"""trials.py [--mutate]: docs/design/compare_builds.py on the files of 0.3.0, on copies of them with one fault each and on what it cannot compare.
With --mutate the script is broken in one place at a time, and the trials have to notice each of them."""
import concurrent.futures, gzip, json, copy, io, os, pathlib, shutil, stat, subprocess, sys, tarfile, tempfile, warnings, zipfile, hashlib, base64
warnings.simplefilter("ignore")
HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = pathlib.Path(os.environ["COMPARE"])
KEPT = pathlib.Path("/root/pytest-waves-check/release-0.3.0")
BUILT = pathlib.Path("/root/pytest-waves-check/r6/h/rel/pub/artifact")
WHL, SDIST = "pytest_waves-0.3.0-py3-none-any.whl", "pytest_waves-0.3.0.tar.gz"
INFO, TOP = "pytest_waves-0.3.0.dist-info/", "pytest_waves-0.3.0/"
WHEEL, RECORD = INFO + "WHEEL", INFO + "RECORD"
STATE = "pytest_waves/state.py"
work = pathlib.Path(tempfile.mkdtemp(prefix="compare-", dir=HERE / "tmp"))

# ---- archives as lists of [info, content], read and written anew
def read_zip(path):
    with zipfile.ZipFile(path) as z: return [[copy.copy(i), z.read(i)] for i in z.infolist()]
def write_zip(path, members, method=zipfile.ZIP_DEFLATED):
    with zipfile.ZipFile(path, "w", method) as z:
        for info, content in members:
            i = zipfile.ZipInfo(info.filename, info.date_time); i.external_attr, i.create_system, i.compress_type = info.external_attr, info.create_system, method
            z.writestr(i, content)
def read_tar(path):
    with tarfile.open(path) as t: return [[copy.copy(i), t.extractfile(i).read() if i.isreg() else b""] for i in t.getmembers()]
def write_tar(path, members):
    with tarfile.open(path, "w:gz", format=tarfile.PAX_FORMAT) as t:
        for info, content in members:
            i = copy.copy(info); i.size = len(content); i.pax_headers = {}
            t.addfile(i, io.BytesIO(content) if i.isreg() else None)
def name(member): return member[0].filename if isinstance(member[0], zipfile.ZipInfo) else member[0].name
def pick(members, n): [m] = [m for m in members if name(m) == n]; return m

number = iter(range(10**6))
def directory(whl=None, sdist=None, source=BUILT, extra=(), names=(WHL, SDIST), **how):
    """A copy of a directory with its two files; whl and sdist change the members of the one that is written anew."""
    d = work / f"d{next(number)}"; d.mkdir()
    for n, new, change, read, write in (WHL, names[0], whl, read_zip, write_zip), (SDIST, names[1], sdist, read_tar, write_tar):
        if change is None: shutil.copy2(source / n, d / new)
        else:
            members = read(source / n); members = change(members) or members; write(d / new, members, **(how if n == WHL else {}))
    for n, content in extra: (d / n).mkdir() if content is None else (d / n).write_bytes(content)
    return d

# ---- changes
def content(n, f):
    def change(members): m = pick(members, n); new = f(m[1]); assert new != m[1], n; m[1] = new
    return change
def chain(*changes):
    def change(members):
        for c in changes: members = c(members) or members
        return members
    return change
def add(n, text, twin):
    def change(members): m = [copy.copy(pick(members, twin)[0]), text]; setattr(m[0], "filename" if isinstance(m[0], zipfile.ZipInfo) else "name", n); return members + [m]
    return change
def remove(n): return lambda members: [m for m in members if name(m) != n]
def twice(n): return lambda members: members + [copy.copy(pick(members, n))]
def zip_mode(n, f):
    def change(members): i = pick(members, n)[0]; i.external_attr = f(i.external_attr >> 16) << 16
    return change
def tar_info(n, **values):
    def change(members):
        m = pick(members, n)
        for k, v in values.items(): setattr(m[0], k, v)
        if not m[0].isreg(): m[1] = b""
    return change
def digest(text): return base64.urlsafe_b64encode(hashlib.sha256(text).digest()).rstrip(b"=")
def follow(members):
    """The line of WHEEL in RECORD follows WHEEL."""
    w, r = pick(members, WHEEL)[1], pick(members, RECORD)
    r[1] = b"\n".join(b"%s,sha256=%s,%d" % (WHEEL.encode(), digest(w), len(w)) if l.startswith(WHEEL.encode() + b",") else l for l in r[1].split(b"\n"))
def line_of(n, new): return content(RECORD, lambda t: b"\n".join(new(l) if l.startswith(n.encode() + b",") else l for l in t.split(b"\n")))
other_version = content(WHEEL, lambda t: t.replace(b"(84.2.1)", b"(85.0.0)"))
flip = lambda t: t[:100] + bytes([t[100] ^ 1]) + t[101:]
other_hash = lambda l: l.replace(b"sha256=", b"sha256=X")
kept, built = KEPT, BUILT

T = []  # name, kept, built, exit code, what the output has to say
def trial(name, code, k, b, *says): T.append((name, code, k, b, says))
# exit code 0
trial("the kept files and those of the workflow", 0, kept, built, "compared 12 members, 12 of them files", "compared 47 members, 42 of them files", "the time (12 members)", "the time (47 members)", "the owner (47 members)", "who may read and write, 664 and 644 (34 members)",
      *(hashlib.sha256((d / n).read_bytes()).hexdigest() for d in (kept, built) for n in (WHL, SDIST)))
if (HERE / "umask-002").exists(): trial("built under umask 002", 0, HERE / "umask-002/tree/dist", built, "who may read and write, 664 and 644", "compared 12 members")
if (HERE / "umask-077").exists(): trial("built under umask 077", 0, HERE / "umask-077/tree/dist", built, "who may read and write, 600 and 644", "who may read and write, 700 and 755")
trial("another version of setuptools, RECORD follows", 0, kept, directory(chain(other_version, follow)), "the line Generator of WHEEL, Generator: setuptools (84.2.1) and Generator: setuptools (85.0.0) (1 member)", "the line of WHEEL in RECORD (1 member)")
trial("written anew without a fault", 0, kept, directory(lambda m: m, lambda m: m))
trial("in another order", 0, kept, directory(lambda m: m[::-1], lambda m: m[:1] + m[:0:-1]))
trial("not compressed", 0, kept, directory(lambda m: m, method=zipfile.ZIP_STORED))
trial("without SHA256SUMS", 0, directory(source=kept), built)
trial("sticky bit", 0, kept, directory(zip_mode(STATE, lambda m: m | stat.S_ISUID), tar_info(TOP + "README.md", mode=0o4644)))
trial("the owner may no longer execute, but others may", 0, directory(zip_mode(STATE, lambda m: m | 0o111), source=kept), directory(zip_mode(STATE, lambda m: m | 0o100)), "who may read and write, 755 and 744")
# exit code 1: the faults of 2.4
trial("a changed byte in the wheel", 1, kept, directory(content(STATE, flip)), f"{WHL}: {STATE!r} has other contents")
trial("a changed byte in the sdist", 1, kept, directory(sdist=content(TOP + "README.md", flip)), f"{SDIST}: {TOP + 'README.md'!r} has other contents")
trial("a member more in the wheel", 1, kept, directory(add("pytest_waves/new.py", b"x = 1\n", STATE)), f"{WHL}: 'pytest_waves/new.py' is only in the built file")
trial("a member less in the wheel", 1, kept, directory(remove(STATE)), f"{WHL}: {STATE!r} is only in the kept file")
trial("a member more in the sdist", 1, kept, directory(sdist=add(TOP + "tests/new.py", b"x = 1\n", TOP + "README.md")), f"{SDIST}: {TOP + 'tests/new.py'!r} is only in the built file")
trial("a member less in the sdist", 1, kept, directory(sdist=remove(TOP + "README.md")), f"{SDIST}: {TOP + 'README.md'!r} is only in the kept file")
trial("a name twice in the wheel", 1, kept, directory(twice(STATE)), f"{WHL}: {STATE!r} comes 2 times in the built file")
trial("a name twice in the sdist", 1, kept, directory(sdist=twice(TOP + "README.md")), f"{SDIST}: {TOP + 'README.md'!r} comes 2 times in the built file")
trial("another line of WHEEL, RECORD follows", 1, kept, directory(chain(content(WHEEL, lambda t: t.replace(b"Root-Is-Purelib: true", b"Root-Is-Purelib: false")), follow)), f"{WHL}: {WHEEL!r} has other contents")
for other in b"flit 3.12.0", b"bdist_wheel (0.45.1)", b"setuptools-fork (84.2.1)", b"setuptools 84.2.1", b"setuptools (84.2.1) x", b" setuptools (84.2.1)":
    trial(f"another builder, {other.decode()!r}, RECORD follows", 1, kept, directory(chain(content(WHEEL, lambda t: t.replace(b"setuptools (84.2.1)", other)), follow)), f"{WHL}: {WHEEL!r} has other contents")
trial("another version, RECORD as it was", 1, kept, directory(other_version), f"{WHL}: {RECORD!r} does not give the hash and the size of {WHEEL!r} in the built file")
trial("the line of WHEEL in RECORD alone", 1, kept, directory(line_of(WHEEL, other_hash)), f"{WHL}: {RECORD!r} has other contents")
trial("the line of another file in RECORD", 1, kept, directory(line_of(STATE, other_hash)), f"{WHL}: {RECORD!r} has other contents")
trial("a link in the place of a file, wheel", 1, kept, directory(zip_mode(STATE, lambda m: stat.S_IFLNK | 0o644)), f"{WHL}: {STATE!r} is a file in the kept file and a symbolic link in the built one")
trial("a link in the place of a file, sdist", 1, kept, directory(sdist=tar_info(TOP + "README.md", type=tarfile.SYMTYPE, linkname="LICENSE")), f"{SDIST}: {TOP + 'README.md'!r} is a file in the kept file and a symbolic link in the built one")
trial("a hard link in the place of a file, sdist", 1, kept, directory(sdist=tar_info(TOP + "README.md", type=tarfile.LNKTYPE, linkname=TOP + "LICENSE")), f"{SDIST}: {TOP + 'README.md'!r} is a file in the kept file and a hard link in the built one")
trial("an executable bit in the wheel", 1, kept, directory(zip_mode(STATE, lambda m: m | 0o100)), f"{WHL}: {STATE!r} is executable in the built file alone")
trial("an executable bit in the sdist", 1, kept, directory(sdist=tar_info(TOP + "README.md", mode=0o755)), f"{SDIST}: {TOP + 'README.md'!r} is executable in the built file alone")
trial("another version in the name of the wheel", 1, kept, directory(names=("pytest_waves-0.3.1-py3-none-any.whl", SDIST)), f"the kept file is {WHL}, the built one pytest_waves-0.3.1-py3-none-any.whl")
trial("another version in the name of the sdist", 1, kept, directory(names=(WHL, "pytest_waves-0.3.1.tar.gz")), f"the kept file is {SDIST}, the built one pytest_waves-0.3.1.tar.gz")
for n in "pytest_waves-0.2.1-py3-none-any.whl", "pytest_waves-0.4.0-py3-none-any.whl", "pytest_waves-0.2.1.tar.gz", "pytest_waves-0.4.0.tar.gz":
    trial(f"{n} beside those of the workflow", 1, kept, directory(extra=[(n, (built / (WHL if n.endswith("whl") else SDIST)).read_bytes())]), f"has {n!r} beside its two files")
trial("a file of another kind beside those of the workflow", 1, kept, directory(extra=[("notes.txt", b"x")]), "has 'notes.txt' beside its two files")
trial("SHA256SUMS beside those of the workflow", 1, kept, directory(extra=[("SHA256SUMS", b"x")]), "has 'SHA256SUMS' beside its two files")
trial("a directory beside those of the workflow", 1, kept, directory(extra=[("dir", None)]), "has 'dir' beside its two files")
# exit code 1: more
trial("an executable bit of the others alone, sdist", 1, kept, directory(sdist=tar_info(TOP + "README.md", mode=0o645)), f"{SDIST}: {TOP + 'README.md'!r} is executable in the built file alone")
trial("a directory that nobody may enter", 0, kept, directory(sdist=tar_info(TOP + "tests", mode=0o600)), "who may read and write, 755 and 600 (1 member)")
trial("another builder in the kept wheel", 1, directory(chain(content(WHEEL, lambda t: t.replace(b"setuptools (84.2.1)", b"flit 3.12.0")), follow), source=kept), built, f"{WHL}: {WHEEL!r} has other contents")
trial("a directory in the place of a file, sdist", 1, kept, directory(sdist=tar_info(TOP + "README.md", type=tarfile.DIRTYPE)), "a file in the kept file and a directory in the built one")
link = lambda to: tar_info(TOP + "README.md", type=tarfile.SYMTYPE, linkname=to)
trial("another target of a link, sdist", 1, directory(sdist=link("LICENSE"), source=kept), directory(sdist=link("CHANGELOG.md")), f"{SDIST}: {TOP + 'README.md'!r} links to 'LICENSE' in the kept file and to 'CHANGELOG.md' in the built one")
trial("the same link in both, sdist", 0, directory(sdist=link("LICENSE"), source=kept), directory(sdist=link("LICENSE")))
zip_link = lambda to: chain(zip_mode(STATE, lambda m: stat.S_IFLNK | 0o644), content(STATE, lambda t: to))
trial("another target of a link, wheel", 1, directory(zip_link(b"a"), source=kept), directory(zip_link(b"b")), f"{WHL}: {STATE!r} has other contents")
without_type = zip_mode(STATE, lambda m: stat.S_IMODE(m) | 0o111)  # pip installs it as 644
for side, source in ("kept", kept), ("built", built):
    one, other = directory(without_type, source=source), directory(zip_mode(STATE, lambda m: m | 0o111), source=built if side == "kept" else kept)
    trial(f"a member of the wheel without a type, executable by its mode, {side}", 1, *((one, other) if side == "kept" else (other, one)), f"{WHL}: {STATE!r} is a member of the type 0 in the {side} file" if side == "kept" else f"{WHL}: {STATE!r} is a file in the kept file and a member of the type 0 in the built one")
trial("an executable bit in the kept wheel", 1, directory(zip_mode(STATE, lambda m: m | 0o111), source=kept), built, f"{WHL}: {STATE!r} is executable in the kept file alone")
trial("a name twice in the kept wheel", 1, directory(twice(STATE), source=kept), built, "comes 2 times in the kept file")
trial("another version and one more line in WHEEL", 1, kept, directory(chain(other_version, content(WHEEL, lambda t: t + b"\n"), follow)), f"{WHL}: {WHEEL!r} has other contents")
trial("a second line Generator", 1, kept, directory(chain(content(WHEEL, lambda t: t.replace(b"Root", b"Generator: setuptools (84.2.1)\nRoot")), follow)), f"{WHL}: {WHEEL!r} has other contents")
trial("an empty line in the place of Generator", 1, kept, directory(chain(content(WHEEL, lambda t: t.replace(b"Generator: setuptools (84.2.1)", b"")), follow)), f"{WHL}: {WHEEL!r} has other contents")
trial("another version, the line in RECORD empty", 1, kept, directory(chain(other_version, line_of(WHEEL, lambda l: b""))), f"{WHL}: {RECORD!r} has other contents")
trial("another version, RECORD follows and has another line of another file", 1, kept, directory(chain(other_version, follow, line_of(STATE, other_hash))), f"{WHL}: {RECORD!r} has other contents")
trial("another version, RECORD follows and has a line more", 1, kept, directory(chain(other_version, follow, content(RECORD, lambda t: t + b"x,,\n"))), f"{WHL}: {RECORD!r} has other contents")
trial("another version, RECORD without a line of WHEEL on both sides", 1, directory(content(RECORD, lambda t: b"\n".join(l for l in t.split(b"\n") if not l.startswith(WHEEL.encode()))), source=kept), directory(chain(other_version, content(RECORD, lambda t: b"\n".join(l for l in t.split(b"\n") if not l.startswith(WHEEL.encode()))))), "does not give the hash and the size of", "in the kept file", "in the built file")
trial("another version, no RECORD on both sides", 1, directory(remove(RECORD), source=kept), directory(chain(other_version, remove(RECORD))), "does not give the hash and the size of", "in the kept file", "in the built file")
trial("another version, WHEEL of a package inside of the wheel", 1, directory(add("a/b.dist-info/WHEEL", b"Generator: setuptools (1)\n", STATE), source=kept), directory(add("a/b.dist-info/WHEEL", b"Generator: setuptools (2)\n", STATE)), "'a/b.dist-info/WHEEL' has other contents")
trial("both files with a fault each", 1, kept, directory(content(STATE, flip), content(TOP + "README.md", flip)), f"{WHL}: {STATE!r} has", f"{SDIST}: {TOP + 'README.md'!r} has")
# ---- the review's: the hash and the size of WHEEL, a place far into a long line, the two sides
def hash_line(how):
    def change(members):
        w, r = pick(members, WHEEL)[1], pick(members, RECORD)
        new = how(w)
        r[1] = b"\n".join(new if l.startswith(WHEEL.encode() + b",") else l for l in r[1].split(b"\n"))
    return change
said = f"{RECORD!r} does not give the hash and the size of {WHEEL!r} in the "
W_ = WHEEL.encode()
faults = {
    "a wrong hash": lambda w: b"%s,sha256=%s,%d" % (W_, digest(w + b"x"), len(w)),
    "a wrong size": lambda w: b"%s,sha256=%s,%d" % (W_, digest(w), len(w) + 1),
    "no hash and no size": lambda w: b"%s,," % W_,
    "no size": lambda w: b"%s,sha256=%s," % (W_, digest(w)),
    "a hash of another name": lambda w: b"%s,md5=%s,%d" % (W_, base64.urlsafe_b64encode(hashlib.md5(w).digest()).rstrip(b"="), len(w)),
    "a hash with its padding": lambda w: b"%s,sha256=%s=,%d" % (W_, digest(w), len(w)),
    "a field more before the hash": lambda w: b"%s,x,sha256=%s,%d" % (W_, digest(w), len(w)),
    "a field more behind the size": lambda w: b"%s,sha256=%s,%d,x" % (W_, digest(w), len(w)),
    "zeros before the size": lambda w: b"%s,sha256=%s,%06d" % (W_, digest(w), len(w)),
    "a size of 5000 digits": lambda w: b"%s,sha256=%s,%s" % (W_, digest(w), b"9" * 5000),
    "its line twice": lambda w: b"\n".join([b"%s,sha256=%s,%d" % (W_, digest(w), len(w))] * 2),
}
for what, how in faults.items():
    trial(f"another version, {what}, built", 1, kept, directory(chain(other_version, hash_line(how))), said + "built file")
    trial(f"another version, {what}, kept", 1, directory(chain(other_version, hash_line(how)), source=kept), built, said + "kept file")
    trial(f"{what} on both sides, WHEEL the same", 1, directory(hash_line(how), source=kept), directory(hash_line(how)), said + "built file", said + "kept file")
for algorithm in "sha384", "sha512":
    good = lambda w, a=algorithm: b"%s,%s=%s,%d" % (W_, a.encode(), base64.urlsafe_b64encode(hashlib.new(a, w).digest()).rstrip(b"="), len(w))
    trial(f"another version, {algorithm} in RECORD on both sides", 0, directory(hash_line(good), source=kept), directory(chain(other_version, hash_line(good))), "the line of WHEEL in RECORD (1 member)")
    trial(f"another version, {algorithm} in RECORD on one side", 0, kept, directory(chain(other_version, hash_line(good))), "the line of WHEEL in RECORD (1 member)")
readme = pick(read_tar(built / SDIST), TOP + "README.md")[1].split(b"\n")
long_ = max(range(len(readme)), key=lambda n: len(readme[n])); place = 1500; assert len(readme[long_]) > 2000
def in_long_line(new):
    def f(text): lines = text.split(b"\n"); lines[long_] = new(lines[long_]); return b"\n".join(lines)
    return content(TOP + "README.md", f)
l = readme[long_]; other = bytes([l[place] ^ 1])
trial("a byte far into a long line", 1, kept, directory(sdist=in_long_line(lambda l: l[:place] + other + l[place + 1:])), f"first in line {long_ + 1} at byte {place + 1}, {l[place - 40:place + 60]!r} in the kept file and {(l[place - 40:place] + other + l[place + 1:place + 60])!r} in the built one")
trial("a long line that goes on", 1, kept, directory(sdist=in_long_line(lambda l: l + b" more")), f"at byte {len(l) + 1}, {l[-40:]!r} in the kept file and {(l[-40:] + b' more')!r} in the built one")
trial("a long line cut off", 1, kept, directory(sdist=in_long_line(lambda l: l[:place])), f"at byte {place + 1}, {l[place - 40:place + 60]!r} in the kept file and {l[place - 40:place]!r} in the built one")
trial("a line more at the end", 1, kept, directory(sdist=content(TOP + "README.md", lambda t: t + b"one more\n")), "b'' in the kept file and b'one more' in the built one")
trial("a line less at the end", 1, kept, directory(sdist=content(TOP + "README.md", lambda t: t[:-1])), "at byte 1, b'' in the kept file and no such line in the built one")
third = readme[2]; assert 60 < len(third) < 100
trial("a byte near the beginning of a line", 1, kept, directory(sdist=content(TOP + "README.md", lambda t: t.replace(third, third[:5] + b"X" + third[6:]))), f"first in line 3 at byte 6, {third[:65]!r} in the kept file and {(third[:5] + b'X' + third[6:65])!r} in the built one")
trial("the first byte", 1, kept, directory(sdist=content(TOP + "README.md", lambda t: b"X" + t[1:])), "first in line 1 at byte 1, b'# pytest-waves' in the kept file and b'X pytest-waves' in the built one")
trial("the sides", 0, kept, built, "!the line Generator", "!the line of WHEEL", f"kept: {kept / WHL}, ", f"kept: {kept / SDIST}, ", f"built: {built / WHL}, ", f"built: {built / SDIST}, ")

# exit code 2
def only(source, *names):
    d = work / f"d{next(number)}"; d.mkdir()
    for n in names: shutil.copy2(source / n, d / n)
    return d
def put(source, n, data): d = only(source, WHL, SDIST); (d / n).write_bytes(data); return d
for n, other in (WHL, SDIST), (SDIST, WHL):
    trial(f"only {n} on the side of the workflow", 2, kept, only(built, n), "has no file *" + (".tar.gz" if n == WHL else ".whl"))
    trial(f"only {n} on the side of the kept ones", 2, only(kept, n), built, "has no file *" + (".tar.gz" if n == WHL else ".whl"))
    for side, source in ("kept", kept), ("built", built):
        whole = (source / n).read_bytes()
        for what, data in (("no archive", b"hello\n" * 100), ("empty", b""), ("half", whole[:len(whole) // 2]), ("without its last four bytes", whole[:-4]), ("damaged inside", whole[:5000] + bytes([whole[5000] ^ 0xFF]) + whole[5001:])):
            bad = put(source, n, data)
            trial(f"{n}, {side}: {what}", 2, bad if side == "kept" else kept, bad if side == "built" else built, f"{bad / n} cannot be read")
    trial(f"{n} the same on both sides", 2, kept, put(built, n, (kept / n).read_bytes()), f"{n} is the same on both sides")
# what stands behind the end of the sdist: pip reads a further gzip part, also behind zero bytes
def parts(source, between, changed=True):
    """The sdist in two gzip parts with something between them; the second holds a further conftest.py, or the end of the same archive."""
    raw = gzip.decompress((source / SDIST).read_bytes())
    if not changed: return gzip.compress(raw[:5120], mtime=1) + between + gzip.compress(raw[5120:], mtime=1)
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        end = max(m.offset_data + (m.size + 511) // 512 * 512 for m in t.getmembers()); m = copy.copy(t.getmember(TOP + "tests/conftest.py")); text = t.extractfile(m).read() + b"x = 'other'\n"
    more = io.BytesIO(); m.size, m.pax_headers = len(text), {}
    with tarfile.open(fileobj=more, mode="w", format=tarfile.PAX_FORMAT) as t: t.addfile(m, io.BytesIO(text))
    return gzip.compress(raw[:end], mtime=1) + between + gzip.compress(more.getvalue(), mtime=1)
for side, source in ("kept", kept), ("built", built):
    pair_ = lambda data: (put(source, SDIST, data), built) if side == "kept" else (kept, put(source, SDIST, data))
    whole = (source / SDIST).read_bytes()
    trial(f"the sdist in two gzip parts, {side}", 0, *pair_(parts(source, b"", changed=False)), "compared 47 members")
    trial(f"a further gzip part with another conftest.py, {side}", 1, *pair_(parts(source, b"")), f"'{TOP}tests/conftest.py' comes 2 times in the {side} file")
    for what, data in (("zero bytes and a further gzip part", parts(source, b"\0" * 512)), ("zero bytes behind the end", whole + b"\0" * 512), ("other bytes behind the end", whole + b"more"), ("the beginning of a gzip part behind the end", whole + whole[:100])):
        trial(f"{what}, {side}", 2, *pair_(data), f"{SDIST} cannot be read")
trial("an empty directory", 2, kept, only(built), "has no file *.whl", "has no file *.tar.gz")
for n in "pytest_waves-0.2.1-py3-none-any.whl", "pytest_waves-0.4.0.tar.gz", "pytest_waves-0.3.0.zip", "notes.txt":
    trial(f"{n} beside the kept files", 2, directory(source=kept, extra=[(n, b"x")]), built, f"has {n!r} beside its two files")
trial("the same directory twice, kept", 2, kept, kept, f"{WHL} is the same on both sides", f"{SDIST} is the same on both sides")
trial("the same directory twice, built", 2, built, built, f"{WHL} is the same on both sides", f"{SDIST} is the same on both sides")
trial("a path that is not there", 2, kept, pathlib.Path("/nonexistent/x"), "cannot be read")
trial("a file in the place of a directory", 2, kept, built / WHL, "cannot be read")
trial("a fault in a copy of a kept file", 2, kept, directory(content(STATE, flip), source=kept), f"{WHL}: {STATE!r} has other contents", f"{SDIST} is the same on both sides")
trial("a directory by the name of the wheel", 2, kept, directory(names=("x", SDIST), extra=[(WHL, None)]), "cannot be read")

def run(script, k, b):
    p = subprocess.run([sys.executable, "-I", str(script), str(k), str(b)], capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout + p.stderr
def verdict(script, t):
    name, code, k, b, says = t
    got, out = run(script, k, b)
    problems = [f"exit code {got} instead of {code}"] * (got != code) + [f"does not say {s!r}" for s in says if not s.startswith("!") and s not in out] + [f"says {s[1:]!r}" for s in says if s.startswith("!") and s[1:] in out] + ["a traceback"] * ("Traceback" in out) + ["a warning"] * ("Warning" in out)
    return name, code, got, problems, out

MUTATIONS = json.loads((HERE / "mutations.json").read_text()) if "--mutate" in sys.argv else []
with concurrent.futures.ThreadPoolExecutor(12) as pool:
    results = list(pool.map(lambda t: verdict(SCRIPT, t), T))
    bad = [r for r in results if r[3]]
    for name, code, got, problems, out in results:
        print(f"{'FAIL' if problems else 'ok  '} {got} {name}" + "".join(f"\n       {p}" for p in problems) + (f"\n{out}" if problems else ""))
    print(f"{len(results)} trials, {len(bad)} failed; exit codes: " + ", ".join(f"{c}: {sum(r[1] == c for r in results)}" for c in (0, 1, 2)))
    usage = subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True); print("without arguments: exit", usage.returncode, "and the docstring" if "Exit codes" in usage.stdout else "NO DOCSTRING")
    if MUTATIONS:
        source, missed = SCRIPT.read_text(encoding="utf-8"), []
        def mutant(i):
            title, old, new = MUTATIONS[i]
            assert source.count(old) == 1, (title, source.count(old))
            path = work / f"mutant{i}.py"; path.write_text(source.replace(old, new), encoding="utf-8"); compile(path.read_text(encoding="utf-8"), str(path), "exec")
            return title, path
        def first(path): return next((r[0] for r in (verdict(path, t) for t in T) if r[3]), None)
        mutants = [mutant(i) for i in range(len(MUTATIONS))]
        for (title, path), noticed in zip(mutants, pool.map(first, [path for _, path in mutants])):
            print(f"{'noticed' if noticed else 'MISSED '} {title}: {noticed or '-'}"); missed += [title] * (not noticed)
        print(f"{len(MUTATIONS)} changes, {len(missed)} missed", missed)
shutil.rmtree(work)
sys.exit(bool(bad))

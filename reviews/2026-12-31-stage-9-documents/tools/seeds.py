"""Faulty copies of the built files of a release, one fault each, for a script that compares two builds.

Usage: python -I seeds.py KEPT BUILT WORK SCRIPT [SCRIPT ...]      (UMASK002: a directory with a build made under umask 002, if there is one)
Each fault but one goes into a copy of BUILT; every SCRIPT is run as `python -I SCRIPT KEPT COPY`.  Prints the exit codes.
"""
import copy, hashlib, base64, io, os, shutil, subprocess, sys, tarfile, zipfile
from pathlib import Path

kept, built, work = map(Path, sys.argv[1:4]); scripts = sys.argv[4:]
WHL = next(built.glob("*.whl")).name; TGZ = next(built.glob("*.tar.gz")).name
TOP = TGZ.removesuffix(".tar.gz"); INFO = TOP + ".dist-info"

def wheel(target, change):
    """Write the wheel again with the members that CHANGE gives: a list of (ZipInfo, bytes)."""
    with zipfile.ZipFile(built / WHL) as z: members = [(copy.copy(i), z.read(i)) for i in z.infolist()]
    with zipfile.ZipFile(target / WHL, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in change(members): z.writestr(info, data)

def sdist(target, change):
    """Write the sdist again with the members that CHANGE gives: a list of (TarInfo, bytes or None)."""
    with tarfile.open(built / TGZ) as t: members = [(m, t.extractfile(m).read() if m.isfile() else None) for m in t.getmembers()]
    with tarfile.open(target / TGZ, "w:gz", format=tarfile.PAX_FORMAT) as t:
        for info, data in change(members):
            if data is not None: info.size = len(data)
            t.addfile(info, io.BytesIO(data) if data is not None else None)

def edit(name, f):
    def change(members):
        assert sum(getattr(i, "filename", None) == name or getattr(i, "name", None) == name for i, _ in members) == 1, name
        return [(i, f(d) if name in (getattr(i, "filename", None), getattr(i, "name", None)) else d) for i, d in members]
    return change

def flip(data): return data[:100] + bytes([data[100] ^ 1]) + data[101:]
def line(start, new):
    def f(data):
        lines = data.decode().split("\n"); hit = [n for n, l in enumerate(lines) if l.startswith(start)]; assert len(hit) == 1, (start, hit)
        lines[hit[0]] = new(lines[hit[0]]); return "\n".join(lines).encode()
    return f
def other_hash(l):
    name, digest, size = l.rsplit(",", 2); return f"{name},{digest[:-1]}{'A' if digest[-1] != 'A' else 'B'},{size}"
def recorded(members, name):
    """The line of NAME in RECORD made right for the contents that MEMBERS have now."""
    data = next(d for i, d in members if i.filename == name); digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
    return edit(f"{INFO}/RECORD", line(name + ",", lambda l: f"{name},sha256={digest},{len(data)}"))(members)
def generator(new, record=True):
    def change(members):
        members = edit(f"{INFO}/WHEEL", line("Generator:", lambda l: new))(members)
        return recorded(members, f"{INFO}/WHEEL") if record else members
    return change
def same(members): return members
def twice(members): return members + [(copy.copy(members[0][0]), members[0][1])]
def without(name):
    return lambda members: [(i, d) for i, d in members if name not in (getattr(i, "filename", None), getattr(i, "name", None))]
def more_wheel(members): return members + [(zipfile.ZipInfo("pytest_waves/extra.py", (2026, 12, 31, 0, 0, 0)), b"x = 1\n")]
def more_sdist(members): info = tarfile.TarInfo(f"{TOP}/extra.py"); return members + [(info, b"x = 1\n")]
def link(name, target):
    def change(members):
        out = []
        for i, d in members:
            if i.name == name: i = copy.copy(i); i.type = tarfile.SYMTYPE; i.linkname = target; i.size = 0; d = None
            out.append((i, d))
        return out
    return change
def executable_sdist(name):
    def change(members):
        for i, d in members:
            if i.name == name: i.mode |= 0o111
        return members
    return change
def executable(name):
    def change(members):
        for i, d in members:
            if i.filename == name: i.external_attr |= 0o111 << 16
        return members
    return change

def files(target, w=None, s=None):
    wheel(target, w) if w else shutil.copy(built / WHL, target / WHL)
    sdist(target, s) if s else shutil.copy(built / TGZ, target / TGZ)
MOD = "pytest_waves/plugin.py"; SRC = f"{TOP}/src/pytest_waves/plugin.py"
def third(t):
    """The kept files with a third archive beside them."""
    more = t.with_name(t.name + "-kept"); shutil.rmtree(more, ignore_errors=True); shutil.copytree(kept, more)
    shutil.copy(kept / WHL, more / "other-1.0-py3-none-any.whl"); return more
CASES = [
    ("0  the files of the workflow as they are", 0, lambda t: files(t)),
    ("0  written again without a change", 0, lambda t: files(t, same, same)),
    ("0  another version of setuptools, RECORD follows", 0, lambda t: files(t, generator("Generator: setuptools (99.1.0)"))),
    ("1  a file of another kind beside those of the workflow", 1, lambda t: (files(t), (t / "SHA256SUMS").write_text("x\n"))),
    ("1  a changed byte in a module of the wheel", 1, lambda t: files(t, edit(MOD, flip))),
    ("1  the same, RECORD follows", 1, lambda t: files(t, lambda m: recorded(edit(MOD, flip)(m), MOD))),
    ("1  a changed byte in the sdist", 1, lambda t: files(t, None, edit(SRC, flip))),
    ("1  a member more in the wheel", 1, lambda t: files(t, more_wheel)),
    ("1  a member less in the wheel", 1, lambda t: files(t, without(MOD))),
    ("1  a member more in the sdist", 1, lambda t: files(t, None, more_sdist)),
    ("1  a member less in the sdist", 1, lambda t: files(t, None, without(SRC))),
    ("1  a name twice in the wheel", 1, lambda t: files(t, twice)),
    ("1  a name twice in the sdist", 1, lambda t: files(t, None, twice)),
    ("1  another tag in WHEEL, RECORD follows", 1, lambda t: files(t, lambda m: recorded(edit(f"{INFO}/WHEEL", line("Tag:", lambda l: "Tag: py2-none-any"))(m), f"{INFO}/WHEEL"))),
    ("1  another builder than setuptools in WHEEL, RECORD follows", 1, lambda t: files(t, generator("Generator: other 1.0"))),
    ("1  another version of setuptools, RECORD stays", 1, lambda t: files(t, generator("Generator: setuptools (99.1.0)", False))),
    ("1  the line of WHEEL in RECORD alone", 1, lambda t: files(t, edit(f"{INFO}/RECORD", line(f"{INFO}/WHEEL,", other_hash)))),
    ("1  the line of a module in RECORD", 1, lambda t: files(t, edit(f"{INFO}/RECORD", line(MOD + ",", other_hash)))),
    ("1  another version of setuptools, and the line of a module in RECORD", 1, lambda t: files(t, lambda m: edit(f"{INFO}/RECORD", line(MOD + ",", other_hash))(generator("Generator: setuptools (99.1.0)")(m)))),
    ("1  a link in the place of a file in the sdist", 1, lambda t: files(t, None, link(SRC, "/etc/passwd"))),
    ("1  another version in the name of the wheel", 1, lambda t: (files(t), (t / WHL).rename(t / WHL.replace("0.3.0", "0.3.1")))),
    ("1  another version in the name of the sdist", 1, lambda t: (files(t), (t / TGZ).rename(t / TGZ.replace("0.3.0", "0.3.1")))),
    ("1  an executable bit in the wheel", 1, lambda t: files(t, executable(MOD))),
    ("1  an executable bit in the sdist", 1, lambda t: files(t, None, executable_sdist(SRC))),
    *([("0  a build under umask 002", 0, lambda t: [shutil.copy(f, t) for f in Path(os.environ["UMASK002"]).iterdir()])] if "UMASK002" in os.environ else []),
    ("2  the kept files given twice", 2, lambda t: [shutil.copy(f, t) for f in kept.iterdir()]),
    ("2  the kept wheel beside the sdist of the workflow", 2, lambda t: (files(t), shutil.copy(kept / WHL, t / WHL))),
    ("2  one file alone", 2, lambda t: shutil.copy(built / WHL, t / WHL)),
    ("2  an empty directory", 2, lambda t: None),
    ("1  a second wheel beside those of the workflow", 1, lambda t: (files(t), shutil.copy(built / WHL, t / "other-1.0-py3-none-any.whl"))),
    ("2  a third archive beside the kept ones", 2, lambda t: files(t), third),
    ("2  a wheel that is no archive", 2, lambda t: (files(t), (t / WHL).write_bytes(b"no archive"))),
    ("2  an sdist that is no archive", 2, lambda t: (files(t), (t / TGZ).write_bytes(b"no archive"))),
    ("2  a wheel cut in half", 2, lambda t: (files(t), (t / WHL).write_bytes((built / WHL).read_bytes()[:30000]))),
    ("2  an sdist cut in half", 2, lambda t: (files(t), (t / TGZ).write_bytes((built / TGZ).read_bytes()[:200000]))),
    ("2  a directory that is not there", 2, None),
]
print("scripts:", *(f"[{n}] {s}" for n, s in enumerate(scripts)))
bad = 0
for number, (title, want, make, *of_kept) in enumerate(CASES):
    target = work / f"{number:02}"
    shutil.rmtree(target, ignore_errors=True)
    if make is not None: target.mkdir(parents=True); make(target)
    got = []
    for script in scripts:
        done = subprocess.run([sys.executable, "-I", script, str(of_kept[0](target) if of_kept else kept), str(target)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        got.append(f"{done.returncode}{' (a traceback)' if 'Traceback' in done.stdout else ''}")
        bad += done.returncode != want
    print(f"{title:75} want {want}, got", *got)
print("other than wanted:", bad)

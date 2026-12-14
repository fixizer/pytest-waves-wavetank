"""Unit-level checks of tests/mutation_part.py at 2884f2d (imported from my clone, unchanged)."""
import importlib.util, os, sys, tempfile, shutil
from pathlib import Path
P = Path("$SP/r288/P")
spec = importlib.util.spec_from_file_location("mutation_part", P / "repo/tests/mutation_part.py")
mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)
S = mp.Sample

def s(t, load=1.0, stalled=10.0, memory=8000, kills=0, space=4000, files=()):
    return S(t, load, stalled, memory, kills, space, tuple(files))

print("== limits and boundaries (_run)")
B = 1_000_000.0
cases = {
    "clean": ([s(B), s(B+15), s(B+30)], []),
    "load 15.99": ([s(B), s(B+15, load=15.99), s(B+30)], []),
    "load 16.00": ([s(B), s(B+15, load=16.00), s(B+30)], []),
    "load 16.00 only in the first sample (the one at the line before)": ([s(B, load=16.0), s(B+15), s(B+30)], []),
    "memory 1024": ([s(B), s(B+15, memory=1024), s(B+30)], []),
    "memory 1023": ([s(B), s(B+15, memory=1023), s(B+30)], []),
    "space 500": ([s(B), s(B+15, space=500), s(B+30)], []),
    "space 499": ([s(B), s(B+15, space=499), s(B+30)], []),
    "kills 0->1 at last": ([s(B), s(B+15), s(B+30, kills=1)], []),
    "kills 1->1": ([s(B, kills=1), s(B+15, kills=1), s(B+30, kills=1)], []),
    "gap 60.0": ([s(B), s(B+60.0), s(B+75)], []),
    "gap 60.0 + 1e-6": ([s(B), s(B+60.000001), s(B+75)], [B+60.000001]),
    "gap 60.04": ([s(B), s(B+60.04), s(B+75)], [B+60.04]),
    "gap 60.4": ([s(B), s(B+60.4), s(B+75)], [B+60.4]),
    "gap 59.96": ([s(B), s(B+59.96), s(B+75)], []),
    "file in the middle": ([s(B), s(B+15, files=["/tmp/pytest.ini"]), s(B+30)], []),
    "file only in the first sample": ([s(B, files=["/tmp/pytest.ini"]), s(B+15), s(B+30)], []),
    "stalled 300 s, nothing else": ([s(B, stalled=0.0), s(B+15), s(B+30, stalled=300.0)], []),
    "stalled not known": ([s(B, stalled=None), s(B+30, stalled=None)], []),
    "two samples only (STALE right after a line)": ([s(B+100), s(B+100.001)], []),
    "one sample": ([s(B+100)], []),
    "first sample IS the first after a gap": ([s(B), s(B+10)], [B]),
    "first sample 0.999 s after": ([s(B+0.999), s(B+10)], [B]),
    "first sample 1.0 s after": ([s(B+1.0), s(B+10)], [B]),
    "first sample 0.5 s BEFORE the resumed one (the gap is inside)": ([s(B-0.5), s(B+10)], [B]),
    "resumed sample is the LAST of the run, 5 s gap only in this slice": ([s(B-5), s(B)], [B]),
    "two resumed moments, first sample 0.2 s after the second": ([s(B+100.2), s(B+110)], [B, B+100]),
    "clock stepped back 100 s between two samples": ([s(B), s(B-100), s(B-85)], []),
    "clock stepped forward 3600 s": ([s(B), s(B+3600), s(B+3615)], [B+3600]),
}
for name, (samples, resumed) in cases.items():
    print(f"  {name}:\n      {mp._run(samples, resumed)}")

print("== _arguments")
for argv in (
    ["R", "--", "--part", "3/29"],
    ["R", "--nice", "-10", "--cores", "4-7", "--", "--part", "3/29"],
    ["R", "--cores", "0,2", "--nice", "5", "--", "a name with spaces", "--no-waves ignored"],
    ["R", "--start-anyway", "--"],
    ["R", "--nice", "-10", "--start-anyway", "--cores", "4-7", "--start-anyway", "--", "x"],
    ["R", "--", "--start-anyway"],
    ["R", "--state", "after the part was cut off"],
    ["R", "--state"],
    ["R", "--state", "a", "b"],
    ["R", "--state", ""],
    ["R", "--state", "--"],
    ["R", "--start-anyway", "--state", "x"],
    ["R"],
    ["R", "--part", "3/29"],
    ["--part", "3/29"],
    ["--", "x"],
    [],
    ["", "--", "x"],
    ["R", "--nice", "x", "--", "w"],
    ["R", "--nice", "1.5", "--", "w"],
    ["R", "--nice", "+5", "--", "w"],
    ["R", "--nice", " 5", "--", "w"],
    ["R", "--nice", "-30", "--", "w"],
    ["R", "--nice", "99999999999999999999999", "--", "w"],
    ["R", "--nice", "٣", "--", "w"],
    ["R", "--nice=5", "--", "w"],
    ["R", "--cores", "7-4", "--", "w"],
    ["R", "--cores", "4-", "--", "w"],
    ["R", "--cores", "", "--", "w"],
    ["R", "--cores", "4-7,4", "--", "w"],
    ["R", "--cores", "4-7,", "--", "w"],
    ["R", "--cores", "-3", "--", "w"],
    ["R", "--cores", "4 - 7", "--", "w"],
    ["R", "--cores", "4095", "--", "w"],
    ["R", "--cores", "4096", "--", "w"],
    ["R", "--cores", "0-0", "--", "w"],
    ["R", "--cores", "1,1,1", "--", "w"],
    ["R", "--cores", "٤-٧", "--", "w"],
    ["R", "--nice", "--", "w"],
    ["R", "--cores", "--", "w"],
    ["R", "--nice", "-10", "--"],
    ["R", "--", "--", "x"],
    ["R", "--nice", "-10", "--state", "x"],
    ["R", "--", "--state", "x"],
    ["R", "--nice", "1", "--nice", "2", "--", "x"],
    ["R", "--bogus", "--", "x"],
):
    try:
        out = mp._arguments(argv)
        shown = repr(out) if len(repr(out)) < 300 else repr(out)[:300] + "..."
        print(f"  {argv!r}\n      -> {shown}")
    except ValueError as e:
        print(f"  {argv!r}\n      -> ValueError: {e}")
    except Exception as e:
        print(f"  {argv!r}\n      -> {type(e).__name__}: {e}")

print("== _cores")
for text in ("4-7", "0,2", "3", "0-0", "1,1,1", "4-7,4", "7-4", "4-", "-4", "", ",", "4,,5", "4095", "4096", "0-4095", "4-7\n", "0x4", "4_0"):
    try:
        got = mp._cores(text); print(f"   {text!r}: {mp._listed(got) if len(got) < 20 else str(len(got)) + ' cores'}")
    except Exception as e:
        print(f"   {text!r}: {type(e).__name__}: {str(e)[:90]}")

print("== _hindrances")
St = mp.State
for st in (
    St("", [], [], []),
    St(" M tests/mutation_check.py", [], [], []),
    St("", ["/tmp/tox.ini"], [], []),
    St("", [], ["/tmp/tmpabc"], []),
    St("", [], [], ["123 python tests/mutation_check.py", "456 python -m pytest"]),
    St("?? x", ["/tox.ini", "/tmp/setup.py"], ["/tmp/a", "/tmp/b"], ["1 x"]),
    St("\n", [], [], []),
    St("", [], [], [""]),
):
    try:
        print(f"   {st!r}\n      -> {mp._hindrances(st)!r}")
    except Exception as e:
        print(f"   {st!r}\n      -> {type(e).__name__}: {e}")

print("== _configuration_files with another directory")
base = P / "unit-tmp"
shutil.rmtree(base, ignore_errors=True)
(base / "above" / "temporary" / "below").mkdir(parents=True)
temporary = base / "above" / "temporary"
print("  nothing:", [f for f in mp._configuration_files(temporary) if str(base) in f])
missed = 0
for name in mp.CONFIGURATION_FILES:
    for where, want in (("above", True), ("above/temporary", True), ("above/temporary/below", False)):
        f = base / where / name
        f.write_text("")
        found = [x for x in mp._configuration_files(temporary) if str(base) in x]
        if (str(f) in found) != want:
            missed += 1; print(f"  WRONG: {where}/{name}: {'found' if str(f) in found else 'not found'}")
        f.unlink()
print(f"  eight names x (above, in, below): {missed} wrong")
d = temporary / "pytest.ini"; d.mkdir()
print("  a directory named pytest.ini:", [x for x in mp._configuration_files(temporary) if str(base) in x]); d.rmdir()
l = temporary / "tox.ini"; l.symlink_to(base / "nowhere")
print("  a dangling symlink tox.ini:", [x for x in mp._configuration_files(temporary) if str(base) in x]); l.unlink()
print("  all found above my directory right now:", mp._configuration_files(temporary))
link = base / "linktmp"; link.symlink_to(temporary)
(base / "above" / "pytest.toml").write_text("")
print("  through a symlinked temporary directory (its real parent has pytest.toml):", [x.replace(str(base), "") for x in mp._configuration_files(link) if str(base) in x])
print("  _directories through the symlink, with temporary/x/control:", end=" ")
(temporary / "x" / "control").mkdir(parents=True); (temporary / "y").mkdir(); (temporary / "y" / "control").write_text("")
print([x.replace(str(base), "") for x in mp._directories(link)], [x.replace(str(base), "") for x in mp._directories(temporary)])
shutil.rmtree(base)

print("== _sample against the machine")
smp = mp._sample(Path(tempfile.gettempdir()))
print("  ", mp._shown(smp))
print("   /proc/loadavg:", open("/proc/loadavg").read().strip())
print("   MemAvailable:", [l.strip() for l in open("/proc/meminfo") if l.startswith("MemAvailable")])
print("   oom_kill:", [l.strip() for l in open("/proc/vmstat") if l.startswith("oom_kill")])
print("   pressure:", open("/proc/pressure/cpu").read().strip().replace("\n", " | "))
print("== _utc", mp._utc(0), mp._utc(1797125510.999))
print("== subreaper: prctl(PR_GET_CHILD_SUBREAPER) before and after _subreaper()")
import ctypes
libc = ctypes.CDLL(None, use_errno=True)
flag = ctypes.c_int(-1)
print("   before:", libc.prctl(37, ctypes.byref(flag), 0, 0, 0), flag.value)
mp._subreaper()
flag = ctypes.c_int(-1)
print("   after: ", libc.prctl(37, ctypes.byref(flag), 0, 0, 0), flag.value, "| machine", os.uname().machine)

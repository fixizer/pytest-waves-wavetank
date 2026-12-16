"""bmref.py CLONE: the refusal of blockmark's RECORD, through the helper's function, with nothing that can write.

For each RECORD: (1) a plain call, not in a mount namespace of its own (a RECORD that is not refused gets the
namespace refusal, which also writes nothing); (2) a call that believes it is in a namespace, with every way of
writing stubbed (Path.mkdir, shutil.copyfile, open for writing, subprocess) to raise instead: what it would make."""
import builtins, importlib.util, os, shutil, subprocess, sys
from pathlib import Path
P = Path("$SP/r32/P")
clone = sys.argv[1]
spec = importlib.util.spec_from_file_location("part_trials_" + clone, P / clone / "docs/design/part_trials.py")
helper = importlib.util.module_from_spec(spec); spec.loader.exec_module(helper)
link = Path("/root/pytest-waves-review-records/r32/lnk-tmp")
if not link.is_symlink():
    link.symlink_to("/tmp")
records = ["/x-record.txt", "/var/x-record.txt", "/usr/x-record.txt", "/tmp/x/record.txt", "/tmp/record.txt",
           "/var/tmp/x/record.txt", "/usr/tmp/record.txt", str(link / "record.txt"),
           "/root/pytest-waves-review-records/r32/bm-would-run.txt"]
class Would(Exception):
    pass
def stubbed(call):
    real = (Path.mkdir, shutil.copyfile, subprocess.run, subprocess.Popen, builtins.open, os.readlink)
    def no(*a, **k):
        raise Would(f"would write or run: {a[:2]!r}")
    def opener(file, mode="r", *a, **k):
        if any(c in mode for c in "wax+"):
            raise Would(f"would open for writing {file}")
        return real[4](file, mode, *a, **k)
    def readlink(path, *a, **k):
        if str(path) == "/proc/1/ns/mnt":
            return "mnt:[0]"  # another namespace than this one
        return real[5](path, *a, **k)
    Path.mkdir = no; shutil.copyfile = no; subprocess.run = no; subprocess.Popen = no; builtins.open = opener; os.readlink = readlink
    helper.subprocess = subprocess
    try:
        return call()
    except Would as e:
        return f"STOPPED: {e}"
    finally:
        Path.mkdir, shutil.copyfile, subprocess.run, subprocess.Popen, builtins.open, os.readlink = real
for record in records:
    print(f"RECORD {record}")
    if clone != "old":
        try:
            code = helper._blockmark(Path(record), [], ["typed", "blockmark", record])
        except TypeError:
            code = helper._blockmark(Path(record), [])
        print(f"   (1) plain: returned {code}")
    try:
        got = stubbed(lambda: helper._blockmark(Path(record), [], ["typed"]))
    except TypeError:
        got = stubbed(lambda: helper._blockmark(Path(record), []))
    print(f"   (2) as in a namespace, writes stubbed: {got}")
link.unlink()
print("conditions' refusal of DIRECTORY (_refused_directory):")
for directory in ["/", "/tmp", "/tmp/x", "/var", "/var/tmp/x", "/usr", "/usr/tmp", "/root", "/root/pytest-waves-review-records/r32/F"]:
    print(f"   {directory}: {helper._refused_directory(Path(directory)) or 'taken'}")

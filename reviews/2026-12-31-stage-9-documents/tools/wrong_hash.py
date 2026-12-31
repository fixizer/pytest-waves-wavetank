import sys, zipfile, pathlib, subprocess, shutil, re
kept, built, work, script = map(pathlib.Path, sys.argv[1:5])
shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
whl = next(built.glob('*.whl')); sd = next(built.glob('*.tar.gz'))
def make(name, wheel_edit, record_edit):
    d = work/name; d.mkdir(); shutil.copy(sd, d/sd.name)
    with zipfile.ZipFile(whl) as a, zipfile.ZipFile(d/whl.name, 'w', zipfile.ZIP_DEFLATED) as b:
        for i in a.infolist():
            data = a.read(i)
            if i.filename.endswith('/WHEEL'): data = wheel_edit(data)
            if i.filename.endswith('/RECORD'): data = record_edit(data)
            b.writestr(i, data)
    r = subprocess.run([sys.executable, '-I', str(script), str(kept), str(d)], capture_output=True, text=True)
    print(f'{name}: exit {r.returncode}'); print('   ' + '\n   '.join((r.stdout + r.stderr).strip().splitlines()[-4:]))
import base64, hashlib
gen = lambda b: re.sub(rb'(Generator: setuptools) \([^)]*\)', rb'\1 (99.0.0)', b)
with zipfile.ZipFile(whl) as a: new = gen(a.read(next(n for n in a.namelist() if n.endswith('/WHEEL'))))
right = 'sha256=' + base64.urlsafe_b64encode(hashlib.sha256(new).digest()).rstrip(b'=').decode()
def rec(h, size): return lambda b: re.sub(rb'(?m)^(.*/WHEEL),sha256=[^,]*,\d+', lambda m: m[1] + f',{h},{size}'.encode(), b)
make('right-hash', gen, rec(right, len(new)))
make('wrong-hash', gen, rec('sha256=' + 'A'*43, len(new)))
make('wrong-size', gen, rec(right, 1))
make('no-hash', gen, rec('', 0))

# five survivors by their behaviour: unchanged code against the changed copy
SP=$1; W=$(mktemp -d $SP/chk/beh-XXXX); mkdir $W/tmp; cd $W
run() { TMPDIR=$W/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$W/$1 $SP/venv39/bin/python -m pytest -p no:cacheprovider "${@:2}" 2>&1; echo "exit $?"; }
$SP/venv39/bin/python -B - "$SP" 2>/dev/null <<'PY'
import json,sys,shutil; SP=sys.argv[1]
for c in json.load(open(SP+"/chk/cands-run.json")):
    if c["id"] in ("plugin-1-1","plugin-1-3","plugin-3-7","plugin-2-6"):
        shutil.copytree(SP+"/review/src",c["id"]); f=f"{c['id']}/pytest_waves/{c['file']}"; t=open(f).read(); assert t.count(c["old"])==1; open(f,"w").write(t.replace(c["old"],c["new"]))
shutil.copytree(SP+"/review/src","plain")
PY
mkdir p1 p2 p3; printf '[pytest]\nwaves = a b\nwaves_default = a\n' | tee p1/tox.ini p2/tox.ini > p3/tox.ini
printf 'import os\ndef test_1(): os._exit(1)\ndef test_2(): pass\n' > p1/test_a.py
printf 'def test_1(): pass\n' > p2/test_a.py
printf 'import pytest\n@pytest.mark.xfail(strict=True)\ndef test_1(): pass\n@pytest.mark.wave("b")\ndef test_2(): pass\n' > p3/test_a.py
for v in plain plugin-1-1; do echo "== $v: crash with --max-worker-restart=2"; (cd p1; run $v -q -n 2 --max-worker-restart=2 | grep -E "restart|replac|passed|failed|exit" | tail -4); done
for v in plain plugin-1-3; do echo "== $v: --waves-plan -n 2 --dist loadfile"; (cd p2; run $v --waves-plan -n 2 --dist loadfile | tail -4); done
for v in plain plugin-3-7; do echo "== $v: --waves-plan -q"; (cd p2; run $v --waves-plan -q | tail -4); done
for v in plain plugin-2-6; do echo "== $v: strict xfail that passes, then wave b"; (cd p3; run $v -q | tail -4); done

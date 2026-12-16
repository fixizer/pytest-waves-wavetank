#!/usr/bin/env python3
"""Show what the script and the reader list as to be dealt with and to run again, for cases of a directory.

    tools/lists.py [--cases DIR] [--profile] WORD ...
"""
import json
import re
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import diff  # noqa: E402
import reader  # noqa: E402

args = sys.argv[1:]
folder = R / "cases"
profile: dict[str, str] = {}
while args and args[0].startswith("--"):
    option = args.pop(0)
    if option == "--cases":
        folder = R / args.pop(0)
    elif option == "--profile":
        profile = dict(reader.SCRIPT_PROFILE)


def short(text: str) -> str:
    text = re.sub(r"/tmp/[^ ]*/cases/(_base/)?", "", text)
    text = re.sub(r"/root/pytest-waves-check/stage-8/records/", "", text)
    return text[:260]


for manifest in sorted(folder.glob("*/case.json")):
    case = json.loads(manifest.read_text())
    if args and not any(word in case["name"] for word in args):
        continue
    code, out, err = diff.run_script(Path(case["checkout"]), str(case["tests"]), case["records"], case.get("extra"), case.get("env"))
    script = diff.read_script(code, out, err)
    print(f"######## {case['name']}: script {script['exit']}" + (f" ({out.strip().splitlines()[0][:200]})" if code == 2 else ""))
    for title, items in (("script with a report", script["with_report"]), ("script without one", script["without_report"])):
        print(f"  {title}:")
        for item in items:
            print("    " + short(item))
    if script["again"]:
        print(f"  script again: " + "; ".join(f"{name[:40]!r}: {rules[0][:120]}" for name, rules in list(script["again"].items())[:4])
              + (f" and {len(script['again']) - 4} more" if len(script["again"]) > 4 else ""))
    if case.get("extra") is None:
        result = reader.judge(case["records"], Path(case["checkout"]), case["tests"], case.get("choices", {}) | profile)
        print(f"  reader {result.exit_code}" + (f" ({result.error[:200]})" if result.error else ""))
        for title, items in (("reader with a report", result.with_report), ("reader without one", result.without_report)):
            print(f"  {title}:")
            for item in items:
                print("    " + short(item))
        if result.again:
            print(f"  reader again: " + "; ".join(f"{name[:40]!r}: {rules[0][:120]}" for name, rules in list(result.again.items())[:4])
                  + (f" and {len(result.again) - 4} more" if len(result.again) > 4 else ""))

"""The GitHub release of a version against the changelog at its tag: python -I checkrelease.py VERSION   (reads GitHub through gh, changes nothing)"""
import json, re, subprocess, sys
version = sys.argv[1]
repo = "fixizer/pytest-waves"
def gh(*words): return subprocess.run(["gh", *words, "-R", repo], check=True, capture_output=True, text=True).stdout
r = json.loads(gh("release", "view", f"v{version}", "--json", "tagName,name,isDraft,isPrerelease,publishedAt,body,assets,author,targetCommitish,url"))
latest = [x["tagName"] for x in json.loads(gh("release", "list", "--json", "tagName,isLatest")) if x["isLatest"]]
log = subprocess.run(["gh", "api", f"repos/{repo}/contents/CHANGELOG.md?ref=v{version}", "-H", "Accept: application/vnd.github.raw+json"], check=True, capture_output=True, text=True).stdout
entry = re.search(rf"(?ms)^## {re.escape(version)} \([^)]*\)\n(.*?)(?=^## |\Z)", log).group(1).strip()
wanted = f"{entry}\n\nPyPI: https://pypi.org/project/pytest-waves/{version}/"
body = r["body"].replace("\r\n", "\n").strip()
wrong = 0
def told(what, right):
    global wrong; wrong += not right; print("right:" if right else "WRONG:", what)
told(f"tag {r['tagName']}, title {r['name']!r}, by {r['author']['login']}, published {r['publishedAt']}", r["tagName"] == f"v{version}" and r["name"] == f"pytest-waves {version}" and r["author"]["login"] == "fixizer")
told(f"neither draft nor prerelease, {len(r['assets'])} files attached", not r["isDraft"] and not r["isPrerelease"] and not r["assets"])
told(f"latest: {latest}", latest == [f"v{version}"])
told(f"the notes ({len(body)} characters) are the entry of the changelog ({len(entry)}) and the link to PyPI", body == wanted)
if body != wanted:
    import difflib
    print("\n".join(l[:200] for l in difflib.unified_diff(wanted.splitlines(), body.splitlines(), "wanted", "there", lineterm="", n=0)))
print("wrong:", wrong)

"""What PyPI has of a version, through its APIs: python -I checkpypi.py VERSION DIR   (DIR: the files that the release workflow built)

The names and the hashes of the files against those of the workflow, the uploader and the time, the attestations with the repository, the workflow and
the environment that they name, the metadata, and the description against README.md in the sdist.
"""
import base64, hashlib, io, json, sys, tarfile, urllib.request
from pathlib import Path
version, place = sys.argv[1], Path(sys.argv[2])
def get(url, accept="application/json"):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "release-check"}), timeout=30) as r: return r.read()
d = json.loads(get(f"https://pypi.org/pypi/pytest-waves/{version}/json"))
latest = json.loads(get("https://pypi.org/pypi/pytest-waves/json"))["info"]["version"]
print("latest on PyPI:", latest)
mine = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in place.iterdir()}
wrong = 0
def told(what, right):
    global wrong; wrong += not right; print("right:" if right else "WRONG:", what)
told(f"files {sorted(u['filename'] for u in d['urls'])}", {u["filename"] for u in d["urls"]} == set(mine))
for u in d["urls"]:
    data = get(u["url"], "*/*")
    told(f"{u['filename']} {u['upload_time_iso_8601']} {len(data)} bytes, sha256 {u['digests']['sha256'][:12]}", u["digests"]["sha256"] == hashlib.sha256(data).hexdigest() == mine.get(u["filename"]) and not u["yanked"])
    told("  uploaded on 2026-12-31 UTC", u["upload_time_iso_8601"].startswith("2026-12-31"))
    p = json.loads(get(f"https://pypi.org/integrity/pytest-waves/{version}/{u['filename']}/provenance", "application/vnd.pypi.integrity.v1+json"))
    for b in p["attestation_bundles"]:
        s = json.loads(base64.b64decode(b["attestations"][0]["envelope"]["statement"]))
        told(f"  attestation by {b['publisher'].get('repository')} {b['publisher'].get('workflow')} environment {b['publisher'].get('environment')}",
             b["publisher"].get("repository") == "fixizer/pytest-waves" and b["publisher"].get("workflow") == "release.yml" and b["publisher"].get("environment") == "pypi" and s["subject"][0]["name"] == u["filename"] and s["subject"][0]["digest"]["sha256"] == u["digests"]["sha256"])
    if u["filename"].endswith(".tar.gz"):
        with tarfile.open(fileobj=io.BytesIO(data)) as t: readme = t.extractfile(f"pytest_waves-{version}/README.md").read().decode()
i = d["info"]
told("the description is README.md", i["description"].strip() == readme.strip())
told(f"license {i.get('license_expression')}, Python {i['requires_python']}, requires {i['requires_dist']}", i.get("license_expression") == "MIT" and i["requires_python"] == ">=3.11" and i["requires_dist"] == ["pytest>=9.0"])
print("links:", i["project_urls"])
print("wrong:", wrong)

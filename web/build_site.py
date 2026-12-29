"""Build the flasher site: web/build_site.py <out dir> --repo owner/name       all firmware releases of the repository (uses gh)
                           web/build_site.py <out dir> --local <dir with zips>  test with packages of firmware/tools/package_release.py

Browsers may not load release files from github.com directly (no CORS), so the files are copied into the site.
Writes firmware/<version>/<board>/{*.bin, manifest.json} and versions.json. Releases without firmware packages are ignored.
"""
import argparse, glob, io, json, os, re, shutil, subprocess, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--repo"); ap.add_argument("--local")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
for f in ("index.html", "style.css", "app.js", "show.js", "favicon.svg"): shutil.copy(os.path.join(HERE, f), a.out)
shutil.copytree(os.path.join(HERE, "media"), os.path.join(a.out, "media"), dirs_exist_ok=True)
shutil.copytree(os.path.join(HERE, "..", "docs", "img", "models"), os.path.join(a.out, "models"), dirs_exist_ok=True)

def gh(*args): return subprocess.run(["gh", "api", *args], check=True, capture_output=True).stdout

releases = []   # version, date, beta, link, {board: zip bytes}
ZIP = re.compile(r"^grind-zero-(\d+\.\d+\.\d+)-(\w+)\.zip$")
if a.local:
    zips = [(m, f) for f in glob.glob(os.path.join(a.local, "*.zip")) if (m := ZIP.match(os.path.basename(f)))]
    for v in {m[1] for m, f in zips}:
        releases.append((v, "2000-01-01", True, "#", {m[2]: open(f, "rb").read() for m, f in zips if m[1] == v}))
else:
    for r in json.loads(gh(f"repos/{a.repo}/releases?per_page=100")):
        if r["draft"] or not re.fullmatch(r"v\d+\.\d+\.\d+", r["tag_name"]): continue
        z = {m[2]: gh(x["url"], "-H", "Accept: application/octet-stream") for x in r["assets"] if (m := ZIP.match(x["name"])) and "v" + m[1] == r["tag_name"]}
        if z: releases.append((r["tag_name"][1:], r["published_at"][:10], r["prerelease"], r["html_url"], z))
releases.sort(key=lambda r: [int(n) for n in r[0].split(".")], reverse=True)

versions = []
for version, date, beta, link, boards in releases:
    for board, data in boards.items():
        d = os.path.join(a.out, "firmware", version, board); os.makedirs(d, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            info = json.loads(z.read("info.json")); assert info["board"] == board and info["version"] == version
            for p in info["parts"]:
                assert re.fullmatch(r"\w+\.bin", p["path"]); open(os.path.join(d, p["path"]), "wb").write(z.read(p["path"]))
        json.dump({"name": "Grind Zero", "version": version, "new_install_prompt_erase": True, "new_install_improv_wait_time": 0,
                   "builds": [{"chipFamily": info["chipFamily"], "parts": info["parts"]}]}, open(os.path.join(d, "manifest.json"), "w"), indent=2)
    versions.append({"version": version, "date": date, "beta": beta, "link": link, "boards": sorted(boards)})
json.dump(versions, open(os.path.join(a.out, "versions.json"), "w"), indent=2)
print(len(versions), "versions:", ", ".join(v["version"] + (" (beta)" if v["beta"] else "") + " " + "/".join(v["boards"]) for v in versions))

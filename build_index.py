#!/usr/bin/env python3
"""Build INDEX.md + index.json: what is in every public-toolbox-<N> repo of OWNER.

Kinds: python-wheel / python-sdist (wheelhouse/), npm-package (npm/package-lock.json,
top-level), js-tool (js/<name>/), deb (debs/<set>/), font (fonts/<family>/),
file (anything else useful). Split copies in store/parts are counted, not listed
(their store/MANIFEST.csv maps them back to the original file).
"""
import json, os, re, sys, urllib.parse, urllib.request
from collections import defaultdict
from datetime import datetime, timezone

OWNER = os.environ.get("OWNER", "silicon-valley-mafia")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
SKIP_DIRS = (".github/", "fetch/", "store/parts/", "npm/node_modules/")


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def raw(repo, branch, path):
    return f"https://raw.githubusercontent.com/{OWNER}/{repo}/{branch}/{urllib.parse.quote(path)}"


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024


repos = []
page = 1
while True:
    batch = api(f"/users/{OWNER}/repos?per_page=100&page={page}&type=owner")
    repos += [r for r in batch if re.fullmatch(r"public-toolbox-\d+", r["name"]) and not r["private"]]
    if len(batch) < 100:
        break
    page += 1
repos.sort(key=lambda r: int(r["name"].rsplit("-", 1)[1]))

items, summary, too_big = [], [], []
for r in repos:
    name, br = r["name"], r["default_branch"]
    tree = api(f"/repos/{OWNER}/{name}/git/trees/{br}?recursive=1")
    blobs = [t for t in tree["tree"] if t["type"] == "blob"]
    total = sum(t.get("size", 0) for t in blobs)
    too_big += [(t.get("size", 0), name, t["path"]) for t in blobs if t.get("size", 0) >= 100_000_000]
    parts = sum(1 for t in blobs if t["path"].startswith("store/parts/"))
    nm = sum(1 for t in blobs if t["path"].startswith("npm/node_modules/"))
    summary.append({"repo": name, "description": r.get("description") or "", "files": len(blobs),
                    "bytes": total, "store_parts": parts, "node_modules_files": nm,
                    "truncated": tree.get("truncated", False), "url": r["html_url"]})

    def add(kind, nm_, ver, path, size, group=""):
        items.append({"kind": kind, "name": nm_, "version": ver, "group": group, "repo": name,
                      "path": path, "bytes": size, "url": raw(name, br, path) if path else ""})

    js_seen = set()
    for t in blobs:
        p, size = t["path"], t.get("size", 0)
        if p.startswith(SKIP_DIRS):
            continue
        parts_ = p.split("/")
        fn = parts_[-1]
        if fn.endswith(".whl"):
            m = fn[:-4].split("-")
            add("python-wheel", m[0].replace("_", "-").lower(), m[1], p, size, parts_[-2] + " [" + "-".join(m[-3:]) + "]")
        elif p.startswith("wheelhouse/") and fn.endswith((".tar.gz", ".zip")) and "bundles/" not in p:
            m = re.match(r"(.+?)-(\d[^-]*)\.(tar\.gz|zip)$", fn)
            add("python-sdist", (m.group(1) if m else fn).lower(), m.group(2) if m else "", p, size, parts_[-2])
        elif fn.endswith(".deb"):
            m = fn[:-4].split("_")
            add("deb", m[0], urllib.parse.unquote(m[1]) if len(m) > 1 else "", p, size, parts_[-2])
        elif p.startswith("fonts/") and fn.lower().endswith((".ttf", ".otf", ".woff2")):
            add("font", fn, "", p, size, parts_[1])
        elif p.startswith("js/") and len(parts_) > 2:
            if parts_[1] not in js_seen:
                js_seen.add(parts_[1])
                add("js-tool", parts_[1], "", "js/" + parts_[1] + "/", 0)
        elif p == "npm/package-lock.json":
            lock = json.loads(urllib.request.urlopen(raw(name, br, p), timeout=120).read())
            for k, v in sorted(lock.get("packages", {}).items()):
                if k.count("node_modules/") == 1 and k.startswith("node_modules/"):
                    add("npm-package", k[len("node_modules/"):], v.get("version", ""), "npm/" + k + "/", 0)
        elif fn.lower() not in ("license", "license.txt", ".gitattributes", ".gitignore") and "/logs/" not in p:
            add("file", fn, "", p, size, parts_[0] if len(parts_) > 1 else "")

now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
json.dump({"generated": now, "owner": OWNER, "repos": summary, "items": items},
          open("index.json", "w"), indent=1)

by = defaultdict(list)
for it in items:
    by[it["kind"]].append(it)
L = [f"# Public toolbox index", "", f"Generated {now} by `build_index.py` (every 6 h and on demand).",
     "Machine-readable copy: [`index.json`](index.json). Raw links work without login (1 MB fetch limit? use the",
     "repo's `store/parts` + `store/MANIFEST.csv`, or read the file in slices).", "",
     "**Size rule:** every file in every toolbox is < 100 MB (100,000,000 bytes); bigger files are stored as",
     "`<file>.part01, .part02, ...` + `<file>.parts.sha256`. " + (f"**{len(too_big)} VIOLATION(S):** " + ", ".join(
         f"`{r}/{p}` ({s:,} B)" for s, r, p in too_big) if too_big else "Status: **OK** (0 files >= 100 MB)."),
     "", "## Repos", "",
     "| repo | holds | files | size | split parts |", "|---|---|---|---|---|"]
for s in summary:
    L.append(f"| [{s['repo']}]({s['url']}) | {s['description']} | {s['files']:,} | {human(s['bytes'])} | {s['store_parts']:,} |")
L += ["", "Jump to: " + " · ".join(f"[{k}](#{k})" for k in sorted(by)), ""]
for kind in sorted(by):
    rows = sorted(by[kind], key=lambda i: (i["name"].lower(), i["version"], i["repo"], i["path"]))
    L += [f"## {kind}", "", f"{len(rows)} entries.", ""]
    if kind == "npm-package":
        L.append(", ".join(f"`{i['name']}@{i['version']}`" for i in rows) + f" - all in `{rows[0]['repo']}/npm/node_modules/`")
    else:
        L += ["| name | version | set / group | repo | path | size |", "|---|---|---|---|---|---|"]
        for i in rows:
            link = f"[{i['path']}]({i['url']})" if i["url"] and not i["path"].endswith("/") else f"`{i['path']}`"
            L.append(f"| {i['name']} | {i['version']} | {i['group']} | {i['repo']} | {link} | {human(i['bytes']) if i['bytes'] else ''} |")
    L.append("")
open("INDEX.md", "w").write("\n".join(L))
print(f"{len(repos)} repos, {len(items)} items, {len(too_big)} file(s) >= 100 MB")
if too_big:
    sys.exit("size rule violated: " + "; ".join(f"{r}/{p}" for _, r, p in too_big))

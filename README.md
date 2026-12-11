# public-toolbox-index

One place to find every reusable tool in the public `public-toolbox-N` repos of
**silicon-valley-mafia**. Open **[INDEX.md](INDEX.md)** (human) or **[index.json](index.json)**
(machine: `items[]` with kind, name, version, repo, path, raw url).

## Which repo holds what

| repo | kind | add more by editing |
|---|---|---|
| [public-toolbox-1](https://github.com/silicon-valley-mafia/public-toolbox-1) | **Python** wheels (`wheelhouse/wheels/<set>/`, incl. `harness-py312/` = the claude.ai sandbox set, 130 exact pins), helper `tools/mount_wheels.py` | `fetch/requests/<set>.txt`; sandbox set: `fetch/requests-exact/harness-py312.txt` |
| [public-toolbox-2](https://github.com/silicon-valley-mafia/public-toolbox-2) | **npm / Node** (`npm/node_modules`, `js/PptxGenJS`, ...; `sandbox-node22/` = claude.ai sandbox tools + Playwright browsers + Node 22 runtime) | `sandbox-node22/npm/package.json` |
| [public-toolbox-3](https://github.com/silicon-valley-mafia/public-toolbox-3) | **other**: apps, CLI tools (Go, ripgrep, `cli/rclone/`), **fonts**, scripts | `fetch/fonts.txt` (Google Fonts folder) |
| [public-toolbox-4](https://github.com/silicon-valley-mafia/public-toolbox-4) | **Linux x86_64 packages**, unpack-and-run without root: Debian (Icarus Verilog, Graphviz) + Ubuntu 24.04 `debs/*-noble/` (LibreOffice, pandoc, poppler, Tesseract, ImageMagick, Java 21, TeX Live, ffmpeg, GCC 13, git, Xvfb, fonts) | `fetch/requests/<name>@<suite>.txt` |
| [public-toolbox-5](https://github.com/silicon-valley-mafia/public-toolbox-5) | **RPM packages for Azure Linux 3.0** (glibc 2.38), unpack-and-run without root: the RPM equivalent of every toolbox-4 deb (Azure Linux 3.0 repos first, Fedora 39 fallback; `rpms/MAPPING.md`) | `fetch/candidates.txt` |
| [public-toolbox-6](https://github.com/silicon-valley-mafia/public-toolbox-6) | **RPM packages, overflow of toolbox-5**: the ChatGPT-sandbox (Debian 13) equivalent sets `rpms/{azl3,f39}/chatgpt-*` (Azure Linux 3.0 first, Fedora 39 fallback), same `tools/unpack_rpms.py` | `fetch/candidates.txt` |

One repo per TYPE: new sets go into the matching repo above, not into a new repo (only when that type's repo reaches the 5 GB cap does it continue in the next free `public-toolbox-N`).

Each toolbox repo fetches with its own GitHub Actions workflow (public repo = free
minutes), smoke-tests what it fetched, splits files over 950,000 bytes into
`store/parts/` (+ `store/MANIFEST.csv` with SHA-256s) and commits. A new repo named
`public-toolbox-<N>` is picked up by the index automatically.

## Using things

- **Python**: `python -m pip install --no-index --find-links <wheel folder> <pkg>`, or without pip
  `tools/mount_wheels.py` (toolbox-1).
- **Linux binaries**: `python3 tools/unpack_debs.py debs/<set> ~/opt && export PATH=~/opt/bin:$PATH`
  (toolbox-4; check `debs/COMPAT.md` for your glibc).
- **RPM systems (Azure Linux 3.0)**: `python3 tools/unpack_rpms.py rpms/<set>-f39 ~/tbx/f39` and
  `rpms/<set>-azl3 ~/tbx/azl3` (one prefix per source), then `export PATH=~/tbx/azl3/bin:~/tbx/f39/bin:$PATH`
  (toolbox-5; results in `rpms/SMOKE-azl3.md`).
- **1 MB fetch limit**: download `store/parts/<file>.part0001...` in order, join, unzip
  (`python -m zipfile -e joined.zip out/`), check the SHA-256 in `store/MANIFEST.csv`.

**Toolboxes 5-9 mirror the claude.ai code sandbox** (Ubuntu 24.04.5, Python 3.12, Node 22; inventory of
2026-12-11): its Python, Node, apt and font packages. Not mirrored: Google Chrome (not redistributable),
Anthropic's `/mnt/skills` content, and the sandbox's own runtime folders.

**Size rule: every file in every toolbox is < 100 MB** (100,000,000 bytes). Each repo has
`fetch/size_guard.py` (its fetch workflow splits anything bigger into `<file>.part01, .part02, ...` +
`<file>.parts.sha256`) and a `size-guard` workflow that fails on a violation; the index run fails too.
Rebuild: `cat <file>.part?? > <file> && sha256sum -c <file>.parts.sha256`.
A file over 100 MB is always stored this way (95,000,000-byte parts), never skipped (rule since 2026-12-12).

**Repo size cap: 5 GB per toolbox repo** (the size GitHub reports, history included; warning from 4 GB).
Each repo has `fetch/size_cap.py` + a `size-cap` workflow (on push and daily); fetch workflows refuse a push
that would cross 5 GB. When a repo of a type is full, that type continues in an overflow repo
= the **next free `public-toolbox-N`** (names are always `public-toolbox-<number>`), listed here like the others.
Example: the RPM type continues in public-toolbox-6 (ChatGPT-sandbox sets moved out of -5 on 2026-12-12).

Only open-source / redistributable items; upstream licences apply. No PDKs, no
licensed EDA tools, nothing private.

## Agents without pip, git or network (fetch through an MCP)

Verified 2026-12-11 by the VLSI Coach (sandbox: no pip/git/DNS, glibc 2.38): `debs/icarus-trixie`
fetched in slices, joined, SHA-256 checked, unpacked with `unpack_debs.py`, Icarus 12.0 compiled +
simulated a mux and wrote a VCD.

- Python wheels without pip: fetch the `.whl`, then `tools/mount_wheels.py` (toolbox-1) puts it on `sys.path`.
- Budget about one MCP call per ~200 KB: fetch big wheels (yowasp-yosys ~18 MB) only when needed.
- Small files: read them with a call whose result is above ~33.5 KB (e.g. `read_file_padded`) so they
  arrive as a file in the sandbox instead of inline text.
- Check `ldd --version` first and pick the matching set in toolbox-4 `debs/COMPAT.md`.

## tree.txt in every toolbox repo (rule since 2026-12-12)

Every `public-toolbox-N` repo (and this index) has a `tree.txt` at its root: the full file tree with file sizes and
folder totals, so you can see what is there and pick single files without cloning. It is rebuilt by
`.github/workflows/tree.yml` (on push, hourly and by hand) from the GitHub API, and like every file it stays < 100 MB.

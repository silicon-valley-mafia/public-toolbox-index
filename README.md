# public-toolbox-index

One place to find every reusable tool in the public `public-toolbox-N` repos of
**silicon-valley-mafia**. Open **[INDEX.md](INDEX.md)** (human) or **[index.json](index.json)**
(machine: `items[]` with kind, name, version, repo, path, raw url).

## Which repo holds what

| repo | kind | add more by editing |
|---|---|---|
| [public-toolbox-1](https://github.com/silicon-valley-mafia/public-toolbox-1) | **Python** wheels (`wheelhouse/wheels/<set>/`), helper `tools/mount_wheels.py` | `fetch/requests/<set>.txt` (one requirement per line) |
| [public-toolbox-2](https://github.com/silicon-valley-mafia/public-toolbox-2) | **npm / Node** (`npm/node_modules`, `js/PptxGenJS`, ...) | - |
| [public-toolbox-3](https://github.com/silicon-valley-mafia/public-toolbox-3) | **other**: apps, CLI tools, **fonts**, scripts | `fetch/fonts.txt` (Google Fonts folder) |
| [public-toolbox-4](https://github.com/silicon-valley-mafia/public-toolbox-4) | **Linux x86_64 binaries** as Debian packages, unpack-and-run without root (Icarus Verilog, Graphviz) | `fetch/requests/<name>@<suite>.txt` |
| [public-toolbox-5](https://github.com/silicon-valley-mafia/public-toolbox-5) | **Python**: the claude.ai sandbox set, 130 packages, exact versions (cp312) | `fetch/requests/harness-py312.txt` |
| [public-toolbox-6](https://github.com/silicon-valley-mafia/public-toolbox-6) | **npm / Node 22**: the claude.ai sandbox global tools (+ ~470 deps) + Playwright browser zips | `npm/package.json` |
| [public-toolbox-7](https://github.com/silicon-valley-mafia/public-toolbox-7) | **Ubuntu 24.04 debs**: LibreOffice, pandoc, poppler, qpdf, pdftk, wkhtmltopdf, Tesseract, ImageMagick, Graphviz, Java 21 | `fetch/requests/office@noble.txt` |
| [public-toolbox-8](https://github.com/silicon-valley-mafia/public-toolbox-8) | **Ubuntu 24.04 debs**: TeX Live (+ `tools/tex_env.sh` to build formats without root) | `fetch/requests/texlive@noble.txt` |
| [public-toolbox-9](https://github.com/silicon-valley-mafia/public-toolbox-9) | **Ubuntu 24.04 debs**: ffmpeg, GStreamer, GCC 13, git, Xvfb, dev libs, ~190 font families; upstream Node 22 + rclone | `fetch/requests/*@noble.txt` |

Each toolbox repo fetches with its own GitHub Actions workflow (public repo = free
minutes), smoke-tests what it fetched, splits files over 950,000 bytes into
`store/parts/` (+ `store/MANIFEST.csv` with SHA-256s) and commits. A new repo named
`public-toolbox-<N>` is picked up by the index automatically.

## Using things

- **Python**: `python -m pip install --no-index --find-links <wheel folder> <pkg>`, or without pip
  `tools/mount_wheels.py` (toolbox-1).
- **Linux binaries**: `python3 tools/unpack_debs.py debs/<set> ~/opt && export PATH=~/opt/bin:$PATH`
  (toolbox-4; check `debs/COMPAT.md` for your glibc).
- **1 MB fetch limit**: download `store/parts/<file>.part0001...` in order, join, unzip
  (`python -m zipfile -e joined.zip out/`), check the SHA-256 in `store/MANIFEST.csv`.

**Toolboxes 5-9 mirror the claude.ai code sandbox** (Ubuntu 24.04.5, Python 3.12, Node 22; inventory of
2026-12-11): its Python, Node, apt and font packages. Not mirrored: Google Chrome (not redistributable),
Anthropic's `/mnt/skills` content, and the sandbox's own runtime folders.

**Size rule: every file in every toolbox is < 100 MB** (100,000,000 bytes). Each repo has
`fetch/size_guard.py` (its fetch workflow splits anything bigger into `<file>.part01, .part02, ...` +
`<file>.parts.sha256`) and a `size-guard` workflow that fails on a violation; the index run fails too.
Rebuild: `cat <file>.part?? > <file> && sha256sum -c <file>.parts.sha256`.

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

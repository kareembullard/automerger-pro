# AutoMerger Pro v2.0

A desktop tkinter application that intelligently merges and organizes text
files (notes, markdown, logs) using configurable strategies — PARA method,
business-category classification, work-package consolidation, timeline
reconstruction, status-workflow snapshots, and more. Includes an NLTK-based
content classifier, YAML-driven configuration, a built-in scheduler for
recurring merges, and a tabbed GUI with progress feedback and threading so
the interface never freezes during a merge.

Originally architected via AI-agent-directed development (see
`AutoMerger Pro - Supporting Files.md` for the original build spec) and
refined by hand from there.

## Status

Fully working. Already packaged to a standalone Windows `.exe` via
PyInstaller — tested and verified (merge engine runs correctly: files are
grouped by strategy, merged, and written to the expected output).

## What's in this folder

```
src/            Application source (main_app.py is the entry point GUI)
config/         YAML rule sets: classification rules, merge presets, schedules
data/           Keyword scoring + prefix mapping used by the classifier
docs/           API reference, user guide, and the original docs/README.md
scripts/        Windows batch + PowerShell helpers (run, schedule as a task)
requirements.txt
run.py          Convenience launcher
setup.py        Packaging metadata
automerger.spec, AutoMergerPro.spec   PyInstaller build specs
```

## Deliberately NOT copied here

- `.venv/` — reproducible from `requirements.txt`, don't need to carry it around
- `build/` — PyInstaller's intermediate build cache, regenerates automatically
- `dist/AutoMergerPro.exe` (424 MB) — too large for a git repo (GitHub hard-blocks
  files over 100MB) and too large to duplicate casually. It still lives at:
  `_inbox/New Additions/AutoMerger Pro/dist/AutoMergerPro.exe`.
  **For GitHub:** push this folder as the repo, then create a GitHub Release
  and attach the .exe there as a release asset (Releases support large files
  outside the repo's git history). Rebuilding it yourself is just:
  `pyinstaller AutoMergerPro.spec` from a venv with `requirements.txt` installed.

## To run from source

```
pip install -r requirements.txt
python run.py
```

## Before pushing to GitHub

- Add a `.gitignore` covering `.venv/`, `__pycache__/`, `build/`, `dist/`, `*.pyc`
- Add a LICENSE (MIT is a reasonable default for a tool like this)
- Consider a screenshot or two of the GUI in the README for the repo landing page
- Frame it honestly in any CV/portfolio copy: "designed and directed the build"
  is accurate given the AI-agent-orchestrated development process — don't
  overclaim hand-written-line-by-line if that's not quite how it happened

# WCC Canvas Ready in Microsoft 365 Copilot

This folder holds the Copilot version of the skill. It is not released yet and has not been tested in Panorama.

## How it works

Microsoft 365 Copilot Chat, the free tier WCC faculty have, can run Python on an attached file and hand back a fixed copy. Its sandbox can't reach GitHub, but it can install packages from PyPI (Python's package site). So the skill goes to Copilot as a Python package:

- `pyproject.toml` at the top of the repo builds the package `wcc-canvas-ready`. It carries the `wcc-canvas-ready/` skill folder unchanged, so Copilot runs the same tested scripts and reads the same SKILL.md as Claude. There is one copy of the rules, and its version comes from `VERSION`.
- `package/wcc_canvas_ready/` adds a small command line: `setup` checks the tools and adds Chromium and the docx npm package, `guide` prints the rules a section at a time, and `run` runs a script.
- `copilot/instructions.md` is the text pasted into the agent's Instructions box. Copilot allows 8,000 characters at most; it is about 6,100. It installs the package, reads the rules from it, and follows them. It sends the instructor to the Claude skill when Copilot can't do a job.

Each chat installs the newest package, so faculty never download an update. Publishing a new version to PyPI updates every Copilot user at once. Treat a PyPI publish as a release.

What Copilot's sandbox had on November 30, 2026 (tested in Aaron's account): python-docx, python-pptx, openpyxl, lxml, Pillow, pikepdf, pdfplumber and PyMuPDF; LibreOffice 25.2, Node 24 with npm, Tesseract 5.5 and Pandoc 3.6; no Chrome, but `playwright install chromium` worked. Files uploaded from the computer arrive in `/mnt/data` as the original files; files attached from OneDrive arrive as text only. Not yet checked: `pdftoppm`, and whether the sandbox can reach test.pypi.org.

## Set up the agent

Make it with **New agent** in Microsoft 365 Copilot Chat if that option is offered. Microsoft's billing pages say agents made there don't use up college-paid Copilot Credits. Agents built in Copilot Studio can (about 2 credits per answer when used by people without a paid Copilot license), and they can be blocked when the college has no credits.

- **Name:** WCC Canvas Ready
- **Description:** Fixes Word, PowerPoint and Excel course files so they pass Panorama, the accessibility checker in WCC's Canvas, without rewriting or losing content. Upload the file from your computer. Built by WCC faculty from the WCC Canvas Ready skill for Claude.
- **Instructions:** paste all of `copilot/instructions.md`.
- **Capabilities:** turn on the code interpreter (Python). Leave knowledge sources empty.
- **Starter prompts:** "Make this file Canvas ready." · "What will Panorama flag in this file?" · "How do I attach a file from Canvas?"

## Test before sharing

1. Publish a trial version to TestPyPI (the practice copy of PyPI) and, in the agent's instructions for that test only, change the install line to
   `pip install -U --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ wcc-canvas-ready`
2. Run test files of each type through the agent. Upload each result to the hidden Panorama test folder. A file passes only when Panorama scores it, not when the report predicts it.
3. Compare with the Claude skill on the same files. Copilot writes the alt text and titles itself, so its scores may differ.

## Release steps (added to the usual ones in CLAUDE.md)

1. Build: `python -m build` in the repo (needs `pip install build`). It makes a `.whl` and a `.tar.gz` in `dist/`.
2. Publish to PyPI. Plan: publish from GitHub with PyPI's "trusted publishing", so no password or token is kept anywhere, and turn on two-step sign-in for the PyPI account. Whoever controls that account controls code that runs on faculty files.

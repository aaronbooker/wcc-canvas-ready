# WCC Canvas Ready (Python package)

This package is the WCC Canvas Ready skill for Microsoft 365 Copilot. The skill fixes Word, PowerPoint, Excel, PDF and HTML course files so they pass Panorama, the accessibility checker in Whatcom Community College's Canvas, without rewriting or losing content.

Faculty don't install this package themselves. The WCC Canvas Ready agent in Microsoft 365 Copilot Chat installs it at the start of each chat, so every chat uses the newest version.

If you use Claude, install the skill instead. A free Claude account works. Get it from the [latest release](https://github.com/aaronbooker/wcc-canvas-ready/releases/latest), with [steps and pictures](https://github.com/aaronbooker/wcc-canvas-ready/blob/main/docs/install-and-update.md).

Source, changelog and credits: [github.com/aaronbooker/wcc-canvas-ready](https://github.com/aaronbooker/wcc-canvas-ready). Licensed under the Apache License 2.0.

## Commands

```
python -m wcc_canvas_ready setup            check the tools; add Chromium and the docx npm package if missing
python -m wcc_canvas_ready guide [TOPIC]    print the skill's rules (no topic: the list of topics)
python -m wcc_canvas_ready run SCRIPT ...   run one of the skill's scripts
python -m wcc_canvas_ready path             where SKILL.md and scripts/ are
python -m wcc_canvas_ready version          the installed version
```

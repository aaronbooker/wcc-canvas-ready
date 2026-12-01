"""WCC Canvas Ready as a Python package, for sandboxes that can install from PyPI but can't load a Claude skill
(Microsoft 365 Copilot's code interpreter). The skill itself (SKILL.md and scripts/) ships unchanged inside the
package, in the `skill` folder next to this file."""
import os

SKILL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skill')
SCRIPTS_DIR = os.path.join(SKILL_DIR, 'scripts')


def version():
    try:
        from importlib.metadata import version as v
        return v('wcc-canvas-ready')
    except Exception:
        return 'unknown'

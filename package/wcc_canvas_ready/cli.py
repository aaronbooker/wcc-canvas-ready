"""Command line for WCC Canvas Ready outside Claude (Microsoft 365 Copilot's code interpreter).

  python -m wcc_canvas_ready version          the installed version
  python -m wcc_canvas_ready setup            check the tools the scripts use; add Chromium and the docx
                                              npm package when they are missing (about a minute)
  python -m wcc_canvas_ready guide [TOPIC]    print the skill's rules. No topic: the topic list.
                                              Topics: core, issues, word, powerpoint, excel, pdf, html,
                                              learned, cant, delivering, scripts, all
  python -m wcc_canvas_ready run SCRIPT [ARGS...]
                                              run one of the skill's scripts (.py, .js or .sh), for example
                                              run preflight_docx.py /mnt/data/work/file.docx
  python -m wcc_canvas_ready path             the folder that holds SKILL.md and scripts/

Only the standard library is used here. Always exits 0 except for `run`, which passes on the script's exit code."""
import os, re, shutil, subprocess, sys

from . import SKILL_DIR, SCRIPTS_DIR, version

NODE_DIR = os.path.join(os.path.expanduser('~'), '.cache', 'wcc-canvas-ready', 'node')

# Topic -> headings (as they start) of the SKILL.md sections it prints, in order.
TOPICS = {
    'core': ['## How Panorama scores', '## The workflow', '## Ask the instructor', '## Golden rules'],
    'issues': ['## WCC Panorama issues seen'],
    'word': ['# Word'],
    'powerpoint': ['# PowerPoint'],
    'excel': ['# Excel'],
    'pdf': ['# PDF'],
    'html': ['# HTML'],
    'learned': ['# Learned from'],
    'cant': ["# Can't be fixed"],
    'delivering': ['# Delivering'],
    'scripts': ['# Scripts'],
}
ABOUT = {
    'core': 'how Panorama scores, the workflow, what to ask the instructor, golden rules (read first)',
    'issues': 'every Panorama flag seen at WCC, its severity and the script that fixes it',
    'word': 'Word (.docx, .doc, .rtf, .odt)', 'powerpoint': 'PowerPoint (.pptx, .ppt, .odp)',
    'excel': 'Excel (.xlsx, .xls, .ods)', 'pdf': 'PDF (all kinds)', 'html': 'web pages and Canvas pages',
    'learned': 'lessons from 50 real course files', 'cant': "what can't be fixed in the file (report it)",
    'delivering': 'how to hand back files and the report', 'scripts': 'what each script does',
    'all': 'the whole SKILL.md (long)',
}

COPILOT_NOTE = """[Note for Microsoft 365 Copilot] These rules were written for Claude. Read "Claude" and "the skill" as you, the
agent. Skip "Update check": pip installed the newest version. A script named as scripts/NAME runs as
python -m wcc_canvas_ready run NAME ... . Work in /mnt/data/work and save delivered files in /mnt/data with a download
link. Where the rules say to use a question tool, ask in plain text and wait for the answer. The docx skill's
validate.py isn't available here: open the file with python-docx and render it to images instead.
"""


def sections():
    text = open(os.path.join(SKILL_DIR, 'SKILL.md'), encoding='utf8').read()
    lines = text.split('\n')
    heads = [i for i, l in enumerate(lines) if re.match(r'#{1,2} ', l)]
    out = []
    for k, i in enumerate(heads):
        j = heads[k + 1] if k + 1 < len(heads) else len(lines)
        out.append((lines[i], '\n'.join(lines[i:j]).rstrip() + '\n'))
    return text, out


def guide(args):
    topic = (args[0].lower() if args else '').strip()
    text, secs = sections()
    if topic in ('all', 'skill'):
        print(COPILOT_NOTE)
        print(text)
        return
    if topic not in TOPICS:
        if topic:
            print('Unknown topic "%s".' % topic)
        print('WCC Canvas Ready v%s. Topics (python -m wcc_canvas_ready guide TOPIC):' % version())
        for k in list(TOPICS) + ['all']:
            print('  %-11s %s' % (k, ABOUT[k]))
        print('Start with core, then the topic for the file type, then issues and delivering.')
        return
    print(COPILOT_NOTE)
    for start in TOPICS[topic]:
        for head, body in secs:
            if head.startswith(start):
                print(body)


def find_chrome():
    for p in ('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'):
        if os.path.exists(p):
            return p
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            p = pw.chromium.executable_path
        return p if p and os.path.exists(p) else None
    except Exception:
        return None


def node_env():
    env = dict(os.environ)
    mods = os.path.join(NODE_DIR, 'node_modules')
    env['NODE_PATH'] = mods + (os.pathsep + env['NODE_PATH'] if env.get('NODE_PATH') else '')
    return env


def node_has_docx():
    if not shutil.which('node'):
        return False
    r = subprocess.run(['node', '-e', "require('docx')"], env=node_env(), capture_output=True)
    return r.returncode == 0


def setup(args):
    print('WCC Canvas Ready v%s, Python %s' % (version(), sys.version.split()[0]))
    ok = True
    # Python packages: the scripts start each other with `python -I`, which can't see packages pip put in the
    # user's own folder. Check both ways.
    mods = 'docx pptx openpyxl lxml PIL pikepdf pdfplumber fitz numpy wordfreq bs4'
    r = subprocess.run([sys.executable, '-c', 'import ' + ', '.join(mods.split())], capture_output=True, text=True)
    print('Python packages: ' + ('OK' if r.returncode == 0 else 'MISSING: ' + r.stderr.strip().splitlines()[-1]))
    ok &= r.returncode == 0
    core = 'docx pptx openpyxl lxml PIL pikepdf pdfplumber fitz'
    r = subprocess.run([sys.executable, '-I', '-c', 'import ' + ', '.join(core.split())], capture_output=True, text=True)
    if r.returncode:
        print('WARNING: the core packages are not visible to "python -I", which the scripts use to start each other. '
              'Install them for the whole system: pip install --break-system-packages python-docx python-pptx '
              'openpyxl lxml pillow pikepdf pdfplumber pymupdf')
        ok = False
    # Chromium: PDFs with links are printed through it, and web pages are checked in it.
    chrome = find_chrome()
    if not chrome and '--no-chrome' not in args:
        print('Chromium: not found, downloading it (about a minute)...')
        subprocess.run([sys.executable, '-m', 'playwright', 'install', 'chromium'], capture_output=True, timeout=900)
        chrome = find_chrome()
    print('Chromium: ' + (chrome or 'MISSING (PDFs with links and web pages need it; use the Claude skill for those)'))
    # Node and the docx package: md2docx.js rebuilds PDFs with no source through Word.
    if shutil.which('node'):
        if not node_has_docx() and shutil.which('npm'):
            os.makedirs(NODE_DIR, exist_ok=True)
            subprocess.run(['npm', 'install', '--prefix', NODE_DIR, '--no-audit', '--no-fund', 'docx'],
                           capture_output=True, timeout=600)
        print('Node docx package: ' + ('OK' if node_has_docx() else 'MISSING (PDF rebuilds need it)'))
    else:
        print('Node: MISSING (PDF rebuilds need it)')
    for tool, use in (('soffice', 'converting files, exporting PDFs, slide previews'),
                      ('pdftoppm', 'scanned PDFs and slide previews'), ('tesseract', 'scanned PDFs'),
                      ('pandoc', 'some Word and web page steps')):
        print('%s: %s' % (tool, 'OK' if shutil.which(tool) else 'MISSING (needed for %s)' % use))
    print('Ready.' if ok else 'Not ready: see the lines above.')


def run(args):
    if not args:
        print('Usage: python -m wcc_canvas_ready run SCRIPT [ARGS...]. Scripts: ' +
              ', '.join(sorted(f for f in os.listdir(SCRIPTS_DIR) if f.endswith(('.py', '.js', '.sh')))))
        return 0
    name = args[0]
    name = os.path.basename(name[len('scripts/'):] if name.startswith('scripts/') else name)
    path = os.path.join(SCRIPTS_DIR, name)
    if not os.path.exists(path):
        for ext in ('.py', '.js', '.sh'):
            if os.path.exists(path + ext):
                path += ext
                break
        else:
            print('No script named %s. Run with no script name for the list.' % name)
            return 2
    if path.endswith('.js'):
        cmd, env = ['node', path], node_env()
    elif path.endswith('.sh'):
        cmd, env = ['bash', path], None
    else:
        # -E (ignore PYTHONPATH) rather than the skill's usual -I: pip may have put packages in the user's own
        # folder, which -I hides. A script's own folder, not the working folder, goes first on the import path.
        cmd, env = [sys.executable, '-E', path], None
    return subprocess.run(cmd + args[1:], env=env).returncode


def main():
    args = sys.argv[1:]
    cmd = args[0] if args else ''
    if cmd == 'version':
        print(version())
    elif cmd == 'path':
        print(SKILL_DIR)
    elif cmd == 'guide':
        guide(args[1:])
    elif cmd == 'setup':
        setup(args[1:])
    elif cmd == 'run':
        sys.exit(run(args[1:]))
    else:
        print(__doc__)


if __name__ == '__main__':
    main()

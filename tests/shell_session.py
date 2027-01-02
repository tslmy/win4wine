#!/usr/bin/env python3
"""The same made-up user session on every shell: ReactOS, XP, 2000 and 7 (end-to-end).

Run on the display of a session that session/supervisor.c --config CONFIG
started, with the same CONFIG, whose "shell" picks the profile below. The steps
are what a user does first; a profile says what differs between the shells, and
which steps a shell cannot do. On Wayland, run it on Xwayland's display, with
--input for the display that shows the compositor. Every step runs, also after one
that failed, and the summary at the end is for a pull request. Exit status 1: a
step failed.
Needs python3-xlib, xdotool and xterm, .local/bridge/exit-windows-test.exe
(tests/exit-windows.c), and an untouched session in English. The session ends."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
from Xlib import X, display, error, protocol

ROOT = Path(__file__).resolve().parents[1]
# program: the shell's explorer, which also shows the folders. start_menu: its window class.
# unknown_type: the title of what answers a file of an unknown type. my_computer: its place
# on the desktop, or why the step is skipped. show_my_computer: the desktop is without it until
# the user asks for it, so the test does (it stays in the prefix).
SHELLS = {
    'reactos': dict(program=r'C:\ros\ros-explorer.exe', start_menu='BaseBar',
                    unknown_type='Open With', my_computer=(37, 90)),
    'xp': dict(program=r'C:\xp\xp-explorer.exe', start_menu='DV2ControlHost',
               unknown_type='Windows', my_computer=(37, 95)),
    # Not tested yet: guesses, mostly the values of ReactOS, whose shell looks like 2000's
    'win2k': dict(program=r'C:\win2k\w2k-explorer.exe', start_menu='BaseBar',
                  unknown_type='Open With', my_computer=(37, 90)),
    'win7': dict(program=r'C:\w7\w7-explorer.exe', start_menu='DV2ControlHost',
                 unknown_type='Windows', my_computer=(37, 31), show_my_computer=True),
}

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument('config', type=Path)
parser.add_argument('--input', metavar='DISPLAY', help='Wayland: the X display that labwc has its window on')
args = parser.parse_args()
config = json.loads(args.config.read_text())
shell_name = config.get('shell', 'xp')
shell = SHELLS[shell_name]
owner = shell['program'].rsplit('\\', 1)[1]
state = Path(config.get('state', str(Path.home() / '.local/state/win4wine')))
env = dict(os.environ, WINEPREFIX=str(Path(config['prefix']).resolve(strict=True)), WINEDEBUG='-all',
           WIN4WINE_EXTERNAL_SHELL='1', WIN4WINE_FOLDER_SHELL=shell['program'],
           WIN4WINE_SESSION_REQUEST='Z:' + str((state / 'session-request').resolve()).replace('/', '\\'))
env.pop('WINEARCH', None)
d = display.Display()
class_atom = d.intern_atom('_WIN4WINE_CLASS')
size = d.screen().root.get_geometry()


def wait(predicate, label, timeout=60):
    until = time.monotonic() + timeout
    while time.monotonic() < until:
        if predicate():
            return
        time.sleep(.2)
    raise AssertionError(label)


def status():
    try:
        return json.loads((state / 'status.json').read_text())
    except (OSError, ValueError):
        return {}


def windows(win32_class, all_windows=not args.input):
    """Viewable top-level X windows of this Win32 class, by id, with their program.

    labwc keeps minimized windows mapped, below the desktop, where a new window
    is for a moment too."""
    found = {}
    for w in d.screen().root.query_tree().children:
        try:
            if w.get_attributes().map_state != X.IsViewable:
                continue
            p = w.get_full_property(class_atom, X.AnyPropertyType)
            name = bytes(p.value).rstrip(b'\0').lower() if p else b''
            all_windows = all_windows or name == b'progman'
            if name == win32_class.lower().encode() and all_windows:
                found[w.id] = w, (w.get_wm_class() or ('', ''))[0]
        except error.XError:
            pass
    return found


def xdotool(*arguments):
    subprocess.run(['xdotool', *map(str, arguments)], check=True,
                   env=dict(os.environ, DISPLAY=args.input or d.get_display_name()))


def opened(win32_class, action, label):
    """The window of this class that ACTION opens, and its program."""
    old = windows(win32_class).keys()
    new = {}
    action()
    wait(lambda: new.update((i, w) for i, w in windows(win32_class).items() if i not in old) or new, label)
    return next(iter(new.values()))


def close(window):
    window.send_event(protocol.event.ClientMessage(window=window, client_type=d.intern_atom('WM_PROTOCOLS'),
                                                   data=(32, [d.intern_atom('WM_DELETE_WINDOW'), X.CurrentTime, 0, 0, 0])))
    d.flush()


def close_all(win32_class):
    for w, _ in windows(win32_class, all_windows=True).values():
        close(w)
    wait(lambda: not windows(win32_class, all_windows=True), f'the windows of class {win32_class} close')


def taskbar_and_desktop():
    for name in ('Shell_TrayWnd', 'Progman'):
        wait(lambda: windows(name), name)
        assert all(program == owner for _, program in windows(name).values()), f'{name} is of {owner}'


def folder():
    """Wine's explorer.exe hands it to the shell (Wine patch explorer-external-folder-shell)."""
    _, program = opened('CabinetWClass', lambda: subprocess.Popen([config['wine'], 'explorer.exe', 'C:\\'], env=env),
                        'a folder window')
    assert program == owner, f'folder window of {program}'
    assert not windows('ExplorerWClass'), "Wine's own folder browser"
    close_all('CabinetWClass')


def start_menu():
    opened(shell['start_menu'], lambda: xdotool('key', 'super'), 'the Windows key opens it')
    time.sleep(.5)  # as a person: a click as the menu opens can be lost
    xdotool('mousemove', size.width // 2, size.height // 2, 'click', 1)
    wait(lambda: not windows(shell['start_menu']), 'it closes at a click on the desktop')


def unknown_type():
    with tempfile.NamedTemporaryFile(suffix='.win4wine-unknown') as file:
        run, _ = opened('#32770', lambda: xdotool('key', 'super+r'), 'the Run dialog')
        time.sleep(1)  # until it has the keyboard
        xdotool('type', 'Z:' + file.name.replace('/', '\\'))
        answer, _ = opened('#32770', lambda: xdotool('key', 'Return'), 'an answer')
        title = answer.get_wm_name()
        assert title == shell['unknown_type'], f'"{title}" answers'
        wait(lambda: run.id not in windows('#32770'), 'the Run dialog closes')
        close_all('#32770')


def my_computer():
    if shell.get('show_my_computer'):  # what Desktop Icon Settings writes, then Refresh
        subprocess.run([config['wine'], 'reg', 'add', r'HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer'
                        r'\HideDesktopIcons\NewStartPanel', '/v', '{20D04FE0-3AEA-1069-A2D8-08002B30309D}',
                        '/t', 'REG_DWORD', '/d', '0', '/f'], env=env, timeout=60, check=True)
        xdotool('mousemove', size.width // 2, size.height // 2, 'click', 1, 'key', 'F5')
        time.sleep(3)
    x, y = shell['my_computer']
    window, _ = opened('CabinetWClass', lambda: xdotool('mousemove', x, y, 'click', '--repeat', 2, '--delay', 80, 1),
                       'a double click opens it')
    # "Computer" on 7, "My Computer" on the others: not the Recycle Bin beside it
    wait(lambda: (window.get_wm_name() or '').endswith('Computer'), 'the window is of My Computer', timeout=10)
    close_all('CabinetWClass')


def show_desktop():
    opened('CabinetWClass', lambda: subprocess.Popen([config['wine'], 'explorer.exe', 'C:\\'], env=env),
           'a folder window')
    linux = subprocess.Popen(['xterm'])
    try:
        shown = lambda: (bool(windows('CabinetWClass')), bool(windows('Win4WineProxy')))
        wait(lambda: shown() == (True, True), 'a Linux window with its frame')
        for _ in range(2):
            time.sleep(.5)  # as a person: a press right after the windows changed can be lost
            xdotool('key', 'super+d')
            wait(lambda: shown() == (False, False), 'it minimizes the windows')
            time.sleep(.5)
            xdotool('key', 'super+d')
            wait(lambda: shown() == (True, True), 'it brings the windows back')
    finally:
        linux.kill()
    wait(lambda: not windows('Win4WineProxy'), 'the frame of a killed Linux window goes')
    close_all('CabinetWClass')


def no_restart():
    assert status()['attempt'] == 1, f'the shell started {status()["attempt"]} times'


def log_off():
    """Wine patch user32-external-session-request."""
    subprocess.run([config['wine'], str(ROOT / '.local/bridge/exit-windows-test.exe'), 'logoff'], env=env, timeout=60)
    wait(lambda: status().get('state') == 'stopped', 'the session ends', timeout=90)
    assert (state / 'session-request').read_text().strip() == 'logoff'


STEPS = (
    ('Taskbar and desktop', taskbar_and_desktop),
    ('Folder from explorer.exe', folder),
    ('Start menu', start_menu),
    ('Run, with a file of an unknown type', unknown_type),
    ('My Computer on the desktop', my_computer),
    ('Show Desktop, with a Linux window', show_desktop),
    ('The shell did not restart', no_restart),
    ('Log off', log_off),
)


def tidy():
    """What a failed step left open must not fail the next one."""
    for win32_class in ('#32770', 'CabinetWClass'):
        try:
            close_all(win32_class)
        except AssertionError:
            pass


wait(lambda: status().get('state') == 'xp-shell', 'shell readiness')
results = []
for name, step in STEPS:
    reason = shell.get(step.__name__)
    if step is my_computer and isinstance(reason, str):
        results.append(('skipped', name, reason))
    else:
        try:
            step()
            results.append(('passed', name, ''))
        except (AssertionError, subprocess.SubprocessError, error.XError, OSError, KeyError) as problem:
            results.append(('FAILED', name, str(problem) or type(problem).__name__))
            if step is not log_off:
                tidy()
    print(results[-1], flush=True)
print(f'\n{shell_name}, {config.get("locale", "")}\n\n| Step | Result |\n|---|---|')
for result, name, reason in results:
    print(f'| {name} | {result}{reason and ": " + reason} |')
raise SystemExit(any(result == 'FAILED' for result, _, _ in results))

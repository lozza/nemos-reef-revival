# Windows & Linux desktop prototype

[All guides](README.md)

**Experimental. Last updated 27 October 2026.**

This runs the original Nemo's Reef game in a window on your computer. It
emulates the phone's ARM chip, so you don't need Android, an emulator or Java.
It's still early and slow, and it's not a proper native Windows or Linux port
yet.

The [website countdown](https://nemos-reef-revival.pages.dev/) is for the
Windows version.

## Where it's at

| Platform | Status |
|---|---|
| Windows | A test build runs the original reef, menus, mouse, sound effects and the start of the game. Fullscreen works. |
| Linux | Planned, but I haven't built or played it on Linux yet. |
| Public download | Not yet. There's no installer or desktop code on GitHub so far. |

The `re-notes` branch only has the Android server and patcher, so its ZIP
won't give you the desktop game. If you'd like to try a test build, ask in
the [Discord](https://discord.gg/2J3TqJn4jk). The Android APK and the Docker
image aren't the desktop game either.

## What works on Windows so far

- The original reef graphics, fish animations and opening conversation.
- Mouse, typing, collecting algae, picking a plant in the Nursery and placing
  your first plant, and it saves your rewards and where you put things.
- Fullscreen in the right shape, with the mouse lined up properly, and going
  back to the normal window size.
- The original sound effects from the APK.
- The daily bonus crash is fixed. I tested it on a copy of a save that had
  the crash and it now finishes properly. Any XP the old crash gave you stays.
- All the automated tests pass on the 27 October build, but that doesn't
  cover every menu or later quests yet.

## Trying a Windows test build

This is for when I've sent you a test build. There's no public download yet.

1. Extract the whole package into a folder on your PC.
2. Put your original Android 1.8.1 APK in the same folder as
   `NemosReef.exe` and its `_internal` folder, and name it `nemo.apk`.
   Don't change the APK itself.
3. Double-click **NemosReef.exe**. You don't need Python or Android.
4. The first load can take several minutes, even if the loading window looks
   like it's done.
5. Play with the controls below, and just close the window when you're done.

To start in fullscreen, open PowerShell in that folder and run:

```powershell
.\NemosReef.exe --fullscreen
```

## Controls

| Action | Control |
|---|---|
| Select buttons and things on the reef | Left click |
| Drag something, or move around the reef | Hold the left mouse button and move |
| Type a name or age | Click the box, type, then press Enter |
| Fullscreen on or off | F11 or Alt+Enter |
| Leave fullscreen | Esc (click the game window first) |
| Quit | Close the game window |

Fullscreen keeps the game's shape, so you'll see black bars if your screen
is a different shape. The mouse still lines up properly.

## Server and saves

The desktop game starts **its own little server** on your PC when you open it
and stops it when you close the game. You don't need Docker.

**It doesn't use your Docker, NAS or Android server.** Your desktop reef is
separate, and I haven't tested moving a reef between them yet.

| How you run it | Where your save is |
|---|---|
| Windows test build | `%LOCALAPPDATA%\NemosReef\work\play\` |
| From the source code | `desktop/work/play/` in that copy of the code |

In that folder, `client-data` is your game profile and `server-data/nemo.db`
is your reef. Back up both, with the game closed.

New test builds use the same save folder, so moving the game to another
folder won't start you a new reef. Running from the source code uses its own
separate save.

## Running from the source code

You'll need a copy of the desktop source code that has `desktop/play.py`,
`desktop/requirements-graphics.txt` and `server/nemo_server.py` in it. The
normal server ZIP won't work.

### Windows

I use Python 3.14 on Windows. Put your original APK in the main folder as
`nemo.apk` and double-click `play-desktop.bat`. It installs what it needs
the first time.

Or, from the main folder:

```powershell
python -m pip install --target desktop/.deps -r desktop/requirements-graphics.txt
python desktop/play.py
```

Add `--fullscreen` to the last line to start in fullscreen.

### Linux (not tested yet)

I haven't run it on Linux yet, but these steps should be close:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r desktop/requirements-graphics.txt
python desktop/play.py
```

Put the original `nemo.apk` in the main folder first. You'll need a desktop
with OpenGL working, GLFW, and Python's Tk for typing. Sound, screens and
what packages your distro needs are all still untested.

## Known problems

- **It's slow.** One reef scene went from about 2 FPS to 3.27 FPS after a
  fix, but that's still too slow to play comfortably. It'll vary with the
  scene and your computer.
- Loading can take several minutes. One test, from starting up to the game's
  first 120 frames, took about four minutes.
- I haven't played far into the game on desktop yet, so expect crashes and
  other problems further in.
- Older test builds can still crash on the daily bonus. Use the latest build.
- Sound effects work, but there's no background music yet. The
  [music step for Android](PATCHING.md#3-download-the-original-music-required)
  doesn't apply to the desktop version.
- Just because something works on the Android server doesn't mean I've
  tested it on desktop yet.

## Reporting a desktop bug

Post in the desktop-prototype channel on the
[Discord](https://discord.gg/2J3TqJn4jk), or open a
[GitHub issue](https://github.com/lozza/nemos-reef-revival/issues). Say
which build you're on (its date), what you did, the last screen or button,
and add a screenshot or the error. If it's about speed, say which scene and
roughly how many FPS.

On the Windows test build, these files help:

- `%LOCALAPPDATA%\NemosReef\work\play\client-session.json`
- `%LOCALAPPDATA%\NemosReef\work\launch-error.txt` (if it crashed on start)

Check them before you share them, as they can include your player ID and your
home network address. Don't post your save, the APK or music files publicly.

[Android setup](PATCHING.md) · [Android/server status](STATUS.md) ·
[Project Discord](https://discord.gg/2J3TqJn4jk)

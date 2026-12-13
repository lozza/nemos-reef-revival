# Linux version

Download: [Linux version](https://github.com/lozza/nemos-reef-revival/releases/download/linux-2026.12.13.3/NemosReef-Linux-x86_64.tar.gz)

1. Extract the download.
2. Put your original Android 1.8.1 APK inside the NemosReef folder.
   Name it nemo.apk.
3. Open a terminal in that folder and run:

```sh
./NemosReef
```

First load can take a few minutes. No Python or Docker needed.

Includes the fixes from Windows beta 7. Nemo's anemone has its yellow tentacles back, including in existing reefs. Nursery loading and general slowness still need work.

**Updating:** reopen the game and accept the update. Older builds need this download once: close the old game, extract into a new folder, then add your APK and optional music. Your reef stays in the same save folder.

Age/name: click the box, type in the Text entry window, then choose Done.
F11: fullscreen. Close the game window to quit.

Experimental Linux x86_64 build. Runtime checked on Ubuntu 22.04 and 24.04; the latest fixes still need gameplay testing on Linux.
Requires glibc 2.36+, OpenGL 2.1 and X11/XWayland.
Your original APK is not included.

## Optional music

[Download the four music tracks](https://downloads.khinsider.com/game-soundtracks/album/nemos-reef-android-ios-gamerip-2012).
Put them in the included **music** folder, next to **NemosReef**.
Rename tracks 1–4 to `music0.mp3`, `music1.mp3`, `music2.mp3`, `music3.mp3`.
Then restart the game. Music is optional.

Saves: ~/.local/share/nemos-reef/work/play
Back up that folder with the game closed. Never run two copies at once.

[Release notes](https://github.com/lozza/nemos-reef-revival/releases/tag/linux-2026.12.13.3) · [Report a bug](https://discord.com/channels/1563263515261800500/1563320294930784438)

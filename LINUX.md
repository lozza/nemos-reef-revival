# Play on Linux

[Download the Linux build](https://github.com/lozza/nemos-reef-revival/releases/download/linux-2026.12.13.3/NemosReef-Linux-x86_64.tar.gz)

This is an experimental x86_64 build. You'll need your original Android 1.8.1 APK and glibc 2.35 or newer, OpenGL 2.1 and X11 or XWayland. The latest package was checked on Ubuntu 22.04 and 24.04, though the latest gameplay fixes still need more testing on Linux.

1. Extract the download.
2. Copy your APK into the extracted `NemosReef` folder, beside the launcher, and name it `nemo.apk`.
3. Open a terminal in that folder and run:

   ```sh
   ./NemosReef
   ```

The first load can take a few minutes. When the game asks for your age or name, click the input box, type in the **Text entry** window and choose **Done**. Press **F11** to switch fullscreen on or off.

If you have the music, put `music0.mp3` through `music3.mp3` (or the matching `.ogg` files) in the `music` folder beside the launcher and restart the game.

## Updates and saves

Reopen the game to check for updates. If your build predates the updater, close it, extract the current download into a new folder and copy your APK and optional music across. Your reef is stored separately at `~/.local/share/nemos-reef/work/play`. Close the game before backing up that folder or opening another copy.

## Known issues

The current build restores the missing tentacles and front rim on Nemo's anemone, including on existing reefs. It also makes Squirt's story wait until the Hide and Seek round ends. The Nursery can still be slow to open or switch tabs, and there are reports of delays in Collections. [Current Linux issues](STATUS.md#linux-desktop--202612133)

[Linux release notes](https://github.com/lozza/nemos-reef-revival/releases/tag/linux-2026.12.13.3) · [Report a bug](https://discord.com/channels/1563263515261800500/1563320294930784438) · [All guides](README.md)

# Patch and install the game

[All guides](README.md)

Do this **after** your server is running and its `/healthz` check says
`{"status":"ok"}`.

This makes your own copy of the game that talks to your server. You do it on a
**Windows PC**, even if your server is on a NAS.

> **Followed the [Easy setup (Windows PC)](WINDOWS.md)?** You don't need this
> page, it's all in there.

---

## 1. Get your PC ready (one time only)

1. **Install Python:** [download it](https://www.python.org/ftp/python/3.13.1/python-3.13.1-amd64.exe),
   open it, ⚠️ **tick "Add python.exe to PATH"**, then click **Install Now**.
2. **Install Java:** [download it](https://api.adoptium.net/v3/installer/latest/21/ga/windows/x64/jre/hotspot/normal/eclipse?project=jdk),
   open it and keep clicking **Next**, then **Install**.
3. **Download the project:** [click here](https://github.com/lozza/nemos-reef-revival/archive/refs/heads/re-notes.zip),
   then right-click the file in Downloads → **Extract All** → **Extract**.
   The folder that opens is your **Nemo folder**.
4. **Download the signing tool:** [click here](https://github.com/patrickfav/uber-apk-signer/releases/download/v1.3.0/uber-apk-signer-1.3.0.jar),
   then move it into the **patcher** folder inside your Nemo folder.
5. **Add your game file:** copy your original Nemo's Reef APK into the Nemo
   folder and rename it to `nemo` (or `nemo.apk` if you can see file endings).

## 2. Know your server's address

It's the address from your `/healthz` check, **without** the `/healthz`.

For example: `192.168.1.20` and port `8080`.

- **NAS or Docker:** it's the NAS's IP address.
- **Changed the port?** Use the **left** number from `"8085:8080"`.

## 3. Download the original music (required)

The Android game came without its music, so you add it yourself.

1. Go to [the Nemo's Reef soundtrack page](https://downloads.khinsider.com/game-soundtracks/album/nemos-reef-android-ios-gamerip-2012).
2. Download the 4 tracks **Music 0**, **Music 1**, **Music 2** and **Music 3** as MP3.
3. In your Nemo folder, make a new folder called `music`.
4. Put the 4 files in it and rename them to:

| Track | Rename it to |
|---|---|
| Music 0 | `music0` |
| Music 1 | `music1` |
| Music 2 | `music2` |
| Music 3 | `music3` |

(If you can see file endings, they should be `music0.mp3` and so on, **not**
`music0.mp3.mp3`.)

## 4. Make the patched copy

**If your port is 8080:**

1. Double-click **patch-apk.bat** in your Nemo folder.
2. Type your server's IP address (for example `192.168.1.20`) and press **Enter**.

**If your port is something else (like 8085):**

1. In your Nemo folder, click the address bar at the top, type `cmd` and press **Enter**.
2. Type this, using your IP and port, then press **Enter**:

```bat
python patcher/patch_apk.py nemo.apk http://192.168.1.20:8085 --music music
```

Then wait. It takes a few minutes.

✅ When it says **wrote signed nemo-private.apk**, it's done. Check it also
said **adding 4 music track(s)**.

❌ If it says **UNSIGNED**, Java or the signing tool from step 1 is missing.

## 5. Install it on your tablet

1. Copy `nemo-private.apk` to your tablet (USB cable, Google Drive or email).
2. Tap it on the tablet. If asked, allow **install unknown apps**.
3. Tap **Install**.
4. Open Nemo's Reef and pick a player name. Have fun! 🐠

---

## Good to know

- **Never uninstall the game** to fix a problem. You could lose your reef.
  To update, just install the new copy over the top. See [Saves](SAVES.md).
- **Keep your original APK.** The server needs it, and you always patch the
  original, never the patched copy.
- **Changed your server's IP or port?** Make a new patched copy (step 4) and
  install it over the top.
- The game needs a tablet that can run **32-bit apps**.
- **Stuck?** See [connection problems](TROUBLESHOOTING.md#the-game-cannot-connect)
  or ask in the Discord.
- Emulators and other options: see [Development](DEVELOPMENT.md#patcher-options).

# Easy setup (Windows PC)

[All guides](README.md)

New to this? **Follow this page from top to bottom and you'll be playing at the end.**
Do each step in order. Don't skip any.

**What you need:**

- A Windows PC (it stays switched on while you play)
- An Android tablet or phone on the **same Wi-Fi** as the PC
- The Nemo's Reef game file, called an **APK** (version 1.8.1). We can't share it, you need your own copy.

---

## Part 1: Get your PC ready (one time only)

### Step 1. Install Python

1. Click here: [Download Python](https://www.python.org/ftp/python/3.13.1/python-3.13.1-amd64.exe). It downloads straight away.
2. Open the file you downloaded (it's in your **Downloads** folder).
3. ⚠️ At the bottom of the first screen, **tick the box that says "Add python.exe to PATH"**.
4. Click **Install Now**. Wait for it to finish, then close it.

### Step 2. Install Java

1. Click here: [Download Java](https://api.adoptium.net/v3/installer/latest/21/ga/windows/x64/jre/hotspot/normal/eclipse?project=jdk). It downloads straight away.
2. Open the file you downloaded and keep clicking **Next**, then **Install**.

### Step 3. Download Nemo's Reef Revival

1. Click here: [Download the project](https://github.com/lozza/nemos-reef-revival/archive/refs/heads/re-notes.zip)
2. Find the file in your **Downloads** folder.
3. **Right-click** it and choose **Extract All**, then **Extract**.
4. A new folder opens. You'll see a file called `start-server.bat` in it.
   **This is your Nemo folder.** Keep it open.

### Step 4. Download the signing tool

1. Click here: [Download uber-apk-signer](https://github.com/patrickfav/uber-apk-signer/releases/download/v1.3.0/uber-apk-signer-1.3.0.jar)
2. Move the downloaded file into the **patcher** folder inside your Nemo folder.

### Step 5. Add your game file

1. Copy your Nemo's Reef APK into your Nemo folder.
2. Rename it to exactly: `nemo`

   (If Windows shows file endings, make it `nemo.apk`.)

### Step 6. Add the music

The Android game came without its music, so you add it yourself. Follow
[the music step](PATCHING.md#3-download-the-original-music-required) and then come back here.

---

## Part 2: Start the server

### Step 7. Start it

1. In your Nemo folder, **double-click** `start-server.bat`.
2. A black window opens. **Leave it open.** That's the server running.
3. If Windows asks about the firewall, click **Allow**.

> Every time you want to play, start this first.

### Step 8. Find your PC's number (its IP address)

1. Press the **Windows key**, type `cmd` and press **Enter**.
2. Type `ipconfig` and press **Enter**.
3. Look for the line **IPv4 Address**. Write down the number, for example
   `192.168.1.20`. **This is your PC's number.**

### Step 9. Check it works

On your tablet, open the web browser and go to (using your number):

```text
http://192.168.1.20:8080/healthz
```

✅ If it says `{"status":"ok"}`, it's working!

❌ If the page doesn't load, check the black window is still open and both
devices are on the same Wi-Fi. Then see [Troubleshooting](TROUBLESHOOTING.md).

---

## Part 3: Make your copy of the game

### Step 10. Make it

1. In your Nemo folder, **double-click** `patch-apk.bat`.
2. It asks for your address. Type **your PC's number** from Step 8
   (for example `192.168.1.20`) and press **Enter**.
3. Wait. It can take a few minutes.
4. When it says **wrote signed nemo-private.apk**, it's done.

A new file called `nemo-private.apk` is now in your Nemo folder.
**This is your game.**

---

## Part 4: Put it on your tablet

### Step 11. Install it

1. Copy `nemo-private.apk` to your tablet, using a USB cable, Google Drive,
   or emailing it to yourself.
2. On the tablet, tap the file to open it.
3. If it asks, allow it to **install unknown apps**.
4. Tap **Install**.

### Step 12. Play! 🐠

1. Make sure the black server window is open on your PC.
2. Open **Nemo's Reef** on your tablet.
3. Pick a player name.

That's it, enjoy your reef!

---

## Good to know

- **The PC must be on, with the black window open, whenever you play.**
- **Never uninstall the game** to fix a problem. You could lose your reef.
  Ask in Discord first.
- **Your reef is saved** in the `server\data` folder inside your Nemo folder.
  Back that folder up now and then.
- The game needs a tablet that can run **32-bit apps**. Most older and mid-range
  Android tablets can. Some very new phones can't.
- **Stuck?** See [Troubleshooting](TROUBLESHOOTING.md) or ask in the
  [Discord](https://nemos-reef-revival.pages.dev/).

<details>
<summary>For tech-savvy people: using a different port</summary>

If port 8080 is already used on your PC, close the server window, open
Command Prompt in the Nemo folder and run (changing 8081 to a free port):

```bat
python server/nemo_server.py --apk nemo.apk --data server/data --port 8081
```

Then patch with:

```bat
python patcher/patch_apk.py nemo.apk http://YOUR-PC-NUMBER:8081 --music music
```

</details>

# Patch and install the Android game

Once your server is running, patch a copy of your original Android 1.8.1 APK with the server's address. These steps use a Windows PC for patching, even if your server runs on a NAS. The phone or tablet you'll play on needs to support 32-bit apps.

## 1. Prepare the patcher

If you set up the server on Windows, use the folder and Python install you already have. Otherwise, install [Python for Windows](https://www.python.org/downloads/windows/) with **Add python.exe to PATH** enabled if offered. [Download and extract the server and patcher ZIP](https://github.com/lozza/nemos-reef-revival/archive/refs/heads/re-notes.zip), then put your original `nemo.apk` beside `patch-apk.bat`.

Install [Java (Temurin JRE)](https://adoptium.net/temurin/releases/) and put [uber-apk-signer 1.3.0](https://github.com/patrickfav/uber-apk-signer/releases/download/v1.3.0/uber-apk-signer-1.3.0.jar) in the `patcher` subfolder. Android needs the modified APK to be signed before it can install it.

## 2. Check the address

On the Android device, open the server's health page on your home network. If `http://192.168.1.20:8080/healthz` works with your IP and port, patch for that same address without `/healthz`. For Docker, use your server's IP and the port on the left of the Compose mapping.

<a name="3-download-the-original-music-required"></a>

## 3. Add music if you have it

The APK comes without the background music. To add your own copy of the tracks, make a `music` folder beside `patch-apk.bat` and put `music0.mp3` through `music3.mp3` (or matching `.ogg` files) in it before patching. The patcher adds the tracks to the new APK, so adding them afterwards means patching again.

<a name="3-make-the-patched-copy"></a>

## 4. Make the patched copy

**Port 8080:** double-click **patch-apk.bat** and enter the server's IP address, for example `192.168.1.20`.

**Any other port:** open Command Prompt in the project folder and run this with your own address:

```bat
python patcher/patch_apk.py nemo.apk http://192.168.1.20:8081
```

Add `--music music` to that command if you're including tracks. When adding music, check that the patcher reports four tracks before you install the APK. Wait for **wrote signed nemo-private.apk**. If it says **UNSIGNED**, check Java and the signer from step 1 and try again.

## 5. Install it on Android

Copy `nemo-private.apk` to your phone or tablet, open it in the Files app and tap **Install**. Allow that app to install unknown apps if Android asks. Leave the server running, then open Nemo's Reef and choose a player name if it's your first time.

Keep your original `nemo.apk`. If you change server address or want a newer patch, start from that file and install the signed update over the existing app using the same signing setup. Uninstalling or clearing the app's data can leave it unable to find your reef.

[Installation and connection help](TROUBLESHOOTING.md) · [Saves and backups](SAVES.md) · [All guides](README.md)

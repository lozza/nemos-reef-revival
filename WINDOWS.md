# Run the Android server on Windows

Use this guide if you're playing on an Android phone or tablet and want your Windows PC to host the server. Keep the PC on and the server window open while you play. If you want to play directly on the PC, use the [Windows desktop version](https://github.com/lozza/nemos-reef-revival/blob/main/DESKTOP.md).

<a name="2-download-the-project"></a>

## Install the server

1. Install [Python for Windows](https://www.python.org/downloads/windows/). If the installer offers **Add python.exe to PATH**, tick it. Open a new Command Prompt and run `python --version` to check it works.
2. [Download the server and patcher ZIP](https://github.com/lozza/nemos-reef-revival/archive/refs/heads/re-notes.zip) and choose **Extract All**. Open the folder that contains `start-server.bat`.
3. Put your original Android 1.8.1 APK beside `start-server.bat` and name it `nemo.apk`.
4. Double-click **start-server.bat**. If Windows Firewall asks, allow access on **Private networks**.

## Check the connection

Run `ipconfig` on the PC and find the **IPv4 Address** for the Wi-Fi or Ethernet connection you're using. From your Android device on the same home network, open the address below with your PC's IP:

```text
http://192.168.1.20:8080/healthz
```

If you see `{"status":"ok"}`, you're ready to [patch and install the Android game](PATCHING.md). Use the same IP and port when you patch it.

If port 8080 is taken, close the server and run this from the extracted folder, replacing 8081 with a free port:

```bat
python server/nemo_server.py --apk nemo.apk --data server/data --port 8081
```

Use that command each time you start the server, and use the new port in the health check and when patching. The batch file always uses 8080.

[Connection help](TROUBLESHOOTING.md#the-game-cannot-connect) · [Back up or update the server](SAVES.md) · [All guides](README.md)

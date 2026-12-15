# Run the Android server with Docker

<a name="1-put-the-original-apk-on-your-server"></a>

## 1. Copy your APK to the server

You can run the server on a NAS, mini PC or any other Docker host. The prebuilt image supports AMD64 and ARM64. The server reads the item definitions, text and starter reef from the original Android 1.8.1 APK. Copy your APK to the Docker host and note its full path, such as `/media/nemo/nemo.apk`. Use the path shown on the server itself. A Windows network path such as `\\NAS\share\nemo.apk` won't work here.

<a name="2-copy-the-compose-file"></a>
<a name="3-start-it"></a>

## 2. Start it

Open [compose.yaml](compose.yaml) or [copy the raw file](https://raw.githubusercontent.com/lozza/nemos-reef-revival/main/compose.yaml) and change `source: /path/to/nemo.apk` to the APK's full path. The source is where the file lives on your server. Leave the container's `target: /game/nemo.apk` as it is. Docker mounts the original APK read-only and keeps your reef in the `nemos-reef_reef-data` volume.

- **Portainer:** go to **Stacks → Add stack**, name it `nemos-reef`, paste the edited Compose file into the web editor and deploy it.
- **Terminal:** save the edited file as `compose.yaml` and run `docker compose up -d` from that folder.
- **OpenMediaVault Compose plugin:** follow the [OpenMediaVault guide](OMV.md).

If port 8080 is in use, change the number on the left of `"8080:8080"` to a free port. For example, `"8085:8080"` makes the server available on port 8085.

## Check the connection

On your Android device, open the server's health page while connected to your home network:

```text
http://192.168.1.20:8080/healthz
```

Replace the example IP and port with yours. If you see `{"status":"ok"}`, [patch and install the game](PATCHING.md) using that same IP and port. Keep the server on your home network or a private VPN.

[Use a shared folder for saves](SHARES.md) · [Back up or update the server](SAVES.md) · [Troubleshooting](TROUBLESHOOTING.md)

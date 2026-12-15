# Run the Android server on OpenMediaVault

Use **Services → Compose → Files** if your OpenMediaVault installation has the Compose plugin. If you use Portainer, follow the [Docker guide](DOCKER.md) instead.

## 1. Choose your storage

Copy your original Android 1.8.1 APK to a share. You can find the share's full path under **Storage → Shared Folders**. Use [compose.yaml](compose.yaml) to let Docker keep the saves in a volume, or follow the [shared folder guide](SHARES.md) if you want to see the save files on your share.

## 2. Deploy

1. Add a Compose file named `nemos-reef` under **Services → Compose → Files**.
2. Paste in the Compose file. Set `source:` to the full path of your APK. If you're using the shared-folder version, set the second `source:` to your save folder.
3. Leave **Environment** empty, save and click **Up**.

## Check the connection

On your Android device, open `http://YOUR-OMV-IP:8080/healthz` using your server's IP. If you changed the published port, use that port here too. Once you see `{"status":"ok"}`, [patch and install the game](PATCHING.md) with the same IP and port.

[Port problems](TROUBLESHOOTING.md#port-is-already-allocated) · [Backups and updates](SAVES.md) · [All guides](README.md)

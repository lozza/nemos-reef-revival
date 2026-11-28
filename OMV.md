# OpenMediaVault setup

[All guides](README.md)

Use this if you have the Compose plugin installed on OMV. If you use
Portainer instead, follow [Docker setup](DOCKER.md).

## 1. Choose your storage

Copy your original Android 1.8.1 APK to one of your OMV shares. You'll find
its full path under **Storage → Shared Folders**.

Then pick where your reefs get saved:

| Where | Use this |
|---|---|
| Let Docker look after it (easiest) | [Docker setup, steps 1–2](DOCKER.md#1-copy-your-apk-to-the-server) |
| A folder on your own share | [Shared folders](SHARES.md) |

## 2. Deploy

1. Go to **Services → Compose → Files** and create one called `nemos-reef`.
2. Paste in the Compose file you picked.
3. Change the `source:` paths to your OMV paths. Leave **Environment** empty.
4. Save, then click **Up**. You don't need to build anything.

If the port's already taken, see [port problems](TROUBLESHOOTING.md#port-is-already-allocated).

## 3. Check and connect

Open `http://YOUR-OMV-IP:8080/healthz` in a browser, using your OMV's IP
(and your port, if you changed it). You should see `{"status":"ok"}`.

**Next: [Patch and install the game](PATCHING.md)** using that same IP and port.

[Folder permissions](SHARES.md#2-allow-the-server-to-save) ·
[Backups and updates](SAVES.md)

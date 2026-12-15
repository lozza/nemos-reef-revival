# Docker saves in your own shared folder

[All guides](README.md) · [Docker setup](DOCKER.md)

Use this setup if you want to keep your save files in a folder on your NAS or server. If you've already started playing with the default Docker volume, [move your save first](SAVES.md#move-from-a-docker-volume-to-a-shared-folder).

## 1. Choose a folder on your Docker host

Make a folder on your NAS or server, for example:

```text
/media/nemo/
  nemo.apk       your original Android 1.8.1 APK
  data/          where your reefs get saved
```

Use the full path on your server. On OMV, look under **Storage → Shared Folders** for the share's path.

Use **[compose.shares.yaml](compose.shares.yaml)**
([raw copy](https://raw.githubusercontent.com/lozza/nemos-reef-revival/main/compose.shares.yaml))
and change **both `source:` lines**:

| What | Example path on your server | Inside the container |
|---|---|---|
| Your APK | `/media/nemo/nemo.apk` | `/game/nemo.apk` |
| Save folder | `/media/nemo/data` | `/data` |

Use your own paths in the middle column. Compose mounts those paths at the destinations in the right column. The APK is read-only, and the server can write to the save folder.

## 2. Allow the server to save

The server runs as user and group **10001:10001**, so on Linux it needs
permission to write to your data folder.

**If you have sudo**, run these on the server, using your own path:

```sh
sudo mkdir -p /media/nemo/data
sudo chown 10001:10001 /media/nemo/data
```

**If you don't have sudo**, you can do it from Portainer or OMV Compose
instead. Deploy this as a separate, temporary stack called
`nemo-folder-setup`, changing the path on the left of `:/data` to your
data folder:

```yaml
name: nemo-folder-setup

services:
  prepare-nemo:
    image: ghcr.io/lozza/nemos-reef-revival:latest
    user: "0:0"
    entrypoint: ["/bin/sh", "-c"]
    command:
      - "chown 10001:10001 /data && echo 'Nemo data folder ready'"
    volumes:
      - /media/nemo/data:/data
    restart: "no"
```

The helper changes the folder's owner and exits. Once its log says **Nemo data folder ready** and its status is **Exited (0)**, you can remove the helper stack.

If the folder already has a save in it, that file needs the same owner. See
[moving your save](SAVES.md) for how.

## 3. Deploy the game server

Go back to [Docker setup, step 2](DOCKER.md#2-start-it) or
[OMV setup, step 2](OMV.md#2-deploy) and deploy your edited
`compose.shares.yaml` instead of the normal Compose file.


[Next: patch the APK](PATCHING.md) · [Back up this folder](SAVES.md)

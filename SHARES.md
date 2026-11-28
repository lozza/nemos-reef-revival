# Docker saves in your own shared folder

[All guides](README.md) · [Docker setup](DOCKER.md)

This is optional. Use it if you want your reefs saved in a folder you can
see on your NAS or server. The normal Docker setup already saves everything
for you in a Docker volume.

**Already playing on the normal setup?**
[Move your save first](SAVES.md#move-from-a-docker-volume-to-a-shared-folder).
Just changing the paths won't bring your reef with it.

## 1. Choose a folder on your Docker host

Make a folder on your NAS or server, for example:

```text
/media/nemo/
  nemo.apk       your original Android 1.8.1 APK
  data/          where your reefs get saved
```

Your path will probably be different. On OMV, you'll find it under
**Storage → Shared Folders**. Use the path on the server itself, starting
with `/`. A Windows network address like `\\NAS\share` won't work.

Use **[compose.shares.yaml](compose.shares.yaml)**
([raw copy](https://raw.githubusercontent.com/lozza/nemos-reef-revival/main/compose.shares.yaml))
and change **both `source:` lines**:

| What | Example path on your server | Inside the container (don't change) |
|---|---|---|
| Your APK | `/media/nemo/nemo.apk` | `/game/nemo.apk` |
| Save folder | `/media/nemo/data` | `/data` |

For example, if your folder is `/srv/storage/appdata/nemo`, the two
`source:` lines become `/srv/storage/appdata/nemo/nemo.apk` and
`/srv/storage/appdata/nemo/data`.

`read_only: true` (or `:ro`) means the server can read the APK but not change
it. The save folder has to stay writable.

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

It just sets the folder's owner and then stops. **If you see “Nemo data
folder ready” and Exited (0), it worked.** You can delete that stack
afterwards.

If the folder already has a save in it, that file needs the same owner. See
[moving your save](SAVES.md) for how.

## 3. Deploy the game server

Go back to [Docker setup, step 2](DOCKER.md#2-start-it) or
[OMV setup, step 2](OMV.md#2-deploy) and deploy your edited
`compose.shares.yaml` instead of the normal Compose file.

It replaces the normal file completely, so you don't need the
`volumes: reef-data:` bit at the bottom.

[Next: patch the APK](PATCHING.md) · [Back up this folder](SAVES.md)

# Back up or move your reef

If you play directly on a computer, use the [Windows](https://github.com/lozza/nemos-reef-revival/blob/main/DESKTOP.md#updates-and-saves) or [Linux](https://github.com/lozza/nemos-reef-revival/blob/main/LINUX.md#updates-and-saves) save instructions. The rest of this guide is for the Android server.

## Where is my save?

| How you run the server | Where your save is |
|---|---|
| Windows (`start-server.bat`) | `server/data/nemo.db` in your Nemo folder |
| Docker (normal setup) | `nemo.db` in the Docker volume `nemos-reef_reef-data` |
| Docker with your own shared folder | `nemo.db` in the data folder you picked |

The database holds the players, reefs and friends on your server. Your Android app also stores the login details it uses to find your reef. Keep the app installed and use the same signing setup when you update it.

## Back up

Stop the server before copying your save. Keep dated backups off the server and check each copy before starting the server again.

**Windows:** close the black server window, copy the whole `server/data`
folder somewhere safe, then start the server again.

**Docker with a shared folder:** stop the stack, copy the data folder
somewhere safe, then start the stack again.

**Docker (normal setup):** stop the stack in Portainer or OMV. Then open a
terminal on the Docker machine, go to your backup folder, and run this. Use
a new file name each time:

```sh
docker run --rm --entrypoint cat --mount type=volume,source=nemos-reef_reef-data,target=/data,readonly ghcr.io/lozza/nemos-reef-revival:latest /data/nemo.db > nemo-backup.db
```

Check it worked and the file isn't empty, then start the stack again.

`docker compose down -v` deletes the save volume. Keep it when removing or replacing a stack. Run only one server against a save at a time.

## Move from a Docker volume to a shared folder

1. Stop the old stack and back up your save with the command above.
2. Set up your new data folder using [Shared folders](SHARES.md).
3. Copy the backup into the new data folder and name it **nemo.db**.
   If there's already a `nemo.db` there, stop, and keep both safe until
   you've worked out which one you want.
4. Give the copied file the right owner, `10001:10001`. With sudo:
   `sudo chown 10001:10001 /your/data/path/nemo.db`.
   Without sudo, run the setup helper from the shared folders guide again,
   but change its command to:
   `chown 10001:10001 /data /data/nemo.db && echo 'Nemo data folder ready'`.
5. Deploy the shared-folder Compose file with your new paths.

Keep the old volume and your backup until you've checked your reef in the
game. Don't run the old and new stacks at the same time.

## Move from Windows to Docker

1. Close the Windows server and back up the whole `server/data` folder.
2. Set up Docker with [your own shared folder](SHARES.md), but don't start
   the game server yet.
3. Copy `nemo.db` from your backup into the new data folder.
4. Give it the owner `10001:10001`, the same as above.
5. Start Docker and check the health page.
6. If the server's address has changed, [patch the APK](PATCHING.md) for the
   new address and install it over the top. Don't uninstall the old one.

Keep your original backup. If your reef looks brand new afterwards, either
the server is reading the wrong save, or the game on your tablet has lost
track of who you are.

## Restore a backup

Stop the server. Copy its current save somewhere safe first, then copy the
backup you want into the save location from the table above, named
`nemo.db`. For a Docker shared folder, set the owner again as above.

To restore into the normal Docker volume, put your backup in a folder on the
Docker machine. With the game stack stopped, deploy this as a separate,
temporary stack, changing the backup's `source:` path:

```yaml
name: nemo-save-restore

services:
  restore:
    image: ghcr.io/lozza/nemos-reef-revival:latest
    user: "0:0"
    entrypoint: ["/bin/sh", "-c"]
    command:
      - "test ! -e /data/nemo.db && cp /backup/nemo.db /data/nemo.db && chown 10001:10001 /data/nemo.db"
    volumes:
      - type: bind
        source: /path/to/backup/nemo.db
        target: /backup/nemo.db
        read_only: true
        bind:
          create_host_path: false
      - reef-data:/data
    restart: "no"

volumes:
  reef-data:
    external: true
    name: nemos-reef_reef-data
```

It won't overwrite a save that's already in the volume. If there is one,
move it out first (keep it, don't just delete it). Once the helper has
finished without errors, remove its stack and start the game stack again.

## Update the server

Make a backup before updating.

- **Portainer:** open the stack, click **Update the stack**, turn on
  **Re-pull image**, then deploy.
- **OMV Compose:** pull the image, then click **Up**.
- **Docker terminal:** run `docker compose pull`, then `docker compose up -d`
  in your Compose folder.
- **Windows:** extract the new ZIP into a new folder and close the old server.
  Copy your `nemo.apk` and the `server/data` folder from the old folder into
  the new one, then start it. Keep the old folder as a backup, and keep your
  patching setup in case you need to patch again.

You don't need to patch the APK again after a normal update, unless the
server's address changed or the update notes say so.

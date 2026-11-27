# Docker setup

[All guides](README.md)

Use this if you have Docker, Portainer or a NAS. It takes about 10 minutes.
You don't need to install or build anything else on the server.

**You need:** your original Nemo's Reef Android 1.8.1 APK.

## 1. Copy your APK to the server

Copy the APK onto the machine that runs Docker, for example your NAS.

Make a note of its full path, for example `/media/nemo/nemo.apk`.
You'll need it in the next step.

> Use the server's own path, starting with `/`. A Windows address like
> `\\NAS\share\nemo.apk` won't work.

## 2. Start it

**In Portainer:**

1. Go to **Stacks → Add stack**.
2. Call it `nemos-reef`.
3. Paste this into the **Web editor**:

```yaml
name: nemos-reef

services:
  nemo:
    image: ghcr.io/lozza/nemos-reef-revival:latest
    pull_policy: always
    ports:
      - "8080:8080"
    volumes:
      - type: bind
        # Change this to your APK's full path from step 1.
        source: /path/to/nemo.apk
        target: /game/nemo.apk
        read_only: true
        bind:
          create_host_path: false
      - reef-data:/data
    restart: unless-stopped

volumes:
  reef-data:
    name: nemos-reef_reef-data
```

4. Change **only** the `source:` line to your APK's path from step 1.
5. Click **Deploy the stack**.

**From a terminal instead:** save the file above as `compose.yaml`, change the
`source:` line, then run `docker compose up -d` in that folder.

**On OpenMediaVault:** see [the OMV steps](OMV.md).

## 3. Check it works

On any device on your home Wi-Fi, open this in a browser, using your server's IP:

```text
http://YOUR-SERVER-IP:8080/healthz
```

If you see `{"status":"ok"}`, you're done here. 🎉

Keep that address, **without** the `/healthz` on the end, for example
`http://192.168.1.20:8080`.

**Next: [Patch and install the game](PATCHING.md).**

## If something's different for you

- **Port 8080 is already in use?** Change the **left** number in `"8080:8080"`
  (for example `"8085:8080"`) and use that number everywhere instead of 8080.
  See [port problems](TROUBLESHOOTING.md#port-is-already-allocated).
- **Want your saves in a folder you can see?** Use [Shared folders](SHARES.md)
  instead of step 2.
- **Updating later?** See [Saves and backups](SAVES.md#update-the-server).
- **Something not working?** See [Troubleshooting](TROUBLESHOOTING.md).
- **Algae exchange and seed settings:** see [Revival economy](ECONOMY.md).

Your reefs are saved in Docker (the `nemos-reef_reef-data` volume), so they
stay safe when you update or restart the server.

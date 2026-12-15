# Troubleshooting

## Port is already allocated

Something else on the server is already using that port.

In Portainer, check **Containers → Published Ports**. If an old Nemo stack has the port, stop that stack. If you're keeping the service that uses the port, pick a free one for Nemo. For example, if 8081 is free:

```yaml
ports:
  - "8081:8080"
```

Only change the number on the **left**. The right one always stays 8080.
Then use your new number in the health check and when you
[patch the APK](PATCHING.md#4-make-the-patched-copy).

## APK file not found or invalid mount

The APK has to be on the **Docker machine itself**, at exactly the path in
`source:`. Check it's a file and not a folder, and that it isn't accidentally
called `nemo.apk.apk`.

Leave `target: /game/nemo.apk` as it is, and use the original Android 1.8.1
APK. [Path examples](SHARES.md#1-choose-a-folder-on-your-docker-host).

## Permission denied or unable to open database

If you're using a shared folder, the server (user and group 10001:10001)
needs permission to write to it, and to any `nemo.db` already in it.
[Set folder permissions](SHARES.md#2-allow-the-server-to-save).

If your SSH account lacks sudo access, use the temporary setup stack from the same guide through Portainer or OMV.

## The game cannot connect

1. Make sure the server is running and your tablet is on the same home Wi-Fi.
2. Open the server's `/healthz` address in the **tablet's browser**.
3. If that doesn't load, check the server's IP, the port, the firewall, and
   that you're not on guest Wi-Fi (it often stops devices seeing each other).
   On Windows, allow Python on **Private networks**.
4. If the health page works but the game doesn't, your APK was probably
   patched for a different IP or port. Patch it again with the right one.

Use the server computer's IP on your home network. `localhost`, `0.0.0.0`,
the container's IP, or your laptop's IP (if Docker is on another machine)
won't work.

## Android will not install the APK

Check the patcher ended with **wrote signed nemo-private.apk**, and that your
tablet can run 32-bit apps.

If Android says the package conflicts, the game on your tablet was signed
with a different key. **If you've already got a reef, don't uninstall it or
clear its data**, as you could lose your reef. Patch again using your
original patching setup instead.

If you're installing for the first time and have nothing to lose, you may
need to uninstall the old copy first.

## Python or Java is not recognised

Close Command Prompt and open it again after installing. Then try
`python --version` and `java -version`. If either one doesn't work,
reinstall it (for Python, tick **Add python.exe to PATH**) before patching
again.

## Image download says denied

The image is public, so you shouldn't need to log in:
[container package](https://github.com/users/lozza/packages/container/package/nemos-reef-revival).

Check the image name is exactly `ghcr.io/lozza/nemos-reef-revival:latest`.
If your container manager has old GitHub login details saved, remove them and
try again. You don't need a GitHub token.

## My reef looks new after moving or updating

Stop the server and keep copies of both the old and new saves. Check
[where your save should be](SAVES.md#where-is-my-save), and that you haven't
uninstalled the game or cleared its data on your tablet. Changing a Docker
path doesn't move your save for you.

## Reporting a game problem

Open a post in [Discord's bug-report forum](https://discord.com/channels/1563263515261800500/1563320294930784438). Include your platform, the version you're running and what you did just before the problem. For Android server issues, include the server version if you know it. The server log is `requests.log`, next to `nemo.db`.
You can also see the logs in Portainer or OMV, or with
`docker compose logs --tail=50 nemo`.

Remove player names and IDs from logs before posting them.
For more detailed logs from the game itself, see
[Android game logs](DEVELOPMENT.md#android-game-logs).

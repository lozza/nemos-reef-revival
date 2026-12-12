# Development and advanced tools

[All guides](README.md)

The code and launchers are on the
[re-notes branch](https://github.com/lozza/nemos-reef-revival/tree/re-notes).
The main branch has the setup guides and Compose files.

## Desktop version

[Windows download and simple instructions](DESKTOP.md).

The Windows beta runtime source, native wrappers and packaging script are on
[release/windows-v0.1.0-beta.1](https://github.com/lozza/nemos-reef-revival/tree/release/windows-v0.1.0-beta.1).
The tested Linux source and text-entry fix are on
[release/linux-20261205](https://github.com/lozza/nemos-reef-revival/tree/release/linux-20261205).
[Linux player instructions](LINUX.md).

The downloads contain the runtime only. Players supply their own original APK and optional music.
The `re-notes` ZIP remains the Android server and patcher.

## Source and tests

The Python server only uses the standard library. From a copy of the code:

```sh
python -m unittest discover -s tests -v
```

The tests use made-up assets, so you don't need any original game files.

Main files:

- [server/nemo_server.py](https://github.com/lozza/nemos-reef-revival/blob/re-notes/server/nemo_server.py):
  the HTTP server. Takes `--apk`, `--port`, `--data` and `--worlddef`.
- [server/worlddef.py](https://github.com/lozza/nemos-reef-revival/blob/re-notes/server/worlddef.py):
  reads the game's definitions from the original APK.
- [patcher/patch_apk.py](https://github.com/lozza/nemos-reef-revival/blob/re-notes/patcher/patch_apk.py):
  patches the game's server URLs and textures, and signs the APK.
- [tools/build_story.py](https://github.com/lozza/nemos-reef-revival/blob/re-notes/tools/build_story.py):
  builds the story data. The story JSON only has text keys; the actual text
  comes from the APK.
- [Protocol notes](https://github.com/lozza/nemos-reef-revival/blob/re-notes/PROTOCOL.md)
  and [game-action notes](https://github.com/lozza/nemos-reef-revival/blob/re-notes/ACTIONS.md):
  my reverse-engineering notes.

## Economy profiles

The default `revival` profile turns on the algae exchange, the seed changes,
the production and growing changes and the new pearl rewards. Use
`--economy classic` or `NEMO_ECONOMY=classic` for the old economy. See
[Revival economy](ECONOMY.md) for the player side.

- `server/economy.py` has the seed rarity groups, the rare guarantee, timer
  migration, exchange prices, the daily limits (saved per UTC day) and
  request receipts.
- `server/economy_ui.py` builds the fixed exchange screens from your own APK,
  so no original artwork or compiled UI files are in the repo. The server
  sends these two files through the game's normal resource download. In
  classic mode it sends the original files instead.
- Exchange prices and rewards are set by the server. A successful exchange
  saves the balances, the daily count and its receipt together. Rewards sent
  by the game are ignored.
- The Mystery Seed guarantee counts across the whole account and survives
  reconnecting. Seed results and paid stages are kept.
- Harvests are fixed amounts. Nursery costs and pearl-fish feeding have caps,
  and pearls come from story quests and future level-ups. A one-off migration
  gives the new pearls for story quests already finished. There's no sand
  dollar to pearl exchange.

The patcher fixes the exchange screen's hardcoded pearl check, and uses the
API route `/nemo/e1/` to tell the server it supports the exchange. Older
routes still work for normal play and the server-side economy, but don't get
exchange offers. The account API route hasn't changed. The server always has
the final say on prices, balances and daily limits.

## Local Docker builds

From a copy of the code:

```sh
docker build -t nemos-reef:local .
```

In a development copy of the Compose file, set `image: nemos-reef:local` and
remove `pull_policy: always`. Keep your APK and data mounts.

The publish workflow tests the server and Docker saves, builds AMD64 and
ARM64 images, and checks the published image. Each image is tagged `latest`
and `sha-FULL_COMMIT_SHA`, so you can pin a version.

## Patcher options

The patcher writes both old API URLs into the game. Keep the server address
short (29 characters at most). The patcher checks it fits.

**Android Studio emulator:** I use an Android 11 (API 30) x86_64 image with
ARM translation. From the emulator, the PC is `10.0.2.2`:

```sh
python patcher/patch_apk.py nemo.apk http://10.0.2.2:8080 --debug-log --emulator --music music
```

`--emulator` works around a graphics driver check that can crash the game on
start. You don't need it on a real tablet.

**Music (required):** the original APK has no background music. Follow
[the music step](PATCHING.md#3-download-the-original-music-required)
before patching. The patcher takes `music0` to `music3` as MP3 or Ogg. Add
`--music music` when running it by hand. The Windows batch file finds the
folder on its own. Check all four tracks were added. The repo doesn't
include any music.

## Economy checks

Run the tests with `python -m unittest discover -s tests -v`. They use
made-up assets, so you don't need game files or saves.

To rebuild the balance numbers from your own original APK:

```sh
python tools/economy_report.py --apk nemo.apk --output BALANCE.md
```

The report compares the classic and revival economies without reading any
save, and explains its schedules, costs and pearl assumptions. Use copies of
saves for testing on a device. Harvests are fixed amounts, with no hidden
saved-up rewards, and faster timers round XP down so the most XP per hour
never goes up.

## Android game logs

For an APK patched with `--debug-log`, install
[Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools),
turn on USB debugging on the tablet, plug it in and accept the prompt.

Then, in a terminal where `adb` works:

```sh
adb logcat -c
adb logcat -s SDR:* AndroidRuntime:E DEBUG:* > nemo-log.txt
```

Make the problem happen, then press Ctrl+C. Check the log before you share it.

## Reset tools

⚠️ These delete things. Stop the server and [back up first](SAVES.md).

- `reset-reef.bat` asks first, then deletes **every saved reef** but keeps
  the accounts.
- `new-start.bat` asks first, then deletes **every account and reef**.
- `reef-report.bat` writes a report of the fish and plants in saved reefs.

They only work on the Windows server's data folder. They're not for moving
or updating a Docker setup.

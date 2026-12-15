# Nemo's Reef Revival server and patcher

This branch contains the server and patcher for the Android version of Nemo's Reef. If you're looking to play on a computer, start with the [Windows guide](https://github.com/lozza/nemos-reef-revival/blob/main/DESKTOP.md) or the [Linux guide](https://github.com/lozza/nemos-reef-revival/blob/main/LINUX.md).

To play on an Android phone or tablet, you'll need your own original Android 1.8.1 APK and a device that supports 32-bit apps. The server reads the game data from your original APK. The patcher makes a separate copy for your device that connects to your server.

1. Set up the server on [Windows](WINDOWS.md), [Docker](DOCKER.md) or [OpenMediaVault](OMV.md).
2. [Patch and install the APK](PATCHING.md) once the server is running.

Keep the server running while you play. Friends need to connect to the same server to visit each other's reefs. Use your home network or a private VPN and leave router port forwarding off.

See [what's changed](CHANGES.md) for the differences from the original game and [game status](STATUS.md) for known issues. If you're updating or moving the server, [back up your reef](SAVES.md) first.

If you're working on the server or patcher, start with the [development guide](DEVELOPMENT.md). The [protocol](PROTOCOL.md) and [game-action](ACTIONS.md) notes are the technical reference.

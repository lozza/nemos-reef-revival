# Nemo's Reef Revival

[Visit the project website](https://nemos-reef-revival.pages.dev/).

A fan project to bring back Nemo's Reef. You run the server at home and play
the Android 1.8.1 game on your tablet. It's still early days, so here's
[what works and what's still missing](STATUS.md).

## Start here

**New to this?** 👉 **[Easy setup (Windows PC)](WINDOWS.md)**

It's one page, step by step, from nothing to playing. No experience needed.

You'll need:

- A Windows PC that stays on while you play
- An Android tablet or phone on the same Wi-Fi
- Your own copy of the Nemo's Reef Android 1.8.1 game file (APK). It isn't included.

**Already know Docker or have a NAS?** Use [Docker setup](DOCKER.md) or
[OpenMediaVault setup](OMV.md) for the server, then
[Patch and install the game](PATCHING.md).

## Desktop version (experimental)

I'm also working on a version that runs the original game straight on
Windows, no Android needed. It works, but it's still very slow, and Linux
hasn't been tried yet. There's no public download yet.
[More about the desktop version](DESKTOP.md).

The [website countdown](https://nemos-reef-revival.pages.dev/) is for the
Windows version.

## What's different from the original?

Small fish stay visible when you zoom out, and the last daily reward tap
always gives pearls, since you can't buy them any more. You can also swap
sand dollars for algae, plants are cheaper to grow, slow plants give bigger
harvests, and you earn pearls from story quests, levelling up and rare fish
that are now affordable to feed.

If you were already playing, patch your APK again to get the algae exchange.
The full list, including events and fixes, is in
[Changes from the original game](CHANGES.md).

## Screenshots

Taken from the game running on an Android tablet.

![A level 12 reef with corals, plants and fish](docs/screenshots/reef-overview.png)

| Nursery | Sand dollars to algae |
|---|---|
| ![Plants available in the nursery](docs/screenshots/nursery.png) | ![Algae packs bought with sand dollars](docs/screenshots/algae-exchange.png) |

## Other guides

| I want to… | Guide |
|---|---|
| Put Docker saves in my own folder or NAS share | [Shared folders](SHARES.md) |
| Back up, restore or move my reef | [Saves and backups](SAVES.md) |
| Fix a setup problem | [Troubleshooting](TROUBLESHOOTING.md) |
| See what works in the game | [Game status and playing](STATUS.md) |
| See the economy changes, pearl rewards and example budgets | [Revival economy](ECONOMY.md) |
| Find out about the desktop version | [Desktop prototype](DESKTOP.md) |
| Work on the server or use an emulator | [Development](DEVELOPMENT.md) |

The server has to stay on while you play. A NAS or mini PC can run it so
your laptop doesn't have to. Keep it on your home network or a private VPN,
and don't open it up with port forwarding. The game talks to the server over
plain HTTP with very basic logins, so it isn't safe on the open internet.

This is a fan project and isn't connected to Disney or Pixar.

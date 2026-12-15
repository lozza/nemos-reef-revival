# Revival economy: balance examples

These figures match Windows beta 8, Linux 2026.12.13.3 and the published Android server. They come from the released server code and an original Android 1.8.1 APK.

**Classic** is the project's earlier reconstructed economy, available as an option on the self-hosted server. Its numbers describe that setting. The original Disney server's prices and timers may have differed. **Revival** is the economy used by the desktop builds and the default on the Android server.

## Harvests with two visits a day

Each row represents one fully grown plant. The model checks for a harvest every minute during two 15-minute visits, twelve hours apart, and reports the total on day 14. A plant holds one ready harvest. These are estimates for that schedule and exclude upgrades, quests and the exchange.

| Plant | Resource | Classic harvest and wait | Revival harvest and wait | Classic per day | Revival per day |
|---|---|---:|---:|---:|---:|
| Blue Mushroom Coral | Algae | 10 every 1 h | 20 every 1 h | 20 | 40 |
| Green Mushroom Coral | Algae | 15 every 5 h | 120 every 4 h | 30 | 240 |
| Bamboo Coral | Algae | 50 every 24 h | 240 every 4 h | 50 | 480 |
| Tentacle Coral | Algae | 40 every 8 h | 560 every 4 h | 80 | 1,120 |
| Barrel Sponges | Sand dollars | 250 every 24 h | 800 every 4 h | 250 | 1,600 |
| Blue Tube Sponges | Sand dollars | 50 every 4 h | 1,520 every 4 h | 100 | 3,040 |

## Example daily budgets in Revival

Each reef starts with five fully grown corals and two fully grown sand dollar plants. It uses the same two-visit schedule. The algae allowance sets aside **25 × your level** for each of three new Nursery plants, 180 algae to feed a Mystery Seed and up to 250 to feed a fish that gives one pearl. Actual feeding costs can be lower because the cap is based on the plant's unlock level and each feed is rounded down.

The plant purchase prices and the Mystery Seed's 150 sand dollars are separate. The harvest totals leave out quests, daily rewards and the algae exchange.

| Level | Five corals | Two sand dollar plants | Algae earned | Sand dollars earned | Algae set aside | Algae left after allowance |
|---|---|---|---:|---:|---:|---:|---:|
| 6 | Green Mushroom Coral | Yellow Sponge Beds | 1,200 | 800 | 880 | 320 |
| 20 | Bamboo Coral | Barrel Sponges | 2,400 | 3,200 | 1,930 | 470 |
| 38 | Tentacle Coral | Blue Tube Sponges | 5,600 | 6,080 | 3,280 | 2,320 |

## Growing costs

The algae totals include every feed. Growing times assume you feed again as soon as the next stage is ready.

| Plant | Classic algae | Revival algae | Classic growing time | Revival growing time |
|---|---:|---:|---:|---:|
| Bamboo Coral | 450 | 300 | 210 min | 60 min |
| Barrel Sponges | 4,500 | 498 | 15 min | 15 min |
| Yellow Mangrove | 15,000 | 948 | 3 min | 3 min |

## Daily pearls in both modes

Classic and Revival use the same daily reward. The third tap guarantees pearls, and each of the first two has a 15% chance of giving the same number. The average is over many days. The last column starts from zero pearls and counts only the guaranteed reward at that level.

| Level | Pearls guaranteed on the third tap | Average pearls from all three taps | Days to 10 / 25 pearls from the third tap alone |
|---|---:|---:|---:|
| 6 | 2 | 2.6 | 5 / 13 |
| 10 | 3 | 3.9 | 4 / 9 |
| 20 | 4 | 5.2 | 3 / 7 |
| 38 | 5 | 6.5 | 2 / 5 |
| 51 | 7 | 9.1 | 2 / 4 |

Revival also gives pearls for levelling up and for eligible story or Tank Gang quests based on the level the quest unlocks at. There are 62 one-off quests with pearl rewards in the Revival catalogue, worth 188 pearls across all entries. That total includes separate Kids edition versions of quests.

The Blue Bicolor Angelfish gives four pearls per feed in both modes. It costs 450,000 algae to feed in Classic and 1,000 in Revival. A paid speed-up costs five pearls in Revival. The Extraordinary Seed costs 10 pearls at its normal Nursery price.

[Economy rules and exchange limits](ECONOMY.md) · [Game changes](CHANGES.md)

# Revival economy

Windows and Linux include the Revival economy. It's also the default for the self-hosted Android server. “Classic” below means the server's earlier reconstructed settings. Real-money purchases are unavailable in either mode.

## Plants and harvests

For plants covered by the Nursery rebalance, the total algae needed to grow one is capped at **25 × its unlock level**. The server divides that cap between the feeds and rounds down. The growing timers add up to at most **one hour** if you feed the plant as soon as each stage is ready. Seeds have their own costs and timers.

Algae and sand dollar producers covered by the rebalance with a harvest timer of 15 minutes or more can give larger harvests, and their timers are capped at **four hours**. A plant holds one harvest at a time. Shorter harvest cycles can give less XP per harvest to keep the maximum hourly XP from rising. Plants upgraded from a full Patch still yield four times their base harvest.

| Plant | Classic harvest | Revival harvest | Algae to grow |
|---|---|---|---|
| Bamboo Coral | 50 algae every 24 hours | 240 algae every 4 hours | 450 in Classic, 300 in Revival |
| Barrel Sponges | 250 sand dollars every 24 hours | 800 sand dollars every 4 hours | 4,500 in Classic, 498 in Revival |

## Earning pearls

- The third daily reward tap gives **2 pearls, plus 1 for every 10 player levels**. The first two taps can give sand dollars, algae or pearls. The old XP-only reward is replaced with algae because it could crash the reward screen.
- In Revival, levelling up gives at least **1 pearl**, or at least **3** when you reach a multiple of five. Larger existing rewards still apply.
- Eligible main story and Tank Gang quests give at least **2 pearls** if the quest unlocks at levels 6–19, **3** at levels 20–39 or **4** from level 40. The same quest pays the same bonus at any player level. Rewarded, non-repeating story quests that unlock from level 6 also give at least **10 × their unlock level** in algae and **20 × their unlock level** in sand dollars.
- For rare fish that produce pearls, Revival caps each feeding at **250 algae per pearl produced** and the wait at **24 hours**. The Blue Bicolor Angelfish gives four pearls and costs 1,000 algae to feed, compared with 450,000 in Classic. Speeding it up costs five pearls.

Premium Nursery items have base prices of **3–25 pearls**. An Extraordinary Seed costs **10 pearls** at its normal price. At level 10, four days of third-tap rewards give you 12 pearls.

[See example reef budgets and harvests](BALANCE.md)

## Exchange sand dollars for algae

From **level 6**, tap the **+** next to your algae, then open **Exchange** in Treasures Cave. Each pack costs two sand dollars per algae. You can buy up to three packs per account each day, and the limit resets at midnight UTC. The exchange gives you algae.

| Player level | Algae per pack | Sand dollars per pack | Algae per day |
|---|---:|---:|---:|
| 6 | 120 | 240 | 360 |
| 10 | 200 | 400 | 600 |
| 20 | 400 | 800 | 1,200 |
| 38 | 760 | 1,520 | 2,280 |

A pack contains **20 × your level** in algae and costs **40 × your level** in sand dollars. Treasures Cave may still show the original notice about real money, but the server supplies no purchase offers for the old currency tabs.

Windows and Linux include the exchange. Android needs the updated server and a recent [APK patch](PATCHING.md). Seed costs and timers come from the server.

## Growing seeds

The seed purchase price is separate from the algae you spend on feeding. The times below assume you feed each seed as soon as it's ready. Mystery and Enigmatic Seeds are cheaper to feed and quicker to grow than in Classic. The Extraordinary Seed has the same feeding cost and a longer wait.

| Seed | Algae per feed | Total algae | Wait per stage | Total wait | Base chance of a rare plant |
|---|---:|---:|---:|---:|---:|
| Mystery | 60 | 180 | 15 minutes | 45 minutes | 25% |
| Enigmatic | 150 | 450 | 20 minutes | 1 hour | 75% |
| Extraordinary | 10 | 30 | 5 minutes | 15 minutes | 100% |

The result is chosen when you plant the seed. If four Mystery Seeds in a row give ordinary plants, the next Mystery Seed gives a rare one and resets the count. Enigmatic and Extraordinary Seeds use their own odds.

## Server setting

If you host the Android server and want to use the Classic growth costs, timers and rewards, back up the server and switch its economy setting to `classic`.

**Docker:** add this under the `nemo` service and redeploy:

```yaml
    environment:
      NEMO_ECONOMY: classic
```

**Android server on Windows:** run this from the folder containing `nemo.apk`:

```bat
python server/nemo_server.py --apk nemo.apk --data server/data --economy classic
```

Use `revival` to switch back. The setting applies to everyone on that server. Balances, paid feeds, quest progress and the Mystery Seed count carry over. Classic uses its own costs and timers for future stages. The third daily tap still gives pearls in Classic.

## Existing saves

The first time a save loads in Revival, the server can credit pearl rewards once for eligible story quests already completed. Past level-up rewards are left as recorded.

When a new timer is shorter, the server scales the time left on supported growth and harvest timers. Already paid feeds still count. Switching to Classic keeps earned rewards and any timers that were shortened. Restore a backup if you want the original state of the save.

[Changes from the original game](CHANGES.md) · [Back up your reef](SAVES.md)

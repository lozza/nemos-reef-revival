# Revival economy

[All guides](README.md) · [Changes from the original game](CHANGES.md)

The original game expected players to buy resources. In Revival, you can earn what you need from your reef, quests and daily rewards. Here's how the numbers work.

## Plants and harvests

- Nursery plants cost at most **25 × their unlock level** in algae across all
  their feeds. Plants that were already cheaper stay cheaper. Because each
  feed costs the same, the total can come out one or two algae under that.
- Growing in the Nursery takes at most **one hour** in total, if you feed it
  as soon as it's ready. Quicker plants stay quicker. Mystery seeds have their
  own rules, below.
- Plants that took 15 minutes or more to produce now give bigger harvests,
  and never wait more than **four hours**. Quick starter plants are unchanged.
- A plant still only holds one harvest at a time. It doesn't save up days of
  harvests while you're away.

For example, Bamboo Coral gives **240 algae every four hours** instead of 50
a day, and Barrel Sponges give **800 sand dollars every four hours** instead
of 250 a day. Growing them costs 300 algae instead of 450, and 498 instead of
4,500. What they cost to buy, and when they unlock, hasn't changed.

When a plant produces faster, it gives a bit less XP per harvest (rounded
down), so you can't earn more XP per hour from it than before. Upgraded
Patches still give four times the harvest.

## Earning pearls

- The last daily reward tap always gives **2 pearls, plus 1 for every 10
  levels**. The first two taps give sand dollars, algae or pearls. They never
  give just XP, because the original reward screen can't show that properly.
- Every level-up gives at least **one pearl**, and **three at every fifth
  level**. If a level already gave more, you still get the bigger reward.
- From level 6, main story and Tank Gang quests give **two pearls**, three
  from level 20, and four from level 40. Side quests and repeatable minigames
  don't. Story quests from level 6 that give rewards also give at least
  **10 × their unlock level in algae** and **20 × their level in sand dollars**.
- Rare fish that make pearls cost at most **250 algae for each pearl** and
  take at most **24 hours**. If feeding was already cheaper, it stays cheaper.

You still have to attract rare fish first. The Blue Bicolor Angelfish, which
gives four pearls, now costs 1,000 algae to feed instead of 450,000. Speeding
up a pearl fish costs one more pearl than it gives you, so you can't farm
pearls that way.

Premium nursery items still cost **3–25 pearls**, and an Extraordinary Seed
is still **10 pearls**. At level 10, the daily pearls alone get you a 10-pearl
seed in four days, and quests and fish make that quicker. The sand dollar exchange only sells algae.

See [balance examples](BALANCE.md) for early, middle and later reefs, what you
earn in a day, growing costs and how I worked the numbers out.

If you're playing on Android, the algae exchange needs both the updated server and a recent [APK patch](PATCHING.md). Seed changes come from the server.

## Exchange sand dollars for algae

From **level 6**, tap the **+** next to your algae, then the **Exchange** tab
in Treasures Cave. You can buy up to **three packs a day**, all at once or one
at a time. Each algae costs two sand dollars.

| Your level | Algae per pack | Sand dollars per pack | Most algae per day |
|---|---:|---:|---:|
| 6 | 120 | 240 | 360 |
| 10 | 200 | 400 | 600 |
| 20 | 400 | 800 | 1,200 |
| 38 | 760 | 1,520 | 2,280 |

A pack has **20 × your level** algae and costs **40 × your level** sand
dollars. The limit resets at midnight UTC and counts across all your devices
on the same account. Packs don't give XP or pearls. You can still get algae
from your corals for free.

Treasures Cave can still show the original real-money notice on your first visit. The exchange uses sand dollars, and the old Algae, Pearls and Sand Dollars tabs are empty.

## Growing seeds

Seeds cost the same to buy. Feeding, waiting and results work like this:

| Seed | Algae per feed | Total algae | Wait per stage | Total wait | Rare chance |
|---|---:|---:|---:|---:|---:|
| Mystery | 60 | 180 | 15 minutes | 45 minutes | 25% |
| Enigmatic | 150 | 450 | 20 minutes | 1 hour | 75% |
| Extraordinary | 10 | 30 | 5 minutes | 15 minutes | 100% |

The total wait assumes you come back to feed it at each stage. If four
Mystery Seeds in a row give you ordinary plants, the next Mystery Seed is
guaranteed rare. Getting a rare plant starts the count again. Enigmatic and
Extraordinary Seeds don't affect that count.

The game rolls for rarity first, then picks a plant from that group. If you already planted a seed, you keep the feeds you've paid for. If the new timer is shorter, the update scales the time left on your current stage down with it.

## Server setting

This is all switched on by default. Back up your save before updating.
If you run the server and want the old economy back, use `classic`:

**Docker:** add this inside the `nemo` service, next to `ports` and
`volumes`, then redeploy:

```yaml
    environment:
      NEMO_ECONOMY: classic
```

**Windows:** start the server from your Nemo folder with:

```bat
python server/nemo_server.py --apk nemo.apk --data server/data --economy classic
```

Use `revival` instead of `classic` to switch back. It applies to everyone on
that server. Switching keeps everyone's balances, plants, exchange limits and
Mystery Seed count. In classic, future seed stages go back to the old costs
and timers, but timers that were already shortened stay shortened.

## Existing saves

The first time you connect after updating, any story quests you'd already
finished that now give pearls pay out those pearls once. Old quests don't
replay, and their XP and other rewards aren't paid again. New level-ups give
the new rewards, but past ones don't pay out again.

If a plant or fish has a shorter timer after the update, the time left on its current timer is reduced proportionally. Your balances, player, paid feeds and quest progress all stay.
Old feeding costs aren't refunded. Switching to classic keeps anything you've
already earned and any timers that were shortened. To go back exactly to how
things were, restore a backup.

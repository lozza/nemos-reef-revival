# Changes from the original game

[All guides](README.md) · [Game status](STATUS.md)

Nemo's Reef Revival uses the Android 1.8.1 game with a new server. These are
the changes I've made to how it plays and runs.

## Fish stay visible when you zoom out

Small background fish don't fade away any more when you zoom out, so you can
watch them swim around while you look at your whole reef.

This comes with the APK patch. It only changes whether you can see them, not
how many fish are in your reef.

## Pearls you can earn every day

You can't buy pearls with real money any more. So that everyone has a steady
way to get them, the **third and last daily reward tap always gives pearls**.

You get **2 pearls, plus 1 more for every 10 levels**:

| Player level | Pearls on the last daily tap |
|---|---|
| 1–9 | 2 |
| 10–19 | 3 |
| 20–29 | 4 |
| 30–39 | 5 |

The first two taps can give pearls too, or sand dollars or algae. Do all
three taps to get the guaranteed pearls.

Daily taps don't give XP any more, because the original screen crashes on an
XP-only reward. You get algae instead. Trying to claim again after your three
taps does nothing.

The "watch an ad for an extra tap" button and the "get everything" pearl
option are hidden. The three normal taps are still there, and things still
cost the same number of pearls in the game.

## Spend sand dollars on algae

From level 6, the algae shop sells packs for sand dollars. Each pack has
**20 × your level** algae and costs **40 × your level** sand dollars. You can
buy up to **three packs a day**, and that resets at midnight UTC. Packs don't
give XP or pearls.

You need the latest server **and** the latest APK patch for this. The patch
fixes a check in the original screen that only looked at pearls. On an older
patched APK, the packs just won't show up.

## Mystery seeds are quicker

Mystery, Enigmatic and Extraordinary Seeds now take **45 minutes, 1 hour and
15 minutes** to grow, and need **180, 450 and 30 algae** across their three
feeds. Their chance of a rare plant is **25%, 75% and 100%**. If you get four
ordinary plants from Mystery Seeds in a row, the next one is guaranteed rare.

Plants you already have stay the same, and you keep the feeds you've paid for.
If one of your plants grew from a seed but the seed quest didn't count it,
the server now catches that up. An ornamental plant still won't count as a
rare one.

## A reef you can grow without buying anything

Growing a Nursery plant now costs at most **25 × its unlock level** in algae,
and takes at most **one hour** in total. Plants that were already cheaper or
quicker stay that way. Slow plants give bigger harvests and wait at most four
hours. For example, Bamboo Coral now gives 240 algae every four hours instead
of 50 a day. The quick starter plants are unchanged.

From level 6, main story and Tank Gang quests give **two to four pearls**.
Every level-up gives at least one pearl, or three at every fifth level. Rare
fish cost at most **250 algae for each pearl** they give, and never take more
than 24 hours. The pop-up that kept trying to sell you a premium rare seed is
gone.

Your save keeps its plants, balances and quest progress. If you'd already
finished story quests that now give pearls, you get those pearls once next
time you connect. Old XP and rewards aren't paid out again.

See [Revival economy](ECONOMY.md) for prices, limits and how to switch back to
the old economy, or [balance examples](BALANCE.md) for the numbers. This is a
first go at the balance, and I'll keep adjusting it as people play.

## Events come back

Seasonal events come back every year around Christmas, Halloween,
Valentine's Day and Easter. Other events take turns on weekends, Friday to
Monday, for players at level 6 and up. The server handles the dates now,
since the old online calendar is gone.

## Your server, your reef

You can run the server on Windows, Docker or a NAS, and your save stays with
you. Friends are added by player name and need to be on the same server.
There's no shared online network of players.

## Fixes for the patched game

- **Settings:** fixed a crash when opening Settings while connected to a
  server by IP address.
- **Saving on newer Android:** the game now keeps its login details and
  cache in its own app storage, instead of the old shared storage.
- **Graphics on more tablets:** the patcher adds PNG copies of the textures
  for tablets that can't read the original PowerVR format.
- **Big event task windows:** events with more than two goals now use the
  normal quest card. That fixes the crash after the opening chat in
  “Let's go to the beach!”, and you still get every goal and reward.

You can also add your own music when patching. See
[patcher options](DEVELOPMENT.md#patcher-options).

## What to update

The fish change and the Android fixes come with the
[APK patch](PATCHING.md). If your APK was patched before these changes, patch
it again and install it over the top, without uninstalling.

Harvests, growing costs, pearl rewards, seeds, events and quest fixes all
come from the server, so they work on Windows and Docker without patching
again. The algae exchange is the exception: it needs the new APK patch too.

## About the rebuild

The original server is long gone, so parts of the economy and progression
have been rebuilt from what information is out there. Some prices, timers and
rewards might not match the original exactly. That's separate from the
changes listed above, which are on purpose.

For what's still missing or not quite right, see [Game status](STATUS.md).

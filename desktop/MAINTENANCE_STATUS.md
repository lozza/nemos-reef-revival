# Desktop maintenance — 12 December 2026

## Anemone artwork and remaining Nursery performance — 13 December

The starting scene places spec_house_nemo, spec_house_nemo_2 and
spec_house_nemo_3 at the same tile. Decoding their original sprite rectangles
confirms they are the base, yellow tentacles and foreground rim, rather than
successive upgrades. The server incorrectly removed the last two pieces.
New reefs now receive all three; startgame adds only missing layers to older
reefs, preserving existing entities, currencies and quest progress. The original
client renders the repaired house correctly in an isolated copied reef.

The remaining Nursery delay is not claimed fixed. Current-source tests load
all five tabs in about 25 seconds on the first pass, then roughly 2 seconds
for cached repeat visits with stable card/heap counts. Profiling adds overhead;
those timings must not be compared directly with profiled experimental runs.
General-channel reports include beta 6 on a Ryzen 7 3800X/RTX 2070 Super/64 GB
system with current drivers, and the user confirms Linux eventually recovers.
The compiled/JIT path is active. A private short-copy experiment did not give
a convincing improvement and is not enabled in release source. Whole-game
CPU overhead and repeated UI asset loading still need investigation.

Verified against GitHub before starting this branch:

- Public Windows: `windows-v0.1.0-beta.1`, published 5 December, source `dbc985b`.
- Public Linux: `linux-2026.12.05`, published 5 December, source `dbd6713`.
- Newer Linux source: `build/linux-parity-20261207` at `59632cb`; its build and
  Ubuntu compatibility checks passed in run 47829064329, but it is not a public
  release. This brings Linux up to Windows gameplay parity: fish visibility,
  economy, quest recovery, wheel zoom, Patch shop labels and crab rewards.
- Shared server/story/gameplay files in that Linux branch already match the
  Windows release source. Its remaining runtime differences are Linux's X11 and
  text-entry fixes in desktop_gl.py, run_client.py and text_overlay.py. This branch
  retains those three changes and the published Windows build sources.
- Main is documentation-focused; desktop runtime changes live on separate build
  and release branches. Do not infer executable contents from the default branch.

Reported issues to investigate next (reports are confirmed, root causes are not):

1. Combining four Fan Corals can leave the Patch tutorial unfinished and prevent
   buying more patches. Multiple Windows reports describe this state.
2. A quest shortcut for Bright Green Thalassodendron crashes while the coral is
   absent from the Nursery.
3. Reopening the Nursery can become progressively slower; Linux also reports
   5–10 second delays when switching Nursery tabs.
4. Linux fullscreen exit can lose desktop/window controls; re-entering fullscreen
   can lose mouse interaction. Windows reports overly bright/low-quality sprites.

Windows beta 2 (`windows-v0.1.0-beta.2`, source `c5d3159`) is now public with the
updater, and installed locally under C:\nemo\NemosReef-Windows. The local copy
must stay at beta 2 until the player tests its offer of beta 3.

The next build repairs the two Patch tutorials at startgame, using existing
Patch plant identity/count as evidence of the consumed plants. A partially filled
Patch preserves partial progress; repeated logins do not duplicate rewards.
Patch placement also rejects stale, duplicate, mixed, immature or full-Patch
requests without changing the save. Players with stuck progress should restart
the game once after upgrading. No original dialogue or new Patch allowance was
invented. The other reported issues above remain open.

All 86 shared game/updater tests pass, including actual Android and desktop login
responses with synthetic saved Patches. The updater-only Linux build passed its
Ubuntu 22.04 build/archive checks and Ubuntu 24.04 compatibility checks in run
49037357266. A new build must include and recheck the Patch fix before publication.

## Missing rare-plant shortcut — 13 December

The original Bright Green Thalassodendron quest (`side_quest_24`, "Bright Green
with Envy") requires the correct rare plant. That plant exists, but is a seed
result and has no Nursery shop entry. The original quest shortcut tries to select
it anyway. A real-client comparison with copied state reproduced an invalid read
at address 0x1e in ShopScreen::setActiveCategory, through quest::open_shop.

The desktop memory guard sends unsold rare_plant_* shortcut targets to the
existing Mystery Seed card. Sold targets and owned-plant camera shortcuts keep
their original behavior. Quest objectives, seed outcomes, prices, rewards, APK
files and player saves are unchanged. The same fix covers other rare plants.

The fixed real-client comparison opened the Rare Nursery with Mystery Seed and
ran to frame 180 without a memory fault. Focused synthetic tests execute the
actual Thumb guard in both Unicorn and Dynarmic, including normal targets,
missing fallback, register/stack preservation and refusal of unsupported code.
Private screenshots and copied saves stay outside the public repository.

This is a desktop client fix, shared by Windows/Linux source. Android would need
a corresponding APK patch; updating only its backend will not fix this shortcut.

## Hide and Seek story ending — 13 December

The Let's Play story (squirt_quest_03) incorrectly used CID_MINIGAME with a
target of one. QuestGameSquirt::increaseFishCounter sends that condition for
each found fish. In an isolated original-client comparison, one event exhausted
the story task while the round was still active. Its ending could restore the
normal reef controls while Hide and Seek continued running.

The story now uses CID_MINIGAME_FINISHED_COUNT, the native event emitted by
QuestMinigame::finish only for a completed minigame. The generator carries the
same correction. Individual fish counting, minigame rewards, cooldowns, Bruce's
event and already completed story quests are unchanged. The shared desktop
packaging contract checks the corrected definition for Windows and Linux.

All 99 shared tests pass, including both economies/editions, pending-save
reload, duplicate reward protection and preserving completed story progress.
Native diagnostics use a private copy of the save. These are event-level
checks, not confirmation of an entire player-controlled Hide and Seek round.

## Nursery catalogue cleanup — 13 December

The original asyncPrototypeLoadingFinished callback reruns
initPrototypesForEachCategory. This resets the loading cursor/card pointer
vectors without deleting the ShopItems still owned by each ShopSpringArea.
An isolated real-client test replaying that callback across all tabs confirmed
28 -> 56 -> 84 children in a 28-card tab, and guest heap usage of approximately
28.1 -> 36.6 -> 45.2 MB. Ordinary cached reopenings without a catalogue refresh
were fairly steady; the exact sequence behind every reported long wait has not
been confirmed. Do not claim every Nursery loading delay is resolved.

The desktop guard disposes owned cards using the original Panel::disposeAll
before the catalogue-reset call site forgets their pointers. It does not patch
ShopCategory destruction, whose parent may already have freed the area. Original
catalogue filtering, prices, unlocks, sorting and incremental loading continue.
In the first repeated real-client comparisons the fixed tab remains at 28 cards
and roughly 28 MB rather than accumulating another full set on refresh.

All 96 shared tests pass. The new regression executes the actual Thumb guard in
Unicorn and Dynarmic, including repeated resets, null areas, stack/callee-saved
register preservation and refusing unsupported client code. Windows and Linux
share this client-memory change; Android APKs and public Linux downloads are not
automatically changed. Private copied saves and screenshots are not published.

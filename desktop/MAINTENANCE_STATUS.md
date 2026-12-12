# Desktop maintenance — 12 December 2026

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

These reports remain in the original Discord bug-reports forum. No save was
altered and no reported issue has been marked fixed by this maintenance branch.

This branch implements desktop updates; see UPDATES.md. Existing public releases
are unchanged until new, tested update-enabled runtime archives are published.

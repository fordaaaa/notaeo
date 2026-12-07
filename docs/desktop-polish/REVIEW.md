# Desktop review loop — 2026-10-22

## Findings verified before changes

| Observation | Resolution |
| --- | --- |
| No native notebook deletion affordance | Confirmed backlog gap; do not add destructive UI as a drive-by polish change |
| Reader find-in-page | Future improvement |
| Answer drafts leak across sessions | Rejected: actual key is session.id + task.id; deleting drafts on navigation would regress intentional draft preservation |
| Main launch has default size but no explicit placement | Confirmed; this iteration adds main-only placement and lifecycle tests |
| Startup uses NativeAIActivity for ordinary local initialization | Confirmed; replace with folio identity and truthful startup status |
| Native sound is missing | Confirmed; browser implementation is historical, native Settings has no current sound controls |

## Free projects checked for reusable assets

| Candidate | Verified source | Decision this iteration |
| --- | --- | --- |
| Microsoft Fluent System Icons | [MIT license](https://github.com/microsoft/fluentui-system-icons/blob/main/LICENSE) | Suitable future Windows control icons with notices; keep original Notaeo identity |
| Google Material Design Icons | [Apache2 license](https://github.com/google/material-design-icons/blob/master/LICENSE) | Alternative control icon family, not an additional mixed set |
| KDE Ocean Sound Theme | [Source/project files](https://github.com/KDE/ocean-sound-theme), [intended cue usage](https://raw.githubusercontent.com/KDE/ocean-sound-theme/master/README.md) | Useful sound-design reference; individual asset license must be checked before copying, no files imported |

No external icon/sound/framework is bundled by this pass. Original code-native
assets keep the app offline and its MIT attribution boundary simple; native
platform controls remain in place. GitHub availability alone is not treated as
permission to copy project logos or every media asset.

## Implementation and retest

- `f1bc878`: native main-window launch placement and folio startup, preserving
  Settings and later user moves. Phase 1 native 87/87 and signed build passed.
- `ef795a6`: original matching app icon and quiet opt-in completion feedback.
  WAV/policy/export acceptance tests were RED for missing helpers; the icon
  consistency test was RED for the previous asset. Final native 94/94 pass.
  New helper line coverage 171/176 (97.16%); ResearchApp 215/254 (84.65%).
- An actual test-host main-window check verifies current-screen bounds,
  centering, windowed style and disabled restoration. Its isolated host has no
  restored account/sidecar. This does not test fullscreen relaunch or all monitors.
- The full backend verifier also passed 670 tests, 88.93% combined coverage,
  types/lint/security0. Its four-file diff was the snapshot at that earlier
  measurement, not the final native feature diff. No backend source changed.
- Both final signed arm64 sidecar/Release builds and signature checks pass.
  Original generated icon and reduced-motion startup preview were inspected.

## Owner trial

Open the rebuilt local macOS app and use a disposable course account. Quit and
relaunch normally and after fullscreen, move between monitors, then resize and
open Settings without losing the main window's position. Under Settings → Sound,
preview the chime, opt in, save an export, cancel another export, then mute and
export again. There should be one cue only for a successful opted-in save, no
startup sound and no cue for cancellation. Separately try source import → local
search → exam-coach answer/reference/self-rating → export. Record concrete
friction before choosing the next feature. Native dialogs and real listening
are not replaced by the automated results above.

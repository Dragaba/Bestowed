# Review progress

- Read README.md, CONTEXT.md and animation/AUTHORING.md. Checked actual clip folders against their source scripts and Blender filenames. The exported library extends beyond the two reference sets described in the README's known limits.
- Located the ten GLBs and mapped the set scripts' preview equipment. Reviewed attack definitions, clip lookup, timing, client blending, pelvis lock and RightGrip handling.
- Generated clips.tsv (110 clips) and attacks.tsv (51 attacks). Reproduce the metadata check with `node animation/review/tools/inventory.mjs` from the repository root.
- Blender MCP reconnected to Blender 5.2.2. The live file was an unsaved default scene. Verified visual access on the Recruit M1_1 three-angle image, then used separate headless processes on saved sets. The Recruit four-hit pilot passed the coverage and framing checks. No Studio MCP was available.
- **In depth:** RecruitMedium, WatchmanMedium and WayfarerMedium each have separate M1 chain and critical reports. GildedRiftblade has a three-hit chain and a critical report. Every integer frame, both phase markers and the exact endpoint appear in the captures. See [report index](MASTER.md).
- **Skimmed:** Heavy Idle, Walk, Run, Hold and Block, six times per clip from three angles. **Context only:** selected drawn-weapon Equip and Hold poses plus locomotion layers for the four reviewed weapons. Other groups are unreviewed.
- **Evidence counts:** 19 clips, 871 integer frames, 914 source samples with fractional frames, 1,160 additional layered sequence frames. Each sampled sword uses the R6 RightGrip parent. All in-depth source captures pass the camera-bounds check. The `frames.csv` files map numbered image filenames to animation frames and times.
- **Resume:** RecruitGreatsword, WatchmanGreatsword, WayfarerGreatsword, then the Light class and dagger attacks. Keep the separate Heavy class notes provisional. Continue the priority order in the master report. The next session can use the saved tools, frames and briefs without recapturing the medium swords.

## Reproduce the pilot

From the repository root, run the following commands. Capture and sequence scripts write inside this review directory. The saved sequence tools currently implement Medium and Heavy locomotion contexts. Select the correct class fallback before extending them to a different class.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b animation/blend/RecruitMedium.blend --python-exit-code 1 --python animation/review/tools/capture.py -- M1_1 M1_2 M1_3 M1_4 Critical
& $blender -b animation/blend/RecruitMedium.blend --python-exit-code 1 --python animation/review/tools/sequence.py
& $blender -b animation/blend/RecruitMedium.blend --python-exit-code 1 --python animation/review/tools/context_views.py
node animation/review/tools/metrics.mjs
node animation/review/tools/verify.mjs
```

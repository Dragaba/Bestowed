# Bestowed · Director sign-off · Correction pass 01

**Viewed · Five groups need revision.** Gilded’s second windup is still hard to distinguish from its first catch. Recruit’s thrust finds the target but hangs there. Three medium chains still lose support under a loaded foot. **Viewed · Approved for animation** are Watchman critical, Wayfarer critical with notes, and Gilded Slamdown. [Open the three disputed silhouettes](decision-frames.jpg) · [Animator handoff](HANDOFF-02.md)

**Measured · Review scope.** At `543ede0`, all 16 original HTML players ran on their native 60 fps clocks in Edge. The playback monitor observed every numbered image in each version across repeated loops. **Viewed ·** I inspected paired samples from the running players every sixth sequence frame and the matching before/after capture and context sheets, including intervening strike frames. Frames below are local to the named clip. **Reported ·** The moving sequence uses one gait phase and a fixed root. Studio checks cover Recruit critical and Watchman combo spacing only. Live foot slip and hit registration remain unverified here. [Playback log](playback.json) · [Paired sheets and players](../compare.html) · [Animator’s report](../REPORT.md)

## Group decisions

**Revise · Recruit combo · 6→7 [viewed].** The reverse cut now feeds the high third attack in one lift. The overhead cue for hit four is clear. On its recovery, compare the sword hand against the front thigh at f27, f30 and f33. The chest and point lift together, as if the sword weighs nothing after the catch. **Require the wrist trail.** **Measured ·** From f27→30→33, neck height goes 3.79→3.86→4.00 studs while tip height goes 0.33→0.58→1.25. On M1_3 at f24 the entire flat right sole sits 0.123 stud below the floor. Require the support fix too.

**Revise · Recruit critical · 4→6 [viewed].** Keep the low hip draw. The point now finishes down the lane, but at f34 it aims at the floor by the feet. At f39 and f48 the extended arm, blade and pitched chest make almost the same outline. The withdrawal reads late and the return to guard feels compressed. **Measured ·** Tip height goes 0.83→0.58→2.06 at f30/34/39. Between f39 and f48 the wrist moves a further 0.11 stud forward. Rework the passing angle and start the hand back while the weight is still forward.

**Revise · Watchman combo · 4→7 [viewed].** The compact cuts finally travel through the front. Hit two opens from its high catch, passes across the chest, then drops out of the next attack’s way. Hit three’s lower catch leaves the overhead preparation readable. Keep that rhythm. The weak point is the base under the two middle catches. **Measured ·** Hit two at f24 has its flat left sole at −0.142 and the opposite sole at +0.220. Hit three reverses the fault at f21.42 (right −0.124, left +0.222). Require both. **Viewed ·** Accept M1_4 as is. The angled feet still read as a lunge into a catch. **Measured ·** At f20 its lowest corners are −0.160/−0.156, but the corresponding four-corner means are +0.017/+0.022.

**Approve · Watchman critical · 5→8 [viewed].** The upright salute at roughly f10 and the lower chamber by f22 give the player two distinct warnings. The chest takes the hand forward through f34. After f39 the hand draws back toward the chest while the legs still carry the lunge. The direction of the following return to guard is clear. This is the strongest medium thrust.

**Revise · Wayfarer combo · 6→7 [viewed].** The wide flourish and second-hit overhead roll survive. Hit three now shows steel outside the right shoulder before sweeping forward, and the fourth hit drops from a visibly different high pose. Keep both cues. Revise the support on hit three only. **Measured ·** Its right sole is flat at −0.131 in the coil (f12) and −0.138 in the catch (f24). M1_4 has completed 36.6% of its vertical descent by f17. At f0 its right corner is −0.104 but the four-corner mean is −0.008. **Viewed ·** Accept that inherited f0 pose. The hop and outward exit read continuously.

**Approve with notes · Wayfarer critical · 6→7 [viewed].** The high presentation and open off arm identify the fighter before the thrust. The hand gets out early, then eases into extension. This gives the contact a softer accent than Watchman’s. The point reads on target and the withdrawal is clear. **Accept the inward hand travel as is.** **Measured ·** At f39 the wrist moved from x −1.37 to −1.09, or 0.28 stud inward. The tip ends 0.45 stud from center at 9.19° of blade yaw. **Reported ·** The requested hand shift was 0.3–0.5 stud.

**Revise · Gilded Riftblade combo · 7→7 [viewed].** The two hands stay together through both crescents, and the low second catch clearly sets up the centered overhead. The first-to-second join still fails at player size. Compare M1_2 f0, f10 and f22. The fists retract, but the fork draws essentially the same up-right line beside the head in all three poses. At f27 it is already cutting. Give the next attack a silhouette the opponent can recognize before release. **Measured ·** Wrist depth changes from −0.71 to −0.32 stud by f10. M1_3’s soles are both +0.037 at contact f31.8. **Reported ·** Maximum grip error is 0.11–0.14 stud across the hits. [First row of enlarged frames](decision-frames.jpg)

**Approve · Gilded Riftblade Slamdown · 6→8 [viewed].** The long two-hand circle still gives fair warning. In profile the blade tips past the face and is visibly falling at f59. The floor-level catch at f63 pays off that preparation, then the chest comes back while the blade stays down. The return to guard reads cleanly. **Accept the windup foot corners as is.** **Measured ·** The low left corner at f18 is −0.114 with a four-corner mean of −0.016. At f44 the right corner is −0.120 with mean +0.006. **Reported ·** Maximum grip error through contact is 0.118 stud.

## Independent Blender spot checks

**Measured ·** World space, studs, forward = −Y. Blade yaw comes from wrist to tip, lateral distance is absolute tip x. Tip-path percentage sums consecutive 3D distances from exact WindupEnd to StrikeEnd. Current values come from freshly evaluated rigs with the preview pelvis lock. I recomputed the original thrust and Watchman path values from archived baseline motion CSVs. The saved Recruit critical and Watchman combo “before” actions already reproduce their corrected readings. Slamdown heights were evaluated from both Blender files. [Blender sampler](check_blends.py) · [Raw samples](blender-checks.json)

| Measured test | Original | Pass 01 | Ruling |
|---|---:|---:|---|
| Recruit thrust f39, absolute yaw / lateral | 52.65° / 3.02 | 6.18° / 0.66 | Inside 10° / 1.1 |
| Watchman thrust f39, absolute yaw / lateral | 38.75° / 1.95 | 4.12° / 0.72 | Inside both |
| Wayfarer thrust f39, absolute yaw / lateral | 0.00° / 1.37 | 9.19° / 0.45 | Inside both |
| Watchman tip path at f18, hits 1–4 | 5.28 / 2.46 / 4.41 / 5.06% | 43.90 / 28.82 / 35.64 / 42.36% | All exceed 25% |
| Slamdown tip height at f54 / f59 / f63 | 9.50 / 9.60 / 0.19 | 9.50 / 7.08 / 0.36 | Descent established by f59 |

## Scores out of 10

**Measured ·** Original grades transcribed from the eight baseline score tables. **Viewed ·** New grades are director judgments. Each cell reads original→pass 01. M1 is the combo, C is critical, and Slam is Gilded’s critical. Responsiveness grades judge visible timing. A standalone critical has no internal combo transition.

| Criterion | Recruit M1 | Recruit C | Watchman M1 | Watchman C | Wayfarer M1 | Wayfarer C | Gilded M1 | Gilded Slam |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fluidity | 6→7 | 5→6 | 4→7 | 5→8 | 7→7 | 6→7 | 7→7 | 6→8 |
| Natural poses | 6→6 | 5→6 | 6→6 | 6→7 | 6→7 | 6→7 | 7→7 | 6→7 |
| Body mechanics | 6→6 | 4→5 | 5→5 | 5→8 | 6→6 | 5→7 | 6→7 | 6→8 |
| Timing and spacing | 5→7 | 4→6 | 3→8 | 4→8 | 5→7 | 4→7 | 6→7 | 4→8 |
| Weight and momentum | 6→6 | 5→5 | 4→7 | 5→7 | 6→7 | 6→7 | 7→8 | 6→8 |
| Visual impact | 7→7 | 6→6 | 5→7 | 6→7 | 7→8 | 6→7 | 8→8 | 8→9 |
| Movement arcs | 6→7 | 3→6 | 5→8 | 4→8 | 5→8 | 7→8 | 7→8 | 6→8 |
| Anticipation | 7→7 | 5→7 | 7→7 | 7→8 | 6→8 | 7→8 | 6→6 | 8→9 |
| Follow-through | 5→6 | 5→4 | 3→7 | 4→8 | 7→7 | 5→7 | 7→7 | 5→8 |
| Internal transitions | 7→8 | N/A | 6→8 | N/A | 7→8 | N/A | 7→6 | N/A |
| Gameplay responsiveness | 5→7 | 4→7 | 3→8 | 4→8 | 5→7 | 5→7 | 6→7 | 4→8 |
| Animation identity | 7→7 | 4→7 | 6→8 | 6→8 | 8→8 | 8→8 | 8→8 | 8→9 |
| Overall polish | 6→7 | 4→6 | 4→7 | 5→8 | 6→7 | 6→7 | 7→7 | 6→8 |


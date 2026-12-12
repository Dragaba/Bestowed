#!/bin/bash
# Pass-03 evidence: captures, context, 60 fps players (both gait phases), from the repository root.
set -e
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
T=animation/review-after-03/tools
q() { grep -E "Error|Traceback|Exception" || true; }
"$B" -b animation/blend/RecruitMedium.blend --python $T/capture.py -- Critical 2>&1 | q
"$B" -b animation/blend/WatchmanMedium.blend --python $T/capture.py -- M1_2 M1_3 2>&1 | q
"$B" -b animation/blend/RecruitMedium.blend --python $T/context_views.py 2>&1 | q
echo captures done
SEQ_ONLY=critical "$B" -b animation/blend/RecruitMedium.blend --python $T/sequence.py 2>&1 | q
SEQ_ONLY=critical GAIT_SHIFT=0.5 SEQ_SUFFIX=-gaitB "$B" -b animation/blend/RecruitMedium.blend --python $T/sequence.py 2>&1 | q
SEQ_ONLY=combo "$B" -b animation/blend/WatchmanMedium.blend --python $T/sequence.py 2>&1 | q
SEQ_ONLY=combo GAIT_SHIFT=0.5 SEQ_SUFFIX=-gaitB "$B" -b animation/blend/WatchmanMedium.blend --python $T/sequence.py 2>&1 | q
echo after sequences done
SEQ_ONLY=combo GAIT_SHIFT=0.5 SEQ_SUFFIX=-gaitB-pass02 "$B" -b animation/review-after-03/blend-before/WatchmanMedium.blend --python $T/sequence.py 2>&1 | q
SEQ_ONLY=critical GAIT_SHIFT=0.5 SEQ_SUFFIX=-gaitB-pass02 "$B" -b animation/review-after-03/blend-before/RecruitMedium.blend --python $T/sequence.py 2>&1 | q
"$B" -b --python $T/measure03.py -- before animation/review-after-03/measure-pass02.json > /dev/null 2>&1
"$B" -b --python $T/measure03.py -- after animation/review-after-03/measure-pass03.json 2>&1 | grep -E "^(RECRUIT|WATCHMAN|  f)" > animation/review-after-03/measure-pass03.txt
"$B" -b --python $T/measure03.py -- before 2>&1 | grep -E "^(RECRUIT|WATCHMAN|  f)" > animation/review-after-03/measure-pass02.txt
echo ALL DONE

cd /tmp/fl
P=/tmp/bv/bin/python
for r in 0.05 0.25 0.5 0.8; do $P knob.py -- /tmp/fl/R_$r.png hero 1080x1920 64 $r 0; done
$P knob.py -- /tmp/fl/R_metal.png hero 1080x1920 64 0.3 1
$P knob.py -- /tmp/fl/RM_0.05.png macro 1296x2304 96 0.05 0
$P knob.py -- /tmp/fl/RM_0.8.png macro 1296x2304 96 0.8 0
for f in 24 28 32 38 45 55 65 85; do $P scene_dolly.py -- /tmp/fl/D_$f.png dolly 1080x1920 48 $f; done
for f in 24 85; do $P scene_dolly.py -- /tmp/fl/DS_$f.png dolly 1296x2304 96 $f; done
echo ALLDONE

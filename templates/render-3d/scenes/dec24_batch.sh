cd /tmp/fl; P=/tmp/bv/bin/python; H="1296x2304 96"; L="1080x1920 48"
r(){ o=$1; s=$2; shift 2; [ -s $o ] || $P $s -- $o "$@" >/dev/null 2>&1; echo "$(date +%T) $o"; }
r x/01.png caus.py post 1080x1350 160 on
r m/hero.png sm.py hero $H 45 0 press
r g/hero.png gau.py hero $H hang
r m/B0.png sm.py press $L 0 .45 press
i=1; for a in 0 15 30 45 60 75 90; do r m/B$i.png sm.py press $L $a 0 press; i=$((i+1)); done
i=1; for t in 0 .2 .4 .6 .8 1; do r g/S$i.png gau.py front $L settle $t; i=$((i+1)); done
i=1; for a in 36 72 108 144 180; do r g/F$i.png gau.py front $L flip $a; i=$((i+1)); done
r g/F6.png gau.py front $L stone
r m/macro.png sm.py macro $H 90 0 part gauge
r g/macro.png gau.py macro $H hang
r m/flange.png sm.py flange $H 90 0 part screw
r g/low.png gau.py low $H stone
r m/in.png sm.py in $H 90 0 part gauge
echo ALLDONE

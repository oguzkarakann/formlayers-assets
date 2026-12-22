cd /tmp/fl; P=/tmp/bv/bin/python; H="1296x2304 96"; L="1080x1920 56"
r(){ o=$1; s=$2; shift 2; [ -s $o ] || $P $s -- $o "$@" >/dev/null 2>&1; echo "$(date +%T) $o"; }
r p/hero.png ply.py hero $H 1 0 0 shell
r c/hero.png cnc.py hero $H 1 .05 up
r p/macro.png ply.py macro $H 1 0 0 shell
r c/macro.png cnc.py macro $H 1 0 beside
r p/wing.png ply.py wing $H 1 0 0 shell
r c/side.png cnc.py side $H 1 .05 sec 1
r p/A1.png ply.py press $L 0 .07 2.05 press
r p/A2.png ply.py press $L 0 0 1.75 press
r p/A3.png ply.py press $L .5 0 0 press
r p/A4.png ply.py press $L .8 0 0 press
r p/A5.png ply.py press $L 1 0 0 press
r p/A6.png ply.py press $L 1 0 2.05 press
i=1; for g in .05 .2 .35 .5 .65 .8 .92; do r c/T$i.png cnc.py top $L $g .05 path; i=$((i+1)); done
r c/T8.png cnc.py top $L 1 .05 none
r c/C1.png cnc.py corner $L 1 0 plug
r c/C2.png cnc.py corner $L 1 .14 plug
echo ALLDONE

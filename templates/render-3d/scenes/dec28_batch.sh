# renders every line of dec28_jobs.txt (<out> <scene> <shot> <size class> [args]); finished frames are skipped
cd /tmp/fl
while pgrep -f "part_._hero" >/dev/null; do sleep 5; done; for x in a b; do [ -s part_${x}_hero.png ] && mv part_${x}_hero.png $x/hero.png; done
job(){ o=$1; s=$2; sh=$3; case $4 in H) q="1080x1920 22";; L) q="864x1536 18";; P) q="1080x1350 160";; esac; shift 4
  [ -s $o ] || { /tmp/bv/bin/python $s -- /tmp/fl/part_${o//\//_} $sh $q "$@" >/dev/null 2>&1; mv part_${o//\//_} $o; }; echo "$(date +%T) $o"; }
export -f job
xargs -P2 -L1 bash -c 'job "$@"' _ < dec28_jobs.txt
echo ALLDONE

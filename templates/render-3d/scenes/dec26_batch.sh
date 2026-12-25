# renders every line of dec26_jobs.txt (<out> <scene> <shot> <size class> [args]); finished frames are skipped, so it can be restarted
cd /tmp/fl
job(){ o=$1; s=$2; sh=$3; case $4 in H) q="1296x2304 96";; L) q="1080x1920 48";; P) q="1080x1350 160";; esac; shift 4
  [ -s $o ] || { /tmp/bv/bin/python $s -- /tmp/fl/part_${o//\//_} $sh $q "$@" >/dev/null 2>&1; mv part_${o//\//_} $o; }; echo "$(date +%T) $o"; }
export -f job
xargs -P2 -L1 bash -c 'job "$@"' _ < dec26_jobs.txt
echo ALLDONE

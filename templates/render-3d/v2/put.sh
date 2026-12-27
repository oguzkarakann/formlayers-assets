# put.sh NNN "message" : copy reel+cover to the folder named in the schedule, push to main, check URLs
set -e; cd /tmp/main; git fetch -q origin main; git checkout -q --detach origin/main
d=posts/$(grep -o "posts/[0-9-]*_$1-[a-z0-9-]*" schedule/2026-12-28.json | head -1 | cut -c7-)
[ -e $d ] && { echo "EXISTS $d"; exit 1; }; mkdir -p $d
if [ -f /tmp/w/f/$1/reel.mp4 ]; then cp /tmp/w/f/$1/{reel.mp4,cover.png} $d/; else cp /tmp/w/f/$1/01.png $d/; fi
git add $d; git commit -qm "$2

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Kj4trRRppwN8pFFw3JZcz9"; git push -q origin HEAD:main
for f in $d/*; do curl -sIL -o /dev/null -w "%{http_code} $f\n" https://raw.githubusercontent.com/oguzkarakann/formlayers-assets/main/$f; done
cp $d/$( [ -f $d/reel.mp4 ] && echo reel.mp4 || echo 01.png ) /mnt/project-files/week-dec28/v2/$(basename $d | cut -c12-).$( [ -f $d/reel.mp4 ] && echo mp4 || echo png )

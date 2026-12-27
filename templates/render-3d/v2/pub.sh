# pub.sh <NNN> <reel config> <post folder> : assemble, contact sheet
cd /tmp/w; FRAMES=/tmp/w/f/$1 /tmp/venv/bin/python film.py $2 f/$1/reel.mp4 f/$1/cover.png && ffmpeg -v error -y -i f/$1/reel.mp4 -vf "fps=1.9,scale=300:-1,tile=6x3" -frames:v 1 f/$1/sheet.jpg

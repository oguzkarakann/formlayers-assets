# get.sh NNN shot mp4key jsonkey : copy fetched files into f/NNN
R=/tmp/claude-tool-results/7e403c40-49ab-5911-80c7-7d19833419da; mkdir -p /tmp/w/f/$1/$2; cp $R/*$3*.mp4 /tmp/w/f/$1/$2.mp4; cp $R/*$4*.json /tmp/w/f/$1/$2/track.json; sha256sum /tmp/w/f/$1/$2.mp4 | cut -c1-12

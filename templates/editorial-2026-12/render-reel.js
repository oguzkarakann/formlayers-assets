// usage: node reelrender.js page.html out.mp4 dur [stillsDir t1,t2,...]
const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const [,,page,out,dur,stills,ts]=process.argv;
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+page);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
if(stills){for(const t of ts.split(',')){await p.evaluate(t=>setTime(t),+t);await p.screenshot({path:`${stills}/t${t}.png`});}
 if(out==='-'){await b.close();return;}}
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
const N=Math.round(+dur*30);
for(let i=0;i<N;i++){await p.evaluate(t=>setTime(t),i/30);const buf=await p.screenshot({type:'png'});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();})();

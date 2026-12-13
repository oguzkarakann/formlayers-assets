const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
await p.goto('file://'+process.argv[2]);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
for(const id of process.argv.slice(4)){await (await p.$('#'+id)).screenshot({path:process.argv[3]+'/'+id+'.png'});}
await b.close();})();

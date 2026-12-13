// Deterministic frame engine: window.setTime(t) renders the frame at t seconds.
(function(){
const clamp=x=>Math.max(0,Math.min(1,x));
const ease=x=>1-Math.pow(1-x,3);
const easeIO=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const FADE=.35;
let scenes=[],els=[],total=0;
function init(){
  scenes=[...document.querySelectorAll('.scene')].map(s=>({el:s,a:+s.dataset.a,b:+s.dataset.b,bg:s.dataset.bg||null}));
  total=+document.getElementById('stage').dataset.dur;
  document.querySelectorAll('[data-fx]').forEach(e=>{
    const sc=e.closest('.scene');const base=sc?+sc.dataset.a:0;
    const o={e,fx:e.dataset.fx,t:base+ +(e.dataset.t||0),d:+(e.dataset.d||.7)};
    if(o.fx==='draw'){o.paths=[...e.querySelectorAll('path,circle,rect,line,ellipse,polyline')].map(p=>{let L=1;try{L=p.getTotalLength()}catch(_){};p.style.strokeDasharray=L;return [p,L]});}
    if(o.fx==='count'){o.to=+e.dataset.to;o.from=+(e.dataset.from||0);o.suf=e.dataset.suf||'';}
    els.push(o);
  });
}
window.setTime=function(t){
  const stage=document.getElementById('stage');
  scenes.forEach((s,i)=>{
    let op=0;
    if(t>=s.a&&t<s.b){op=1;
      if(i>0)op=Math.min(op,clamp((t-s.a)/FADE));
      if(i<scenes.length-1)op=Math.min(op,clamp((s.b-t)/FADE));
    }
    s.el.style.opacity=op;
    if(t>=s.a&&t<s.b&&s.bg){stage.style.background=s.bg;}
  });
  const cur=scenes.findIndex(s=>t>=s.a&&t<s.b);
  const sc=scenes[cur<0?scenes.length-1:cur];
  const light=sc.el.classList.contains('light');
  const ch=document.querySelector('.chrome');ch.style.color=light?'#2E211A':'#F6F1E9';
  ch.querySelectorAll('.logo path').forEach(p=>{p.setAttribute('stroke',light?'#2E211A':'#F6F1E9');});
  ch.querySelector('.logo path').setAttribute('fill',light?'#2E211A':'#F6F1E9');
  const n=String((cur<0?scenes.length-1:cur)+1).padStart(2,'0');
  ch.querySelector('.cnt').innerHTML='<b>'+n+'</b><span> / '+String(scenes.length).padStart(2,'0')+'</span>';
  ch.querySelector('.prog').style.width=(920*clamp(t/total))+'px';
  els.forEach(o=>{
    const p=ease(clamp((t-o.t)/o.d));
    switch(o.fx){
      case 'up':o.e.style.opacity=p;o.e.style.transform='translateY('+((1-p)*44)+'px)';break;
      case 'fade':o.e.style.opacity=p;break;
      case 'left':o.e.style.opacity=p;o.e.style.transform='translateX('+((1-p)*-60)+'px)';break;
      case 'wipe':o.e.style.clipPath='inset(0 '+((1-p)*100)+'% 0 0)';break;
      case 'grow':o.e.style.transform='scaleX('+p+')';o.e.style.transformOrigin='left';break;
      case 'scale':o.e.style.opacity=p;o.e.style.transform='scale('+(.92+.08*p)+')';break;
      case 'draw':{const q=easeIO(clamp((t-o.t)/o.d));o.paths.forEach(([el,L])=>el.style.strokeDashoffset=L*(1-q));break;}
      case 'count':{const v=Math.round(o.from+(o.to-o.from)*p);o.e.textContent=v.toLocaleString('en-US')+o.suf;break;}
      case 'rot':{const q=easeIO(clamp((t-o.t)/o.d));const a=+o.e.dataset.from+(+o.e.dataset.to-+o.e.dataset.from)*q;o.e.setAttribute('transform',`rotate(${a} ${o.e.dataset.cx} ${o.e.dataset.cy})`);break;}
      case 'rotloop':{const per=+o.e.dataset.per;const x=Math.max(0,t-o.t);const a=+o.e.dataset.amp*(.5-.5*Math.cos(2*Math.PI*x/per));o.e.setAttribute('transform',`rotate(${-a} ${o.e.dataset.cx} ${o.e.dataset.cy})`);break;}
      case 'rough':{const q=easeIO(clamp((t-o.t)/o.d));const v=+o.e.dataset.from+(+o.e.dataset.to-+o.e.dataset.from)*q;const h=o.e.querySelector('.hl');h.setAttribute('r',16+150*v);h.style.opacity=1-.72*v;if(o.e.dataset.label){const L=document.getElementById(o.e.dataset.label);if(L)L.textContent=v.toFixed(2);}break;}
      case 'zoom':{const q=clamp((t-o.t)/o.d);o.e.style.transform='scale('+(1+.06*q)+')';break;}
    }
  });
};
window.addEventListener('DOMContentLoaded',()=>{init();setTime(+(new URLSearchParams(location.search).get('t')||0));});
})();

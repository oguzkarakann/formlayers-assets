s=open('/tmp/tpl/ulm-reel.html').read()
head=s[:s.index('<!-- 1 COVER')].replace('Story · No. 09','Making · No. 16').replace('HfG Ulm · 1953–1968','Roughness · Making')

def sphere(idn, rough, fx='', base=('#C9A882','#5A3E2B'), label=''):
    lab=f' data-label="{label}"' if label else ''
    return f'''<g data-fx="rough" data-from="{rough[0]}" data-to="{rough[1]}" {fx}{lab}>
<defs><radialGradient id="b{idn}" cx="38%" cy="34%" r="75%"><stop offset="0" stop-color="{base[0]}"/><stop offset="1" stop-color="{base[1]}"/></radialGradient>
<radialGradient id="h{idn}"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".95"/><stop offset=".35" stop-color="#FFFFFF" stop-opacity=".45"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<clipPath id="c{idn}"><circle cx="0" cy="0" r="200"/></clipPath></defs>
<circle cx="0" cy="0" r="200" fill="url(#b{idn})"/>
<g clip-path="url(#c{idn})"><circle class="hl" cx="-70" cy="-80" r="20" fill="url(#h{idn})"/></g></g>'''

ST='data-t="0" data-d=".1"'
html = head + f'''
<section class="scene" data-a="0" data-b="4">
  <div class="abs" style="left:80px;right:80px;top:340px;height:620px;background:#35271F" data-fx="fade" data-t="0" data-d=".4">
    <svg class="abs" style="left:0;top:0" width="920" height="620" viewBox="0 0 920 620"><ellipse cx="460" cy="560" rx="200" ry="22" fill="#000" opacity=".25"/><g transform="translate(460,310) scale(1.1)">{sphere('c',(0.05,0.6),'data-t=".3" data-d="3.2"')}</g></svg>
    <div class="cap abs" style="left:28px;top:24px;color:#C9A882">Fig. 01</div>
  </div>
  <div class="kick abs" style="left:80px;top:1010px" data-fx="up" data-t=".4">Making — Materials</div>
  <div class="serif abs" style="left:74px;top:1058px;font-size:150px;line-height:.94" data-fx="up" data-t=".6" data-d=".9">Matte or<br><i>gloss?</i></div>
  <div class="body abs" style="left:80px;top:1370px;opacity:.78" data-fx="fade" data-t="1.2">Much of it comes down to one slider.</div>
</section>

<section class="scene" data-a="4" data-b="9">
  <div class="kick abs" style="left:80px;top:380px" data-fx="up" data-t=".1">§ 1 &nbsp;The sweep</div>
  <svg class="abs" style="left:80px;top:440px" width="920" height="520" viewBox="0 0 920 520"><ellipse cx="460" cy="490" rx="190" ry="20" fill="#000" opacity=".25"/><g transform="translate(460,250)">{sphere('s',(0,1),'data-t=".5" data-d="3.6"',label='rv')}</g></svg>
  <div class="abs" style="left:80px;right:80px;top:1010px;border-top:1px solid rgba(246,241,233,.22);padding-top:24px;display:flex;justify-content:space-between;align-items:baseline">
    <div class="kick" style="color:#C9A882">Roughness</div><div class="serif" style="font-size:120px;line-height:1"><span id="rv">0.00</span></div></div>
  <div class="abs" style="left:80px;right:80px;top:1200px;height:6px;background:#5A3E2B"></div>
  <div class="abs" style="left:80px;width:920px;top:1200px;height:6px;background:#A4643C" data-fx="grow" data-t=".5" data-d="3.6"></div>
  <div class="body abs" style="left:80px;right:80px;top:1250px;font-size:34px;opacity:.75" data-fx="up" data-t=".8">Low: small, sharp highlight. High: soft and spread out.</div>
</section>

<section class="scene" data-a="9" data-b="13.4">
  <div class="kick abs" style="left:80px;top:380px" data-fx="up" data-t=".1">§ 2 &nbsp;Why</div>
  <svg class="abs" style="left:80px;top:440px" width="920" height="420" viewBox="0 0 920 420">
    <g fill="none" stroke="#C9A882" stroke-width="2.5">
      <path d="M20 300H420" data-fx="draw" data-t=".2" data-d=".6"/>
      <path d="M500 300l30-22 26 30 24-34 30 28 22-18 28 26 24-30 26 22 30-26 24 24 26-20 30 20" data-fx="draw" data-t=".2" data-d=".8"/>
    </g>
    <g stroke="#A4643C" stroke-width="2" fill="none" data-fx="draw" data-t=".9" data-d="1">
      <path d="M90 120 220 300 350 120"/><path d="M60 140 190 300 320 140"/><path d="M120 100 250 300 380 100"/>
      <path d="M600 110 700 295 790 120"/><path d="M560 140 660 290 610 120"/><path d="M640 100 740 292 880 200"/>
    </g>
    <g font-family="Plex" font-size="20" letter-spacing="2.4" fill="#F6F1E9" opacity=".6"><text x="220" y="360" text-anchor="middle">SMOOTH · ROUGHNESS 0</text><text x="700" y="360" text-anchor="middle">MICRO-ROUGH · ROUGHNESS 1</text></g>
  </svg>
  <div class="serif abs" style="left:74px;top:900px;font-size:96px;line-height:1.02" data-fx="up" data-t=".5">Tiny facets <i>scatter</i> the light.</div>
  <div class="body abs" style="left:80px;right:80px;top:1140px;font-size:34px;opacity:.75" data-fx="up" data-t="1.0">In Blender's Principled BSDF, roughness sets the microfacet roughness of the surface.</div>
</section>

<section class="scene light" data-a="13.4" data-b="17.6">
  <div class="kick abs" style="left:80px;top:380px" data-fx="up" data-t=".1">§ 3 &nbsp;Metallic</div>
  <div class="serif abs" style="left:74px;top:430px;font-size:110px;line-height:1" data-fx="up" data-t=".25">Plastic or <i>metal?</i></div>
  <svg class="abs" style="left:80px;top:620px" width="920" height="420" viewBox="0 0 920 420">
    <g transform="translate(220,200) scale(.8)">{sphere('m0',(0.3,0.3),ST,('#E8DCCB','#8B6347'))}</g>
    <g transform="translate(700,200) scale(.8)">{sphere('m1',(0.12,0.12),ST,('#C9A882','#2E211A'))}</g>
  </svg>
  <div class="abs" style="left:80px;right:80px;top:1080px;display:grid;grid-template-columns:1fr 1fr;border-top:1.5px solid #2E211A">
    <div style="padding:24px 32px 0 0" data-fx="up" data-t=".9"><div class="kick" style="color:#8B6347">Metallic 0</div><div class="body" style="font-size:32px;margin-top:10px">A diffuse base with a specular layer on top.</div></div>
    <div style="padding:24px 0 0 32px;border-left:1px solid rgba(46,33,26,.22)" data-fx="up" data-t="1.1"><div class="kick" style="color:#8B6347">Metallic 1</div><div class="body" style="font-size:32px;margin-top:10px">Fully specular, tinted by the base colour.</div></div>
  </div>
</section>

<section class="scene" data-a="17.6" data-b="21.4">
  <div class="kick abs" style="left:80px;top:380px" data-fx="up" data-t=".1">§ 4 &nbsp;Same colour, same light</div>
  <svg class="abs" style="left:80px;top:470px" width="920" height="320" viewBox="0 0 920 320">
    <g transform="translate(150,150) scale(.62)">{sphere('l1',(0.1,0.1),ST)}</g>
    <g transform="translate(460,150) scale(.62)">{sphere('l2',(0.4,0.4),ST)}</g>
    <g transform="translate(770,150) scale(.62)">{sphere('l3',(0.85,0.85),ST)}</g>
  </svg>
  <div class="abs" style="left:80px;right:80px;top:800px;display:grid;grid-template-columns:1fr 1fr 1fr;text-align:center" data-fx="fade" data-t=".6"><div class="cap">0.10</div><div class="cap">0.40</div><div class="cap">0.85</div></div>
  <div class="serif abs" style="left:74px;top:920px;font-size:104px;line-height:1.02" data-fx="up" data-t=".8">Only roughness <i>changes.</i></div>
  <div class="body abs" style="left:80px;right:80px;top:1180px;font-size:34px;opacity:.75" data-fx="up" data-t="1.2">Before you change the colour, try the roughness.</div>
</section>

<section class="scene light" data-a="21.4" data-b="25.1" style="background:#E8DCCB">
  <div class="kick abs" style="left:80px;top:380px" data-fx="up" data-t=".1">Your turn</div>
  <div class="serif abs" style="left:74px;top:440px;font-size:120px;line-height:1;width:920px" data-fx="up" data-t=".25" data-d=".9">What roughness do you <i>start</i> with?</div>
  <div class="body abs" style="left:80px;top:880px;color:#5A3E2B" data-fx="up" data-t=".7">Tell us in the comments.</div>
  <div class="abs" style="left:80px;right:80px;top:1060px;border-top:1.5px solid #2E211A;padding-top:26px" data-fx="up" data-t="1.0">
    <div class="kick" style="color:#8B6347;margin-bottom:18px">Source</div>
    <div style="font-size:28px;line-height:1.55">Blender Manual, “Principled BSDF”</div>
  </div>
</section>
</div></body></html>'''
open('/tmp/tpl/rough-reel.html','w').write(html)
print('ok')

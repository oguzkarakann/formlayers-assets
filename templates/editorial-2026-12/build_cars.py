import sys; sys.path.insert(0, '/tmp/tpl')
from gen_car import slide, page, cover, ending

RULE_D = 'rgba(246,241,233,.22)'
RULE_L = 'rgba(46,33,26,.22)'

def row(l, r, rule, last=False, size=28):
    bb = f';border-bottom:1px solid {rule}' if last else ''
    return f'<div style="display:flex;justify-content:space-between;align-items:baseline;padding:18px 0;border-top:1px solid {rule}{bb}"><span class="body" style="font-size:{size}px">{l}</span><span class="cap">{r}</span></div>'

# ---------------- ULM ----------------
U = dict(issue='Story · No. 13', topic='HfG Ulm · 1953–1968')
ulm_plate = ('''<svg width="936" height="640" viewBox="0 0 936 640" style="position:absolute;inset:0"><g stroke="#C9A882" fill="none">
<g stroke-width="1" opacity=".18"><path d="M108 80V560M228 80V560M348 80V560M468 80V560M588 80V560M708 80V560M828 80V560"/><path d="M108 80H828M108 200H828M108 320H828M108 440H828M108 560H828"/></g>
<g stroke-width="1.6" opacity=".9"><rect x="108" y="80" width="480" height="480"/><circle cx="348" cy="320" r="240"/><path d="M588 560A480 480 0 0 0 108 80"/><path d="M108 560 588 80"/><rect x="588" y="80" width="240" height="240"/><circle cx="708" cy="200" r="120"/></g>
<g stroke-width="1" opacity=".45" stroke-dasharray="4 6"><circle cx="348" cy="320" r="170"/><path d="M108 320H828M348 80V560"/></g></g>
<rect x="588" y="320" width="240" height="240" fill="#A4643C"/><circle cx="348" cy="320" r="5" fill="#F6F1E9"/></svg>
<div class="cap" style="position:absolute;left:28px;bottom:22px;color:#C9A882;opacity:.75">Fig. 01</div><div class="cap" style="position:absolute;right:28px;top:24px;color:#C9A882;opacity:.75">Grundlehre-style study</div>''', '#35271F')

ulm = [
 ('dark', None, cover(ulm_plate, 'Story — Design Schools', 'The <i>Ulm</i><br>School.', 'Hochschule für Gestaltung Ulm. Design after the Bauhaus.', '1953–<i>68</i>')),
 ('dark', None, f'''<div class="serif" style="position:absolute;left:52px;top:150px;font-size:400px;line-height:.86;color:#5A3E2B;letter-spacing:-.045em">19<br>53</div>
<div style="position:absolute;left:576px;right:72px;top:220px"><div class="kick cu" style="margin-bottom:28px">§ 1 &nbsp;Founding</div><div style="height:1px;background:#F6F1E9;opacity:.22;margin-bottom:36px"></div>
<div class="serif" style="font-size:58px;line-height:1.06">Three founders, <i>one</i> new school.</div></div>
<div style="position:absolute;left:576px;right:72px;top:620px">{row('Inge Scholl','Co-founder',RULE_D)}{row('Otl Aicher','Co-founder',RULE_D)}{row('Max Bill','First rector',RULE_D,True)}</div>
<div class="body" style="position:absolute;left:576px;top:940px;width:420px;font-size:28px;opacity:.7">First classes ran in temporary rooms at the vh Ulm.</div>'''),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 2 &nbsp;The building</div>
<svg style="position:absolute;left:72px;top:270px" width="936" height="150" viewBox="0 0 936 150"><rect x="0" y="70" width="936" height="2" fill="#C9A882" opacity=".6"/>
<g font-family="Plex" font-size="17" letter-spacing="2" fill="#F6F1E9"><circle cx="4" cy="71" r="6" fill="#C9A882"/><text x="0" y="40" opacity=".6">1953</text>
<circle cx="125" cy="71" r="11" fill="#A4643C"/><text x="125" y="125" text-anchor="middle">1955</text><circle cx="250" cy="71" r="6" fill="#C9A882"/><text x="250" y="40" opacity=".6" text-anchor="middle">1957</text>
<circle cx="930" cy="71" r="6" fill="#C9A882"/><text x="936" y="40" opacity=".6" text-anchor="end">1968</text></g></svg>
<div class="serif" style="position:absolute;left:58px;top:500px;font-size:300px;line-height:.9">1955.</div>
<div class="body" style="position:absolute;left:72px;right:300px;top:840px">Max Bill's building on the Oberer Kuhberg opens. Bill is the first rector.</div>
<div style="position:absolute;left:72px;right:72px;top:1060px;border-top:1px solid rgba(246,241,233,.22);padding-top:24px;display:grid;grid-template-columns:200px 1fr"><div class="kick" style="color:#C9A882">1957</div><div class="body" style="font-size:28px;opacity:.7">Bill leaves the school.</div></div>'''),
 ('light', None, '''<div style="position:absolute;left:72px;top:176px;width:380px"><div class="kick cu" style="margin-bottom:28px">§ 3 &nbsp;Structure</div><div class="serif" style="font-size:76px;line-height:1">Five <i>depart&shy;ments.</i></div></div>
<div class="body" style="position:absolute;left:72px;top:1010px;width:360px;font-size:28px;color:#5A3E2B">Film went independent in 1961. Information closed in 1964.</div>
<div style="position:absolute;left:504px;right:72px;top:176px"><div style="border-top:1.5px solid #2E211A"></div>''' + ''.join(
  f'<div style="display:grid;grid-template-columns:70px 1fr;align-items:baseline;padding:34px 0 30px;border-bottom:{"1.5px solid #2E211A" if k==5 else "1px solid rgba(46,33,26,.22)"};{"color:rgba(46,33,26,.45)" if k>3 else ""}"><span class="kick" style="color:{"inherit" if k>3 else "#8B6347"}">0{k}</span><span class="serif" style="font-size:50px;line-height:1.02">{t}</span></div>'
  for k,t in [(1,'Industrial <i>Design</i>'),(2,'Visual Comm&shy;unication'),(3,'Building'),(4,'Information <span class="cap" style="font-size:16px;margin-left:10px;opacity:1">–1964</span>'),(5,'Film <span class="cap" style="font-size:16px;margin-left:10px;opacity:1">–1961</span>')]) + '</div>'),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 4 &nbsp;Industry</div>
<div class="serif" style="position:absolute;left:66px;top:250px;font-size:128px;line-height:.98">Teaching<br>meets <i>industry.</i></div>
<div class="body" style="position:absolute;left:72px;right:200px;top:560px">In the mid-1950s, Ulm lecturer Hans Gugelot designed phono devices for Braun.</div>
<div style="position:absolute;left:72px;right:72px;top:900px;border-top:1px solid rgba(246,241,233,.22);padding-top:26px;display:grid;grid-template-columns:240px 1fr"><div class="kick" style="color:#C9A882">SK 4 · 1956</div><div class="body" style="font-size:28px;opacity:.75">The compact Braun SK 4 is credited to Hans Gugelot and Dieter Rams.</div></div>'''),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 5 &nbsp;Closure</div>
<div style="position:absolute;left:72px;right:72px;top:270px;height:8px;background:#5A3E2B"></div><div style="position:absolute;right:72px;width:62px;top:262px;height:24px;background:#A4643C"></div>
<div class="cap" style="position:absolute;left:72px;top:300px">1953</div><div class="cap" style="position:absolute;right:72px;top:300px;opacity:1;color:#A4643C">1968</div>
<div class="serif" style="position:absolute;left:66px;top:420px;font-size:96px;line-height:1">In November, <i>the funding</i> stopped.</div>
<div class="body" style="position:absolute;left:72px;top:690px;width:560px;opacity:.75">The state parliament withdrew support. The school closed.</div>
<div style="position:absolute;left:72px;right:72px;top:880px;display:grid;grid-template-columns:1fr 1fr;border-top:1px solid rgba(246,241,233,.22)">
<div style="padding-top:26px"><div class="serif" style="font-size:150px;line-height:.9">15</div><div class="cap" style="margin-top:14px">Years</div></div>
<div style="padding-top:26px;padding-left:36px;border-left:1px solid rgba(246,241,233,.22)"><div class="serif" style="font-size:150px;line-height:.9">637</div><div class="cap" style="margin-top:14px">Students in total</div></div></div>'''),
 ('light', '#E8DCCB', ending('Which school shaped how <i>you</i> design?', ['HfG-Archiv Ulm / Museum Ulm, “History”','Museum Ulm, “HfG Ulm” collection','City of Ulm, “HfG College for Design”'])),
]

# ---------------- THONET ----------------
T = dict(issue='Form · No. 15', topic='Thonet No. 14 · Bentwood')
chair = '''<g fill="none" stroke="#C9A882" stroke-width="3" stroke-linecap="round"><path d="M150 330 L150 120 Q150 30 240 30 Q330 30 330 120 L330 330"/><path d="M185 300 L185 150 Q185 85 240 85 Q295 85 295 150 L295 300"/><ellipse cx="240" cy="335" rx="150" ry="34"/><path d="M120 352 L100 640M360 352 L380 640M170 362 L180 620M310 362 L300 620"/><ellipse cx="240" cy="520" rx="122" ry="22"/></g>'''
thonet_plate = (f'''<svg style="position:absolute;left:258px;top:30px" width="420" height="580" viewBox="40 0 400 680">{chair}</svg>
<div class="cap" style="position:absolute;left:28px;top:24px;color:#C9A882;opacity:.75">Fig. 01</div><div class="cap" style="position:absolute;right:28px;bottom:22px;color:#C9A882;opacity:.75">Steam-bent solid wood</div>''', '#35271F')
thonet = [
 ('dark', None, cover(thonet_plate, 'Form — Bentwood', 'Six parts, ten<br><i>screws</i>, two nuts.', 'Thonet chair No. 14, 1859.')),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 1 &nbsp;Launch</div>
<div class="serif" style="position:absolute;left:52px;top:240px;font-size:330px;line-height:.9;letter-spacing:-.045em">1859<span style="color:#A4643C">.</span></div>
<div class="serif" style="position:absolute;left:72px;right:72px;top:640px;font-size:76px;line-height:1.04">Thonet launches chair <i>No.&nbsp;14.</i></div>
<div style="position:absolute;left:72px;right:72px;top:900px;border-top:1px solid rgba(246,241,233,.22);padding-top:26px;display:grid;grid-template-columns:240px 1fr"><div class="kick" style="color:#C9A882">1850s</div><div class="body" style="font-size:28px;opacity:.75">Michael Thonet had perfected the bending of solid wood.</div></div>'''),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 2 &nbsp;Process</div>
<svg style="position:absolute;left:72px;top:250px" width="936" height="460" viewBox="0 0 920 460">
<g fill="none" stroke="#C9A882" stroke-width="2" opacity=".7"><path d="M90 300q-14-20 0-40t0-40 0-40"/><path d="M150 300q-14-20 0-40t0-40 0-40"/><path d="M210 300q-14-20 0-40t0-40 0-40"/><path d="M270 300q-14-20 0-40t0-40 0-40"/></g>
<rect x="40" y="320" width="300" height="26" fill="none" stroke="#C9A882" stroke-width="2.5"/><path d="M380 333H500M486 323l14 10-14 10" fill="none" stroke="#C9A882" stroke-width="2"/>
<path d="M560 400 L560 250 Q560 60 730 60 Q880 60 880 250 L880 400" fill="none" stroke="#A4643C" stroke-width="22" stroke-linecap="round"/>
<text x="40" y="400" font-family="Plex" font-size="17" letter-spacing="2.5" fill="#F6F1E9" opacity=".6">SOLID WOOD + STEAM</text><text x="720" y="450" font-family="Plex" font-size="17" letter-spacing="2.5" fill="#F6F1E9" opacity=".6" text-anchor="middle">BENT INTO CURVES</text></svg>
<div class="serif" style="position:absolute;left:66px;top:780px;font-size:120px;line-height:1">Steam, then <i>bend.</i></div>
<div class="body" style="position:absolute;left:72px;right:200px;top:960px">Solid wood is steamed for hours until it is soft enough to bend.</div>'''),
 ('light', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 3 &nbsp;Bill of materials</div>
<svg style="position:absolute;left:72px;top:260px" width="936" height="330" viewBox="0 0 920 330"><g fill="none" stroke="#2E211A" stroke-width="3" stroke-linecap="round">
<path d="M20 260V90Q20 20 90 20Q160 20 160 90V260"/><path d="M210 260V170Q210 120 260 120Q310 120 310 170V260"/><ellipse cx="450" cy="200" rx="90" ry="22"/><path d="M590 40 580 260M640 40 650 260"/><ellipse cx="800" cy="200" rx="80" ry="16"/></g>
<g font-family="Plex" font-size="17" letter-spacing="2" fill="#8B6347" text-anchor="middle"><text x="90" y="310">01 BACK</text><text x="260" y="310">02 LOOP</text><text x="450" y="310">03 SEAT</text><text x="615" y="310">04·05 LEGS</text><text x="800" y="310">06 RING</text></g></svg>
<div style="position:absolute;left:72px;right:72px;top:700px;border-top:1.5px solid #2E211A;display:grid;grid-template-columns:1fr 1fr 1fr">
<div style="padding-top:24px"><div class="serif" style="font-size:170px;line-height:.9">6</div><div class="cap" style="margin-top:14px;opacity:1;color:#8B6347">Bent-wood parts</div></div>
<div style="padding:24px 0 0 32px;border-left:1px solid rgba(46,33,26,.22)"><div class="serif" style="font-size:170px;line-height:.9">10</div><div class="cap" style="margin-top:14px;opacity:1;color:#8B6347">Screws</div></div>
<div style="padding:24px 0 0 32px;border-left:1px solid rgba(46,33,26,.22)"><div class="serif" style="font-size:170px;line-height:.9;color:#A4643C">2</div><div class="cap" style="margin-top:14px;opacity:1;color:#8B6347">Nuts</div></div></div>
<div class="body" style="position:absolute;left:72px;top:1060px;color:#5A3E2B">That is the whole chair.</div>'''),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 4 &nbsp;Logistics</div>
<svg style="position:absolute;left:290px;top:240px" width="500" height="460" viewBox="0 0 500 460"><path d="M250 30 450 130 250 230 50 130Z" fill="#5A3E2B"/>
<g fill="none" stroke="#C9A882" stroke-width="2.5"><path d="M250 30 450 130 250 230 50 130Z"/><path d="M50 130V330L250 430V230"/><path d="M450 130V330L250 430"/></g>
<text x="250" y="152" font-family="Fraunces" font-style="italic" font-size="84" font-weight="300" fill="#F6F1E9" text-anchor="middle">×36</text>
<text x="10" y="250" font-family="Plex" font-size="17" fill="#F6F1E9" opacity=".6" letter-spacing="2">1 M</text><text x="490" y="250" font-family="Plex" font-size="17" fill="#F6F1E9" opacity=".6" letter-spacing="2" text-anchor="end">1 M</text></svg>
<div class="serif" style="position:absolute;left:66px;top:760px;font-size:110px;line-height:1">36 chairs,<br>one <i>cubic metre.</i></div>
<div class="body" style="position:absolute;left:72px;right:200px;top:1010px;opacity:.78">Shipped apart, 36 chairs and their screws fit in one box.</div>'''),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 5 &nbsp;By 1930</div>
<div class="serif" style="position:absolute;left:52px;top:230px;font-size:420px;line-height:.9;letter-spacing:-.045em">50<i style="color:#C9A882">M</i></div>
<div class="body" style="position:absolute;left:72px;right:72px;top:700px;font-size:40px">Over 50 million had been produced by 1930.</div>
<div style="position:absolute;left:72px;right:72px;top:900px;border-top:1px solid rgba(246,241,233,.22);padding-top:26px;display:grid;grid-template-columns:240px 1fr"><div class="kick" style="color:#C9A882">Today</div><div class="body" style="font-size:28px;opacity:.75">Thonet still makes the chair, as the 214.</div></div>'''),
 ('light', '#E8DCCB', ending('What would you design with only <i>six</i> parts?', ['Design Museum, “Thonet Chair No. 14”','Thonet, “The Thonet principle”'])),
]

# ---------------- FILLET ----------------
F = dict(issue='Form · No. 18', topic='Fillet vs chamfer')
fill_plate = ('''<svg width="936" height="640" viewBox="0 0 936 640" style="position:absolute;inset:0">
<g fill="#E8DCCB" stroke="#2E211A" stroke-width="2.2"><path d="M110 520V170H330A110 110 0 0 1 440 280V520Z"/><path d="M520 520V170H720L830 280V520Z"/></g>
<g stroke="#A4643C" stroke-width="1.6" fill="none"><path d="M330 280 407.8 202.2"/><circle cx="330" cy="280" r="5" fill="#A4643C"/><path d="M720 130H830M720 122v16M830 122v16"/></g>
<g font-family="Plex" font-size="17" letter-spacing="2.4" fill="#5A3E2B"><text x="340" y="300">R</text><text x="775" y="112" text-anchor="middle">C</text><text x="275" y="568" text-anchor="middle">FILLET</text><text x="675" y="568" text-anchor="middle">CHAMFER</text></g></svg>
<div class="cap" style="position:absolute;left:28px;top:24px;color:#5A3E2B">Fig. 01</div>''', '#EFE5D6')
fillet = [
 ('light', None, cover(fill_plate, 'Form — Edges', 'Fillet or<br><i>chamfer?</i>', 'Two ways to break a sharp edge.')),
 ('light', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 1 &nbsp;Definitions</div>
<div style="position:absolute;left:72px;right:72px;top:260px;display:grid;grid-template-columns:1fr 1fr;border-top:1.5px solid #2E211A">
<div style="padding:40px 36px 0 0"><svg width="380" height="260" viewBox="0 0 380 260"><path d="M10 250V30H230A130 130 0 0 1 360 160V250" fill="none" stroke="#2E211A" stroke-width="2.5"/></svg><div class="serif" style="font-size:84px;margin-top:40px">Fillet</div><div class="body" style="margin-top:18px">A rounded edge or corner.</div></div>
<div style="padding:40px 0 0 36px;border-left:1px solid rgba(46,33,26,.22)"><svg width="380" height="260" viewBox="0 0 380 260"><path d="M10 250V30H230L360 160V250" fill="none" stroke="#2E211A" stroke-width="2.5"/></svg><div class="serif" style="font-size:84px;margin-top:40px"><i>Chamfer</i></div><div class="body" style="margin-top:18px">A flat, sloped edge. Also called a bevel.</div></div></div>'''),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 2 &nbsp;Stress</div>
<svg style="position:absolute;left:72px;top:250px" width="936" height="420" viewBox="0 0 936 420"><g fill="#3A2B22" stroke="#C9A882" stroke-width="2">
<path d="M40 20H120V280H400V360H40Z"/><path d="M520 20H600V200A80 80 0 0 0 680 280H880V360H520Z"/></g>
<g fill="none" stroke="#C9A882" stroke-dasharray="5 7" opacity=".55"><path d="M60 20V340H400M80 20V320H400M100 20V300H400"/><path d="M540 20V200A140 140 0 0 0 680 340H880M560 20V200A120 120 0 0 0 680 320H880M580 20V200A100 100 0 0 0 680 300H880"/></g>
<circle cx="120" cy="280" r="18" fill="none" stroke="#A4643C" stroke-width="2.5"/>
<g font-family="Plex" font-size="17" letter-spacing="2.4" fill="#F6F1E9" opacity=".6"><text x="220" y="405" text-anchor="middle">SHARP CORNER</text><text x="700" y="405" text-anchor="middle">FILLETED CORNER</text></g></svg>
<div class="serif" style="position:absolute;left:66px;top:740px;font-size:110px;line-height:1">Fillets <i>spread</i> stress.</div>
<div class="body" style="position:absolute;left:72px;right:200px;top:880px">A fillet reduces stress and spreads it over a larger surface.</div>
<div style="position:absolute;left:72px;right:72px;top:1060px;border-top:1px solid rgba(246,241,233,.22);padding-top:24px;display:grid;grid-template-columns:240px 1fr"><div class="kick" style="color:#C9A882">Moulding</div><div class="body" style="font-size:28px;opacity:.75">Rounded corners also help molten plastic flow.</div></div>'''),
 ('light', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 3 &nbsp;The moulding rule</div>
<svg style="position:absolute;left:72px;top:250px" width="936" height="470" viewBox="0 0 936 470"><path d="M120 40H200V250A60 60 0 0 0 260 310H880V390H260A140 140 0 0 1 120 250Z" fill="#E8DCCB" stroke="#2E211A" stroke-width="2.2"/>
<g stroke="#A4643C" stroke-width="1.6" fill="none"><path d="M120 22H200M120 14v16M200 14v16"/><path d="M260 250 217.6 292.4"/><path d="M260 250 161 349" stroke-dasharray="4 6" stroke="#8B6347"/></g>
<g font-family="Plex" font-size="18" letter-spacing="2" fill="#2E211A"><text x="215" y="27">T = WALL</text><text x="300" y="235">INSIDE R ≥ 0.5 T</text><text x="140" y="440">OUTSIDE R = INSIDE R + T</text></g></svg>
<div class="serif" style="position:absolute;left:66px;top:770px;font-size:100px;line-height:1">Half the <i>wall</i>, at least.</div>
<div class="body" style="position:absolute;left:72px;right:160px;top:900px;color:#5A3E2B">Protolabs: inside radius at least half the wall. Outside radius: inside radius plus the wall.</div>'''),
 ('dark', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 4 &nbsp;Assembly</div>
<svg style="position:absolute;left:72px;top:240px" width="936" height="440" viewBox="0 0 936 440">
<g fill="#3A2B22" stroke="#C9A882" stroke-width="2"><path d="M40 220H400L430 280V420H40Z"/><path d="M896 220H536L506 280V420H896Z"/></g>
<g fill="none" stroke="#F6F1E9" stroke-width="2"><path d="M448 20H488V170L468 200 448 170Z"/><path d="M448 50l40-10M448 80l40-10M448 110l40-10M448 140l40-10"/></g>
<g stroke="#A4643C" stroke-width="2"><path d="M400 220 370 160M536 220 566 160"/></g>
<text x="580" y="150" font-family="Plex" font-size="18" letter-spacing="2" fill="#A4643C">60° CHAMFER = LEAD-IN</text></svg>
<div class="serif" style="position:absolute;left:66px;top:740px;font-size:110px;line-height:1">Chamfers <i>guide.</i></div>
<div class="body" style="position:absolute;left:72px;right:200px;top:880px">A 60° chamfer on a hole works as a lead-in for the screw.</div>
<div style="position:absolute;left:72px;right:72px;top:1060px;border-top:1px solid rgba(246,241,233,.22);padding-top:24px;display:grid;grid-template-columns:240px 1fr"><div class="kick" style="color:#C9A882">Fit</div><div class="body" style="font-size:28px;opacity:.75">Chamfers also make mating parts easier to assemble.</div></div>'''),
 ('light', None, '''<div class="kick cu" style="position:absolute;left:72px;top:190px">§ 5 &nbsp;Which, where</div>
<div style="position:absolute;left:72px;right:72px;top:260px;display:grid;grid-template-columns:1fr 1fr;border-top:1.5px solid #2E211A">
<div style="padding:30px 36px 0 0"><div class="serif" style="font-size:84px">Fillet</div>''' + ''.join(f'<div class="body" style="padding:22px 0;border-top:1px solid rgba(46,33,26,.22)">{x}</div>' for x in ['Spreads stress','Helps plastic flow','Easier to handle']) + '''</div>
<div style="padding:30px 0 0 36px;border-left:1px solid rgba(46,33,26,.22)"><div class="serif" style="font-size:84px"><i>Chamfer</i></div>''' + ''.join(f'<div class="body" style="padding:22px 0;border-top:1px solid rgba(46,33,26,.22)">{x}</div>' for x in ['Lead-in for screws','Easier assembly','Simpler tooling']) + '''</div></div>
<div style="position:absolute;left:72px;right:72px;top:900px;background:#E8DCCB;padding:30px 34px;display:grid;grid-template-columns:140px 1fr"><div class="kick cu">Note</div><div class="body" style="font-size:30px">Filleting every edge drives up the cost of a part.</div></div>'''),
 ('light', '#E8DCCB', ending('Which do you reach for first: fillet or <i>chamfer?</i>', ['Protolabs, “Fillets and chamfers”','Protolabs, “Cutting corners on injection-molded parts”','Xometry, “Machining costs of chamfers and fillets”'])),
]

for name, meta, sl in [('ulm', U, ulm), ('thonet', T, thonet), ('fillet', F, fillet)]:
    n = len(sl)
    html = page([slide(i+1, n, th, meta['issue'], meta['topic'], inner, bg) for i, (th, bg, inner) in enumerate(sl)])
    open(f'/tmp/tpl/car-{name}.html', 'w').write(html)
print('ok')

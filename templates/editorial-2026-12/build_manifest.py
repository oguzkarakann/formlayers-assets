import json
RAW = 'https://raw.githubusercontent.com/oguzkarakann/formlayers-assets/main/'
IG = '6b1161ea8541f09ecb2f1d8a'; LI = '6b15593f5ead0a865d3194ea'

def car(folder, slug, n=7): return [f'{RAW}posts/{folder}/{i:02d}.png' for i in range(1, n+1)], f'{RAW}posts/{folder}/{slug}.pdf', f'{RAW}posts/{folder}/01.png'

ulm_i, ulm_pdf, ulm_th = car('2026-12-15_013-ulm-school', 'ulm-school')
th_i, th_pdf, th_th = car('2026-12-17_015-thonet-no-14', 'thonet-no-14')
fi_i, fi_pdf, fi_th = car('2026-12-20_018-fillet-or-chamfer', 'fillet-or-chamfer')

ulm_alt = ["Cover: geometric construction drawing of squares and circles; headline 'The Ulm School', 1953–68.",
 "1953: Inge Scholl, Otl Aicher and Max Bill found the school; first classes at the vh Ulm.",
 "Timeline 1953–1968; 1955: Max Bill's building on the Oberer Kuhberg opens, Bill is first rector; he leaves in 1957.",
 "Five departments: Industrial Design, Visual Communication, Building, Information (closed 1964), Film (independent 1961).",
 "Teaching meets industry: Hans Gugelot designed phono devices for Braun; the 1956 SK 4 is credited to Gugelot and Dieter Rams.",
 "1968: the state parliament withdrew funding and the school closed; 15 years, 637 students.",
 "Question: Which school shaped how you design? Sources: HfG-Archiv Ulm / Museum Ulm, City of Ulm."]
th_alt = ["Cover: line drawing of a bentwood side chair; headline 'Six parts, ten screws, two nuts.' Thonet chair No. 14, 1859.",
 "1859: Thonet launches chair No. 14; Michael Thonet perfected bending solid wood in the 1850s.",
 "Diagram: a straight piece of wood with steam becomes a bent curve. Steam, then bend.",
 "Bill of materials: six bent-wood parts (back, loop, seat, two legs, ring), 10 screws, 2 nuts.",
 "Isometric one-cubic-metre box marked x36: 36 chairs shipped apart fit in one box.",
 "50M: over 50 million produced by 1930; Thonet still makes it as the 214.",
 "Question: What would you design with only six parts? Sources: Design Museum, Thonet."]
fi_alt = ["Cover: section drawings of a filleted (rounded) corner and a chamfered (sloped) corner; headline 'Fillet or chamfer?'",
 "Definitions: a fillet is a rounded edge or corner; a chamfer is a flat, sloped edge, also called a bevel.",
 "Sharp vs filleted L-shaped corner with stress lines: fillets spread stress and help molten plastic flow.",
 "Moulding rule diagram: inside radius at least half the wall thickness; outside radius equals inside radius plus wall.",
 "A screw above a hole with a 60-degree chamfer acting as a lead-in; chamfers ease assembly.",
 "Comparison table: fillet spreads stress, helps flow, easier to handle; chamfer is a lead-in, eases assembly, simpler tooling. Filleting every edge drives up cost.",
 "Question: Which do you reach for first? Sources: Protolabs, Xometry."]

C = {}
C['ulm_ig'] = "After the Bauhaus came Ulm.\n\nThe Hochschule für Gestaltung Ulm was founded in 1953 by Inge Scholl, Otl Aicher and Max Bill. Bill designed its building and was its first rector. In the mid-1950s, Ulm lecturer Hans Gugelot designed phono devices for Braun. In November 1968 the state parliament withdrew all funding; only 637 students had studied there.\n\nWhich design school shaped how you think?\n\nSources: HfG-Archiv Ulm / Museum Ulm, “History”; City of Ulm, “HfG College for Design”.\n\n#hfgulm #designhistory #industrialdesign #bauhaus #braun"
C['ulm_li'] = "When people talk about design schools, the Bauhaus usually takes the spotlight. I keep coming back to the school that came after it: the Hochschule für Gestaltung Ulm.\n\nIt was founded in 1953 by Inge Scholl, Otl Aicher and Max Bill. Bill designed the building on the Oberer Kuhberg and served as its first rector. The school taught industrial design, visual communication, building, information and film, and in the mid-1950s lecturer Hans Gugelot was already designing phono devices for Braun.\n\nThen it ended. In November 1968 the state parliament withdrew all funding. Only 637 students studied there in 15 years, yet I still see its systematic way of thinking in how many of us approach products today.\n\nWhich school or teacher shaped the way you design? I break down topics like this every week on Form Layers, @formlayers on Instagram.\n\nSources: HfG-Archiv Ulm / Museum Ulm, “History”; City of Ulm, “HfG College for Design”.\n\n#industrialdesign #designhistory #productdesign"
C['hinge_ig'] = "One part. No pin.\n\nA living hinge is a thin, flexible web that joins two rigid parts in a single moulding. Polypropylene and polyethylene suit it best: their high melt flow fills thick and thin sections. Protolabs gives about 0.3 mm (0.012 in) thickness as a starting point. Too thin and it tears; too thick and it fractures.\n\nWhere have you seen a living hinge today?\n\nSource: Protolabs, “Living hinge basics for injection molding”.\n\n#livinghinge #injectionmolding #productdesign #dfm #industrialdesign"
C['hinge_li'] = "Some of my favourite details have no separate moving parts at all.\n\nA living hinge is a thin, flexible web that joins two rigid parts, moulded in one shot. No pin, no assembly. Polypropylene and polyethylene are the usual choices because their high melt flow fills both the thick and the thin sections.\n\nProtolabs gives a starting point of about 0.3 mm (0.012 in) thickness, with a radius on the stretched side. Get it wrong and it fails: too thin tears, too thick fractures. Done right, it can bend from 1 to 180 degrees.\n\nWhere have you used a living hinge in your own work? I post short design notes like this on Form Layers, @formlayers on Instagram.\n\nSource: Protolabs, “Living hinge basics for injection molding”.\n\n#productdesign #injectionmolding #dfm"
C['th_ig'] = "Six parts, ten screws, two nuts.\n\nThonet launched chair No. 14 in 1859. Its wood is steamed for hours until it is soft enough to bend into curves. Shipped apart, 36 chairs fit in a one-cubic-metre box, and over 50 million had been produced by 1930. Thonet still makes it today as the 214.\n\nWhat would you design with only six parts?\n\nSources: Design Museum, “Thonet Chair No. 14”; Thonet, “The Thonet principle”.\n\n#thonet #bentwood #furnituredesign #industrialdesign #designhistory"
C['th_li'] = "Some of the best design lessons are more than 160 years old.\n\nThonet launched chair No. 14 in 1859: six pieces of bent wood, ten screws and two nuts. Michael Thonet had perfected the bending of solid wood in the 1850s. Steam it for hours and it becomes soft enough to bend into curves.\n\nWhat I admire most is the logistics. Shipped apart, 36 chairs and their screws fit in a box of one cubic metre. By 1930 over 50 million had been produced, and Thonet still makes the chair today as the 214.\n\nWhat would you design if you were limited to six parts? I share stories like this a few times a week on Form Layers, @formlayers on Instagram.\n\nSources: Design Museum, “Thonet Chair No. 14”; Thonet, “The Thonet principle”.\n\n#furnituredesign #industrialdesign #designhistory"
C['rough_ig'] = "Matte or gloss? Start with one slider.\n\nIn Blender's Principled BSDF, roughness sets the microfacet roughness of a surface. Low values give small, sharp highlights; high values spread them out and soften them. Metallic changes the rest: at 1 the surface is fully specular and tinted by its base colour.\n\nWhat roughness do you start with?\n\nSource: Blender Manual, “Principled BSDF”.\n\n#productrendering #blender3d #3drendering #materials #industrialdesign"
C['rough_li'] = "When a render looks like cheap plastic, I check the roughness before I touch the colour.\n\nIn Blender's Principled BSDF, roughness sets the microfacet roughness of the surface. Tiny facets scatter the light: low values give small, sharp highlights, high values spread them out into a soft sheen. Same base colour, same light, and the object reads as a completely different material.\n\nMetallic is the other big switch. At 0 you get a diffuse base with a specular layer on top; at 1 the surface is fully specular and tinted by its base colour.\n\nWhat roughness value do you start with for product renders? More short render notes on Form Layers, @formlayers on Instagram.\n\nSource: Blender Manual, “Principled BSDF”.\n\n#productdesign #3drendering #industrialdesign"
C['fo_ig'] = "Same object, same size, different shape.\n\nIn a dolly zoom the camera moves back while the lens zooms in, here from 24 mm to 85 mm, so the object stays the same size. What changes is perspective: it comes from camera distance, not focal length. Up close, near parts look bigger. Rhino’s docs suggest 50 mm as a starting point for product shots.\n\nWhich focal length do you render with?\n\nSources: PetaPixel, “Lenses don’t cause perspective distortion”; McNeel, “Framing a rendering”; Adobe, “Dolly zoom shot”.\n\n#productrendering #3drendering #keyshot #blender #industrialdesign"
C['fo_li'] = "A render can look “off” even when the model is perfect. Often the culprit is the camera.\n\nI made a short dolly zoom to show it. The camera pulls back while the lens zooms from 24 mm to 85 mm, so the object stays the same size in frame. Its shape does not: perspective comes from the distance between camera and object, not from the focal length itself.\n\nClose up, the nearest parts look bigger. For product shots, Rhino’s documentation suggests 50 mm as a starting point and notes that shorter focal lengths give a more aggressive perspective.\n\nWhich focal length do you use for product renders, and why? More short design and render notes on Form Layers, @formlayers on Instagram.\n\nSources: PetaPixel, “Lenses don’t cause perspective distortion”; McNeel, “Framing a rendering”; Adobe, “Dolly zoom shot”.\n\n#productdesign #3drendering #industrialdesign"
C['fi_ig'] = "Fillet or chamfer?\n\nA fillet is a rounded edge; a chamfer is a flat, sloped one, also called a bevel. Fillets help spread stress, and for moulded parts Protolabs suggests an inside radius of at least half the wall thickness. A 60° chamfer on a hole works as a lead-in for the screw. Filleting every edge, though, drives up cost.\n\nWhich one do you reach for first?\n\nSources: Protolabs, “Fillets and chamfers” and “Cutting corners on injection-molded parts”; Xometry, chamfers and fillets.\n\n#productdesign #cad #dfm #injectionmolding #industrialdesign"
C['fi_li'] = "Every sharp edge on a part is a small decision: fillet or chamfer?\n\nA fillet rounds the edge; a chamfer cuts it at a flat slope, also called a bevel. Fillets help reduce stress and spread it over a larger surface, and in injection moulding rounded corners help molten plastic flow. Protolabs recommends an inside radius of at least half the wall thickness, with the outside radius equal to the inside radius plus the wall.\n\nChamfers earn their place at assembly. A 60° chamfer on a screw hole acts as a lead-in, and chamfers make mating parts easier to fit. Neither is free: filleting every edge drives up the cost of a part.\n\nWhich do you reach for first in CAD, and what makes you switch? I post short notes like this on Form Layers, @formlayers on Instagram.\n\nSources: Protolabs, “Fillets and chamfers” and “Cutting corners on injection-molded parts”; Xometry, “Machining costs of chamfers and fillets”.\n\n#productdesign #mechanicaldesign #dfm"

def igc(dt, text, imgs, alts): return dict(dueAt=dt, channel='instagram', channelId=IG, kind='carousel', text=text, images=[dict(url=u, altText=a) for u, a in zip(imgs, alts)], instagram=dict(type='post', shouldShareToFeed=True))
def lic(dt, text, pdf, title, thumb): return dict(dueAt=dt, channel='linkedin', channelId=LI, kind='carousel', text=text, document=dict(url=pdf, title=title, thumbnailUrl=thumb))
def igr(dt, text, folder): return dict(dueAt=dt, channel='instagram', channelId=IG, kind='reel', text=text, video=f'{RAW}posts/{folder}/reel.mp4', cover=f'{RAW}posts/{folder}/cover.png', instagram=dict(type='reel', shouldShareToFeed=True))
def lir(dt, text, folder, title): return dict(dueAt=dt, channel='linkedin', channelId=LI, kind='reel', text=text, video=f'{RAW}posts/{folder}/reel.mp4', title=title)

posts = [
 igc('2026-12-15T15:00:00+03:00', C['ulm_ig'], ulm_i, ulm_alt),
 lic('2026-12-15T16:00:00+03:00', C['ulm_li'], ulm_pdf, 'The Ulm School, 1953–1968', ulm_th),
 igr('2026-12-15T19:00:00+03:00', C['hinge_ig'], '2026-12-15_014-living-hinge'),
 lir('2026-12-15T22:00:00+03:00', C['hinge_li'], '2026-12-15_014-living-hinge', 'Living hinge: one part, no pin'),
 igc('2026-12-17T09:00:00+03:00', C['th_ig'], th_i, th_alt),
 lic('2026-12-17T17:00:00+03:00', C['th_li'], th_pdf, 'Thonet No. 14: six parts, ten screws, two nuts', th_th),
 igr('2026-12-17T19:00:00+03:00', C['rough_ig'], '2026-12-17_016-roughness'),
 lir('2026-12-17T21:00:00+03:00', C['rough_li'], '2026-12-17_016-roughness', 'Matte or gloss? Roughness in rendering'),
 lir('2026-12-19T18:00:00+03:00', C['fo_li'], '2026-12-19_017-focal-length', '24 mm or 85 mm? Dolly zoom'),
 igr('2026-12-19T21:00:00+03:00', C['fo_ig'], '2026-12-19_017-focal-length'),
 igc('2026-12-20T21:00:00+03:00', C['fi_ig'], fi_i, fi_alt),
 lic('2026-12-20T22:00:00+03:00', C['fi_li'], fi_pdf, 'Fillet or chamfer?', fi_th),
]
for p in posts: p['status'] = 'pending_approval'
m = dict(
 week='2026-12-14', organizationId='6b11572397ea59d3666e583a',
 note='Buffer queue for this week. Collages (Mon/Wed/Fri) are already scheduled in Buffer. Only entries with status "approved" may be scheduled; Oğuz approves on Sunday. Schedule with schedulingType automatic, mode customScheduled. Images as {image:{url, metadata:{altText}}}; LinkedIn carousels as a document asset; reels as a video asset. Max 10 scheduled posts in Buffer at once: fill free slots in dueAt order, then set status to "scheduled" with the Buffer post id.',
 already_scheduled=[
  dict(day='Mon 14', what='Collage · Red Dot', instagram='19:00', linkedin='17:00'),
  dict(day='Wed 16', what='Collage · Pritzker', instagram='12:00', linkedin='16:00'),
  dict(day='Fri 18', what='Collage · Design Turkey', instagram='21:00', linkedin='15:00')],
 posts=posts)
open('/tmp/repo/schedule/2026-12-14.json', 'w').write(json.dumps(m, ensure_ascii=False, indent=1))
print(len(posts))

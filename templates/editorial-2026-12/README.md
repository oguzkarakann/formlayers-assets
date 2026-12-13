# Form Layers editorial template (Dec 2026)

Approved by Oğuz on 2026-12-13. Same palette and fonts, editorial/magazine layout.

- Carousels (1080x1350): `gen_car.py` (slide shell, cover, ending helpers) + `car.css`; example posts in `build_cars.py` (Ulm, Thonet, fillet/chamfer). Render: `node render-slides.js page.html outDir s1 s2 ...`.
- Reels (1080x1920, 25 s, 30 fps): `reel.css` + `reel.js` frame engine (`data-fx`: up, fade, left, wipe, grow, scale, draw, count, rot, rotloop, rough; `data-t` delay, `data-d` duration, scenes via `data-a`/`data-b`). Examples: `hinge-reel.html`, `rough-reel.html` (built by `build_rough.py`). Render: `node render-reel.js page.html out.mp4 25` (stills: `node render-reel.js page.html - 25 stillsDir 2,5,9`).
- Fonts (not in repo): Fraunces variable, IBM Plex Mono Regular/Medium, Inter variable from github.com/google/fonts `ofl/`; copy the .ttf files next to the HTML.
- Header: logo + FORM LAYERS · "<Layer> · No. <folder number>" · counter, hairline rule; copper § kickers; footer topic + SWIPE →, @formlayers on the last slide. Reel text stays between y=244 and y=1536.
- Weekly Buffer queue: `schedule/<monday>.json` (`build_manifest.py` is the example).

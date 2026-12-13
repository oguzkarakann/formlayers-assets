import sys
LOGO = '<svg width="34" height="30" viewBox="0 0 34 30"><g fill="none" stroke="{c}" stroke-width="1.6"><path d="M17 2 32 9 17 16 2 9Z" fill="{c}"/><path d="M2 15l15 7 15-7" opacity=".75"/><path d="M2 21l15 7 15-7" opacity=".5"/></g></svg>'

def slide(i, n, theme, issue, topic, inner, bg=None):
    dark = theme == 'dark'
    c = '#F6F1E9' if dark else '#2E211A'
    style = f' style="background:{bg}"' if bg else ''
    last = i == n
    ft = '' if i == 1 else f'<div class="rule" style="bottom:104px"></div><div class="ft"><span class="l">{topic}</span><span>{"@formlayers" if last else "Swipe →"}</span></div>'
    return f'''<section class="s {theme}" id="s{i}"{style}>
<div class="hd"><div class="l">{LOGO.format(c=c)}Form Layers</div><div class="c">{issue}</div><div class="r"><b>{i:02d}</b><span> / {n:02d}</span></div></div>
<div class="rule" style="top:118px"></div>
{inner}
{ft}
</section>'''

def page(slides):
    return '<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="car.css"></head><body>' + '\n'.join(slides) + '</body></html>'

def cover(plate, kick, title, sub, right=''):
    return f'''<div style="position:absolute;left:72px;right:72px;top:150px;height:640px;background:{plate[1]}">{plate[0]}</div>
<div style="position:absolute;left:72px;top:842px" class="kick cu">{kick}</div>
<div class="serif" style="position:absolute;left:66px;top:892px;font-size:124px;line-height:.96">{title}</div>
<div style="position:absolute;left:72px;right:72px;top:1180px;display:flex;justify-content:space-between;align-items:flex-end">
<div class="body" style="opacity:.78;max-width:600px">{sub}</div><div class="serif" style="font-size:44px;line-height:1;opacity:.9">{right}</div></div>'''

def ending(question, sources, light_bg='#E8DCCB'):
    src = ''.join(f'<div style="padding:14px 0;border-bottom:1px solid rgba(46,33,26,.2)">{s}</div>' for s in sources)
    return f'''<div class="kick cu" style="position:absolute;left:72px;top:190px">Your turn</div>
<div class="serif" style="position:absolute;left:66px;top:250px;font-size:100px;line-height:1;width:920px">{question}</div>
<div class="body" style="position:absolute;left:72px;top:640px;color:#5A3E2B">Tell us in the comments.</div>
<div style="position:absolute;left:72px;right:72px;top:820px;border-top:1.5px solid #2E211A;display:grid;grid-template-columns:200px 1fr;padding-top:14px">
<div class="kick" style="color:#8B6347;padding-top:14px">Sources</div><div style="font-size:24px;line-height:1.5">{src}</div></div>'''

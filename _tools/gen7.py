#!/usr/bin/env python3
"""gen4: premium demo-site generator. Usage: python3 gen4.py data.json outdir
Each record: slug, trade, name, short, city, headline, sub, phone, addr, hours, email,
logo (url|None), logo_dark (bool: logo is light-on-dark), ink, acc, hero (url),
rating, reviews_n, services [[t,d]], why [[big,small]], towns [], quotes [[text,name,ctx]],
team [[name,role,photo]], steps [[t,d]]x4 (optional), scene_title, scene_sub, faq [[q,a]]
"""
import json, sys, os, html, re, colorsys

E = lambda s: html.escape(str(s), quote=True)

def hex2rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def rgb2hex(r): return '#%02x%02x%02x' % tuple(max(0, min(255, round(c*255))) for c in r)
def lum(h):
    def ch(c): return c/12.92 if c <= .03928 else ((c+.055)/1.055)**2.4
    r, g, b = hex2rgb(h); return .2126*ch(r)+.7152*ch(g)+.0722*ch(b)
def shade(h, l=None, s=None, dl=0):
    r, g, b = hex2rgb(h); H, L, S = colorsys.rgb_to_hls(r, g, b)
    if l is not None: L = l
    if s is not None: S = s
    return rgb2hex(colorsys.hls_to_rgb(H, max(0, min(1, L+dl)), S))
def on(h): return '#16171a' if lum(h) > .36 else '#ffffff'

FONTS = {  # display family, google css spec, weight, uppercase?
 'roof': ('Saira Condensed', 'Saira+Condensed:wght@600;700;800', 800, True),
 'fence': ('Saira Condensed', 'Saira+Condensed:wght@600;700;800', 800, True),
 'concrete': ('Barlow Condensed', 'Barlow+Condensed:wght@600;700;800', 800, True),
 'auto': ('Barlow Condensed', 'Barlow+Condensed:wght@600;700;800', 800, True),
 'lawn': ('Bricolage Grotesque', 'Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800', 800, False),
 'landscape': ('Fraunces', 'Fraunces:opsz,wght@9..144,600;9..144,800', 700, False),
 'pest': ('Archivo', 'Archivo:wght@700;800;900', 900, False),
 'electric': ('Chakra Petch', 'Chakra+Petch:wght@600;700', 700, True),
 'hvac': ('Archivo', 'Archivo:wght@700;800;900', 900, False),
 'paint': ('Fraunces', 'Fraunces:opsz,wght@9..144,600;9..144,800', 700, False),
}

U = lambda i, w=2000: f"https://images.unsplash.com/photo-{i}?auto=format&fit=crop&w={w}&q=70"
HERO = {
 'roof': '1632759145351-1d592919f522', 'lawn': '1558904541-efa843a96f01',
 'landscape': '1694885186013-5aa7d91ae5d5', 'pest': '1628625251833-04eeafb7a2db',
 'electric': '1621905251189-08b45d6a269e', 'hvac': '1776860155275-eee24bfb1dee',
 'auto': '1625047509248-ec889cbff17f', 'fence': '1604015641586-6fa03629f976',
 'concrete': '1783125127341-81112b795c23', 'paint': '1574359411659-15573a27fd0c',
}

STEPS = {
 'roof': ('From first call to new roof', 'Scroll and watch every layer go on.',
   [['Inspection', 'We get on the roof, take photos and show you exactly what we found.'],
    ['Written estimate', 'A clear quote in writing before any work starts.'],
    ['Tear-off & install', 'Old roof off, new roof on. Beds and plants covered.'],
    ['Clean-up', 'Nails and debris gone, and a final walkthrough with you.']]),
 'fence': ('How your fence goes up', 'Scroll and watch it rise, post by post.',
   [['Measure', 'We walk the line with you and mark every post.'],
    ['Written quote', 'Materials, height and price in writing before we start.'],
    ['Build', 'Posts set, rails run, pickets hung straight.'],
    ['Walkthrough', 'Gates checked, site cleaned, done.']]),
 'lawn': ('A better lawn, week after week', 'Scroll and watch the stripes go down.',
   [['Walk the yard', 'We see your lawn and what it needs.'],
    ['Set a plan', 'Mowing, edging and treatments on a schedule that fits.'],
    ['Same crew, every visit', 'Cut, edged, trimmed and blown clean.'],
    ['Looking sharp', 'Clean lines you will notice from the street.']]),
 'landscape': ('From bare yard to finished space', 'Scroll and watch it grow.',
   [['Consultation', 'We walk the property and hear what you want.'],
    ['Design', 'A plan for plants, beds, stone and light.'],
    ['Install', 'Our crew builds it, start to finish.'],
    ['Enjoy it', 'A yard that looks better every season.']]),
 'pest': ('How we get them out', 'Scroll and watch the protection go up.',
   [['Inspection', 'We find where they are and how they get in.'],
    ['Treatment', 'Targeted treatment, inside and out.'],
    ['Seal it up', 'Entry points handled so they stay out.'],
    ['Stay protected', 'Follow-up visits to keep your home pest-free.']]),
 'electric': ('Power on, done right', 'Scroll and watch the lights come on.',
   [['Diagnose', 'We find the real problem, not just the symptom.'],
    ['Clear quote', 'You know the price before the work starts.'],
    ['Wire it right', 'Licensed work, done to code.'],
    ['Lights on', 'Tested, cleaned up, and safe.']]),
 'hvac': ('Back to comfortable', 'Scroll and watch the temperature drop.',
   [['Diagnose', 'A technician finds what is wrong.'],
    ['Upfront price', 'You approve the price before the work.'],
    ['Fix it', 'Repair or replace, done properly.'],
    ['Comfortable again', 'Your home back to the temperature you want.']]),
 'auto': ('From check engine to road ready', 'Scroll and watch it come back to life.',
   [['Diagnose', 'We find out what is actually wrong.'],
    ['Straight answer', 'What it needs, what it costs, before we start.'],
    ['Repair', 'Done right with quality parts.'],
    ['Road ready', 'Tested and back to you.']]),
 'concrete': ('How your new driveway gets poured', 'Scroll and watch the pour.',
   [['Measure & plan', 'We look at the site, the grade and drainage.'],
    ['Form & prep', 'Old concrete out, base compacted, forms set.'],
    ['Pour & finish', 'Poured, leveled and finished by hand.'],
    ['Cure', 'Clean joints and a surface that lasts.']]),
 'paint': ('How your walls get a fresh look', 'Scroll and watch the color go on.',
   [['Color & quote', 'We help you choose and quote it in writing.'],
    ['Prep', 'Furniture covered, surfaces patched and taped.'],
    ['Paint', 'Clean lines and even coats.'],
    ['Walkthrough', 'Tape off, room clean, every wall checked with you.']]),
}

def scene(trade):
    """SVG scene: final state is the default (works with no JS). JS animates."""
    S = '<svg class="scn" viewBox="0 0 600 440" role="img" aria-hidden="true">'
    g = '<line x1="20" y1="400" x2="580" y2="400" class="gnd"/>'
    if trade == 'roof':
        cx, w, h, t, base = 200, 150, 70, 12, 300
        L = [('Roof deck', 'dk', 0), ('Leak barrier', 'lb', 0), ('Underlayment', 'ul', 0), ('Drip edge and starter', 'de', 0), ('Architectural shingles', 'shg', 1), ('Ridge cap and vents', 'rc', 2)]
        out = ''
        for k, (lab, cls, kind) in enumerate(L):
            y = base - k*t
            if kind == 2:
                ax, ay, bx, by = cx-w*.42, y-h*.42, cx+w*.42, y+h*.42
                ox, oy = w*.06, -h*.06
                top = f'M{ax-ox:.1f} {ay-oy:.1f} L{bx-ox:.1f} {by-oy:.1f} L{bx+ox:.1f} {by+oy:.1f} L{ax+ox:.1f} {ay+oy:.1f}Z'
                body = f'<path d="{top}" class="lyr {cls}" transform="translate(0 -6)"/><path d="{top}" class="lyr {cls}s"/>'
            else:
                top = f'M{cx-w} {y} L{cx} {y-h} L{cx+w} {y} L{cx} {y+h}Z'
                lft = f'M{cx-w} {y} L{cx} {y+h} L{cx} {y+h+t} L{cx-w} {y+t}Z'
                rgt = f'M{cx} {y+h} L{cx+w} {y} L{cx+w} {y+t} L{cx} {y+h+t}Z'
                tex = ''
                if kind == 1:
                    tex = ''.join(f'<path d="M{cx-w+u*w/7:.1f} {y-u*h/7:.1f} L{cx+u*w/7:.1f} {y+h-u*h/7:.1f}" class="course"/>' for u in range(1, 7))
                body = f'<path d="{lft}" class="lyr {cls}l"/><path d="{rgt}" class="lyr {cls}r"/><path d="{top}" class="lyr {cls}"/>{tex}'
            lbl = f'<g class="lab"><path d="M{cx+w+6} {y} H{cx+w+26}" class="lead"/><text x="{cx+w+32}" y="{y+5}" class="ltx">{lab}</text></g>'
            out += f'<g class="ly" data-i="{k}">{body}{lbl}</g>'
        done = f'<text x="{cx}" y="{base+h+t+34}" class="ltx fin" text-anchor="middle">Sealed, layer by layer</text>'
        return S + out + done + '</svg>'
    if trade == 'fence':
        p = ''.join(f'<g class="pk" data-i="{i}"><path d="M{60+i*42} 400V{196 if i%2 else 186}l17-20 17 20V400Z" class="pick"/></g>' for i in range(12))
        return S+g+f'<path class="rail" d="M40 236H560M40 350H560"/>{p}<rect x="40" y="150" width="14" height="250" class="post"/><rect x="546" y="150" width="14" height="250" class="post"/></svg>'
    if trade in ('lawn', 'landscape'):
        st = ''.join(f'<rect class="stripe s{i%2}" data-i="{i}" x="40" y="{150+i*31}" width="520" height="31"/>' for i in range(8))
        extra = ''
        if trade == 'landscape':
            extra = ''.join(f'<g class="tree" data-i="{k}" style="transform-origin:{x}px {by}px"><rect x="{x-5}" y="{by-50}" width="10" height="50" class="trunk"/><circle cx="{x}" cy="{by-80}" r="{r}" class="leaf"/></g>' for k, (x, by, r) in enumerate([(100, 150, 46), (500, 150, 54), (300, 150, 36)]))
        return S+f'<rect x="40" y="150" width="520" height="248" class="lawnbase"/>{st}<g class="mower"><rect x="-70" y="-26" width="56" height="34" rx="6" class="mbody"/><circle cx="-60" cy="10" r="9" class="whl"/><circle cx="-24" cy="10" r="9" class="whl"/><path d="M-14 -20 L26 -64" class="handle"/></g>{extra}{g}</svg>'
    if trade == 'pest':
        bugs = ''.join(f'<g class="bug" data-i="{i}" transform="translate({x} {y})"><ellipse rx="9" ry="12" class="bugb"/><path d="M-9 -4h-8M9 -4h8M-9 4h-8M9 4h8" class="legs"/></g>' for i, (x, y) in enumerate([(170, 300), (420, 280), (240, 380), (380, 370), (300, 250), (470, 360), (130, 380)]))
        return S+g+f'''<path d="M300 110 L470 230 V400 H130 V230 Z" class="wall"/><rect x="272" y="330" width="56" height="70" class="door"/>
<path class="shield" d="M300 40 C380 70 440 70 520 60 C530 230 470 360 300 430 C130 360 70 230 80 60 C160 70 220 70 300 40Z"/>{bugs}</svg>'''
    if trade == 'electric':
        return S+g+'''<rect x="60" y="120" width="16" height="280" class="post"/><path d="M40 140H96" class="rail"/>
<path d="M300 150 L470 250 V400 H130 V250 Z" class="wall"/>
<path class="wire" d="M90 142 C180 200 250 190 300 152"/>
<rect class="lite" data-i="0" x="170" y="280" width="54" height="44"/><rect class="lite" data-i="1" x="376" y="280" width="54" height="44"/><rect class="lite" data-i="2" x="274" y="230" width="52" height="40"/>
<rect x="272" y="330" width="56" height="70" class="door"/><circle class="bolt" cx="300" cy="80" r="0"/></svg>'''
    if trade == 'hvac':
        return S+'''<circle cx="300" cy="220" r="160" class="dialbg"/><circle cx="300" cy="220" r="160" class="dial" pathLength="100"/>
<text x="300" y="248" class="temp" text-anchor="middle"><tspan class="tnum">72</tspan>°</text><text x="300" y="296" class="tlab" text-anchor="middle">INSIDE</text></svg>'''
    if trade == 'auto':
        ticks = ''.join(f'<line x1="300" y1="80" x2="300" y2="104" class="tick" transform="rotate({a} 300 260)"/>' for a in range(-120, 121, 24))
        return S+f'''<path d="M126 330 A190 190 0 1 1 474 330" class="dialbg"/><path d="M126 330 A190 190 0 1 1 474 330" class="dial" pathLength="100"/>{ticks}
<g class="needle"><path d="M296 260 L300 110 L304 260 Z" class="ndl"/></g><circle cx="300" cy="260" r="16" class="hub"/>
<text x="300" y="370" class="tlab" text-anchor="middle">ROAD READY</text></svg>'''
    if trade == 'concrete':
        return S+'''<path d="M60 340 L220 180 H560 L400 340 Z" class="form"/>
<clipPath id="pc"><rect class="pour" x="40" y="160" width="540" height="200"/></clipPath>
<path clip-path="url(#pc)" d="M60 340 L220 180 H560 L400 340 Z" class="slab"/>
<path class="joint" d="M140 260 H480 M310 180 L230 340" pathLength="100"/>
<path d="M60 340 V364 H400 V340 M400 364 L560 204 V180" class="edge2"/></svg>'''
    if trade == 'paint':
        st = ''.join(f'<rect class="stripe2" data-i="{i}" x="{60+i*80}" y="80" width="80" height="300"/>' for i in range(6))
        return S+f'''<rect x="60" y="80" width="480" height="300" class="oldwall"/>{st}<rect x="60" y="80" width="480" height="300" class="frame"/>
<g class="roller"><rect x="-38" y="-14" width="76" height="28" rx="12" class="rhead"/><path d="M0 14 V60" class="handle"/></g>{g}</svg>'''
    return S+g+'</svg>'

CSS = r"""
:root{--ink:%(ink)s;--plate:%(plate)s;--rule:%(rule)s;--acc:%(acc)s;--acc2:%(acc2)s;--on:%(on)s;--paper:#efeeea;--paper2:#e3e1db;--mute:#a7a6a1;--mute2:#5c5c59;--d:"%(dfont)s"}
*{box-sizing:border-box;margin:0;padding:0}
html.lenis,html.lenis body{height:auto}.lenis.lenis-smooth{scroll-behavior:auto!important}
body{font:17px/1.6 "Source Sans 3",system-ui,sans-serif;color:var(--ink);background:var(--paper);-webkit-font-smoothing:antialiased}
img{display:block;max-width:100%%}a{color:inherit}
.wrap{width:min(1180px,100%% - 48px);margin-inline:auto}
h1,h2,h3{font-family:var(--d),sans-serif;font-weight:%(dw)s;line-height:.98;letter-spacing:-.01em}
h2{font-size:clamp(38px,5vw,64px);%(tt)s}
h3{font-size:25px;line-height:1.1}
:focus-visible{outline:3px solid var(--acc);outline-offset:3px}
.btn{display:inline-flex;align-items:center;gap:10px;font:600 17px/1 "Source Sans 3",sans-serif;text-decoration:none;padding:18px 26px;border:0;cursor:pointer;border-radius:4px;transition:background .2s,box-shadow .2s;will-change:transform}
.btn-a{background:var(--acc);color:var(--on)}.btn-a:hover{background:var(--acc2)}
.btn-g{color:#fff;box-shadow:inset 0 0 0 2px var(--rule)}.btn-g:hover{box-shadow:inset 0 0 0 2px var(--acc)}
.btn svg{width:18px;height:18px}
/* nav: transparent over hero, shrinks to frosted bar */
.top{position:fixed;inset:0 0 auto;z-index:50;transition:background .35s,padding .35s,box-shadow .35s;padding:20px 0}
.top.solid{background:color-mix(in srgb,var(--ink) 82%%,transparent);backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px) saturate(1.4);padding:10px 0;box-shadow:0 1px 0 rgba(255,255,255,.06)}
.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:24px}
.logo{display:flex;align-items:center;gap:12px;text-decoration:none;color:#fff}
.logo img{height:46px;width:auto;transition:height .35s}.top.solid .logo img{height:36px}
.logo .lt{font:%(dw)s 24px/1 var(--d),sans-serif;%(tt)s}
.logo .lt.chip{background:#fff;padding:6px 10px;border-radius:4px}
.logo .chip{background:#fff;padding:5px 9px;border-radius:5px}
.top nav{display:flex;gap:28px;font:500 15px "Source Sans 3",sans-serif;color:#dcdbd6}
.top nav a{text-decoration:none}.top nav a:hover{color:var(--acc)}
.top .tel{font:700 19px/1.1 "Source Sans 3",sans-serif;color:#fff;text-decoration:none;text-align:right}
.top .tel span{display:block;font-size:12px;font-weight:500;color:var(--acc)}
/* hero */
.hero{position:relative;background:var(--ink);color:#fff;min-height:100svh;display:grid;align-items:center;overflow:hidden;isolation:isolate}
.hero .bg{position:absolute;inset:-6%% 0 0;z-index:-2;background:url("%(hero)s") center/cover}
.hero video.bg{width:100%%;height:106%%;object-fit:cover;inset:-6%% 0 0}
@media (prefers-reduced-motion:no-preference){.hero div.bg{animation:kb 22s ease-in-out infinite alternate}}@keyframes kb{to{transform:scale(1.08) translate(-1%%,1%%)}}
.hero::before{content:"";position:absolute;inset:0;z-index:-1;--sh:color-mix(in srgb,var(--ink) 45%%,#000);background:linear-gradient(90deg,color-mix(in srgb,var(--sh) 88%%,transparent) 0%%,color-mix(in srgb,var(--sh) 62%%,transparent) 42%%,color-mix(in srgb,var(--sh) 8%%,transparent) 78%%),linear-gradient(0deg,color-mix(in srgb,var(--sh) 70%%,transparent),transparent 38%%),linear-gradient(180deg,color-mix(in srgb,var(--sh) 60%%,transparent),transparent 24%%)}
.hero h1,.hero .lede,.where{text-shadow:0 2px 24px rgba(0,0,0,.35)}
.hero .wrap{display:grid;grid-template-columns:1.3fr .7fr;gap:48px;align-items:end;padding:120px 0 64px}
.where{font:600 15px "Source Sans 3",sans-serif;color:var(--acc);margin-bottom:22px;display:flex;align-items:center;gap:12px;letter-spacing:.02em}
.where::before{content:"";width:34px;height:2px;background:var(--acc)}
.hero h1{font-size:clamp(50px,min(6.6vw,11vh),104px);%(tt)s;max-width:15ch}
.hero h1 .ln{display:block;overflow:hidden}.hero h1 .ln>span{display:inline-block}
.hero h1 .ol{color:transparent;-webkit-text-stroke:2px #fff}
.hero p.lede{font-size:19px;color:#d0cfca;max-width:540px;margin:24px 0 32px}
.ctas{display:flex;flex-wrap:wrap;gap:14px}
.badge{justify-self:end;align-self:end;width:270px;background:var(--acc);color:var(--on);padding:30px 28px;border-radius:6px;text-decoration:none;position:relative}
.badge b{display:block;font:%(dw)s 96px/0.85 var(--d),sans-serif}
.badge .stars{font-size:20px;letter-spacing:3px;margin:12px 0 4px}
.badge small{font:600 15px/1.3 "Source Sans 3",sans-serif}
.badge .g{position:absolute;right:22px;top:24px;width:26px;height:26px;opacity:.9}
/* proof */
.proof{background:var(--acc);color:var(--on)}
.proof .wrap{display:grid;grid-template-columns:repeat(4,1fr)}
.proof div{padding:26px 24px;border-left:1px solid color-mix(in srgb,var(--on) 22%%,transparent);font:600 16px/1.25 "Source Sans 3",sans-serif}
.proof div:first-child{border-left:0;padding-left:0}
.proof b{display:block;font:%(dw)s clamp(21px,5.6vw,32px)/1.05 var(--d),sans-serif;overflow-wrap:anywhere;%(tt)s;margin-bottom:4px}
/* services */
.svc{padding:120px 0 100px}
.head2{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:end;margin-bottom:56px}
.head2 p{font-size:19px;color:var(--mute2);max-width:470px}
.svc ul{list-style:none;border-top:2px solid var(--ink)}
.svc li{display:grid;grid-template-columns:56px 1fr 1.25fr 48px;gap:28px;align-items:center;padding:28px 0;border-bottom:1px solid #cfcdc7;transition:padding .35s,background .35s;position:relative}
.svc li .n{font:600 14px "Source Sans 3",sans-serif;color:var(--mute2);letter-spacing:.05em}
.svc li .go{width:44px;height:44px;border-radius:50%%;display:grid;place-content:center;text-decoration:none;font-size:20px;box-shadow:inset 0 0 0 1.5px #cfcdc7;transition:background .3s,color .3s,box-shadow .3s,transform .3s}
.svc li:hover .go{background:var(--acc);color:var(--on);box-shadow:none;transform:rotate(-45deg)}
.svc .more{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-top:40px;flex-wrap:wrap}
.svc .more p{color:var(--mute2);font-size:18px}
.peek{position:fixed;left:0;top:0;width:300px;aspect-ratio:4/3;border-radius:10px;overflow:hidden;pointer-events:none;z-index:40;opacity:0;transition:opacity .25s;box-shadow:0 30px 60px -20px rgba(0,0,0,.45)}
.peek img{width:100%%;height:100%%;object-fit:cover}
.peek.on{opacity:1}
.svc li:hover{padding-left:12px}
.svc li h3{font-size:30px;%(tt)s}
.svc li p{color:var(--mute2)}

/* signature scene */
.sig{background:var(--ink);color:#fff;position:relative}
.sig .inner{min-height:100vh;display:grid;grid-template-columns:1.05fr .95fr;gap:56px;align-items:center;padding:100px 0}
.sig h2{margin-bottom:14px}.sig .hint{color:var(--mute);font-size:18px;margin-bottom:40px}
.stp{list-style:none;display:grid;gap:6px;counter-reset:s}
.stp li{display:grid;grid-template-columns:56px 1fr;gap:4px 18px;padding:16px 0;border-top:1px solid var(--rule);opacity:.35;transition:opacity .4s}
.stp li.on{opacity:1}
.stp li::before{counter-increment:s;content:"0" counter(s);grid-row:span 2;font:%(dw)s 30px/1 var(--d),sans-serif;color:var(--acc)}
.stp h3{font-size:24px}.stp p{color:var(--mute);font-size:16px}
.bar{height:3px;background:var(--rule);margin-top:20px;border-radius:2px;overflow:hidden}.bar i{display:block;height:100%%;width:100%%;background:var(--acc);transform-origin:left}
.scn{width:100%%;height:auto;position:relative}
.stage{position:relative;background:radial-gradient(ellipse at 50%% 35%%,color-mix(in srgb,var(--acc) 22%%,var(--plate)) 0%%,var(--plate) 62%%);border-radius:12px;padding:56px 34px 30px;overflow:hidden;box-shadow:inset 0 0 0 1px var(--rule)}
.stage .num{position:absolute;right:22px;top:-8px;font:%(dw)s 170px/1 var(--d),sans-serif;color:transparent;-webkit-text-stroke:1.5px color-mix(in srgb,var(--acc) 45%%,transparent);pointer-events:none}
.scn .gnd{stroke:var(--rule);stroke-width:3}
.scn .wall{fill:#3b3d42}.scn .door{fill:color-mix(in srgb,var(--acc) 70%%,var(--ink))}.scn .win{fill:#ffffff18}
.scn .deck{fill:#00000040}.scn .edge{fill:none;stroke:var(--acc);stroke-width:5;stroke-linejoin:round}
.scn .sh{fill:#5a5c63;stroke:var(--ink);stroke-width:2.5}.scn .row:nth-child(odd) .sh{fill:#4c4e55}.scn .chim{fill:#6b5a52}.scn .deck{fill:#2b2c30}
.scn .tab{stroke:var(--ink);stroke-width:2.5}
.scn .lyr{stroke:var(--ink);stroke-width:1.2;stroke-linejoin:round}
.scn .dk{fill:#c49a63}.scn .dkl{fill:#9c7646}.scn .dkr{fill:#86643a}
.scn .lb{fill:#3a3d44}.scn .lbl{fill:#2a2c31}.scn .lbr{fill:#23252a}
.scn .ul{fill:#d9dde2}.scn .ull{fill:#aeb3ba}.scn .ulr{fill:#979ca3}
.scn .de{fill:color-mix(in srgb,var(--acc) 30%%,#9aa0a6)}.scn .del{fill:#7c8187}.scn .der{fill:#6b7076}
.scn .shg{fill:#55585f}.scn .shgl{fill:#3c3e44}.scn .shgr{fill:#33353a}.scn .course{stroke:#3a3c42;stroke-width:1.6}
.scn .rc{fill:#46484e}.scn .rcs{fill:#2e3034}
.sig[data-trade=roof] .stage .num{top:auto;bottom:-24px}.scn .lead{stroke:var(--acc);stroke-width:2}.scn .ltx{font:600 17px "Source Sans 3",sans-serif;fill:#fff}.scn .fin{fill:var(--acc);font-size:19px;opacity:0}
.scn .pick{fill:#e9e5dc;stroke:var(--ink);stroke-width:2}.scn .rail{stroke:var(--acc);stroke-width:12;fill:none}.scn .post{fill:var(--acc)}
.scn .lawnbase{fill:#2f5a2a}.scn .s0{fill:#4f8a3c}.scn .s1{fill:#64a04a}.scn .mbody{fill:var(--acc)}.scn .whl{fill:#111}.scn .handle{stroke:#ddd;stroke-width:5;stroke-linecap:round;fill:none}
.scn .trunk{fill:#5a4030}.scn .leaf{fill:#3f7b35}
.scn .shield{fill:color-mix(in srgb,var(--acc) 12%%,transparent);stroke:var(--acc);stroke-width:5;stroke-linejoin:round}
.scn .bugb{fill:#c7c2b8}.scn .legs{stroke:#c7c2b8;stroke-width:2}
.scn .wire{fill:none;stroke:var(--acc);stroke-width:5;stroke-linecap:round}.scn .lite{fill:var(--acc)}
.scn .dialbg{fill:none;stroke:var(--plate);stroke-width:26}.scn .dial{fill:none;stroke:var(--acc);stroke-width:26;stroke-linecap:round;transform:rotate(-90deg);transform-origin:300px 220px}
.scn .temp{font:%(dw)s 120px/1 var(--d),sans-serif;fill:#fff}.scn .tlab{font:600 18px "Source Sans 3",sans-serif;fill:var(--mute);letter-spacing:.2em}
.scn .tick{stroke:var(--mute);stroke-width:4}.scn .ndl{fill:var(--acc)}.scn .hub{fill:#fff}
.scn .needle{transform-origin:300px 260px}
.scn .form{fill:#3a3b3f}.scn .slab{fill:#b9b6ae}.scn .joint{fill:none;stroke:#8e8b84;stroke-width:4}.scn .edge2{fill:#8e8b84}
.scn .oldwall{fill:#9a9284}.scn .stripe2{fill:var(--acc)}.scn .frame{fill:none;stroke:var(--rule);stroke-width:6}.scn .rhead{fill:#f3f1ec}
/* reviews */
.rev{padding:120px 0}
.rev .head3{display:flex;justify-content:space-between;align-items:end;gap:32px;margin-bottom:56px;flex-wrap:wrap}
.score{display:flex;align-items:center;gap:16px;font:600 16px/1.3 "Source Sans 3",sans-serif;color:var(--mute2)}
.score b{font:%(dw)s 64px/1 var(--d),sans-serif;color:var(--ink)}
.quotes{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:24px}
.q{background:#fff;padding:34px 32px;display:flex;flex-direction:column;gap:20px;border-radius:6px;transition:transform .3s}
.q:hover{transform:translateY(-4px)}
.q:first-child{background:var(--ink);color:#fff;grid-row:span 2;position:relative;overflow:hidden;isolation:isolate}
.q:first-child .qbg{position:absolute;inset:0;z-index:-1;background:center/cover;opacity:.55}
.q:first-child .qbg::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,color-mix(in srgb,var(--ink) 92%%,transparent) 20%%,color-mix(in srgb,var(--ink) 55%%,transparent) 100%%)}
.q:first-child blockquote{font:%(dw)s clamp(26px,2.6vw,34px)/1.18 var(--d),sans-serif}
.q blockquote{font-size:18px;line-height:1.55}
.q .st{color:var(--acc2);letter-spacing:3px;font-size:15px}.q:first-child .st{color:var(--acc)}
.q cite{font:600 15px "Source Sans 3",sans-serif;font-style:normal;margin-top:auto}
.q cite span{display:block;font-weight:400;font-size:14px;color:var(--mute2)}.q:first-child cite span{color:var(--mute)}
/* team */
.team{background:var(--paper2);padding:120px 0}
.crew{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:24px}
.crew figure{text-align:center}
.crew .ph{aspect-ratio:4/5;border-radius:6px;background:var(--plate) center 8%%/cover;margin-bottom:16px;transition:transform .35s}
.crew figure:hover .ph{transform:translateY(-6px)}
.crew b{display:block;font:%(dw)s 22px/1.1 var(--d),sans-serif;%(tt)s}.crew span{font-size:15px;color:var(--mute2)}
/* area+faq */
.area{padding:120px 0;display:grid;grid-template-columns:1fr 1fr;gap:80px}
.towns{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px}
.towns span{font:500 15px "Source Sans 3",sans-serif;padding:9px 16px;background:#fff;border-radius:40px}
.towns span:first-child{background:var(--ink);color:var(--acc)}
.area .note{margin-top:22px;color:var(--mute2)}
.map{margin-top:26px;border-radius:12px;overflow:hidden;aspect-ratio:16/10;background:var(--paper2);box-shadow:0 20px 40px -24px rgba(0,0,0,.35)}.map iframe{width:100%%;height:100%%;border:0;filter:grayscale(.35) contrast(1.05)}
details{border-bottom:1px solid #cfcdc7;padding:20px 0}
details:first-of-type{border-top:2px solid var(--ink);margin-top:30px}
summary{font:%(dw)s 22px/1.2 var(--d),sans-serif;cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:20px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";color:var(--acc2);font-size:28px;line-height:.8;transition:transform .2s}
details[open] summary::after{transform:rotate(45deg)}
details p{margin-top:12px;color:var(--mute2)}
/* contact */
.contact{background:var(--ink);color:#fff;padding:120px 0}
.contact .wrap{display:grid;grid-template-columns:.9fr 1.1fr;gap:80px}
.contact h2 span{color:var(--acc)}
.big{display:block;font:%(dw)s clamp(38px,4.6vw,60px)/1 var(--d),sans-serif;color:var(--acc);text-decoration:none;margin:30px 0 10px}
.offices{margin-top:40px;padding-top:28px;border-top:1px solid var(--rule);color:var(--mute)}
.offices b{color:var(--acc);display:block;margin-bottom:6px;font-weight:600}
form{background:var(--plate);padding:44px;display:grid;grid-template-columns:1fr 1fr;gap:18px;border-radius:6px}
form h3{grid-column:1/-1;font-size:28px}
.full{grid-column:1/-1}
label{font:500 14px "Source Sans 3",sans-serif;color:var(--mute);display:grid;gap:8px}
input,select,textarea{font:inherit;font-size:16px;color:#fff;background:var(--ink);border:1px solid var(--rule);padding:14px 16px;width:100%%;border-radius:4px}
input:focus,select:focus,textarea:focus{outline:2px solid var(--acc);outline-offset:-1px;border-color:transparent}
textarea{min-height:110px;resize:vertical}
form .btn{justify-content:center}
.ok{grid-column:1/-1;color:var(--acc);font-weight:600;display:none}
footer{background:color-mix(in srgb,var(--ink) 85%%,#000);color:var(--mute);padding:40px 0 110px;font-size:14px}
footer .wrap{display:flex;justify-content:space-between;gap:24px;flex-wrap:wrap;align-items:center}
footer .fw{display:block;margin-bottom:34px;overflow:hidden}
footer .mark{font:%(dw)s clamp(64px,14vw,210px)/.85 var(--d),sans-serif;%(tt)s;color:transparent;-webkit-text-stroke:1.5px color-mix(in srgb,var(--acc) 55%%,transparent);white-space:nowrap;letter-spacing:-.02em;display:inline-block}
footer{padding-top:70px!important}
.callbar{display:none}
.rv{opacity:1}
/* recent work: horizontal scroll gallery */
.work{background:var(--paper);padding:110px 0 0;overflow:hidden}
.work .head2{margin-bottom:40px}
.track{display:flex;gap:22px;padding:0 max(24px,calc((100vw - 1180px)/2)) 110px;will-change:transform}
.track figure{flex:0 0 auto;width:min(520px,78vw);aspect-ratio:4/3;border-radius:10px;overflow:hidden;background:var(--paper2);position:relative}
.track figure:nth-child(3n+2){width:min(380px,62vw);aspect-ratio:3/4}
.track img{width:100%%;height:100%%;object-fit:cover;transition:transform .8s cubic-bezier(.2,.7,.2,1)}
.track figure:hover img{transform:scale(1.05)}
.track figure.fit{background:#fff;aspect-ratio:4/5;width:min(340px,70vw)}.track figure.fit img{object-fit:contain;padding:34px 30px 64px}
.track figcaption{position:absolute;left:22px;bottom:18px;font:%(dw)s 24px/1 var(--d),sans-serif;color:var(--ink)}
/* awards */
.awards{background:#fff;padding:46px 0;border-bottom:1px solid #e4e2dc}
.awards .wrap{display:flex;align-items:center;justify-content:space-between;gap:28px;flex-wrap:wrap}
.awards p{font:600 15px "Source Sans 3",sans-serif;color:var(--mute2);max-width:220px}
.awards .arow{display:flex;gap:34px;align-items:center;flex-wrap:wrap}
.awards img{height:92px;width:auto;object-fit:contain;filter:saturate(.95)}
/* spotlight */
.spot{background:var(--paper2);padding:120px 0}
.spot .wrap{display:grid;grid-template-columns:.9fr 1.1fr;gap:70px;align-items:center}
.spot .pic{display:block;width:100%%;aspect-ratio:4/5;object-fit:cover;object-position:center 15%%;border-radius:12px;background:var(--plate);box-shadow:0 30px 60px -30px rgba(0,0,0,.45)}
.spot .pic.wide{aspect-ratio:4/3}
.spot blockquote{font:%(dw)s clamp(28px,3.2vw,42px)/1.15 var(--d),sans-serif;margin:22px 0}
.spot .who{font-weight:600}.spot .who span{display:block;font-weight:400;color:var(--mute2)}
.spot .tag{color:var(--acc2);font-weight:600}
/* towns marquee */
.marq{background:var(--ink);color:#fff;overflow:hidden;padding:22px 0;border-top:1px solid var(--rule)}
.marq .in{display:flex;gap:46px;width:max-content;animation:mq 40s linear infinite;font:%(dw)s 30px/1 var(--d),sans-serif;%(tt)s}
.marq .in span::after{content:"";display:inline-block;width:9px;height:9px;border-radius:50%%;background:var(--acc);margin-left:46px;vertical-align:middle}
@keyframes mq{to{transform:translateX(-50%%)}}
@media (prefers-reduced-motion:reduce){.marq .in{animation:none}}
@media (min-width:961px){.work.acc{padding-bottom:110px}.work.acc .track{padding:0;width:min(1180px,calc(100%% - 48px));margin:0 auto;height:min(560px,62vh);gap:12px}
.work.acc figure,.work.acc figure:nth-child(3n+2){width:auto;aspect-ratio:auto;flex:1 1 0;min-width:0;height:100%%;cursor:pointer;transition:flex-grow .55s cubic-bezier(.32,.72,0,1)}
.work.acc .track:not(:hover):not(:focus-within) figure:first-child,.work.acc figure:hover,.work.acc figure:focus-within{flex-grow:5}
.work.acc figure:hover img{transform:none}
.work.acc figcaption{color:#fff;font-size:20px;opacity:0;transform:translateY(8px);transition:opacity .3s,transform .3s;white-space:nowrap;background:color-mix(in srgb,var(--ink) 82%%,transparent);padding:10px 16px;border-radius:6px;top:18px;bottom:auto;left:18px}
.work.acc figure::after{content:"";position:absolute;inset:50%% 0 0;background:linear-gradient(0deg,rgba(0,0,0,.55),transparent);opacity:0;transition:opacity .3s}
.work.acc .track:not(:hover):not(:focus-within) figure:first-child figcaption,.work.acc figure:hover figcaption,.work.acc figure:focus-within figcaption{opacity:1;transform:none;transition-delay:.15s}
.work.acc .track:not(:hover):not(:focus-within) figure:first-child::after,.work.acc figure:hover::after,.work.acc figure:focus-within::after{opacity:1}}
@media (min-width:961px) and (prefers-reduced-motion:reduce){.work.acc figure{transition:none}}
@media (max-width:960px){.work.acc figcaption{color:#fff;font-size:18px;background:color-mix(in srgb,var(--ink) 82%%,transparent);padding:8px 14px;border-radius:6px;top:14px;bottom:auto;left:14px}}
@media (max-width:960px){.spot .wrap{grid-template-columns:1fr;gap:36px}.work{padding-top:84px}.track{overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:18px;padding:0 18px 84px}.track figure{scroll-snap-align:start}.spot{padding:84px 0}}

@media (max-width:960px){
 .top nav{display:none}
 .hero::before{background:linear-gradient(180deg,color-mix(in srgb,var(--sh) 45%%,transparent),color-mix(in srgb,var(--sh) 78%%,transparent) 45%%,color-mix(in srgb,var(--sh) 94%%,transparent))}
 .hero .wrap{grid-template-columns:1fr;padding:120px 0 56px}
 .badge{justify-self:start;width:auto;display:flex;align-items:center;gap:18px;padding:18px 22px}
 .badge b{font-size:56px}.badge .stars{margin:0 0 4px}.badge .g{display:none}
 .proof .wrap{grid-template-columns:1fr 1fr!important}
 .proof div:nth-child(3){border-left:0;padding-left:0}.proof div{border-top:1px solid color-mix(in srgb,var(--on) 22%%,transparent)}
 .head2,.area,.contact .wrap,.sig .inner{grid-template-columns:1fr;gap:36px}
 .sig .inner{min-height:0;padding:84px 0}
 .svc li{grid-template-columns:40px 1fr 44px;gap:6px 14px}.svc li p{grid-column:2/3}.svc li .go{grid-row:1/3;grid-column:3}
 .quotes{grid-template-columns:1fr}.q:first-child{grid-row:auto}
 .svc,.rev,.team,.area,.contact{padding:84px 0}
}
@media (max-width:600px){
 body{font-size:16px}.wrap{width:calc(100%% - 36px)}
 .logo img{height:36px}.top .tel{display:none}
 .hero h1{font-size:%(mob)s}
 form{grid-template-columns:1fr;padding:26px}
 .crew{grid-template-columns:1fr 1fr}
 .callbar{display:flex;position:fixed;inset:auto 0 0;z-index:60;background:var(--ink);padding:10px;gap:10px;box-shadow:0 -8px 24px rgba(0,0,0,.25)}
 .callbar a{flex:1;justify-content:center;padding:15px 10px}
}
"""

JS = r"""
(function(){
function fitMark(){var m=document.querySelector('footer .mark');if(!m)return;m.style.fontSize='210px';var w=m.parentNode.clientWidth;var k=w/m.scrollWidth;m.style.fontSize=Math.min(210,Math.floor(210*k*0.98))+'px'}fitMark();addEventListener('resize',fitMark);if(document.fonts)document.fonts.ready.then(fitMark);
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
var top=document.querySelector('.top');
function nav(){top.classList.toggle('solid',scrollY>40)}nav();addEventListener('scroll',nav,{passive:true});
document.querySelectorAll('form').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();f.querySelector('.ok').style.display='block'})});
if(reduce||!window.gsap){document.querySelectorAll('.stp li').forEach(function(l){l.classList.add('on')});document.querySelectorAll('.scn .lab').forEach(function(l){l.style.opacity=0});var f=document.querySelector('.scn .fin');if(f)f.style.opacity=1;return}
gsap.registerPlugin(ScrollTrigger);
if(window.Lenis){var lenis=new Lenis({lerp:.11});lenis.on('scroll',ScrollTrigger.update);gsap.ticker.add(function(t){lenis.raf(t*1000)});gsap.ticker.lagSmoothing(0);
 document.querySelectorAll('a[href^="#"]').forEach(function(a){a.addEventListener('click',function(e){var t=document.querySelector(a.getAttribute('href'));if(t){e.preventDefault();lenis.scrollTo(t,{offset:-60})}})})}
/* hero entrance: the one orchestrated load moment */
var hov=matchMedia('(hover:hover)').matches;if(hov){var hb0=document.querySelector('.hero .bg');if(hb0)hb0.style.animation='none'}
var tl=gsap.timeline({defaults:{ease:'power3.out'}});
tl.fromTo('.hero .bg',{scale:1.15},{scale:hov?1.04:1,duration:2.2,ease:'power2.out'},0)
  .from('.where',{y:20,opacity:0,duration:.7},.15)
  .from('.hero h1 .ln>span',{yPercent:110,duration:1,stagger:.09},.2)
  .from('.hero .lede, .hero .ctas',{y:24,opacity:0,duration:.8,stagger:.1},.6)
  .from('.badge',{y:40,opacity:0,rotate:-3,duration:.9,ease:'back.out(1.6)'},.9);
gsap.to('.hero .bg',{yPercent:12,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:true}});
/* hero depth: photo drifts a few px with the cursor */
if(matchMedia('(hover:hover)').matches){var hb=document.querySelector('.hero .bg'),he=document.querySelector('.hero');gsap.set(hb,{transformPerspective:1400});var hx=gsap.quickTo(hb,'x',{duration:1.2,ease:'power3'}),hy=gsap.quickTo(hb,'y',{duration:1.2,ease:'power3'}),hr=gsap.quickTo(hb,'rotationY',{duration:1.2,ease:'power3'});
 he.addEventListener('mousemove',function(e){var nx=e.clientX/innerWidth-.5,ny=e.clientY/innerHeight-.5;hx(-nx*18);hy(-ny*12);hr(nx*1.6)});he.addEventListener('mouseleave',function(){hx(0);hy(0);hr(0)})}
/* magnetic buttons */
if(matchMedia('(hover:hover)').matches)document.querySelectorAll('.btn').forEach(function(b){
 b.addEventListener('mousemove',function(e){var r=b.getBoundingClientRect();gsap.to(b,{x:(e.clientX-r.left-r.width/2)*.25,y:(e.clientY-r.top-r.height/2)*.35,duration:.4})});
 b.addEventListener('mouseleave',function(){gsap.to(b,{x:0,y:0,duration:.7,ease:'elastic.out(1,.4)'})})});
/* count-up on numeric facts */
document.querySelectorAll('[data-count]').forEach(function(el){var n=parseFloat(el.dataset.count),d=(el.dataset.count.split('.')[1]||'').length,o={v:0};
 gsap.to(o,{v:n,duration:1.6,ease:'power2.out',scrollTrigger:{trigger:el,start:'top 90%',once:true},onUpdate:function(){el.firstChild.nodeValue=o.v.toFixed(d)}})});
/* reveal each block once */
gsap.utils.toArray('.rv').forEach(function(el){gsap.from(el,{y:40,opacity:0,duration:.9,ease:'power3.out',scrollTrigger:{trigger:el,start:'top 86%',once:true}})});
/* signature scene, scrubbed by scroll */
var sig=document.querySelector('.sig'),steps=gsap.utils.toArray('.stp li'),bar=document.querySelector('.bar i');
var st=gsap.timeline({paused:true,defaults:{ease:'none'}});
var T=sig.dataset.trade;
if(T==='roof'){var ly=gsap.utils.toArray('.scn .ly');ly.forEach(function(g,i){gsap.set(g,{y:-i*40});gsap.set(g.querySelector('.lab'),{opacity:1})});ly.forEach(function(g,i){if(i){st.to(g,{y:0,duration:1,ease:'power2.inOut'},i*.85);st.to(ly[i-1].querySelector('.lab'),{opacity:0,duration:.3},i*.85+.7)}});st.to(ly[ly.length-1].querySelector('.lab'),{opacity:0,duration:.4},'>').to('.scn .fin',{opacity:1,duration:.6},'<')}
else if(T==='fence'){st.from('.pk',{scaleY:0,transformOrigin:'50% 100%',duration:1,stagger:.5}).from('.rail',{opacity:0,duration:1},'-=1')}
else if(T==='lawn'||T==='landscape'){var s=gsap.utils.toArray('.stripe');st.set('.mower',{x:40,y:166});
 s.forEach(function(r,i){var l=i%2==0,y=166+i*31;st.fromTo(r,{scaleX:0,transformOrigin:l?'0 50%':'100% 50%'},{scaleX:1,duration:1},i).fromTo('.mower',{x:l?40:600,y:y,scaleX:l?1:-1},{x:l?600:40,duration:1},i)});
 st.to('.mower',{opacity:0,duration:.3});if(T==='landscape')st.from('.tree',{scale:0,duration:1,stagger:.4,ease:'back.out(1.7)'})}
else if(T==='pest'){var sh=document.querySelector('.shield'),L=sh.getTotalLength();st.to('.bug',{opacity:0,scale:0,duration:.6,stagger:.35,transformOrigin:'50% 50%'},0).fromTo(sh,{strokeDasharray:L,strokeDashoffset:L},{strokeDashoffset:0,duration:3},0).from(sh,{fillOpacity:0,duration:1})}
else if(T==='electric'){var w=document.querySelector('.wire'),L2=w.getTotalLength();st.fromTo(w,{strokeDasharray:L2,strokeDashoffset:L2},{strokeDashoffset:0,duration:2}).from('.lite',{fill:'#ffffff18',duration:.6,stagger:.5})}
else if(T==='hvac'){var o={t:98};st.fromTo('.dial',{strokeDasharray:'100 100',strokeDashoffset:0},{strokeDashoffset:42,duration:3},0).to(o,{t:72,duration:3,onUpdate:function(){document.querySelector('.tnum').textContent=Math.round(o.t)}},0).fromTo('.dial',{stroke:'#e2552f'},{stroke:getComputedStyle(sig).getPropertyValue('--acc'),duration:3},0)}
else if(T==='auto'){st.fromTo('.needle',{rotation:-120},{rotation:60,duration:3,ease:'power1.inOut'},0).fromTo('.dial',{strokeDasharray:'100 100',strokeDashoffset:100},{strokeDashoffset:25,duration:3},0)}
else if(T==='concrete'){st.fromTo('.pour',{attr:{width:0}},{attr:{width:540},duration:3}).fromTo('.joint',{strokeDasharray:'100 100',strokeDashoffset:100},{strokeDashoffset:0,duration:1})}
else if(T==='paint'){var p=gsap.utils.toArray('.stripe2');p.forEach(function(r,i){st.fromTo(r,{scaleY:0,transformOrigin:'50% 0'},{scaleY:1,duration:1},i).fromTo('.roller',{x:100+i*80,y:94},{y:380,duration:1},i)});st.to('.roller',{opacity:0,duration:.3})}
function upd(p){st.progress(p);if(bar)bar.style.transform='scaleX('+p+')';var k=Math.min(steps.length-1,Math.floor(p*steps.length*0.999));steps.forEach(function(s,i){s.classList.toggle('on',i<=k)});var nb=document.querySelector('.stage .num');if(nb)nb.textContent='0'+(k+1)}
var mm=gsap.matchMedia();
mm.add('(min-width:961px)',function(){ScrollTrigger.create({trigger:sig,start:'top top',end:'+=180%',pin:true,scrub:.6,onUpdate:function(s){upd(s.progress)}})});
mm.add('(max-width:960px)',function(){ScrollTrigger.create({trigger:'.scn',start:'top 85%',end:'bottom 35%',scrub:.6,onUpdate:function(s){upd(s.progress)}})});
upd(0);
if(matchMedia('(hover:hover)').matches&&document.querySelector('.svc li[data-img]')){var pk=document.createElement('div');pk.className='peek';pk.innerHTML='<img alt="">';document.body.appendChild(pk);gsap.set(pk,{xPercent:-50,yPercent:-50});var pim=pk.firstChild;var qx=gsap.quickTo(pk,'x',{duration:.45,ease:'power3'}),qy=gsap.quickTo(pk,'y',{duration:.45,ease:'power3'});document.querySelectorAll('.svc li[data-img]').forEach(function(li){li.addEventListener('mouseenter',function(){pim.src=li.dataset.img;pk.classList.add('on')});li.addEventListener('mouseleave',function(){pk.classList.remove('on')});li.addEventListener('mousemove',function(e){qx(e.clientX+170);qy(e.clientY)})})}
var tr=document.querySelector('.work:not(.acc) .track');
if(tr)mm.add('(min-width:961px)',function(){var dist=function(){return Math.max(0,tr.scrollWidth-innerWidth)};gsap.to(tr,{x:function(){return -dist()},ease:'none',scrollTrigger:{trigger:'.work',start:'top top',end:function(){return '+='+dist()},pin:true,scrub:.6,invalidateOnRefresh:true}})});
})();
"""

GOOG = '<svg class="g" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M21.35 11.1H12v2.98h5.35c-.23 1.4-1.66 4.1-5.35 4.1-3.22 0-5.85-2.67-5.85-5.96S8.78 6.26 12 6.26c1.83 0 3.06.78 3.76 1.45l2.56-2.47C16.68 3.7 14.55 2.75 12 2.75 6.9 2.75 2.75 6.9 2.75 12S6.9 21.25 12 21.25c5.33 0 8.86-3.75 8.86-9.02 0-.6-.07-1.06-.16-1.53z"/></svg>'
PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'

def headline_lines(h):
    """split headline into 2-4 lines; last line(s) outlined for emphasis of the second clause"""
    h = h.strip()
    parts = re.split(r'(?<=[,.;:!?])\s+', h)
    words = h.split()
    if len(parts) >= 2:
        a, b = parts[0], ' '.join(parts[1:])
    else:
        k = (len(words)+1)//2; a, b = ' '.join(words[:k]), ' '.join(words[k:])
    def chunk(s, mx=13):
        w = s.split()
        if not w: return []
        import math
        n = max(1, math.ceil((len(s)-3)/mx))
        best = None
        def rec(i, k, acc):
            nonlocal best
            if k == 1:
                acc2 = acc + [' '.join(w[i:])]
                sc = max(len(x) for x in acc2)
                if best is None or sc < best[0]: best = (sc, acc2)
                return
            for j in range(i+1, len(w)-k+2):
                rec(j, k-1, acc + [' '.join(w[i:j])])
        if len(w) < n: n = len(w)
        rec(0, n, [])
        return best[1]
    if len(parts) < 2:
        ls = chunk(h)
        return ''.join(f'<span class="ln"><span{" class=\"ol\"" if i == len(ls)-1 and len(ls) > 1 else ""}>{E(x)}</span></span>' for i, x in enumerate(ls))
    la, lb = chunk(a), chunk(b) if b else []
    return ''.join(f'<span class="ln"><span>{E(x)}</span></span>' for x in la) + ''.join(f'<span class="ln"><span class="ol">{E(x)}</span></span>' for x in lb)

def fact(big):
    m = re.match(r'^(\$?)(\d+(?:\.\d+)?)(.*)$', big)
    if m: return f'{E(m.group(1))}<span data-count="{m.group(2)}">{m.group(2)}</span>{E(m.group(3))}'
    return E(big)

def page(d):
    t = d['trade']; dfont, spec, dw, up = FONTS[t]
    ink = d.get('ink') or '#1c1d1f'
    if lum(ink) > .06: ink = shade(ink, l=.11)
    acc = d['acc']
    if lum(acc) < .12: acc = shade(acc, l=.55, s=.75)
    acc2 = shade(acc, dl=-.08) if lum(acc) > .36 else shade(acc, dl=.08)
    plate = shade(ink, dl=.05); rule = shade(ink, dl=.15)
    tt = 'text-transform:uppercase' if up else ''
    hero = d.get('hero') or U(HERO[t])
    v = dict(ink=ink, plate=plate, rule=rule, acc=acc, acc2=acc2, on=on(acc), dfont=dfont, dw=dw, tt=tt, hero=hero,
             mob='48px' if up else '44px')
    css = CSS % v
    digits = re.sub(r'\D', '', d.get('phone') or '')
    if len(digits) >= 10:
        tel = 'tel:+1'+digits[-10:]; ph = E(d['phone']); callw = 'Call'; contact_lbl = 'Call us'
    else:
        tel = 'mailto:'+(d.get('email') or ''); ph = E(d.get('email') or ''); callw = 'Email'; contact_lbl = 'Email us'
    st_t, st_s, steps = STEPS[t]
    steps = d.get('steps') or steps
    if d.get('logo'):
        chip = '' if d.get('logo_dark') else ' chip'
        fb = "this.outerHTML='<span class=&quot;lt&quot;>" + E(d['short']).replace("'", "&#39;") + "</span>'"
        logo = f'<img class="{chip.strip()}" src="{E(d["logo"])}" alt="{E(d["name"])}" height="46" onerror="{fb}">'
    else:
        logo = f'<span class="lt">{E(d["short"])}</span>'
    city = d['city'].split(',')[0]
    nav = '<a href="#services">Services</a>' + (f'<a href="#work">{"Our work" if not d.get("gallery_title") else "What we treat"}</a>' if len(d.get('gallery') or []) >= 4 else '') + '<a href="#how">How it works</a>' + ('<a href="#reviews">Reviews</a>' if d.get('quotes') else '') + ('<a href="#team">Team</a>' if d.get('team') else '') + '<a href="#contact">Contact</a>'
    rating = d.get('rating'); rn = d.get('reviews_n') or 0
    if rating: rating = f'{float(rating):.1f}'
    badge = ''
    stars = '<div class="stars" aria-hidden="true">★★★★★</div>' if rating and float(rating) >= 4.8 else '<div class="stars" style="font-size:15px;letter-spacing:0">out of 5 stars</div>'
    if rating and rn >= 8:
        badge = f'<a class="badge" href="#reviews" aria-label="Rated {rating} out of 5 by {rn} Google reviewers">{GOOG}<b><span data-count="{rating}">{rating}</span></b><div>{stars}<small>from {rn} Google reviews</small></div></a>'
    proof = ''.join(f'<div><b>{fact(b)}</b>{E(s)}</div>' for b, s in d['why'][:4])
    sp_ = d.get('svc_photos') or []
    svcs = ''.join(f'<li class="rv"{" data-img=\"" + E(sp_[i]) + "\"" if i < len(sp_) and sp_[i] else ""}><span class="n">{i+1:02d}</span><h3>{E(a)}</h3><p>{E(b)}</p><a href="#contact" class="go" aria-label="Get a quote for {E(a)}">→</a></li>' for i, (a, b) in enumerate(d['services']))
    stp = ''.join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in steps)
    quotes = ''
    if d.get('quotes'):
        qimg = d.get('quote_img') or ((d.get('gallery') or [None])[0] if not d.get('gallery_fit') else None) or (d.get('hero') if d.get('hero') else None)
        qs = ''.join(f'<figure class="q rv">{"<div class=\"qbg\" style=\"background-image:url(" + E(qimg) + ")\"></div>" if (i == 0 and qimg) else ""}<div class="st" aria-label="5-star review">★★★★★</div><blockquote>“{E(q)}”</blockquote><cite>{E(n)}<span>{E(c)}</span></cite></figure>' for i, (q, n, c) in enumerate(d['quotes'][:5]))
        score = '' if not (rating and rn >= 8) else f'<div class="score"><b>{rating}</b><span>{"★★★★★<br>" if float(rating) >= 4.8 else "out of 5<br>"}{rn} reviews on Google</span></div>' if rating else ''
        quotes = f'<section class="rev" id="reviews"><div class="wrap"><div class="head3"><h2 class="rv">What {E(city)}<br>is saying</h2>{score}</div><div class="quotes">{qs}</div></div></section>'
    team = ''
    if d.get('team'):
        fig = ''.join(f'<figure class="rv"><div class="ph" style="background-image:url({E(p)})" role="img" aria-label="{E(n)}"></div><b>{E(n)}</b><span>{E(r)}</span></figure>' for n, r, p in d['team'])
        team = f'<section class="team" id="team"><div class="wrap"><div class="head2"><h2 class="rv">The people<br>who show up</h2><p>{E(d.get("team_sub") or "The same faces from the first visit to the last. Our customers mention them by name.")}</p></div><div class="crew">{fig}</div></div></section>'
    towns = ''.join(f'<span>{E(x)}</span>' for x in d['towns'])
    mq = ''.join(f'<span>{E(x)}</span>' for x in d['towns'])
    marq = f'<div class="marq" aria-hidden="true"><div class="in">{mq}{mq}{mq}</div></div>' if len(d['towns']) >= 5 else ''
    addr_ = d.get('addr') or ''
    maddr = addr_.split(' · ')[0]
    if not re.search(r'\d', maddr) or 'P.O.' in maddr: mq_ = d['name'] + ', ' + d['city']
    else: mq_ = d['name'] + ', ' + maddr
    from urllib.parse import quote as _q
    mapf = f'<div class="map rv"><iframe title="Map to {E(d["name"])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={_q(mq_)}&z=12&output=embed"></iframe></div>'
    work = ''
    if len(d.get('gallery') or []) >= 4:
        caps = d.get('gallery_caps') or []
        acc_ = 4 <= len(d['gallery']) <= 8 and not d.get('gallery_fit')
        figs = ''.join(f'<figure{" class=\"fit\"" if d.get("gallery_fit") else ""}{" tabindex=\"0\"" if acc_ else ""}><img src="{E(u)}" alt="{E(caps[i] if i < len(caps) else "Recent " + d["short"] + " project")}" loading="lazy" onerror="this.parentNode.remove()">{"<figcaption>" + E(caps[i]) + "</figcaption>" if i < len(caps) else ""}</figure>' for i, u in enumerate(d['gallery']))
        work = f'<section class="work{" acc" if acc_ else ""}" id="work"><div class="wrap head2"><h2 class="rv">{E(d.get("gallery_title") or "Recent work")}</h2><p class="rv">{E(d.get("work_sub") or "Real jobs by our crew, right here around " + d["city"].split(",")[0] + ".")}</p></div><div class="track">{figs}</div></section>'
    awards = ''
    if d.get('awards'):
        ims = ''.join(f'<img src="{E(u)}" alt="{E(a)}" loading="lazy" onerror="this.remove()">' for u, a in d['awards'])
        awards = f'<section class="awards" aria-label="Awards"><div class="wrap"><p>{E(d.get("awards_sub") or "Recognized by Tulsa homeowners and the press.")}</p><div class="arow">{ims}</div></div></section>'
    spot = ''
    if d.get('spot'):
        sp = d['spot']
        spot = f'<section class="spot"><div class="wrap"><img class="pic rv{" wide" if sp.get("wide") else ""}" src="{E(sp["photo"])}" alt="{E(sp["alt"])}" loading="lazy" onerror="this.closest(&quot;.wrap&quot;).style.gridTemplateColumns=&quot;1fr&quot;;this.remove()"><div class="rv"><span class="tag">{E(sp["tag"])}</span><blockquote>“{E(sp["quote"])}”</blockquote><p class="who">{E(sp["who"])}<span>{E(sp["ctx"])}</span></p></div></div></section>'
    vid = d.get('video')
    if vid:
        heromedia = f'<video class="bg" autoplay muted loop playsinline preload="auto" poster="{E(hero)}" aria-hidden="true"><source src="{E(vid)}" type="video/mp4"></video>'
    else:
        heromedia = '<div class="bg" role="img" aria-label=""></div>'
    faq = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in d.get('faq', []))
    faqcol = f'<div class="rv"><h2>Questions</h2>{faq}</div>' if faq else ''
    opts = ''.join(f'<option>{E(a)}</option>' for a, _ in d['services']) + '<option>Something else</option>'
    email = f' Or email <a href="mailto:{E(d["email"])}" style="color:#fff">{E(d["email"])}</a>.' if d.get('email') and callw == 'Call' else ''
    hours = f'<p style="margin-top:10px">{E(d["hours"])}</p>' if d.get('hours') else ''
    addr = f'<div class="offices"><b>{E(d["short"])}</b>{E(d["addr"])}{hours}</div>' if d.get('addr') else ''
    gf = f'https://fonts.googleapis.com/css2?family={spec}&family=Source+Sans+3:wght@400;500;600;700&display=swap'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(d["name"])} | {E(d.get("kind","").capitalize() or "Local service")} in {E(d["city"])}</title>
<meta name="description" content="{E(d["sub"])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{gf}" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<header class="top"><div class="wrap">
<a class="logo" href="#" aria-label="{E(d["name"])} home">{logo}</a>
<nav aria-label="Main">{nav}</nav>
<a class="tel" href="{tel}"><span>{contact_lbl}</span>{ph}</a>
</div></header>
<main>
<section class="hero">{heromedia}<div class="wrap">
<div><p class="where">{E((d.get("kind") or "").capitalize())} in {E(d["city"])}</p>
<h1>{headline_lines(d["headline"])}</h1>
<p class="lede">{E(d["sub"])}</p>
<div class="ctas"><a class="btn btn-a" href="#contact">Get a free quote</a><a class="btn btn-g" href="{tel}">{(PHONE + "Call " + ph) if callw=="Call" else "Email us"}</a></div></div>
{badge}
</div></section>
{awards}
<section class="proof" aria-label="Why {E(d["short"])}"><div class="wrap" style="grid-template-columns:repeat({min(4,len(d["why"]))},1fr)">{proof}</div></section>
<section class="svc" id="services"><div class="wrap">
<div class="head2"><h2 class="rv">What we do</h2><p class="rv">{E(d.get("svc_sub") or d["sub"])}</p></div>
<ul>{svcs}</ul><div class="more rv"><p>Not sure what you need? We will take a look and tell you straight.</p><a class="btn btn-a" href="#contact">Get a free quote</a></div></div></section>
<section class="sig" id="how" data-trade="{t}"><div class="wrap inner">
<div><h2>{E(st_t)}</h2><p class="hint">{E(st_s)}</p><ol class="stp">{stp}</ol><div class="bar"><i></i></div></div>
<div class="stage"><span class="num" aria-hidden="true">01</span>{scene(t)}</div>
</div></section>
{work}
{quotes}
{spot}
{team}
{marq}
<section class="wrap area"><div class="rv"><h2>Where we work</h2>{'<div class="towns">' + towns + '</div>' if len(d['towns']) >= 3 else ''}<p class="note">{("<b>" + E(maddr) + "</b><br>") if re.search(r"\d", maddr) and "P.O." not in maddr else "Based in " + E(d["city"]) + ". "}Not sure if we cover you? Just {callw.lower()}.</p>{mapf}</div>{faqcol}</section>
<section class="contact" id="contact"><div class="wrap">
<div><h2 class="rv">Get your<br><span>free quote</span></h2>
<a class="big" href="{tel}"{" style=\"font-size:clamp(24px,3vw,36px);overflow-wrap:anywhere\"" if callw=="Email" else ""}>{ph}</a>
<p style="color:var(--mute)">{callw} or send the form and we will get back to you fast.{email}</p>{addr}</div>
<form class="rv"><h3>Request a quote</h3>
<label>Name<input required autocomplete="name"></label><label>Phone<input required type="tel" autocomplete="tel"></label>
<label class="full">Address<input autocomplete="street-address"></label>
<label class="full">What do you need?<select>{opts}</select></label>
<label class="full">Anything we should know?<textarea></textarea></label>
<button class="btn btn-a full" type="submit">Send my request</button>
<p class="ok">Got it. On your live site, this request goes straight to your inbox.</p></form>
</div></section>
</main>
<footer><div class="wrap fw"><div class="mark" aria-hidden="true">{E(d["short"])}</div></div><div class="wrap"><span>{E(d["name"])} · {E(maddr if re.search(r"\d", maddr) and "P.O." not in maddr else d["city"])}</span><a href="{tel}" style="color:inherit">{ph}</a><span>© 2026 {E(d["name"])}</span></div></footer>
<div class="callbar"><a class="btn btn-g" href="{tel}">{callw} now</a><a class="btn btn-a" href="#contact">Free quote</a></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.13/dist/lenis.min.js"></script>
<script>{JS}</script>
</body></html>'''

if __name__ == '__main__':
    data = json.load(open(sys.argv[1])); out = sys.argv[2]
    for d in data:
        os.makedirs(f'{out}/{d["slug"]}', exist_ok=True)
        open(f'{out}/{d["slug"]}/index.html', 'w').write(page(d))
        print('ok', d['slug'])

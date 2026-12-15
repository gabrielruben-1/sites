"""Demo site generator v2: photo-led, trade-lettering design. python3 gen2.py data.json -> out2/<slug>/index.html"""
import html, json, re, sys
from pathlib import Path

U = "https://images.unsplash.com/photo-"
PH = {  # trade -> (hero, gallery1, gallery2) Unsplash photo ids
    "roof": ("1632759145351-1d592919f522", "1643225523483-e2c434191bba", "1635424709961-f3a150459ad4"),
    "lawn": ("1779636489740-6077a4198be6", "1734303023491-db8037a21f09", "1558904541-efa843a96f01"),
    "landscape": ("1694885186013-5aa7d91ae5d5", "1777539638731-162153332dc5", "1681853108586-f29b4ef5c0fb"),
    "pest": ("1628625251833-04eeafb7a2db", "1747659629851-a92bd71149f6", "1681853108586-f29b4ef5c0fb"),
    "electric": ("1621905251189-08b45d6a269e", "1758101755915-462eddc23f57", "1660330589693-99889d60181e"),
    "hvac": ("1776860155275-eee24bfb1dee", "1718203862467-c33159fdc504", "1776860150305-108ed577d7d4"),
    "auto": ("1625047509248-ec889cbff17f", "1615906655593-ad0386982a0f", "1645445522156-9ac06bc7a767"),
    "fence": ("1604015641586-6fa03629f976", "1586574208875-cd77c2bfb851", "1601042860368-debed90085e0"),
    "concrete": ("1783125127341-81112b795c23", "1781637202423-33ec5b47e52e", "1771366260867-7e07094579d7"),
    "paint": ("1574359411659-15573a27fd0c", "1717281234297-3def5ae3eee1", "1560184897-ae75f418493e"),
}
STEPS = {
    "default": [("Call or send a request", "Tell us what you need. We answer fast."),
                ("Get a free estimate", "We look at the job and give you a clear price."),
                ("We get it done", "Our crew does the work right and cleans up after.")],
    "auto": [("Call or stop by", "Tell us what your car is doing."),
             ("Honest diagnosis", "We find the problem and explain it before we fix it."),
             ("Back on the road", "Quality parts, done right, on time.")],
}

def img(pid, w):
    return f"{U}{pid}?auto=format&fit=crop&w={w}&q=70"

def tel(p):
    return re.sub(r"[^0-9+]", "", p)

CSS = """
:root{--ink:%(ink)s;--brand:%(brand)s;--sig:%(sig)s;--paper:#ffffff;--stone:#eef0f2;--text:#1d2228;--mute:#5b6470}
*{box-sizing:border-box;min-width:0}html{scroll-behavior:smooth}
body{margin:0;color:var(--text);background:var(--paper);font:17px/1.6 'Public Sans',system-ui,sans-serif;overflow-x:clip}
h1,h2,h3,.brand,.sign b,.facts b{font-family:'Barlow Condensed',Impact,sans-serif;font-weight:800;letter-spacing:.2px;line-height:.95;margin:0}
a{color:inherit}.w{max-width:1200px;margin:0 auto;padding:0 24px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 26px;border-radius:6px;font-weight:700;text-decoration:none;font-size:17px;border:2px solid transparent;cursor:pointer;font-family:inherit}
.btn.sig{background:var(--sig);color:#14171a}.btn.line{border-color:#ffffffb3;color:#fff}
.btn:focus-visible,input:focus-visible,textarea:focus-visible,a:focus-visible{outline:3px solid var(--sig);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
nav{position:absolute;inset:0 0 auto;z-index:5;color:#fff}
nav .w{display:flex;align-items:center;gap:28px;min-height:84px}
.brand{font-size:30px;text-transform:uppercase;margin-right:auto}
nav .links{display:flex;gap:26px;font-weight:600;font-size:15px}nav .links a{text-decoration:none;opacity:.9}
nav .btn{min-height:44px;font-size:15px;padding:0 18px}
.hero{position:relative;min-height:min(92vh,820px);display:flex;align-items:flex-end;color:#fff;background:var(--ink) center/cover no-repeat}
.hero:before{content:"";position:absolute;inset:0;background:linear-gradient(100deg,var(--ink) 8%%,color-mix(in srgb,var(--ink) 70%%,transparent) 45%%,transparent 80%%),linear-gradient(0deg,color-mix(in srgb,var(--ink) 85%%,transparent),transparent 45%%)}
.hero .w{position:relative;width:100%%;display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,.8fr);gap:48px;align-items:end;padding-top:140px;padding-bottom:64px}
.hero h1{font-size:clamp(54px,8.2vw,112px);text-transform:uppercase;max-width:9.5em}
.hero p{font-size:19px;max-width:32em;margin:22px 0 30px;color:#ffffffe0}
.cta{display:flex;gap:12px;flex-wrap:wrap}
.sign{background:var(--sig);color:#14171a;padding:26px 28px 24px;border-radius:4px;box-shadow:0 30px 60px -20px #0009;transform:rotate(-1.2deg)}
.sign span{display:block;font-weight:700;font-size:15px}
.sign b{display:block;font-size:clamp(36px,3.9vw,52px);margin:6px 0 10px;white-space:nowrap}
.sign a{text-decoration:none}.sign small{display:block;font-size:14px;line-height:1.45}
.facts{background:var(--brand);color:#fff}
.facts .w{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%%,210px),1fr));gap:24px;padding-top:30px;padding-bottom:30px}
.facts b{display:block;font-size:34px;text-transform:uppercase}.facts span{font-size:15px;opacity:.9}
section{padding:96px 0}
h2{font-size:clamp(40px,5vw,64px);text-transform:uppercase;color:var(--ink)}
.lede{color:var(--mute);max-width:30em;margin:16px 0 0}
.svc .w{display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.4fr);gap:64px}
.svc .head{position:sticky;top:32px;align-self:start}
.svc ul{list-style:none;margin:0;padding:0;border-top:2px solid var(--ink)}
.svc li{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:24px;padding:22px 0;border-bottom:1px solid #d5d9de}
.svc h3{font-size:27px;text-transform:uppercase;color:var(--ink)}.svc li p{margin:0;color:var(--mute)}
.gal{padding:0}.gal .w{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:14px}
.gal img{width:100%%;height:440px;object-fit:cover;border-radius:4px;display:block;background:var(--stone)}
.how{background:var(--stone)}
.how ol{list-style:none;margin:48px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;counter-reset:s}
.how li{counter-increment:s;background:#fff;padding:30px;border-radius:4px;border-top:6px solid var(--brand)}
.how li:before{content:counter(s);display:block;font:800 56px/1 'Barlow Condensed',sans-serif;color:var(--brand);margin-bottom:10px}
.how h3{font-size:28px;text-transform:uppercase;color:var(--ink);margin-bottom:8px}.how p{margin:0;color:var(--mute)}
.area{background:var(--ink);color:#fff}.area h2{color:#fff}
.area .w{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:56px;align-items:start}
.towns{display:flex;flex-wrap:wrap;gap:10px;margin:0;padding:0;list-style:none}
.towns li{border:1px solid #ffffff59;padding:9px 16px;border-radius:99px;font-weight:600}
.area .lede{color:#ffffffc7}
.contact .w{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:56px;align-items:start}
.contact dl{margin:28px 0 0;display:grid;gap:18px}.contact dt{font-weight:700;color:var(--ink)}.contact dd{margin:2px 0 0;color:var(--mute)}
.contact dd a{color:var(--ink);font-weight:700;font-size:22px;text-decoration:none}
form{background:var(--stone);padding:32px;border-radius:4px;display:grid;gap:14px;border-top:6px solid var(--sig)}
label{font-weight:600;font-size:15px;display:grid;gap:6px}
input,textarea{font:inherit;font-size:16px;padding:13px 14px;border:1px solid #c9ced4;border-radius:4px;background:#fff;width:100%%}
form .btn{background:var(--ink);color:#fff;justify-self:start}#ok{font-weight:700;color:var(--ink)}
footer{border-top:1px solid #d5d9de;padding:28px 0 100px;font-size:14px;color:var(--mute)}
footer .w{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}
.callbar{display:none}
@media(max-width:900px){
 nav .links{display:none}.brand{font-size:24px}
 .hero .w,.svc .w,.area .w,.contact .w{grid-template-columns:1fr;gap:36px}
 .sign{transform:none}.svc .head{position:static}.svc li{grid-template-columns:1fr;gap:6px}
 .gal .w{grid-template-columns:1fr}.gal img{height:280px}.how ol{grid-template-columns:1fr}section{padding:72px 0}
 .callbar{display:flex;position:fixed;inset:auto 12px 12px;z-index:9;min-height:56px;border-radius:8px;background:var(--sig);color:#14171a;font-weight:800;font-size:18px;align-items:center;justify-content:center;text-decoration:none;box-shadow:0 12px 30px -8px #0008}
 nav .btn{display:none}
}
"""

PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | {kindcap} in {city}</title>
<meta name="description" content="{sub}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&family=Public+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="{hero}">
<style>{css}</style></head><body>
<nav><div class="w"><span class="brand">{name}</span><span class="links"><a href="#services">Services</a><a href="#area">Service area</a><a href="#contact">Contact</a></span>{navbtn}</div></nav>
<header class="hero" style="background-image:url('{hero}')"><div class="w">
<div><h1>{headline}</h1><p>{sub}</p><div class="cta"><a class="btn sig" href="#contact">Get a free estimate</a>{callbtn}</div></div>
<div class="sign">{sign}</div></div></header>
<div class="facts"><div class="w">{facts}</div></div>
<section class="svc" id="services"><div class="w"><div class="head"><h2>What we do</h2><p class="lede">{svclede}</p></div><ul>{services}</ul></div></section>
<section class="gal" aria-label="Our work"><div class="w"><img src="{g1}" alt="" loading="lazy"><img src="{g2}" alt="" loading="lazy"></div></section>
<section class="how"><div class="w"><h2>How it works</h2><ol>{steps}</ol></div></section>
<section class="area" id="area"><div class="w"><div><h2>Where we work</h2><p class="lede">{arealede}</p></div><ul class="towns">{towns}</ul></div></section>
<section class="contact" id="contact"><div class="w"><div><h2>Get your free estimate</h2><p class="lede">Send a quick request and we'll get back to you, or reach us directly.</p><dl>{contact}</dl></div>
<form id="f"><label>Your name<input name="n" autocomplete="name" required></label><label>Phone or email<input name="c" required></label><label>What do you need?<textarea name="m" rows="4"></textarea></label><button class="btn" type="submit">Request my estimate</button><div id="ok" role="status"></div></form></div></section>
<footer><div class="w"><span>&copy; 2027 {name} &middot; {city}</span><span>Website concept by Gabriel Ruben &middot; Photos: Unsplash</span></div></footer>
{callbar}
<script>{{document.getElementById('f').addEventListener('submit',e=>{{e.preventDefault();document.getElementById('ok').textContent='Thanks, your request is in. We will be in touch shortly.';e.target.reset();}});}}</script>
</body></html>"""


def build(d):
    e = html.escape
    t = d["trade"]
    h, g1, g2 = PH[t]
    phone = d.get("phone", "")
    call = (f'<a href="tel:{tel(phone)}">{e(phone)}</a>') if phone else ""
    sign = (f'<span>Call for a free estimate</span><b>{call}</b>' if phone else
            f'<span>Free estimates</span><b><a href="#contact">Request one</a></b>')
    sign += f'<small>{e(d.get("hours",""))}</small>' if d.get("hours") else ""
    if d.get("rating"):
        sign += f'<small>{e(d["rating"])}</small>'
    facts = "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in d["why"])
    services = "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in d["services"])
    steps = "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in STEPS.get(t, STEPS["default"]))
    towns = "".join(f"<li>{e(x)}</li>" for x in d["towns"])
    contact = ""
    if phone:
        contact += f'<div><dt>Phone</dt><dd><a href="tel:{tel(phone)}">{e(phone)}</a></dd></div>'
    if d.get("email"):
        contact += f'<div><dt>Email</dt><dd>{e(d["email"])}</dd></div>'
    contact += f'<div><dt>Address</dt><dd>{e(d["addr"])}</dd></div>'
    if d.get("hours"):
        contact += f'<div><dt>Hours</dt><dd>{e(d["hours"])}</dd></div>'
    css = CSS % {"ink": d["ink"], "brand": d["brand"], "sig": d["sig"]}
    return PAGE.format(
        name=e(d["name"]), kindcap=e(d["kind"].capitalize()), city=e(d["city"]), sub=e(d["sub"]), css=css,
        hero=img(h, 2000), g1=img(g1, 1400), g2=img(g2, 900), headline=e(d["headline"]),
        navbtn=f'<a class="btn sig" href="tel:{tel(phone)}">{e(phone)}</a>' if phone else '<a class="btn sig" href="#contact">Free estimate</a>',
        callbtn=f'<a class="btn line" href="tel:{tel(phone)}">Call {e(phone)}</a>' if phone else "",
        sign=sign, facts=facts, services=services, steps=steps, towns=towns, contact=contact,
        svclede=e(d.get("svclede", f"Everything {d['short']} handles for homes and businesses around {d['city'].split(',')[0]}.")),
        arealede=e(d.get("arealede", f"Based in {d['city'].split(',')[0]} and serving these communities. Not sure if you're in our area? Just ask.")),
        callbar=f'<a class="callbar" href="tel:{tel(phone)}">Call {e(phone)}</a>' if phone else '<a class="callbar" href="#contact">Get a free estimate</a>')


if __name__ == "__main__":
    out = Path("out2")
    for d in json.loads(Path(sys.argv[1]).read_text()):
        p = out / d["slug"]; p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(build(d))
        print("built", d["slug"])

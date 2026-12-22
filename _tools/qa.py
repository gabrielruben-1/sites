"""Local QA: render each generated site in headless Chrome with local GSAP/Lenis,
collect JS errors and layout problems, and save desktop + mobile screenshots.
External images/fonts/videos are blocked in this sandbox, so photos show as empty."""
import asyncio, os, sys, json, re
from playwright.async_api import async_playwright

OUT = '/home/claude/v4/out'
QA = '/home/claude/qa'
LOCAL = {
 'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js': f'{QA}/node_modules/gsap/dist/gsap.min.js',
 'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js': f'{QA}/node_modules/gsap/dist/ScrollTrigger.min.js',
 'https://cdn.jsdelivr.net/npm/lenis@1.1.13/dist/lenis.min.js': f'{QA}/node_modules/lenis/dist/lenis.min.js',
}

CHECK = r"""() => {
 const issues = [];
 const W = document.documentElement.clientWidth;
 // horizontal overflow (ignore the gallery track, which scrolls sideways on purpose)
 document.querySelectorAll('body *').forEach(el => {
   if (el.closest('.track') || el.closest('.marq') || el.closest('.pin-spacer .work')) return;
   const r = el.getBoundingClientRect();
   if (r.width > 0 && r.right > W + 2 && getComputedStyle(el).position !== 'fixed') issues.push('overflow: ' + el.tagName + '.' + el.className + ' right=' + Math.round(r.right));
 });
 // text overlapping: hero headline lines vs badge
 const h1 = document.querySelector('.hero h1'), b = document.querySelector('.badge');
 if (h1 && b) { const a = h1.getBoundingClientRect(), c = b.getBoundingClientRect();
   if (!(a.right < c.left || c.right < a.left || a.bottom < c.top || c.bottom < a.top)) issues.push('hero h1 overlaps badge'); }
 // hero fits first screen on desktop
 const hero = document.querySelector('.hero .wrap');
 if (hero && innerWidth > 960 && hero.getBoundingClientRect().bottom > innerHeight + 40) issues.push('hero content taller than screen: ' + Math.round(hero.getBoundingClientRect().bottom));
 // tiny text
 document.querySelectorAll('p,li,a,span,small,label').forEach(el => { const fs = parseFloat(getComputedStyle(el).fontSize); if (el.offsetParent && el.textContent.trim().length > 3 && fs < 12) issues.push('tiny text ' + fs + 'px: ' + el.textContent.trim().slice(0, 30)); });
 // empty sections
 return [...new Set(issues)].slice(0, 15);
}"""

async def run(slugs):
    res = {}
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for slug in slugs:
            res[slug] = {}
            for name, vp in (('desk', {'width': 1366, 'height': 820}), ('mob', {'width': 390, 'height': 844})):
                ctx = await br.new_context(viewport=vp, device_scale_factor=1)
                page = await ctx.new_page()
                errs = []
                page.on('pageerror', lambda e: errs.append(str(e)[:160]))
                async def route(r):
                    u = r.request.url
                    if u in LOCAL:
                        await r.fulfill(path=LOCAL[u], content_type='application/javascript')
                    elif u.startswith('file://'):
                        await r.continue_()
                    else:
                        await r.abort()
                await page.route('**/*', route)
                await page.goto(f'file://{OUT}/{slug}/index.html', wait_until='load')
                await page.wait_for_timeout(2500)
                issues = await page.evaluate(CHECK)
                await page.screenshot(path=f'{QA}/shots/{slug}-{name}.png', full_page=False)
                # scroll through the page so every scroll animation runs, then full-page shot
                h = await page.evaluate('document.body.scrollHeight')
                for y in range(0, h, 400):
                    await page.evaluate(f'window.scrollTo(0,{y})'); await page.wait_for_timeout(40)
                await page.wait_for_timeout(600)
                hidden = await page.evaluate("""() => [...document.querySelectorAll('.rv')].filter(e=>parseFloat(getComputedStyle(e).opacity)<0.5).length""")
                res[slug][name] = {'errors': errs, 'issues': issues, 'hidden_after_scroll': hidden}
                await ctx.close()
        await br.close()
    return res

if __name__ == '__main__':
    os.makedirs(f'{QA}/shots', exist_ok=True)
    slugs = sys.argv[1:] or sorted(os.listdir(OUT))
    r = asyncio.run(run(slugs))
    for s, v in r.items():
        bad = {k: x for k, x in v.items() if x['errors'] or x['issues'] or x['hidden_after_scroll']}
        print(s, 'OK' if not bad else json.dumps(bad))

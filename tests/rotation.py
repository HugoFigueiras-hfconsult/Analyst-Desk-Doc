"""Money Rotation: Zeitraum-Leiste, Platz und Platzwechsel gegen unabhängige Rechnung aus den Kursdaten.
Aufruf: python3 tests/rotation.py [port=8765] [bildordner]"""
import asyncio, json, sys, datetime, urllib.request
from playwright.async_api import async_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else "8765"; SHOTS = sys.argv[2] if len(sys.argv) > 2 else None; URL = "http://localhost:%s/" % PORT
G = lambda f: json.load(urllib.request.urlopen(URL + "data/" + f)); P = G("prices.json"); DK = G("desk.json")
def series(k):
    s = P['s'].get(k)
    if not s: return None
    c = P['cal'][s['cal']]; return list(zip(c[len(c)-len(s['c']):], s['c']))
def px(k, d):
    v = None
    for t, c in series(k):
        if t <= d: v = c
        else: break
    return v
def add(d, n): return (datetime.date.fromisoformat(d) + datetime.timedelta(days=n)).isoformat()
def rel(k, days, asof):
    b = DK['rot']['bench']
    e, s0, be, bs = px(k, asof), px(k, add(asof, -days)), px(b, asof), px(b, add(asof, -days))
    if None in (e, s0, be, bs): return None
    return (e / s0 - be / bs) * 100
async def main():
    ok = True
    def chk(name, cond, info=""):
        nonlocal ok; ok = ok and bool(cond); print(("PASS " if cond else "FAIL ") + name, info if not cond else "")
    asof = DK['pxAsOf']; wk = add(asof, -7)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1280, "height": 900}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:300])); pg.on("console", lambda m: errs.append("C " + m.text[:200]) if m.type == "error" and "404" not in m.text else None)
        await pg.goto(URL + "index.html#rotation"); await pg.wait_for_timeout(1500)
        chips = await pg.evaluate("[...document.querySelectorAll('.filters.per .chip')].map(x => [x.textContent, x.getAttribute('aria-pressed')])")
        chk("Zeitraum-Leiste mit 4 Stufen, 1 Monat aktiv", [c[0] for c in chips] == ["1 Woche", "1 Monat", "3 Monate", "6 Monate"] and chips[1][1] == "true", chips)
        for pk, days in [("w1", 7), ("m1", 30), ("m3", 91), ("m6", 175)]:
            await pg.evaluate("document.querySelectorAll('.filters.per .chip')[%d].click()" % ["w1", "m1", "m3", "m6"].index(pk)); await pg.wait_for_timeout(500)
            got = await pg.evaluate("ranked(rotStats('%s').filter(r => r.g === 'sek')).map(k => [k.r.k, k.n, k.was, +k.r.v.toFixed(4), k.r.vp == null ? null : +k.r.vp.toFixed(4)])" % pk)
            exp = sorted([(k, rel(k, days, asof), rel(k, days, wk)) for k in [g[0] for g in got]], key=lambda x: -x[1])
            old = sorted(exp, key=lambda x: -x[2])
            exp_rows = [[k, i + 1, [o[0] for o in old].index(k) + 1, round(v, 4), round(vp, 4)] for i, (k, v, vp) in enumerate(exp)]
            same = all(g[0] == e[0] and g[1] == e[1] and g[2] == e[2] and abs(g[3] - e[3]) < 1e-3 and abs(g[4] - e[4]) < 1e-3 for g, e in zip(got, exp_rows))
            chk("Rang und Vorwochenrang %s gegen unabhängige Rechnung" % pk, same and len(got) >= 8, (got[:3], exp_rows[:3]))
            rows = await pg.evaluate("[...document.querySelectorAll('a.rk')].map(a => [a.querySelector('.rk-p b').textContent, (a.querySelector('.rk-p i') || {}).textContent || '', (a.querySelector('.rk-p i') || {}).className || '', a.querySelector('.rk-l').firstChild.textContent])")
            want = []
            for g in got:
                want.append([str(g[1]), "–" if g[2] == g[1] else ("▲" if g[2] > g[1] else "▼") + str(abs(g[2] - g[1])), "eq" if g[2] == g[1] else ("up" if g[2] > g[1] else "dn")])
            chk("Pfeile in der Rangliste %s" % pk, [r[:3] for r in rows] == want, (rows[:4], want[:4]))
            head = await pg.evaluate("[document.querySelector('.rk-h').textContent, [...document.querySelectorAll('.panel h2, .panel h3, section h2')].map(x => x.textContent).filter(t => /Rein und raus/.test(t))[0], document.querySelector('.crumb, #crumb') ? (document.querySelector('.crumb, #crumb').textContent) : '']")
            print("   ", pk, head[1], "|", head[0][:60], "| Wechsel:", sum(1 for w in want if w[2] != "eq"), "von", len(want))
            for tab in [1, 2, 3, 0]:
                await pg.evaluate("document.querySelectorAll('.tabs .tab')[%d].click()" % tab); await pg.wait_for_timeout(350)
            if SHOTS: await pg.screenshot(path=SHOTS + "/rot-%s.png" % pk, full_page=True)
        # Kurse tab: Platz-Spalte und Sortierung
        await pg.evaluate("document.querySelectorAll('.filters.per .chip')[2].click()"); await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelectorAll('.tabs .tab')[1].click()"); await pg.wait_for_timeout(400)
        k = await pg.evaluate("[[...document.querySelectorAll('.tbl thead th')].map(x => x.textContent), document.querySelectorAll('.tbl tbody tr').length, [...document.querySelectorAll('.tbl tbody tr')].slice(0,3).map(tr => tr.children[0].textContent)]")
        chk("Kurse-Tabelle: Platz, 6 M, Sortierung nach gewähltem Zeitraum", k[0][0] == "Platz" and "6 M" in k[0] and "3 M ▾" in k[0] and k[1] >= 8, k)
        if SHOTS: await pg.screenshot(path=SHOTS + "/rot-kurse.png", full_page=False)
        await pg.evaluate("document.querySelectorAll('.tabs .tab')[3].click()"); await pg.wait_for_timeout(400)
        f3 = await pg.evaluate("[...document.querySelectorAll('.panel')].map(p => p.textContent.slice(0, 160))")
        await pg.evaluate("document.querySelectorAll('.filters.per .chip')[0].click()"); await pg.wait_for_timeout(400)
        f1 = await pg.evaluate("[document.querySelectorAll('ul.list li').length, [...document.querySelectorAll('.panel')].map(p => p.textContent.slice(0, 120))]")
        await pg.evaluate("document.querySelectorAll('.filters.per .chip')[3].click()"); await pg.wait_for_timeout(400)
        f6 = await pg.evaluate("document.querySelectorAll('ul.list li').length")
        chk("Flüsse nach Zeitraum gefiltert", f1[0] <= f6 and "seit" in f1[1][0], (f1, f6))
        # Lage: weiter 1 Monat, mit Pfeilen
        await pg.evaluate("location.hash = '#lage'"); await pg.wait_for_timeout(700)
        lg = await pg.evaluate("[document.querySelectorAll('a.rk').length, document.querySelector('.rk-h').textContent, document.querySelectorAll('a.rk .rk-p i').length]")
        chk("Lage zeigt Sektoren für 1 Monat mit Platzwechsel", lg[0] >= 8 and "1 M" in lg[1] and lg[2] == lg[0], lg)
        chk("keine Seitenfehler", not errs, errs[:5])
        # mobile
        m = await b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        await m.goto(URL + "index.html#rotation"); await m.wait_for_timeout(1500)
        if SHOTS: await m.screenshot(path=SHOTS + "/rot-mobil.png", full_page=False)
        el = await m.query_selector("a.rk"); await el.scroll_into_view_if_needed(); await m.evaluate("window.scrollBy(0, -140)"); await m.wait_for_timeout(300)
        if SHOTS: await m.screenshot(path=SHOTS + "/rot-mobil-rang.png", full_page=False)
        ov = await m.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
        chk("mobil ohne Querscrollen", not ov)
        await b.close()
    print("ALLE BESTANDEN" if ok else "FEHLER")
asyncio.run(main())

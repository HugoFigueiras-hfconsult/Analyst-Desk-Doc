#!/usr/bin/env python3
# Vorlage: wiederholbarer Bau des Bündels für einen Lauf. Im Scratchpad neben base/, k/, desk/, out/ ablegen.
# Eingang base/ (Kopie von memory/pending/data), Kurse k/prices.json (Zweig kurse), Ausgang desk/data/ und out/plan.json.
# Aufruf: python3 bau.py 2026-11-28T06:35Z   (Zeit mit date -u bestimmen)
import json, os, sys, shutil
S = os.path.dirname(os.path.abspath(__file__)); B = S + '/base/'; O = S + '/desk/data/'
AT = sys.argv[1]; TODAY = AT[:10]
L = lambda n: json.load(open(B + n + '.json', encoding='utf-8'))
people, stm, moves, stories, scen, desk, kb, calls, cal, agent = (L(n) for n in ['people', 'statements', 'moves', 'stories', 'scenarios', 'desk', 'kb', 'calls', 'calendar', 'agent'])
RUN = desk['sweep']['n'] + 1  # gegen Datenbank prüfen: max(sw in stm und tl, run in files) + 1
ST = {s['id']: s for s in stories}; KB = {k['id']: k for k in kb}; P = {p['id'] for p in people}; SC = {s['id']: s for s in scen}
TH = {t for s in stm for t in s.get('th', [])}; IDS = {s['id'] for s in stm}

# ---- Quellen: Schlüssel -> (Name mit Datum, URL); kein Schlüssel darf schon vorhanden sein
SRC = {}
URLS = {v['u']: k for k, v in desk['sources'].items()}  # seit Lauf 15: Schlüssel muss neu sein; eine schon vorhandene URL wird nur gemeldet (laufende Seiten haben mehrere datierte Schlüssel)
for k, (n, u) in SRC.items():
    assert k not in desk['sources'], (k, 'Schlüssel vergeben: vorhandenen nutzen oder umbenennen')
    if u in URLS: print('Hinweis: URL schon unter', URLS[u], 'vorhanden:', k)
    desk['sources'][k] = {'n': n, 'u': u}

# ---- Fork-Ergebnisse (seit Lauf 16): Einträge direkt aus out/fork_<X>.json greifen statt abtippen; Abweichungen ausdrücklich überschreiben
# FK = {x: json.load(open(S + '/out/fork_%s.json' % x, encoding='utf-8')) for x in 'ABC'}
def fe(FK, x, p, d):  # genau ein Eintrag des Forks x für Kopf p am Tag d
    r = [e for e in FK[x]['entries'] if e['p'] == p and e['d'] == d]; assert len(r) == 1, (x, p, d); return r[0]
def pick(e, **kw):  # Felder übernehmen; a, t, lv, src usw. per kw ersetzen (a auf belegte Werte kürzen)
    o = {k: e[k] for k in ('d', 'k', 's', 'a', 'th', 'st', 'ar', 't')}
    if e.get('lv'): o['lv'] = e['lv']
    if e.get('da'): o['da'] = 1
    o.update(kw); return o
# Zählungen (STAT) erst nach dem ersten Lauf des Skripts als Zusicherung eintragen: ersetzte Ereignisse zählen nicht als neu

# ---- Aussagen: Felder wie statements.json, ohne sw
NEW = []
for n in NEW:
    assert n['id'] not in IDS and n['src'] in desk['sources'] and all(t in TH for t in n['th']), n['id']
    assert all(a in desk['assets'] for a in n['a']) and all(a in desk['areas'] for a in n['ar']) and all(x in ST for x in n['st']), n['id']
    assert ('p' in n and n['p'] in P) or n.get('who'), n['id']; assert len(n['t']) <= 700, n['id']
    if 'p' in n: assert not [s for s in stm if s.get('p') == n['p'] and s['d'] == n['d']], (n['id'], 'gleicher Tag')  # je Kopf und Tag ein Eintrag
    n['sw'] = RUN; stm.append(n)
CORR = []  # [[id, sw]] für korrigierte Bestandseinträge (sw = Lauf, oder bisherige sw, wenn das Dokument schon in stm liegt)
DEL = []
def stm_rep(i, old, new):  # Text eines Bestandseintrags ändern: genau eine Fundstelle, danach id in CORR eintragen
    s = [x for x in stm if x['id'] == i][0]; assert s['t'].count(old) == 1, (i, old[:40]); s['t'] = s['t'].replace(old, new); assert len(s['t']) <= 700, i

# ---- Kurse (seit Lauf 14): vor der Übernahme die letzten fünf Balken jeder Reihe gegen base/prices.json vergleichen;
# nach einem Kontraktwechsel überschreibt Yahoo den letzten Balken der Futures-Reihen. Abweichungen nicht flicken, im Text erklären.
def px_diff(alt, neu, n=5):
    ser = lambda p, k: dict(zip(p['cal'][p['s'][k]['cal']][-len(p['s'][k]['c']):], p['s'][k]['c']))
    out = []
    for k in neu['s']:
        a, b = ser(alt, k), ser(neu, k)
        out += [(k, d, a[d], b[d]) for d in sorted(set(a) & set(b))[-n:] if a[d] != b[d]]
    return out
# print(px_diff(json.load(open(B + 'prices.json')), json.load(open(S + '/k/prices.json'))))

# ---- Positionen: 13F ohne per und d, alles andere mit per und Handelstag d
def mv_find(p, tk, d=None):
    r = [m for m in moves if m['p'] == p and m['tk'] == tk and (d is None or m.get('d') == d)]; assert len(r) == 1, (p, tk, d, len(r)); return r[0]
MV = []
for x in MV:
    assert x['p'] in P and x['sec'] in desk['areas'] and x['src'] in desk['sources']
    assert not [m for m in moves if m['p'] == x['p'] and m['tk'] == x['tk'] and m.get('d') == x.get('d')], (x['p'], x['tk'])
    moves.append(x)

# ---- Stories: Ereignis anhängen, Quellen ergänzen, Zusammenfassung nur mit geprüftem Anfang ersetzen
def tl(sid, d, t):
    s = ST[sid]; assert not [e for e in s['tl'] if e['d'] == d and e['t'] == t]
    s['tl'].append({'d': d, 't': t}); s['tl'].sort(key=lambda e: e['d'])
def src(sid, *keys):
    for k in keys:
        assert k in desk['sources'], k
        if k not in ST[sid]['src']: ST[sid]['src'].append(k)
def setsum(sid, start, new):
    assert ST[sid]['sum'].startswith(start), (sid, ST[sid]['sum'][:60]); ST[sid]['sum'] = new
def rep(sid, old, new):  # einzelnen Satz der Zusammenfassung ersetzen: genau eine Fundstelle
    assert ST[sid]['sum'].count(old) == 1, (sid, old[:50]); ST[sid]['sum'] = ST[sid]['sum'].replace(old, new)
# Stories ohne px (fed, capex, rot, spx27, gold): kpi, sub und lv.now von Hand, je mit assert auf den alten Wert
# Seit Lauf 17: Vorschau-Ereignisse des Vortags durch das Ergebnis ersetzen statt ein zweites anzuhängen; Textvorlagen nie mit %-Formatierung füllen
# (deutsche Texte enthalten Prozentzeichen): .format oder Verkettung nehmen.
def tl_rep(sid, d, start, t):
    r = [e for e in ST[sid]['tl'] if e['d'] == d and e['t'].startswith(start)]; assert len(r) == 1, (sid, d, start); r[0]['t'] = t
de = lambda x, n=1: (('+' if x >= 0 else '−') + ('%.' + str(n) + 'f') % abs(x)).replace('.', ',') + ' %'  # Prozentzahl in deutscher Schreibweise
# Seit Lauf 18: Tagesänderung aus der Kursreihe und Zahlwörter aus den Daten (nie von Hand zählen); PXN = json.load(open(S + '/k/prices.json'))
# ser = lambda p, k: dict(zip(p['cal'][p['s'][k]['cal']][-len(p['s'][k]['c']):], p['s'][k]['c']))
# def last2(k): b = ser(PXN, k); ds = sorted(b); return b[ds[-2]], b[ds[-1]], ds[-2], ds[-1]
# def chg(k): a, b, d0, d1 = last2(k); return (b / a - 1) * 100
zahlwort = lambda n: {0: 'Kein', 1: 'Einer', 2: 'Zwei', 3: 'Drei', 4: 'Vier', 5: 'Fünf', 6: 'Sechs', 7: 'Sieben', 8: 'Acht', 9: 'Neun', 10: 'Zehn', 11: 'Elf'}[n]

# ---- Kalender: vorhandenen Termin eindeutig greifen, neue anhängen, älter als 14 Tage entfernen
def cal_one(d, start):
    r = [c for c in cal if c['d'] == d and c['t'].startswith(start)]; assert len(r) == 1, (d, start, len(r)); return r[0]
def cal_set(d, start, **kw):  # vorhandenen Termin mit dem Ergebnis überschreiben (t, src, tm)
    c = cal_one(d, start); c.update(kw); assert c['src'] in desk['sources']
CAL = []
for x in CAL:
    assert x['src'] in desk['sources'] and all(a in desk['assets'] for a in x.get('aff', [])); cal.append(x)
cal.sort(key=lambda c: c['d'])

# ---- Wissensbank: open je Leitfigur neu fassen, Thesen vorn einfügen (höchstens 5, neueste zuerst)
def th_add(i, d, t):  # seit Lauf 17: mehrere Thesen je Kopf; open der Leitfiguren direkt aus FK[x]['open'] der Forks übernehmen
    th = KB[i].setdefault('th', []); th.insert(0, {'d': d, 't': t}); th.sort(key=lambda x: x['d'], reverse=True); del th[5:]
OPEN = {}; THN = {}
for i, t in OPEN.items(): KB[i]['open'] = t
for i, (d, t) in THN.items():
    th = KB[i].setdefault('th', []); th.insert(0, {'d': d, 't': t}); th.sort(key=lambda x: x['d'], reverse=True); del th[5:]
    assert {'d': d, 't': t} in th, i

# ---- Desk und Agent: asOf, pxAsOf, read, sweep, sweeps, flows (höchstens 12), snapshot; agent.log und agent.offen
def oset(i, start, new):  # seit Lauf 18: Punkt in agent.offen nur nach geprüftem Anfang ersetzen
    assert agent['offen'][i].startswith(start), (i, agent['offen'][i][:40]); agent['offen'][i] = new
desk['asOf'] = TODAY
# desk['pxAsOf'] = ...; desk['read'] = ...; desk['sweep'] = {'n': RUN, 'last': TODAY, 'at': AT, 'label': ...}; desk['sweeps'].append({...})

# ---- Schreiben im Dateiformat des Repos (Einrückung 0; desk einzeilig; prices unverändert aus dem Zweig kurse)
os.makedirs(O, exist_ok=True)
def W(n, o, one=False):
    with open(O + n + '.json', 'w', encoding='utf-8') as fh: fh.write(json.dumps(o, ensure_ascii=False) if one else json.dumps(o, ensure_ascii=False, indent=0))
for n, o in [('statements', stm), ('moves', moves), ('calls', calls), ('calendar', cal), ('kb', kb), ('people', people), ('stories', stories), ('scenarios', scen), ('agent', agent)]: W(n, o)
W('desk', desk, one=True); shutil.copyfile(S + '/k/prices.json', O + 'prices.json')
json.dump({'new': [n['id'] for n in NEW], 'corr': CORR, 'del': DEL, 'at': AT}, open(S + '/out/plan.json', 'w'))
print('Aussagen', len(stm), 'Positionen', len(moves), 'Calls', len(calls), 'Termine', len(cal), 'tl', {s['id']: len(s['tl']) for s in stories})

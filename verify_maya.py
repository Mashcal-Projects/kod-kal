#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import asyncio, pathlib
from playwright.async_api import async_playwright
URL=pathlib.Path('/home/linux-pc/apps/maya-strategic-planning-agent/maya_agent.html').as_uri()
CHECKS=[
 ('מי את',                       lambda r:'נוֹי' in r['body'],                              'persona'),
 ('היי מה שלומך',                lambda r:r.get('options') and r['conf']=='high',           'greeting+chips'),
 ('כמה תושבים בהוד השרון',       lambda r:'66,644' in r['body'],                            'pop base'),
 ('מה הצפי לגידול',              lambda r:'90,000' in r['body'],                            'forecast'),
 ('ספרי לי על מתחם נוף ירקון',   lambda r:'23,159' in r['body'] and '8,271' in r['body'],   'nof yarkon'),
 ('פרוגרמת מוסדות',             lambda r:'333.5' in r['body'] and '103' in r['body'],      'facility matrix'),
 ('מה תוכנית העבודה',            lambda r:'T3' in r['body'],                                'work plan'),
 ('מה הפער הקריטי',              lambda r:'מצאי' in r['body'],                              'gap'),
 ('הנריאטה סאלד',               lambda r:'216' in r['body'],                               'henrietta'),
 ('מאיפה מושכים נתונים',         lambda r:'iplan' in r['body'] or 'Planer' in r['body'],    'sources'),
 ('תחשב לי מתחם של 1500 יחידות דיור', lambda r:'4,800' in r['body'] and 'תושבים' in r['body'],'compute compound'),
 ('בלה בלה זזז קוונטים',         lambda r:r.get('clarify')==True and r['options'],          'clarify'),
]
async def main():
    errors=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.on('console',lambda m:errors.append('console:'+m.text) if m.type=='error' else None)
        await pg.goto(URL); await pg.wait_for_timeout(2500)
        name=await pg.eval_on_selector('.wa-header .nm','e=>e.textContent')
        hdr=await pg.eval_on_selector('.wa-header','e=>getComputedStyle(e).backgroundColor')
        print(f'header name={name!r} color={hdr}')
        ok=0
        for q,test,desc in CHECKS:
            r=await pg.evaluate('(q)=>resolve(q)',q)
            try: passed=bool(test(r))
            except Exception as ex: passed=False; r={'body':f'<ERR {ex}>','conf':'?'}
            print(('  OK  ' if passed else '  XX FAIL ')+f'[{desc}] «{q}» conf={r.get("conf")} :: {str(r.get("body",""))[:50]}')
            ok+=passed
        await b.close()
    print(f'\npageerrors={len(errors)}'); [print('  !',e) for e in errors[:6]]
    print(f'passed {ok}/{len(CHECKS)}'); print('RESULT:', 'PASS' if ok==len(CHECKS) and not errors else 'NEEDS-FIX')
asyncio.run(main())

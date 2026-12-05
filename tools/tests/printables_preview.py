"""Headless check (Playwright + Chrome). Run from anywhere: python3 tools/tests/printables_preview.py"""
import os
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
import pathlib;INDEX=(pathlib.Path(__file__).resolve().parents[2]/'web'/'index.html').as_uri()
import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    pg=await b.new_page(viewport={'width':900,'height':1200});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script("localStorage.setItem('bright-steps-v1',JSON.stringify({letters:{level:2,mastered:2},words:{level:1},numbers:{level:2},math:{level:3}}));localStorage.setItem('bright-steps-name','Maya')")
    await pg.add_init_script("localStorage.setItem('bright-steps-welcome','1');localStorage.setItem('bright-steps-warmup','0')");await pg.goto(INDEX)
    await pg.click('#gate');q=await pg.inner_text('.gatebox p');x,y=[int(v) for v in q.replace('What is','').replace('?','').split('×')]
    await pg.click(f'.gatebox [data-v="{x*y}"]');await pg.click('#pbtn');await pg.wait_for_timeout(400)
    for i in range(8):
      await pg.click(f'#ptypes [data-i="{i}"]');await pg.wait_for_timeout(300)
      el=await pg.query_selector('#pprev .sheet');await el.screenshot(path=f'/tmp/sh{i}.png')
    # print rendering of the last sheet to PDF
    await pg.click('#ptypes [data-i="0"]');await pg.evaluate("document.getElementById('pprint').click()")
    await pg.emulate_media(media='print');await pg.pdf(path='/tmp/sheet.pdf',format='Letter',print_background=True)
    print('errs',errs);await b.close()
asyncio.run(main())

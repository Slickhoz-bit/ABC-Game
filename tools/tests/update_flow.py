"""Headless check (Playwright + Chrome). Run from anywhere: python3 tools/tests/update_flow.py"""
import os
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
import pathlib;INDEX=(pathlib.Path(__file__).resolve().parents[2]/'web'/'index.html').as_uri()
import asyncio
from playwright.async_api import async_playwright
STUB="""window.__calls=[];window.AndroidTTS={speak:(t,r,id)=>setTimeout(()=>__ttsDone(id),5),stop:()=>{},appVersion:()=>11,
checkForUpdate:()=>{__calls.push('check');setTimeout(()=>__updateInfo({ok:true,latest:12,current:11,url:'https://github.com/Slickhoz-bit/ABC-Game/releases/download/build-12/BrightSteps.apk'}),200)},
installUpdate:u=>{__calls.push('install '+u);setTimeout(()=>__updateState({state:'installing'}),700)},updateProgress:()=>42,openReleasesPage:()=>__calls.push('page')};"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=CHROME)
    pg=await b.new_page(viewport={'width':393,'height':851});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script(STUB);await pg.add_init_script("localStorage.setItem('bright-steps-welcome','1');localStorage.setItem('bright-steps-warmup','0')");await pg.goto(INDEX);await pg.wait_for_timeout(2200)
    print('home button:',await pg.inner_text('#gate'))
    await pg.click('#gate');q=await pg.inner_text('.gatebox p');x,y=[int(v) for v in q.replace('What is','').replace('?','').split('×')]
    await pg.click(f'.gatebox [data-v="{x*y}"]');await pg.wait_for_timeout(300)
    print('grown-ups:',await pg.inner_text('#upd'),'| buttons:',await pg.inner_text('#updbtns'))
    await pg.click('[data-u=install]');await pg.wait_for_timeout(600);print('after tap:',await pg.inner_text('#upd'))
    await pg.wait_for_timeout(500);print('then:',await pg.inner_text('#upd'))
    await pg.screenshot(path='/tmp/v_upd.png',full_page=True)
    print('calls',await pg.evaluate('__calls'),'errs',errs);await b.close()
    # browser (no Android): section hidden
    b=await p.chromium.launch(executable_path=CHROME);pg=await b.new_page();await pg.add_init_script("localStorage.setItem('bright-steps-welcome','1');localStorage.setItem('bright-steps-warmup','0')");await pg.goto(INDEX)
    await pg.click('#gate');q=await pg.inner_text('.gatebox p');x,y=[int(v) for v in q.replace('What is','').replace('?','').split('×')]
    await pg.click(f'.gatebox [data-v="{x*y}"]');print('web version has update section:',bool(await pg.query_selector('#upd')));await b.close()
asyncio.run(main())

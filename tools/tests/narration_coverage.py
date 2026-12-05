"""Headless check (Playwright + Chrome). Run from anywhere: python3 tools/tests/narration_coverage.py"""
import os
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
import pathlib;INDEX=(pathlib.Path(__file__).resolve().parents[2]/'web'/'index.html').as_uri()
import asyncio,json,re,random
from playwright.async_api import async_playwright
STUB="window.__said=[];window.AndroidTTS={speak:(t,r,id)=>{__said.push(t);setTimeout(()=>__ttsDone(id),3)},stop:()=>{}};HTMLMediaElement.prototype.play=function(){setTimeout(()=>this.onended&&this.onended(),3);return Promise.resolve()};"
async def run(p,act,level):
  b=await p.chromium.launch(executable_path=CHROME);pg=await b.new_page(viewport={'width':393,'height':851})
  prog={act:{'level':level,'mastered':level,'intro':list('satpinmdgockeurhbfljvwxyzq')[:4*level]}}
  await pg.add_init_script(STUB+f"localStorage.setItem('bright-steps-v1',JSON.stringify({json.dumps(prog)}))")
  await pg.add_init_script("localStorage.setItem('bright-steps-welcome','1');localStorage.setItem('bright-steps-warmup','0')");await pg.goto(INDEX);await pg.click('[data-e=k]');await pg.click(f'[data-k={act}]')
  for i in range(120):
    await pg.wait_for_timeout(60)
    for sel in ['.tile.hint','#nx','#ok','#roll','.cell.next','.choice:not(.wrong)','.tile','#pa']:
      els=[e for e in await pg.query_selector_all(sel) if await e.is_visible()]
      if els:
        try: await random.choice(els).click(timeout=800)
        except Exception: pass
        break
  said=await pg.evaluate('__said');await b.close();return said
async def main():
  allsaid=[]
  async with async_playwright() as p:
    for act,l in [('letters',0),('letters',3),('words',0),('words',5),('numbers',2),('numbers',4),('math',0),('math',3),('math',5)]:
      allsaid+=await run(p,act,l)
  sent=set(json.load(open(pathlib.Path(__file__).resolve().parents[1]/'audio'/'sentences.json')))
  slot=re.compile(r'^(\d+) and (\d+) more is (\d+)\.$')
  miss=set();tot=0;hit=0
  for t in allsaid:
    t=re.sub(r'\s+',' ',t.replace('’',"'")).strip()
    for sn in [x for x in re.split(r'(?<=[.!?])\s+',t) if x]:
      tot+=1
      if sn in sent or slot.match(sn): hit+=1
      else: miss.add(sn)
  print('device-voice strings seen',len(allsaid),'sentences',tot,'covered',hit);print('MISSING:',sorted(miss)[:40])
asyncio.run(main())

"""Render Bright Steps narration with Kokoro-82M (voice af_heart, speed 0.95) as Ogg Opus clips.
See HANDOVER.md > "Narration". Usage (from an empty work folder, needs ffmpeg + pip kokoro-onnx soundfile):
  KOKORO_DIR=/path/with/kokoro.onnx+voices.bin python3 render_narration.py PART NPARTS
Writes voice/*.ogg and manifest_PART.json; resumes if interrupted. Merge the manifests into web/voice/manifest.js."""
import sys, os, re, json, hashlib, subprocess, numpy as np, soundfile as sf
os.environ.setdefault('OMP_NUM_THREADS','1')
import onnxruntime as ort
from kokoro_onnx import Kokoro
PART,N=int(sys.argv[1]),int(sys.argv[2])
KD=os.environ.get('KOKORO_DIR','.')
os.makedirs('voice',exist_ok=True)
SR=24000;V='af_heart';SP=0.95
opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession(os.path.join(KD,'kokoro.onnx'),opts),os.path.join(KD,'voices.bin')) if hasattr(Kokoro,'from_session') else Kokoro(os.path.join(KD,'kokoro.onnx'),os.path.join(KD,'voices.bin'))
def syn(t): a,_=k.create(t,voice=V,speed=SP);return a.astype(np.float32)
def trim(a,th=0.02,pad=0.02):
    e=np.abs(a);i=np.where(e>e.max()*th)[0];p=int(pad*SR);return a[max(0,i[0]-p):i[-1]+p] if len(i) else a
def fade(a,ms=8):
    n=int(ms*SR/1000);a=a.copy();a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n);return a
def norm(a,target=-20.0):
    r=np.sqrt(np.mean(a[np.abs(a)>0.01*np.abs(a).max()]**2));return np.clip(a*(10**(target/20)/max(r,1e-6)),-1,1)
def rms_frames(a,hop=120): return np.array([np.sqrt(np.mean(a[i:i+hop]**2)) for i in range(0,len(a)-hop,hop)])
def number_mid(n):
    # '<n> cats are here.' cut at the silent closure of the k in "cats": a number with level, continuing pitch
    d=len(trim(syn(f'{n}.')));c=trim(syn(f'{n} cats are here.'),pad=0);e=rms_frames(c);thr=e.max()*0.06;hop=120
    lo,hi=int(0.8*d/hop),int(1.3*d/hop);best=None;run=0
    for i in range(lo,min(hi,len(e))):
        if e[i]<thr:
            run+=1
            if best is None or run>best[1]: best=(i-run+1,run)
        else: run=0
    return fade(c[:(best[0]+1)*hop if best else d])
def save(key,a):
    name=hashlib.sha1(f'{V}|{SP}|{key}'.encode()).hexdigest()[:12]+'.ogg'
    sf.write(f'/tmp/r{PART}.wav',a,SR,subtype='PCM_16')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'/tmp/r{PART}.wav','-c:a','libopus','-b:a','24k','-ac','1',f'voice/{name}'],check=True)
    return {'f':name,'d':round(len(a)/SR,2)}
sent=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sentences.json')))
SLOT=re.compile(r'^(\d+) and (\d+) more is (\d+)\.$')
jobs=[('s',t) for t in sent if not SLOT.match(t)]
jobs+=[('mid',str(n)) for n in range(1,101)]+[('amis',str(m)) for m in range(1,13)]
jobs=jobs[PART::N]
man=json.load(open(f'manifest_{PART}.json')) if os.path.exists(f'manifest_{PART}.json') else {}
def fname(key): return hashlib.sha1(f'{V}|{SP}|{key}'.encode()).hexdigest()[:12]+'.ogg'
def mkey(kind,t): return t if kind=='s' else ('#mid:'+t if kind=='mid' else '#and_more_is:'+t)
def hkey(kind,t): return t if kind=='s' else ('#mid:'+t if kind=='mid' else '#amis:'+t)
def dur(p):
    r=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True);return round(float(r.stdout.strip() or 0),2)
# resume: keep clips already on disk
for kind,t in jobs:
    mk=mkey(kind,t)
    if mk not in man and os.path.exists('voice/'+fname(hkey(kind,t))): man[mk]={"f":fname(hkey(kind,t)),'d':dur('voice/'+fname(hkey(kind,t)))}
jobs=[(kind,t) for kind,t in jobs if mkey(kind,t) not in man]
print('resuming',PART,'remaining',len(jobs),flush=True)
for i,(kind,t) in enumerate(jobs):
    try:
        if kind=='s': man[t]=save(t,norm(fade(trim(syn(t)))))
        elif kind=='mid': man['#mid:'+t]=save('#mid:'+t,norm(number_mid(int(t))))
        else: man['#and_more_is:'+t]=save('#amis:'+t,norm(fade(trim(syn(f'and {t} more is')))))
    except Exception as e: print('FAIL',kind,t,e,flush=True)
    if i%50==0: print(PART,i,len(jobs),flush=True);json.dump(man,open(f'manifest_{PART}.json','w'))
json.dump(man,open(f'manifest_{PART}.json','w'));print('DONE',PART,len(man),flush=True)

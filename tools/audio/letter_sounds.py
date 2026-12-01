"""Rebuild the letter sounds and letter names embedded in web/index.html (CLIPS a..z and n:a..n:z).

Sources (clone both first, see HANDOVER.md > "Audio sources and licenses"):
  FTM   = github.com/curiouslearning/ftm-languagepacks   -> USENGLISH/sounds/letters/{a..z}.WAV, qu.WAV  (CC BY / BSD-2)
  PHOEN = github.com/XPRIZE/GLEXP-Common-Audio          -> letters/en_us/s-phoneme.ogg, {a..z}-name.ogg (CC BY-SA 3.0)

Usage:
  python3 tools/audio/letter_sounds.py FTM_REPO PHOEN_REPO [--write]
Without --write it only prints what it would change. Needs numpy, scipy, soundfile, ffmpeg.

What it does (matches what ships in build 16):
  * letter sounds: FTM recordings used as recorded (silence trimmed, 6 ms fades, peak 0.89, 22,050 Hz mono)
  * s: Phoenicia's /s/ (FTM's is closer to white noise), filtered and set 14 dB below the vowels
  * f, h, x: FTM recordings with background hiss removed (expander) and set to natural levels below the vowels
  * letter names: Phoenicia recordings, trimmed, peak 0.89
"""
import base64, io, json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_fricative import treat, active_rms_db

SR = 22050
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(ROOT, 'web', 'index.html')


def load(path):
    """Any audio file -> mono float array at 44.1 kHz."""
    with tempfile.NamedTemporaryFile(suffix='.wav') as t:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', '44100', t.name], check=True)
        a, _ = sf.read(t.name)
    return a


def as_recorded(a, thr=.02):
    pk = np.abs(a).max(); i = np.where(np.abs(a) > pk * thr)[0]
    a = a[max(0, i[0] - 441):min(len(a), i[-1] + 1323)].copy()
    a = resample_poly(a, 1, 2); f = int(.006 * SR)
    a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return a / np.abs(a).max() * 0.89


def pad(a):
    return np.concatenate([np.zeros(220), a, np.zeros(1100)])


def data_uri(a):
    b = io.BytesIO(); sf.write(b, pad(a), SR, format='WAV', subtype='PCM_16')
    return 'data:audio/wav;base64,' + base64.b64encode(b.getvalue()).decode()


def main(ftm, phoen, write):
    L = os.path.join(ftm, 'USENGLISH', 'sounds', 'letters')
    P = os.path.join(phoen, 'letters', 'en_us')
    clips = {}
    for c in 'abcdefghijklmnopqrstuvwxyz':
        if c in 'sfhx':
            continue
        clips[c] = as_recorded(load(os.path.join(L, ('qu' if c == 'q' else c) + '.WAV')))
    ref = float(np.median([active_rms_db(clips[v]) for v in 'aeiou']))   # vowel loudness, dBFS
    with tempfile.TemporaryDirectory() as d:
        def tr(src, **kw):
            out = os.path.join(d, 'o.wav'); treat(src, out, ref, **kw); return sf.read(out)[0]
        clips['s'] = tr(os.path.join(P, 's-phoneme.ogg'), hp=2500, expand=False)
        clips['f'] = tr(os.path.join(L, 'f.WAV'), rel_db=-15, hp=1500, lp=9500, expand=True, max_dur=0.45, fade_in=0.03, fade_out=0.06)
        clips['h'] = tr(os.path.join(L, 'h.WAV'), rel_db=-13, hp=200, lp=None, expand=True, max_dur=0.45, fade_in=0.01, fade_out=0.06)
        clips['x'] = tr(os.path.join(L, 'x.WAV'), rel_db=-12, hp=150, lp=9500, expand=True, max_dur=0.6, fade_in=0.005, fade_out=0.06)
    for c in 'abcdefghijklmnopqrstuvwxyz':
        clips['n:' + c] = as_recorded(load(os.path.join(P, c + '-name.ogg')), thr=.03)
    for k, a in clips.items():
        print(f'{k:4s} {len(a)/SR:.2f}s  peak {np.abs(a).max():.2f}')
    if not write:
        print('\n(dry run: add --write to update web/index.html)'); return
    s = open(INDEX, encoding='utf-8').read()
    i = s.index('const CLIPS=') + len('const CLIPS='); j = s.index(';\n', i)
    cur = json.loads(s[i:j]); cur.update({k: data_uri(a) for k, a in clips.items()})
    open(INDEX, 'w', encoding='utf-8').write(s[:i] + json.dumps(cur) + s[j:])
    print('updated', INDEX)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 2:
        sys.exit(__doc__)
    main(args[0], args[1], '--write' in sys.argv)

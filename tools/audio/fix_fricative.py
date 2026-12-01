"""Gentle fricative treatment for letter-sound clips -> 22,050 Hz mono 16-bit WAV."""
import numpy as np, soundfile as sf, scipy.signal as ss
from math import gcd
SR = 22050

def frame_rms(x, n):
    k = len(x) // n
    return np.sqrt((x[:k*n].reshape(k, n)**2).mean(1) + 1e-20)

def active_rms_db(x, sr=SR):
    f = frame_rms(x, int(sr*.01)); fl = np.percentile(f, 10)
    thr = max(f.max()*10**(-30/20), min(fl*4, f.max()*.3))
    return 20*np.log10(np.sqrt((f[f > thr]**2).mean()))

def treat(src, dst, vowel_ref_db, rel_db=-14.0, hp=3000, lp=9500,
          expand=True, max_dur=0.45, fade_in=0.04, fade_out=0.08):
    x, sr = sf.read(src, always_2d=True); x = x.mean(1)
    g = gcd(sr, SR); x = ss.resample_poly(x, SR//g, sr//g)          # anti-aliased SRC
    if hp: x = ss.sosfiltfilt(ss.butter(4, hp, 'highpass', fs=SR, output='sos'), x)
    if lp: x = ss.sosfiltfilt(ss.butter(2, lp, 'lowpass', fs=SR, output='sos'), x)
    n = int(SR*.01); f = frame_rms(x, n); floor = np.percentile(f, 10)
    if expand:  # downward expander: frames near the noise floor pulled down up to 18 dB
        gdb = np.clip(20*np.log10(f/(floor*3)), -18, 0)
        gdb = np.convolve(gdb, np.hanning(5)/np.hanning(5).sum(), 'same')
        gain = np.interp(np.arange(len(x)), np.arange(len(f))*n + n/2, 10**(gdb/20))
        x = x*gain; f = frame_rms(x, n)
    on = np.flatnonzero(f > f.max()*10**(-30/20))                   # trim to sound
    a = max(on[0]*n - int(.01*SR), 0); b = min((on[-1]+1)*n + int(.02*SR), len(x))
    x = x[a:min(b, a + int(max_dur*SR))]
    fi, fo = int(fade_in*SR), int(fade_out*SR)                       # raised-cosine fades
    x[:fi] *= 0.5 - 0.5*np.cos(np.pi*np.arange(fi)/fi)
    x[-fo:] *= 0.5 + 0.5*np.cos(np.pi*np.arange(fo)/fo)
    x *= 10**((vowel_ref_db + rel_db - active_rms_db(x))/20)          # level vs vowels
    assert np.abs(x).max() < 0.99
    sf.write(dst, x, SR, subtype='PCM_16')
    return x


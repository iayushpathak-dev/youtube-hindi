import numpy as np, scipy.io.wavfile as w
SR=48000
def L(n):
    sr,x=w.read(n); return x.astype(np.float32)/32768
def rms(x): return 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
dlg=L('dlg.wav'); T=47.6
out=np.zeros(int(T*SR),np.float32); out[:len(dlg)]+=dlg
def fade(x,fi,fo):
    x=x.copy()
    if fi: n=int(fi*SR); x[:n]*=np.linspace(0,1,n)
    if fo: n=min(len(x),int(fo*SR)); x[-n:]*=np.linspace(1,0,n)
    return x
def put(buf,x,t):
    i=int(t*SR); e=min(len(buf),i+len(x)); buf[i:e]+=x[:e-i]
def sfx(n,t,target,maxlen=None,fo=0.05):
    x=L(f'kw2/{n}.wav')
    if maxlen: x=x[:int(maxlen*SR)]
    x=fade(x,0.002,fo); g=min(10**((target-rms(x))/20), 10**(-6/20)/(np.abs(x).max()+1e-9)); x=x*g
    put(out,x,t)
# music bus
mus=np.zeros_like(out)
def music(n,t,target,fi=0.3,fo=0.6,cut=None):
    x=L(f'kw2/{n}.wav')
    if cut: x=x[:int(cut*SR)]
    x=fade(x,fi,fo)*10**((target-rms(x))/20); put(mus,x,t)
music('music_playful',0.0,-24,fi=0.15,fo=0.7,cut=15.9)
music('music_sneaky',18.3,-25,fi=0.8,fo=0.04,cut=14.0)   # ends hard at 32.3 = record scratch
music('music_outro',41.25,-21,fi=0.02,fo=1.0)
# ducking: -9 dB under speech, smooth
env=np.abs(dlg); k=int(0.06*SR); env=np.convolve(env,np.ones(k)/k,'same')
env=np.concatenate([env,np.zeros(len(out)-len(env))])
target=np.where(env>0.015,10**(-9/20),1.0)
from scipy.signal import lfilter
a=np.exp(-1/(0.10*SR)); g=lfilter([1-a],[1,-a],target).astype(np.float32)
out+=mus*g
# SFX
sfx('phone_vibrate',12.95,-31)
sfx('whoosh_time',15.35,-24)
sfx('clock_tick',15.75,-27)
sfx('angry_steps',16.95,-25)
sfx('gulp',20.1,-21)
sfx('heartbeat',25.9,-25)
sfx('riser',26.2,-27)
sfx('drama_hit',27.84,-19,fo=0.4)
sfx('record_scratch',32.28,-18)
sfx('crickets',32.55,-31,maxlen=0.85,fo=0.3)
sfx('sting',35.55,-21)
sfx('chappal_whoosh',36.9,-21)
sfx('chappal_slap',37.38,-17)
old=L('kw/slap.wav'); old=old*min(10**((-20-rms(old))/20),10**(-8/20)/np.abs(old).max()); put(out,old,37.38)   # layer for punch
sfx('sad_trombone',39.15,-24,fo=0.6)
pk=np.max(np.abs(out)); out=out/pk*0.92
w.write('mix2.wav',SR,(out*32767).astype(np.int16))
print('peak before norm',round(20*np.log10(pk),1))

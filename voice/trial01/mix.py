import numpy as np, scipy.io.wavfile as w
SR=48000
def L(n):
    sr,x=w.read(n); x=x.astype(np.float32)/32768; return x
dlg=L('dlg.wav'); T=len(dlg)/SR+1.2
out=np.zeros(int(T*SR),np.float32); out[:len(dlg)]+=dlg
def db(v): return 10**(v/20)
def place(name,t,gain=0,fade_in=0,fade_out=0,maxlen=None):
    x=L('kw/'+name+'.wav').copy()
    if maxlen: x=x[:int(maxlen*SR)]
    if fade_in: n=int(fade_in*SR); x[:n]*=np.linspace(0,1,n)
    if fade_out: n=int(fade_out*SR); x[-n:]*=np.linspace(1,0,n)
    i=int(t*SR); e=min(len(out),i+len(x)); out[i:e]+=x[:e-i]*db(gain)
# --- music beds (built separately for ducking)
mus=np.zeros_like(out)
def mplace(name,t,dur,gain,fi=0.3,fo=0.8,offset=0):
    x=L('kw/'+name+'.wav'); x=x[int(offset*SR):int((offset+dur)*SR)].copy()
    n=int(fi*SR); x[:n]*=np.linspace(0,1,n); n=int(fo*SR); x[-n:]*=np.linspace(1,0,n)
    i=int(t*SR); mus[i:i+len(x)]+=x*db(gain)
mplace('chill_bounce',0.0,15.6,-14,fi=0.2,fo=0.6)     # intro bed under narrator + first exchange
mplace('sneaky',17.0,8.8,-15,fi=0.4,fo=0.5)           # after "do ghante baad", up to "dikha ghadi"
mplace('chill_bounce',39.2,3.6,-13,fi=0.05,fo=1.2,offset=2)  # outro sting
# duck music under dialogue
env=np.abs(dlg); k=int(0.05*SR)
env=np.convolve(env,np.ones(k)/k,'same'); env=np.concatenate([env,np.zeros(len(out)-len(env))])
duck=np.where(env>0.02,db(-7),1.0).astype(np.float32)
a=np.exp(-1/(0.12*SR)); g=np.empty_like(duck); s=1.0
for i in range(len(duck)): s=a*s+(1-a)*duck[i]; g[i]=s
out+=mus*g
# --- SFX on beats
place('phone_vibrate',13.0,-14)          # Bablu busy on phone: "aaya mummy..."
place('whoosh',15.45,-8)                  # time-skip
place('tick_tock',15.75,-10)              # "do ghante baad"
place('anger_pulse',17.2,-10)             # mummy angry
place('sweat_drop',20.25,-8)              # nervous laugh
place('heartbeat',25.95,-9)               # dikha / nahi showdown
place('tension_riser',27.1,-10)
place('dramatic_hit',27.85,-9,fade_out=0.4)   # the scream "dikha!!"
place('record_scratch',32.3,-5)           # after the confession -> everything stops
place('crickets',32.55,-16,fade_out=0.4,maxlen=0.9)  # awkward silence in the pause
place('shock_sting',35.6,-11)             # "chappal..." punch
place('chappal_throw',37.05,-4)
place('slap',37.42,-3)
place('boing',39.05,-10)
place('sad_trombone',39.4,-17,fade_out=0.8)
out=out/ max(1e-6,np.max(np.abs(out)))*0.9
w.write('mix.wav',SR,(out*32767).astype(np.int16))

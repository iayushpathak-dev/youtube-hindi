import numpy as np, scipy.io.wavfile as w, re, subprocess, json
sr,x=w.read('dlg.wav'); x=x.astype(np.float32)/32768
out=subprocess.run(['ffmpeg','-hide_banner','-i','dlg.wav','-af','silencedetect=noise=-40dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
st=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',out)]
segs=[]; prev=0.0
for s,e in zip(st,en):
    if s-prev>0.08: segs.append((prev,s))
    prev=e
if len(x)/sr-prev>0.08: segs.append((prev,len(x)/sr))
def f0(a,b):
    fs=[];win=int(sr*.04);hop=int(sr*.01)
    for i in range(int(a*sr),int(b*sr)-win-sr//60,hop):
        s=x[i:i+win]-x[i:i+win].mean(); 
        if np.mean(s**2)<1e-4: continue
        ac=np.correlate(s,s,'full')[win-1:]; lo,hi=int(sr/550),int(sr/70)
        l=lo+np.argmax(ac[lo:hi])
        if ac[l]/(ac[0]+1e-9)>0.55: fs.append(sr/l)
    return float(np.median(fs)) if fs else 0, len(fs)
rows=[]
for a,b in segs:
    m,n=f0(a,b); rms=20*np.log10(np.sqrt(np.mean(x[int(a*sr):int(b*sr)]**2))+1e-9)
    rows.append((round(a,2),round(b,2),round(m),n,round(rms,1)))
for r in rows: print(r)

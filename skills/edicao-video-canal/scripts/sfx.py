import numpy as np, wave, scipy.signal as ss
SR=44100; rng=np.random.default_rng(3)
def save(name,x):
    x=x/np.abs(x).max()*0.9; st=np.stack([x,x],1)
    with wave.open(f'audio/{name}.wav','wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes())
# whoosh: band-passed noise sweeping up then down
n=int(SR*0.7); t=np.arange(n)/SR; x=rng.standard_normal(n); y=np.zeros(n)
env=np.sin(np.pi*t/0.7)**2
for i in range(0,n,512):
    fc=400+2600*np.sin(np.pi*(i/n))
    b,a=ss.butter(2,[fc*0.6/(SR/2),min(fc*1.6/(SR/2),.99)],'band'); y[i:i+512]=ss.lfilter(b,a,x[i:i+512])
save('whoosh',y*env)
# pop: soft sine blip with pitch drop
n=int(SR*0.18); t=np.arange(n)/SR; f=900*np.exp(-t*18)+300
save('pop',np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)*(1-np.exp(-t*2000)))
# chime: bell partials
n=int(SR*2.5); t=np.arange(n)/SR
save('chime',sum(a*np.sin(2*np.pi*1318.5*k*t)*np.exp(-t*(1.5+k)) for k,a in [(1,1),(2.01,.5),(2.76,.3),(5.4,.12)])*(1-np.exp(-t*800)))
# soft swell (riser) for transitions into verse screens
n=int(SR*1.2); t=np.arange(n)/SR; x=rng.standard_normal(n); b,a=ss.butter(2,1500/(SR/2)); x=ss.lfilter(b,a,x)
save('swell',x*(t/1.2)**2*np.exp(-np.maximum(0,t-1.1)*40))
print('ok')

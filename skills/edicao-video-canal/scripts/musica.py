import numpy as np, wave
SR=44100; DUR=380.0; BPM=68; beat=60/BPM
rng=np.random.default_rng(7)
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
def mtof(m): return 440*2**((m-69)/12)
def piano(m,dur,vel):
    n=int(SR*min(dur+2.5,6)); t=np.arange(n)/SR; f=mtof(m)
    env=np.exp(-t*(1.2+f/900))*(1-np.exp(-t*300))
    s=sum(a*np.sin(2*np.pi*f*k*t*(1+0.0004*k*k))*np.exp(-t*k*0.6) for k,a in [(1,1),(2,.45),(3,.18),(4,.08),(5,.04)])
    return s*env*vel
def pad(ms,dur):
    n=int(SR*dur); t=np.arange(n)/SR
    env=np.minimum(1,t/2.5)*np.minimum(1,(dur-t)/2.5).clip(0)
    s=np.zeros(n)
    for m in ms:
        for det in (-0.07,0.0,0.07):
            f=mtof(m)*2**(det/12)
            s+=np.sin(2*np.pi*f*t+rng.uniform(0,6))+0.25*np.sin(2*np.pi*2*f*t)
    return s*env/ (len(ms)*3)
def add(sig,start,pan=0.0,gain=1.0):
    i=int(start*SR)
    if i>=N: return
    j=min(N,i+len(sig)); sig=sig[:j-i]*gain
    L[i:j]+=sig*(1-pan)*0.5*2**.5*0.71; R[i:j]+=sig*(1+pan)*0.5*2**.5*0.71
# D major: D A Bm G | D/F# G A D  (each chord = 2 bars of 4 beats)
prog=[[50,57,62,66],[45,57,61,64],[47,54,62,66],[43,55,59,62],[42,54,57,62],[43,55,59,64],[45,57,61,64],[50,57,62,66]]
bar=4*beat; t=0.0; ci=0
arp=[0,1,2,3,2,1,2,3]
while t<DUR-4:
    ch=prog[ci%len(prog)]
    add(pad([m+12 for m in ch[1:]]+[ch[0]],2*bar+1.5),t,0,0.22)
    add(piano(ch[0]-12,2*bar,0.30),t,-0.2)
    # gentle arpeggio, sparser in some sections
    dens = 1 if (ci//4)%3!=2 else 2
    for b in range(0,8,dens):
        m=ch[arp[b%8]]+12
        add(piano(m,beat,0.16+0.04*rng.random()),t+b*beat+rng.uniform(0,0.02),rng.uniform(-.4,.4))
    if ci%2==1:  # melody note
        add(piano(ch[rng.integers(1,4)]+24,2*beat,0.09),t+5*beat,0.3)
    t+=2*bar; ci+=1
# reverb (stereo convolution with decaying noise)
ir_n=int(SR*3.2); ti=np.arange(ir_n)/SR
irL=rng.standard_normal(ir_n)*np.exp(-ti*2.2); irR=rng.standard_normal(ir_n)*np.exp(-ti*2.2)
def conv(x,ir):
    n=len(x)+len(ir)-1; nf=1<<(n-1).bit_length()
    return np.fft.irfft(np.fft.rfft(x,nf)*np.fft.rfft(ir,nf),nf)[:len(x)]
wL=conv(L,irL); wR=conv(R,irR)
wL/=np.abs(wL).max(); wR/=np.abs(wR).max()
oL=L/np.abs(L).max()*0.7+wL*0.45; oR=R/np.abs(R).max()*0.7+wR*0.45
# soft lowpass (one-pole) for warmth
def lp(x,fc=4500):
    a=np.exp(-2*np.pi*fc/SR); y=np.empty_like(x); s=0
    import scipy.signal as ss
    return ss.lfilter([1-a],[1,-a],x)
oL=lp(oL);oR=lp(oR)
fade=np.ones(N); fi=int(SR*3); fo=int(SR*6); fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)
st=np.stack([oL*fade,oR*fade],1); st=st/np.abs(st).max()*0.89
with wave.open('audio/musica.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok')

"""v1.169: how much does the stem route cost? Mixes a GuitarSet clip with a synthetic guitar-free band (kick, snare, hi-hat, bass;
same loudness as the guitar), writes /tmp/gsband/<tag>.wav. Then run song_stem.py (Demucs + Lab) and guitab_run.py on it."""
import sys,json,re,numpy as np,scipy.io.wavfile as wf,scipy.signal as ss
sr=44100;rng=np.random.default_rng(5)
def band(n,bpm,root):
    t=np.arange(n)/sr;out=np.zeros(n);spb=60/bpm
    def add(x,at):
        i=int(at*sr);j=min(n,i+len(x))
        if i<n:out[i:j]+=x[:j-i]
    k=np.arange(int(0.25*sr))/sr;kick=np.sin(2*np.pi*(45*k+60*(1-np.exp(-k*30))/30))*np.exp(-k*14)
    sn=(rng.standard_normal(int(0.2*sr))*np.exp(-np.arange(int(0.2*sr))/sr*25)*0.6+np.sin(2*np.pi*190*np.arange(int(0.2*sr))/sr)*np.exp(-np.arange(int(0.2*sr))/sr*30)*0.5)
    hh=ss.lfilter(*ss.butter(2,7000/(sr/2),'high'),rng.standard_normal(int(0.06*sr)))*np.exp(-np.arange(int(0.06*sr))/sr*80)*0.25
    f0=41.2*2**(root/12);prog=[0,0,5,7]
    for b in range(int(n/sr/spb)):
        tt=b*spb;beat=b%4
        if beat in(0,2):add(kick,tt)
        else:add(sn,tt)
        add(hh,tt);add(hh*0.7,tt+spb/2)
        f=f0*2**(prog[(b//4)%4]/12);k2=np.arange(int(spb*0.9*sr))/sr
        add(np.sign(np.sin(2*np.pi*f*k2))*0.0+ (2*((f*k2)%1)-1)*np.exp(-k2*3)*0.6,tt)
    return ss.lfilter(*ss.butter(2,3000/(sr/2),'low'),out)
if __name__=='__main__':
    import subprocess,os;os.makedirs('/tmp/gsband',exist_ok=True)
    for tag,wavf in json.load(open('/tmp/gs_sel.json')):
        g=np.fromfile('/tmp/gt/run/%s.f32'%tag,dtype='float32')  # 22.05 kHz mono
        g=ss.resample_poly(g,2,1);bpm=int(re.search(r'_[A-Za-z]+\d*_(\d+)_',tag).group(1));b=band(len(g),bpm,rng.integers(0,12))
        rm=lambda x:np.sqrt(np.mean(x**2)+1e-12);b*=rm(g)/rm(b);m=g+b;m/=max(1,np.abs(m).max()*1.02)
        wf.write('/tmp/gsband/%s.wav'%tag,sr,(np.stack([m,m],1)*32767).astype(np.int16))
    print('done')

import sys,time,numpy as np,onnxruntime as ort,scipy.io.wavfile as wf,scipy.signal as ss
src,out,model=sys.argv[1:4];sr,x=wf.read(src);x=x.astype(np.float32)/32768;x=x.T  # (2,N)
SEG=588800;HOP=SEG//2;N=x.shape[1]
so=ort.SessionOptions();so.intra_op_num_threads=2
s=ort.InferenceSession(model,so,providers=['CPUExecutionProvider']);print('loaded',[i.type for i in s.get_inputs()])
dt=np.float16 if 'float16' in s.get_inputs()[0].type else np.float32
win=np.hanning(2048).astype(np.float32)
def stft(a):  # a (2,SEG) -> real,imag (2,1025,1151), center reflect
    p=np.pad(a,((0,0),(1024,1024)),mode='reflect');fr=np.lib.stride_tricks.sliding_window_view(p,2048,axis=1)[:,::512][:,:1151]
    sp=np.fft.rfft(fr*win,axis=2);return sp.transpose(0,2,1)  # (2,1025,T)
def istft(sp,n):  # sp (2,1025,T)
    fr=np.fft.irfft(sp.transpose(0,2,1),n=2048,axis=2)*win;T=fr.shape[1];L=512*(T-1)+2048;y=np.zeros((2,L),np.float32);w=np.zeros(L,np.float32)
    for t in range(T):y[:,t*512:t*512+2048]+=fr[:,t];w[t*512:t*512+2048]+=win**2
    y=y/np.maximum(w,1e-8);return y[:,1024:1024+n]
acc=np.zeros((2,N),np.float32);wsum=np.zeros(N,np.float32);fw=np.hanning(SEG).astype(np.float32)+1e-3
starts=list(range(0,max(1,N-SEG+1),HOP));
if starts[-1]+SEG<N:starts.append(N-SEG)
for st in starts:
    t0=time.time();a=x[:,st:st+SEG]
    if a.shape[1]<SEG:a=np.pad(a,((0,0),(0,SEG-a.shape[1])))
    sp=stft(a);r,i=s.run(None,{'spec_real':sp.real[None].astype(dt),'spec_imag':sp.imag[None].astype(dt)})
    g=(r[0,4].astype(np.float32)+1j*i[0,4].astype(np.float32));y=istft(g,SEG)  # guitar = index 4
    n=min(SEG,N-st);acc[:,st:st+n]+=y[:,:n]*fw[:n];wsum[st:st+n]+=fw[:n];print('chunk',st/44100,'s took',round(time.time()-t0,1),flush=True)
g=acc/np.maximum(wsum,1e-6);m=g.mean(0);m22=ss.resample_poly(m,1,2)  # 44.1k -> 22.05k mono
m22.astype(np.float32).tofile(out);print('saved',out,len(m22)/22050,'s')

import numpy as np,onnxruntime as ort,pretty_midi as pm,json
import sys;y=np.fromfile('/tmp/gt/run/'+sys.argv[1]+'.f32',dtype='float32')
mel=ort.InferenceSession('/tmp/gt/beat-this-rs/models/mel_spectrogram.onnx').run(None,{'audio_pcm':y[None]})[0][0]
net=ort.InferenceSession('/tmp/gt/beat-this-rs/models/beat_this_small.onnx')
T=len(mel);C,B=1500,6;step=C-2*B
beat=np.full(T,-1e9,'float32');down=np.full(T,-1e9,'float32')
starts=list(range(-B,T-B,step)); 
if starts[-1]+C<T+B: starts.append(T-C+B)
for s in reversed(starts):
    lo=max(0,s);hi=min(T,s+C);x=mel[lo:hi];padl=max(0,-s);padr=C-(hi-lo)-padl if C-(hi-lo)-padl>0 else 0
    x=np.pad(x,((padl,padr),(0,0)))
    b,d=net.run(None,{'spectrogram':x[None].astype('float32')});b=b[0];d=d[0]
    a=B;e=len(b)-B
    seg=slice(lo+(a-padl if padl<a else 0),0)
    # frames covered: chunk index i -> frame lo-padl+i
    for i in range(a,e):
        f=lo-padl+i
        if 0<=f<T:beat[f]=b[i];down[f]=d[i]
def peaks(l):
    from scipy.ndimage import maximum_filter1d
    m=maximum_filter1d(l,7);idx=np.where((l==m)&(l>0))[0];return idx
bi=peaks(beat);di=peaks(down)
beats=bi/50.0
# snap downbeats to nearest beat
db=sorted({bi[np.argmin(np.abs(bi-d))]/50.0 for d in di})
ib=np.diff(beats);print('beats',len(beats),'median interval %.3f s = %.1f BPM'%(np.median(ib),60/np.median(ib)),'interval p10/p90',np.percentile(ib,[10,90]).round(3))
idb=np.diff(db);print('downbeats',len(db),'median bar %.3f s'%np.median(idb),'beats per bar mode',np.bincount(np.round(idb/np.median(ib)).astype(int)).argmax())
json.dump({'beats':beats.tolist(),'downbeats':db},open('/tmp/gt/bt_out.json','w'))


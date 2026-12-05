function findBeats(mono22){const H=256,F=22050/H,n=Math.floor(mono22.length/H);const e=new Float32Array(n),d=new Float32Array(n);
  for(let i=0;i<n;i++){let q=0;for(let j=0;j<H;j++){const v=mono22[i*H+j];q+=v*v;}e[i]=Math.log(1+100*Math.sqrt(q/H));}
  for(let i=1;i<n;i++)d[i]=Math.max(0,e[i]-e[i-1]);let mu=0;for(let i=0;i<n;i++)mu+=d[i];mu/=n;for(let i=0;i<n;i++)d[i]=Math.max(0,d[i]-mu);
  let best=null;for(let bpm=60;bpm<=180;bpm+=0.25){const L=60*F/bpm,Li=Math.floor(L),fr2=L-Li;let sc=0;for(let i=0;i+Li+1<n;i++)sc+=d[i]*(d[i+Li]*(1-fr2)+d[i+Li+1]*fr2);
    sc*=Math.exp(-0.5*Math.pow(Math.log2(bpm/110)/0.9,2));if(!best||sc>best.sc)best={bpm,sc,L};}
  const L=best.L;let ph=0,bs=-1;for(let p=0;p<L;p+=0.5){let sc=0;for(let x=p;x<n;x+=L)sc+=d[Math.round(x)]||0;if(sc>bs){bs=sc;ph=p;}}
  let bar=0,bb=-1;for(let k=0;k<4;k++){let sc=0;for(let x=ph+k*L;x<n;x+=4*L)sc+=d[Math.round(x)]||0;if(sc>bb){bb=sc;bar=k;}}
  return {bpm:Math.round(best.bpm*4)/4,first:(ph+bar*L)/F,spb:60/best.bpm};}
const fs=require('fs');const b=fs.readFileSync('/tmp/gt/run/'+process.argv[3]+'.f32');const y=new Float32Array(b.buffer,b.byteOffset,b.length/4);const r=findBeats(y);console.log(r.bpm,r.first);

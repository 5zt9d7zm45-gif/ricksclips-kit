import subprocess,glob,os,json,numpy as np
from PIL import Image

def frames_gray(path,W=160,H=284):
    cmd=["ffmpeg","-v","error","-i",path,"-vf",f"fps=30,scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"]
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE); fs=W*H*3
    out=[]
    while True:
        b=p.stdout.read(fs)
        if len(b)<fs: break
        out.append(np.frombuffer(b,np.uint8).reshape(H,W,3))
    p.wait(); return np.array(out)

def phase_shift(a,b):
    A=np.fft.rfft2(a); B=np.fft.rfft2(b)
    R=B*np.conj(A); R/=(np.abs(R)+1e-9)
    c=np.fft.irfft2(R,s=a.shape)
    i=np.unravel_index(np.argmax(c),c.shape); dy,dx=i
    if dy>a.shape[0]//2: dy-=a.shape[0]
    if dx>a.shape[1]//2: dx-=a.shape[1]
    return dy,dx,float(c.max())

def zoom_est(a,b):
    # find scale s (b approx a scaled by s) minimizing SAD
    H,W=a.shape; best=(1e18,1.0)
    for s in [0.96,0.98,1.0,1.02,1.04]:
        nh,nw=max(8,int(H*s)),max(8,int(W*s))
        im=Image.fromarray(a.astype(np.uint8)).resize((nw,nh),Image.BILINEAR)
        arr=np.array(im).astype(np.float32)
        # crop center region of b matching
        ch,cw=min(H,nh),min(W,nw)
        y0=(H-ch)//2; x0=(W-cw)//2
        bb=b[y0:y0+ch,x0:x0+cw]
        aa=arr[:ch,:cw]
        d=np.abs(aa-bb).mean()
        if d<best[0]: best=(d,s)
    return best[1]

res=[]
for path in sorted(glob.glob("/workspace/shorts/*.mp4")):
    V=frames_gray(path)
    n=len(V); G=V.astype(np.float32).mean(2)
    lum=G.mean(axis=(1,2))
    diff=np.abs(np.diff(G,axis=0)).mean(axis=(1,2))
    thr=float(np.percentile(diff,99.5))
    cuts=[i+1 for i in range(len(diff)) if diff[i]>thr]
    # merge tiny shots
    bnd=[0]+cuts+[n]; shots=[]
    for i in range(len(bnd)-1):
        shots.append((bnd[i],bnd[i+1]))
    merged=[shots[0]]
    for s in shots[1:]:
        if (s[1]-s[0])/30 < 0.45: merged[-1]=(merged[-1][0],s[1])
        else: merged.append(s)
    # camera motion per shot (mid-frames)
    pans=[];zooms=[]
    for (a,b) in merged:
        idxs=range(a,min(b-1,a+40),4)
        for i in idxs:
            dy,dx,pk=phase_shift(G[i],G[i+1])
            pans.append((dy,dx))
            zooms.append(zoom_est(G[i],G[i+1]))
    dy=np.array([p[0] for p in pans]); dx=np.array([p[1] for p in pans]); z=np.array(zooms)
    dur=[(b-a)/30 for a,b in merged]
    r,g,b_=V[...,0].mean(),V[...,1].mean(),V[...,2].mean()
    sat=(V.max(3)-V.min(3)).mean()
    res.append({
      "file":os.path.basename(path),"dur":round(n/30,2),"shots":len(merged),
      "shot_dur_med":round(float(np.median(dur)),2),"shot_dur_mean":round(float(np.mean(dur)),2),
      "shot_dur_min":round(float(np.min(dur)),2),"shot_dur_max":round(float(np.max(dur)),2),
      "shots_per_min":round(len(merged)/(n/30)*60,1),
      "cut_times":[round(c/30,2) for c in cuts],
      "lum_mean":round(float(lum.mean()),1),"lum_std":round(float(lum.std()),1),
      "lum_p5":round(float(np.percentile(lum,5)),1),"lum_p95":round(float(np.percentile(lum,95)),1),
      "shadow_frac":round(float((G<30).mean()),3),"highlight_frac":round(float((G>225).mean()),4),
      "rgb":[round(float(r),1),round(float(g),1),round(float(b_),1)],
      "sat":round(float(sat),1),
      "pan_dx_absmean":round(float(np.abs(dx).mean()),3),"pan_dy_absmean":round(float(np.abs(dy).mean()),3),
      "pan_dx_p90":round(float(np.percentile(np.abs(dx),90)),3),
      "zoom_mean":round(float(z.mean()),4),"zoom_p95":round(float(np.percentile(z,95)),3),
      "motion_mean":round(float(diff.mean()),2),
    })
    print(res[-1]["file"],res[-1]["shots"],"shots med",res[-1]["shot_dur_med"],res[-1]["lum_mean"],res[-1]["rgb"],flush=True)
json.dump(res,open("/workspace/shorts/analysis.json","w"),indent=1)

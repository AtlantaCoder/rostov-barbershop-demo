"""Optional render-finishing step with Intel OIDN (installed separately)."""
import os,sys,subprocess,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
src,dst=map(Path,sys.argv[1:3])
with tempfile.TemporaryDirectory() as td:
 inp=Path(td)/'source.pfm';out=Path(td)/'finished.pfm'
 x=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255;h,w,_=x.shape
 with inp.open('wb') as f:
  f.write(f'PF\n{w} {h}\n-1.0\n'.encode());np.ascontiguousarray(x[::-1],dtype='<f4').tofile(f)
 cmd=os.environ.get('OIDN_DENOISE','oidnDenoise')
 subprocess.run([cmd,'-d','cpu','--ldr',str(inp),'--srgb','-o',str(out),'--threads','2','--affinity','0','--maxmem','700','-q','balanced'],check=True,stdout=subprocess.DEVNULL)
 with out.open('rb') as f:
  assert f.readline().strip()==b'PF';ow,oh=map(int,f.readline().split());endian='<' if float(f.readline())<0 else '>';z=np.fromfile(f,endian+'f4').reshape((oh,ow,3))[::-1];assert (ow,oh)==(w,h)
 z=np.clip(.96*z+.04*x,0,1);im=Image.fromarray(np.uint8(z*255+.5),'RGB')
 dst.parent.mkdir(exist_ok=True,parents=True);tmp=dst.with_suffix('.tmp.webp');im.save(tmp,'WEBP',quality=90,method=4);os.replace(tmp,dst)
 print('Finished',dst,w,h,dst.stat().st_size,flush=True)

import sys,os,io,urllib.request,time,re,threading,hashlib
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
import updates
data=bytes(range(253))*36000
size=len(data)
class Reply(io.BytesIO):
 url="https://cdn.test/archive"
 def __enter__(self):return self
 def read(self,n):
  time.sleep(.003)
  return super().read(n)
def fetch(req,timeout):
 rg=req.get_header('Range')
 if not rg or mode=="single":
  r=Reply(data);r.status=200;return r
 i,j=map(int,re.findall(r'\d+',rg))
 r=Reply(data[i:j+1] if mode!="drop" or i==0 else b"")
 r.status=206
 r.headers={'Content-Range':f'bytes {i}-{j}/{size}'}
 return r
urllib.request.urlopen=fetch
for mode in ('single','parallel','drop'):
 dst=io.BytesIO();log=[]
 t=time.perf_counter()
 updates.download({'id':123,'size':size},dst,log.append)
 assert dst.tell()==size and dst.getvalue()==data and log[-1]==size
 if mode=='drop':assert 0 in log
 print(mode,round((time.perf_counter()-t)*1000),'ms')
import labels
html=labels.local_asset("index.html")
assert b'/_libs/html2canvas.min.js' in html and b'/_libs/jspdf.umd.min.js' in html and b'<script src="/_libs/jspdf' not in html
print('local print libraries OK')


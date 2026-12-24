"""Build the portable Windows release only from the verified public bundle."""
import ast,hashlib,json,os,shutil,subprocess,sys,tempfile,time,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO='dro0ne/labels-da220-releases'
VERSION='1.0.12'
TAG='v'+VERSION
SOURCE='1.0.11'
SHA='27c86f36cf6d4e6d893a90a7ae3a0e6ab673bef5632a7a6c9987277b682ae007'

ASSET='Labels-DA220-'+VERSION+'.zip'
GH=shutil.which('gh') or str(Path(os.environ['ProgramFiles'])/'GitHub CLI/gh.exe')
os.environ.update(GH_HOST='github.com',GH_NO_UPDATE_NOTIFIER='1')
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def gh(*args):
    return subprocess.check_output([GH,*args],encoding='utf-8',timeout=480).strip()
def api(path):
    return json.loads(gh('api','repos/'+REPO+path))
def fetch_base(work):
    name=f'Labels-DA220-{SOURCE}.zip'
    for candidate in (ROOT/name,Path.home()/'Desktop'/name):
        if candidate.is_file() and digest(candidate)==SHA:
            return candidate
    target=work/name
    url=f'https://github.com/{REPO}/releases/download/v{SOURCE}/{name}'
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Labels-DA220-build'})
        with urllib.request.urlopen(req,timeout=90) as r,target.open('wb') as f:
            shutil.copyfileobj(r,f)
    except OSError:
        gh('release','download','v'+SOURCE,'--repo',REPO,'--pattern',name,'--dir',str(work),'--clobber')
    return target
def build():
    edits={"Labels-DA220/app/boot.py":[[[0,1,["import os,sys,subprocess,re,time,ctypes\n"]],[45,45,["        import urllib.request\n"]]],"d9c0032012bf3f2cc87b8511b99801ce7c8b31c9cc2cd056149998c2c72dabe6"],"Labels-DA220/app/labels.py":[[[2,3,["import threading, urllib.parse\n"]],[420,420,["    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,\n","                      '.js':'text/javascript', '.css':'text/css', '.svg':'image/svg+xml',\n","                      '.png':'image/png', '.woff2':'font/woff2'}\n"]],[623,623,["    def server_bind(self):\n","        # The server only uses the numeric loopback address. Avoid reverse DNS.\n","        import socketserver\n","        socketserver.TCPServer.server_bind(self)\n","        self.server_name,self.server_port=self.server_address[:2]\n","\n"]],[658,658,["        import da220_print\n"]],[664,665,["    client=None\n"]],[670,670,["            if client is None:\n","                from urllib import request\n","                client=request.build_opener(request.ProxyHandler({}))\n"]]],"278372b08803035097ff4ba53ddd6f2c0e25fa97448f7285abb41f5bfdce74d9"],"Labels-DA220/app/updates.py":[[[1,2,["import hashlib, json, os, re, shutil, stat, subprocess, sys, tempfile\n"]],[18,18,["    import urllib.request, urllib.error\n"]],[48,48,["def download(asset,output,progress):\n","    import urllib.request\n","    size=asset[\"size\"]\n","    api=BASE+\"/releases/assets/\"+str(asset[\"id\"])\n","    if PRIVATE or size<8*1024*1024:\n","        return get(api,output,progress)\n","    from concurrent.futures import ThreadPoolExecutor\n","    from threading import Lock\n","    import http.client\n","    lock=Lock()\n","    counts=[0]*4\n","    def part(url,index):\n","        start,end=size*index//4,size*(index+1)//4\n","        headers={\"User-Agent\":\"Labels-DA220/\"+VERSION,\"Range\":f\"bytes={start}-{end-1}\",\n","                 \"Accept\":\"application/octet-stream\",\"Accept-Encoding\":\"identity\"}\n","        with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=15) as stream:\n","            if not stream.url.startswith(\"https://\"):raise ValueError(\"Ошибка HTTPS\")\n","            if stream.status==200 and index==0:\n","                while chunk:=stream.read(256*1024):\n","                    if output.tell()+len(chunk)>size:raise ValueError(\"Неверный размер архива\")\n","                    output.write(chunk)\n","                    progress(output.tell())\n","                return\n","            if stream.status!=206 or stream.headers.get(\"Content-Range\")!=f\"bytes {start}-{end-1}/{size}\":\n","                raise OSError(\"Range unavailable\")\n","            if index==0:\n","                # Reuse the release CDN URL without additional API calls.\n","                jobs.extend(pool.submit(part,stream.url,i) for i in range(1,4))\n","            pos=start\n","            while pos<end:\n","                chunk=stream.read(min(256*1024,end-pos))\n","                if not chunk:raise OSError(\"Incomplete range\")\n","                with lock:\n","                    output.seek(pos)\n","                    output.write(chunk)\n","                    counts[index]+=len(chunk)\n","                    progress(sum(counts))\n","                pos+=len(chunk)\n","    jobs=[]\n","    try:\n","        with ThreadPoolExecutor(max_workers=3) as pool:\n","            part(api,0)\n","            for job in jobs:job.result()\n","        output.seek(0,2)\n","        if output.tell()!=size:raise OSError(\"Incomplete download\")\n","    except (OSError,http.client.HTTPException):\n","        output.seek(0)\n","        output.truncate()\n","        progress(0)\n","        get(api,output,progress)\n","\n","\n"]],[49,50,["    from concurrent.futures import ThreadPoolExecutor\n","    with ThreadPoolExecutor(max_workers=2) as pool:\n","        release=pool.submit(get,BASE+\"/releases/latest\")\n","        repo=get(BASE)\n"]],[52,53,["    r=release.result()\n"]],[63,63,["    import zipfile\n"]],[96,97,["            download(a,output,lambda n:report(\"download\",n,a[\"size\"]))\n"]]],"5896532b57896aba5e72d361929c26049afc78627391f9006e5c86872030afdc"],"Labels-DA220/app/da220_ui.py":[[[128,129,[]],[160,160,["                        import da220_print\n"]],[217,217,["                    import da220_print\n"]]],"a30547021941ac01e1bba5413ed56bfc138f27e0302bd2dbc18912799363e839"],"Labels-DA220/app/print.js":[[[491,491,["        await window.loadLabelCanvas();\n"]],[526,527,["              const ctx=bitmap.getContext('2d');\n","              ctx.drawImage(image,0,0,bitmap.width,bitmap.height);\n","              // All four green petals are ink. Keep the SVG's transparent gaps.\n","              if(/perekrestok-logo\\.svg$/i.test(image.src)){\n","                ctx.globalCompositeOperation='source-in';\n","                ctx.fillStyle='#000';\n","                ctx.fillRect(0,0,bitmap.width,bitmap.height);\n","              }\n"]],[575,575,["            await window.loadLabelPDF();\n"]]],"9cf8d540f5f3e68d8f3c6a8608fbd573c2e033dd06730669a2ce8d6c1542d4d9"],"Labels-DA220/site/index.html":[[[47,49,["    <script>\n","    (() => {\n","      const tasks = new Map();\n","      function load(name, url) {\n","        if (window[name]) return Promise.resolve();\n","        if (!tasks.has(name)) tasks.set(name, new Promise((resolve, reject) => {\n","          const script = document.createElement('script');\n","          script.src = url;\n","          script.onerror = () => {\n","            tasks.delete(name);\n","            script.remove();\n","            reject(new Error('Не удалось загрузить ' + name));\n","          };\n","          script.onload = () => window[name] ? resolve() : script.onerror();\n","          document.head.appendChild(script);\n","        }));\n","        return tasks.get(name);\n","      }\n","      window.loadLabelCanvas = () => load('html2canvas', 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js');\n","      window.loadLabelPDF = () => load('jspdf', 'https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js');\n","    })();\n","    </script>\n"]],[289,290,["  async function generatePDF() {\n"]],[291,291,["    try { await Promise.all([window.loadLabelCanvas(),window.loadLabelPDF()]); }\n","    catch (e) { alert(e.message); return; }\n"]]],"a061272b9bfcb20751e6dacb86c222f22f85e275bcf6a038d17b41fb46ffd61f"]}
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        base=fetch_base(work)
        assert digest(base)==SHA
        ver='Labels-DA220/app/version.txt'
        with zipfile.ZipFile(base) as old,zipfile.ZipFile(work/ASSET,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as new:
            assert old.read(ver).decode('utf-8-sig').strip()==SOURCE
            for n in old.namelist():
                data=old.read(n)
                if n in edits:
                    changes,expected=edits[n]
                    lines=data.decode().replace('\r\n','\n').splitlines(True)
                    for i,j,block in reversed(changes):lines[i:j]=block
                    data=''.join(lines).encode()
                    if n.endswith('.py'):compile(data,n,'exec')
                    assert hashlib.sha256(data).hexdigest()==expected
                    if n.endswith('.js'):
                        subprocess.run(['node','--check'],input=data,check=True)
                    if n.endswith('.svg'):
                        import xml.etree.ElementTree as ET
                        svg=ET.fromstring(data)
                        assert [svg.get('width'),svg.get('height')]==svg.get('viewBox').split()[2:]
                if n==ver:data=(VERSION+'\n').encode()
                new.writestr(n,data)
        with zipfile.ZipFile(work/ASSET) as z,zipfile.ZipFile(base) as old:
            assert z.testzip() is None and old.namelist()==z.namelist()
            assert {n for n in z.namelist() if z.getinfo(n).CRC!=old.getinfo(n).CRC}==set(edits)|{ver}
            assert z.read(ver).decode().strip()==VERSION
            z.extractall(work/'verify')
        bundle=work/'verify'/'Labels-DA220'
        py=str(bundle/'runtime/python.exe')
        result=subprocess.check_output([py,'-I','-B',str(bundle/'app/labels.py'),'--verify'],cwd=bundle,timeout=60)
        assert result.strip()==VERSION.encode()
        subprocess.run([py,'-I','-B',str(ROOT/'check-speed.py')],cwd=bundle/'app',check=True,timeout=60)
        shutil.copyfile(work/ASSET,ROOT/ASSET)
        print(ASSET,digest(ROOT/ASSET))

def publish():
    repo=api('')
    assert repo['full_name']==REPO and repo['owner']['id']==136015543 and not repo['private']
    if os.environ.get('GITHUB_ACTIONS')!='true':
        assert json.loads(gh('api','user'))['id']==136015543
    asset=ROOT/ASSET
    value='sha256:'+digest(asset)
    latest=api('/releases/latest')
    if latest['tag_name']!='v'+SOURCE:
        if latest['tag_name']==TAG and any(a['name']==ASSET and a.get('digest')==value for a in latest['assets']):
            print(latest['html_url'])
            return
        raise RuntimeError('Latest release changed. No files replaced.')
    releases=api('/releases?per_page=100')
    draft=next((x for x in releases if x['tag_name']==TAG),None)
    if not draft:
        print(gh('release','create',TAG,str(asset),'--repo',REPO,'--draft',
                 '--title','Этикетки '+VERSION,'--notes-file',str(ROOT/'notes.md')))
    draft=next(x for x in api('/releases?per_page=100') if x['tag_name']==TAG)
    assert draft['draft'] and len(draft['assets'])==1
    a=draft['assets'][0]
    assert a['name']==ASSET and a['size']==asset.stat().st_size and a['digest']==value
    assert api('/releases/latest')['tag_name']=='v'+SOURCE
    gh('release','edit',TAG,'--repo',REPO,'--draft=false','--latest')
    for _ in range(10):
        latest=api('/releases/latest')
        if latest['tag_name']==TAG and any(a['name']==ASSET and a.get('digest')==value for a in latest['assets']):
            print('Published',latest['html_url'],value)
            return
        time.sleep(3)
    raise RuntimeError('Publication not confirmed')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with checks enabled')
    if sys.argv[1:]==['--build']:build()
    elif sys.argv[1:]==['--publish']:build();publish()
    elif sys.argv[1:]==['--publish-built']:publish()
    else:raise SystemExit('Choose --build or --publish')



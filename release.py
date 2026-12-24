"""Build the portable Windows release only from the verified public bundle."""
import ast,hashlib,json,os,shutil,subprocess,sys,tempfile,time,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO='dro0ne/labels-da220-releases'
VERSION='1.0.13'
TAG='v'+VERSION
SOURCE='1.0.12'
SHA='47b2daecb1298044d9bd9f96a993e300180c860026bcce5972a2a4f4ab537136'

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
    edits={"Labels-DA220/app/print.js":[[[408,408,["  // Work only on the staged A4 copy. Give html2canvas a bitmap whose\n","  // intrinsic size matches the print resolution, including enlarged logos.\n","  function protectA4Petals(ctx,width,height){\n","    // Retain hue and edge transparency while keeping light greens printable.\n","    const pixels=ctx.getImageData(0,0,width,height);\n","    const data=pixels.data;\n","    for(let i=0;i<data.length;i+=4){\n","      if(!data[i+3])continue;\n","      const gray=(77*data[i]+150*data[i+1]+29*data[i+2])/256;\n","      if(gray<=100)continue;\n","      for(let c=i;c<i+3;c++)data[c]=Math.round(data[c]*100/gray);\n","    }\n","    ctx.putImageData(pixels,0,0);\n","  }\n","\n","  async function prepareA4Images(page,scale){\n","    const images=Array.from(page.querySelectorAll('img'));\n","    await Promise.all(images.map(image=>image.decode()));\n","    await document.fonts.ready;\n","    for(const image of images){\n","      if(!image.closest('.a4-obj-logo,[data-kind=\"logo\"],[data-role=\"logo\"]') &&\n","         !/(?:^|\\/)(?:perekrestok-logo|chizhik-horizontal-logo|pyaterochka(?:-horizontal)?-logo)\\.svg(?:[?#]|$)/i.test(image.src))continue;\n","      const {width,height}=image.getBoundingClientRect();\n","      if(!width || !height)continue;\n","      const bitmap=document.createElement('canvas');\n","      bitmap.width=Math.max(1,Math.round(Math.min(page.clientWidth,width)*scale));\n","      bitmap.height=Math.max(1,Math.round(Math.min(page.clientHeight,height)*scale));\n","      const ctx=bitmap.getContext('2d');\n","      ctx.drawImage(image,0,0,bitmap.width,bitmap.height);\n","      if(/(?:^|\\/)perekrestok-logo\\.svg(?:[?#]|$)/i.test(image.src)){\n","        protectA4Petals(ctx,bitmap.width,bitmap.height);\n","      }\n","      image.style.setProperty('width',width+'px','important');\n","      image.style.setProperty('height',height+'px','important');\n","      image.removeAttribute('srcset');\n","      image.src=bitmap.toDataURL('image/png');\n","      await image.decode();\n","    }\n","  }\n","\n"]],[489,489,["      const printScale=8*25.4/96;\n"]],[498,499,["          await prepareA4Images(el,printScale);\n"]],[509,510,["          canvas,x:offset('x'),y:offset('y'),scale:printScale,\n"]]],"7a98ec5ddf74f74ba6bbde9fc893cca71b5dafc29df7c468ca1999f25c177ab6"]}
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



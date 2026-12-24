"""Build the portable Windows release only from the verified public bundle."""
import ast,hashlib,json,os,shutil,subprocess,sys,tempfile,time,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO='dro0ne/labels-da220-releases'
VERSION='1.0.11'
TAG='v'+VERSION
SOURCE='1.0.10'
SHA='7a5f98865ee95fd142e579b99742310220167b458da8d7c8cc4192e8d118e514'
TEST_SHA='73247dc800bd4d3bbac2c031131536d4db957b5cec9ae82b6ae309280bccc499'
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
    edits={"Labels-DA220/app/print.js": [28658, 28902, "async onclone(doc,sheet){\r\n            // Preserve fractional CSS pixels from preceding labels. Without\r\n            // this offset the rasterizer can round text and bars differently.\r\n            if(top)sheet.parentElement.style.paddingTop=top+'px';\n            // Rasterize the entire SVG viewport before html2canvas measures the image.\n            for(const image of sheet.querySelectorAll('img.lc-print-sheet-logo')){\n              if(!/(perekrestok-logo|chizhik-horizontal-logo)\\.svg$/i.test(image.src))continue;\n              await image.decode();\n              const bitmap=doc.createElement('canvas');\n              bitmap.width=image.naturalWidth;\n              bitmap.height=image.naturalHeight;\n              bitmap.getContext('2d').drawImage(image,0,0,bitmap.width,bitmap.height);\n              image.src=bitmap.toDataURL('image/png');\n              await image.decode();\n            }", "29f94316bc84a83c99c63b96dfab897875bef36c4c0859ebefed2b5b06b950b6"], "Labels-DA220/site/chizhik-horizontal-logo.svg": [261, 260, "width=\"1000\" height=\"256.3996277\" preserveAspectRatio=\"xMidYMid meet\"", "9569e75b1320b60d295e8fef5c13ffecf5568d3827eb3f05bbde7e84e288c117"], "Labels-DA220/site/index.html": [61348, 61341, "// Fit the SVG viewBox within the printable width and the store row.\n      // Set both dimensions before loading so canvas printing uses the same bounds.\n      var ratio = {'perekrestok-logo.svg': 1000/129.8, 'chizhik-horizontal-logo.svg': 1000/256.3996277}[logo.src.split('/').pop()];\n      if (ratio) {\n        var printable = '(var(--sheet-w) - 2 * var(--sheet-pad))';\n        var scale = 'var(--k) * var(--lt-store-s,1) * var(--logo-scale,1)';\n        var height = 'min(calc(' + printable + ' / ' + ratio + '), calc(46mm * ' + scale + ' / ' + ratio + '), calc(7mm * ' + scale + '), calc(10mm * var(--k)))';\n        footer.style.setProperty('height', height, 'important');\n        logoImage.style.setProperty('width', 'calc(' + height + ' * ' + ratio + ')', 'important');\n        logoImage.style.setProperty('height', '100%', 'important');\n        logoImage.style.setProperty('max-width', '100%', 'important');\n      }", "65a86c6894f7dad68942b80f30aa4aad034d91aad8f17efb87876ac2dea9d4bb"], "Labels-DA220/site/perekrestok-logo.svg": [261, 260, "width=\"1000\" height=\"129.8\" preserveAspectRatio=\"xMidYMid meet\"", "ae0e35a25ce55f14412577237c69c7515bd3c2007f3af510c1e55f5007d11020"]}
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
                    i,j,change,expected=edits[n]
                    src=data.decode()
                    data=(src[:i]+change+src[j:]).encode()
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



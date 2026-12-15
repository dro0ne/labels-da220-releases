"""Build the portable Windows release only from the verified public bundle."""
import ast,hashlib,json,os,shutil,subprocess,sys,tempfile,time,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO='dro0ne/labels-da220-releases'
VERSION='1.0.10'
TAG='v'+VERSION
SOURCE='1.0.9'
SHA='b4e151cb559ff06377d297317bbf20fcd15c6ab3089f93f4875fa1dc53c29e4d'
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
    for candidate in (ROOT/name,Path.home()/'Downloads'/name):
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
def build(test=False):
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        base=Path.home()/'Downloads/Labels-DA220-1.0.8.zip' if test else fetch_base(work)
        if digest(base)!=(TEST_SHA if test else SHA):raise RuntimeError('Base ZIP mismatch')
        with zipfile.ZipFile(base) as z:
            if z.testzip():raise RuntimeError('Corrupt base')
            z.extractall(work/'old')
        old=work/'old/Labels-DA220'
        bundle=work/'new/Labels-DA220'
        shutil.copytree(old,bundle)
        folder=bundle/'app'
        expected='1.0.8' if test else SOURCE
        assert (folder/'version.txt').read_text(encoding='utf-8-sig').strip()==expected
        for name in ['da220_print.py','da220_ui.py','label_bitmap.py','print.js']:
            path=ROOT/'app'/name
            if name.endswith('.py'):compile(path.read_bytes(),name,'exec')
            shutil.copyfile(path,folder/name)
        entry=folder/'labels.py'
        src=entry.read_text(encoding='utf-8-sig')
        guard=next(n for n in ast.parse(src).body if isinstance(n,ast.If)
                   and isinstance(n.test,ast.Compare) and ast.unparse(n.test)=="__name__ == '__main__'")
        lines=src.splitlines(keepends=True)
        lines.insert(guard.lineno-1,'\nimport sys as _sys, da220_ui\nda220_ui.attach(_sys.modules[__name__])\n\n')
        src=''.join(lines)
        compile(src,'labels.py','exec')
        entry.write_text(src,encoding='utf-8',newline='\n')
        (folder/'version.txt').write_text(VERSION+'\n',encoding='ascii')
        output=work/ASSET
        with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            for path in sorted(bundle.rglob('*')):
                if path.is_file():
                    z.write(path,path.relative_to(bundle.parent).as_posix())
        with zipfile.ZipFile(output) as z:
            if z.testzip():raise RuntimeError('Corrupt ZIP')
            with zipfile.ZipFile(base) as oldzip:
                changed=set(z.namelist())-set(oldzip.namelist())
                changed.update(n for n in set(z.namelist()) & set(oldzip.namelist())
                               if z.getinfo(n).CRC!=oldzip.getinfo(n).CRC)
                assert changed=={'Labels-DA220/app/'+n for n in
                    ('labels.py','version.txt','da220_ui.py','da220_print.py','print.js','label_bitmap.py')},changed
        subprocess.run([str(old/'runtime/python.exe'),'-I','-B','-X','utf8',str(ROOT/'verify.py'),
            str(old),str(bundle),str(output)],check=True,timeout=150,cwd=work)
        if test:
            print('Fixture validation only. No release produced.')
            return
        shutil.copyfile(output,ROOT/ASSET)
        print(ASSET,output.stat().st_size,digest(output),flush=True)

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
    if sys.argv[1:]==['--test']:build(True)
    elif sys.argv[1:]==['--build']:build()
    elif sys.argv[1:]==['--publish']:build();publish()
    elif sys.argv[1:]==['--publish-built']:publish()
    else:raise SystemExit('Choose --build or --publish')


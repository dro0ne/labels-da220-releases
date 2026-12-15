"""Use the old updater and the included Windows runtime. Never submit a real print job."""
from pathlib import Path
import functools, hashlib, importlib, json, os, sys, tempfile, threading, urllib.request, uuid


old, bundle, archive = map(lambda arg: Path(arg).resolve(),sys.argv[1:])
sys.path.insert(0,str(old/'app'))
import updates as updater
assert updater.VERSION in ('1.0.9','1.0.8')
# The driver DLL stays loaded until this interpreter exits.
# The build process cleans its entire temporary workspace afterwards.
with tempfile.TemporaryDirectory(dir=bundle.parent,delete=False) as work:
    updater.STATE=Path(work)/'Updates'
    payload=archive.read_bytes()
    meta={'size':len(payload),'digest':'sha256:'+hashlib.sha256(payload).hexdigest(),
          'id':123,'name':archive.name}
    def download(url, output, progress):
        output.write(payload)
        progress(len(payload))
    # Exercise the actual install path without installing into a user profile.
    updater.get=download
    assert updater.install('1.0.10',release=('1.0.10',meta))=='1.0.10'
    installed=updater.STATE/'1.0.10'
    assert (installed/'app/version.txt').read_text().strip()=='1.0.10'
    sys.path.remove(str(old/'app'))
    del sys.modules['updates']
    sys.path.insert(0,str(installed/'app'))
    import labels as app, da220_ui, da220_print
    assert app.updates.VERSION=='1.0.10'
    assert issubclass(app.Handler,object)
    for symbol in ['ready','profile','settings','find','driver','printers','cmd','lock','KEY','HOST','URL']:
        assert hasattr(app,symbol),symbol
    app.driver()
    assert (app.TSC/'src/tsc_usb.py').is_file()
    assert app.local_asset("index.html").find(b'/_tsc/print.js')>=0
    assert (installed/'app/print.js').read_bytes()==(bundle/'app/print.js').read_bytes()
    with app.Server(('127.0.0.1',0),functools.partial(app.Handler,directory=str(app.SITE))) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            base='http://127.0.0.1:%s/_tsc/'%server.server_port
            client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
            def request(route,data=None):
                req=urllib.request.Request(base+route,data=data,headers={'Host':app.HOST,
                    'Origin':app.URL,'X-Label-Key':app.KEY,'X-Print-Id':str(uuid.uuid4()),
                    'Content-Type':'application/json'})
                with client.open(req,timeout=8) as response:
                    return response.read()
            assert request('version').strip()==b'1.0.10'
            js=request('print.js').decode()
            assert 'Продолжить' in js and 'printRoll(' in js and '__LOCAL_KEY__' not in js
            before=json.loads(request('usb-options',b''))
            assert before['size'] and before['printer']
            assert 'stage' in json.loads(request('usb-status',b''))
        finally:
            server.shutdown()
    print('OK: update from',updater.VERSION,'to',app.updates.VERSION,'and local server')


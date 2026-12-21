"""Optional Playwright test of an extracted THREADLY folder on loopback."""
import functools,http.server,sys,threading,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(sys.argv[1]).resolve()
assert (root/'cart.js').is_file()
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root))
with http.server.ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as p:
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        kwargs={}
        if not Path(p.chromium.executable_path).is_file() and shutil.which('chromium'):
            kwargs['executable_path']=shutil.which('chromium')
        with p.chromium.launch(**kwargs) as browser:
            page=browser.new_page()
            errors=[];requests=[]
            page.on('pageerror',lambda error:errors.append(str(error)))
            origin=f'http://127.0.0.1:{server.server_port}'
            page.on('request',lambda r:requests.append(r.url))
            page.goto(origin+'/index.html')
            for width,height in [(360,800),(768,1024),(1366,768),(1920,1080)]:
                page.set_viewport_size({'width':width,'height':height})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
            def click(label):
                page.get_by_role('button',name=label,exact=True).click()
            click('Add Dune to bag')
            expect(page.locator('#summary')).to_contain_text('949.00')
            page.get_by_label('Size for Dune').select_option('L')
            click('Add Dune to bag')
            expect(page.locator('#summary')).to_contain_text('1798.00')
            page.reload()
            expect(page.locator('#count')).to_have_text('2')
            for _ in range(5):click('Increase dune M')
            expect(page.locator('#notice')).to_contain_text('limit')
            expect(page.get_by_role('button',name='Increase dune M')).to_be_focused()
            click('Remove dune L')
            expect(page.locator('#count')).to_have_text('5')
            click('Clear bag')
            expect(page.locator('#summary')).to_contain_text('empty')
            assert not errors,errors
            assert all(u.startswith(origin+'/') for u in requests),requests
            print('PASS storefront layout, totals, restore, limits, focus and offline requests')
    finally:
        server.shutdown();thread.join()

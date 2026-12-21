// Real loopback UI with a disposable SQLite profile. Optional Node Playwright.
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
let chromium;
try {
  ({chromium}=require('playwright'));
} catch (error) {
  if(error.code!=='MODULE_NOT_FOUND') throw error;
  console.log('SKIP revision browser check (Node Playwright is not installed)');
  process.exit(0);
}

const fixture = `
from app import make_server
import engine.workshop
from engine.runner import result
# Hold a fake Workshop run until the Stop button signals it.
def wait_for_stop(lang, source, stdin, cancel, **kwargs):
    return result('Cancelled' if cancel.wait(15) else 'Timeout')
engine.workshop.run = wait_for_stop
import tempfile, threading, sys
from pathlib import Path
with tempfile.TemporaryDirectory() as folder:
    with make_server(0,Path(folder)/'test.db') as server:
        thread = threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        print(server.server_port,flush=True)
        sys.stdin.readline()
        server.shutdown()
        thread.join()
`;

async function main() {
  const server = spawn(process.argv[2] || 'python', ['-B', '-c', fixture], {
    cwd:path.resolve(__dirname,'..'), stdio:['pipe','pipe','inherit'],
    env:{...process.env,CQ_WINDOWS_RUNNER:'1'},windowsHide:true
  });
  const exit = once(server,'exit');
  let browser;
  try {
    const lines = readline.createInterface({input:server.stdout});
    const [port] = await Promise.race([once(lines,'line'),exit]);
    assert.match(String(port),/^\d{4,5}$/);
    const base = 'http://127.0.0.1:'+port;
    const options = {headless:true};
    if(!fs.existsSync(chromium.executablePath())) options.channel='chrome';
    browser = await chromium.launch(options);
    const page = await browser.newPage({viewport:{width:1366,height:768}});
    const errors = [];
    page.on('pageerror', error=>errors.push(error.message));
    page.setDefaultTimeout(20000);
    await page.goto(base,{waitUntil:'networkidle'});
    const manifest = JSON.parse(fs.readFileSync(path.resolve(__dirname,'../CONTENT_MANIFEST.json'),'utf8'));
    const health = await (await page.request.get(base+'/api/health')).json();
    assert.equal(health.version,manifest.version);
    assert.equal(await page.locator('#release-info').textContent(),
      'v'+health.version+' • '+manifest.course_count+' courses');
    await page.goto(base+'/#settings');
    await page.getByText('CodeQuest '+health.version+' · '+manifest.course_count+' courses',{exact:true}).waitFor();
    await page.evaluate(()=>localStorage.setItem('cq-revision-known',
      JSON.stringify({'py-recursion':true,'py-backtrack':false})));
    await page.goto(base+'/#revision');
    await page.reload();
    const button = name=>page.getByRole('button',{name,exact:true});
    await button('Due today (1)').waitFor();
    assert.equal(await page.evaluate(()=>localStorage.getItem('cq-revision-known')),null);
    await button('Due today (1)').click();
    assert.ok(await button('Good').isDisabled());
    await button('Reveal answer').click();
    await button('Good').click();
    await page.getByText('No reviews due today').waitFor();
    await page.reload();
    await button('Due today (0)').waitFor();
    const downloading = page.waitForEvent('download');
    await page.getByText('Export revision').click();
    const downloaded = JSON.parse(fs.readFileSync(await (await downloading).path(),'utf8'));
    assert.equal(downloaded.cards['py-backtrack'].reviews,1);
    assert.equal(downloaded.cards['py-recursion'].repetitions,1);
    await page.setViewportSize({width:360,height:800});
    await button('Reveal answer').click();
    await button('Again').click();
    await button('Due today (1)').waitFor();
    await page.locator('#rev-course').selectOption('dsa');
    await button('Assessment').click();
    await button('Random').click();
    await page.getByText('Score: 0/1 answered').waitFor();
    await page.goto(base+'/#code/py-loop');
    await page.getByText('Avoid calling sum().').waitFor();
    await require('./editor_browser')(page,base);
    assert.deepEqual(errors,[]);
    console.log('PASS Chrome revision migration, ratings, reload, JSON download, quiz and mission instructions');
  } finally {
    if(browser) await browser.close();
    server.stdin.end();
    await exit;
  }
}
main().catch(error=>{console.error(error);process.exitCode=1});

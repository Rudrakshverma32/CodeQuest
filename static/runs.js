const labRuns = new Map()
async function followRun(job, status) {
  for (;;) {
    const state = await request('/api/code/poll',{job})
    if (state.done) return state.result
    status(state.queued ? 'Queued' : 'Executing…')
    await delay(200)
  }
}

async function runWorkshop(p) {
  if (p.running) return
  p.running = true
  const status = text=>{
    p.runStatus = text
    if (activeWorkshop() !== p) return
    document.querySelector('[data-ws=run]').disabled = p.running || !p.entry
    document.querySelector('[data-ws=stop]').disabled = !p.job
    const el=document.querySelector('#ws-run-status')
    if (el.textContent !== text) el.textContent=text
  }
  status('Starting…')
  try {
    const start = await request('/api/workshop/start',{files:p.files, entry:p.entry, input:p.input||''})
    p.job = start.job
    const r = await followRun(p.job,status)
    p.output = [r.stdout && 'STDOUT\n'+r.stdout, r.stderr && 'STDERR\n'+r.stderr,
      'Elapsed '+r.ms+' ms'].filter(Boolean).join('\n\n')
    p.runStatus = r.status
  } catch (error) {
    p.runStatus = 'Run failed'
    p.output = error.message
    if (p.job) await request('/api/code/stop',{job:p.job}).catch(()=>{})
  } finally {
    p.running=false
    p.job=null
    status(p.runStatus)
    if (activeWorkshop()===p) document.querySelector('#ws-output').textContent=p.output
  }
}

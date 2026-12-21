// Transfer large snapshots in small requests under the existing POST limit.
async function importProfile(file) {
  if (!file || file.size > 256*1024*1024) throw Error('Choose a CodeQuest JSON file up to 256 MiB.')
  const text = await file.text()
  const data = JSON.parse(text)
  if (data?.format !== 'codequest-1' || !data.tables || !data.web)
    throw Error('Unrecognized CodeQuest backup.')
  const ok = typeof cqConfirm === 'function'
    ? await cqConfirm({ title: 'Import backup?', message: 'Replace all local progress, projects, reviews and the Web Studio draft? Close other CodeQuest tabs first.', confirmLabel: 'Replace & import', danger: true })
    : confirm('Replace all local progress, projects, reviews and the Web Studio draft? Close other CodeQuest tabs first.')
  if (!ok) return
  const prior = localStorage.getItem('cq-web-draft')
  const post = body => request('/api/profile',body)
  const {token} = await post({action:'begin'})
  let index=0
  for (let i=0; i<text.length;) {
    let end = i+28000
    if (/^[\uDC00-\uDFFF]$/.test(text.charAt(end))) end--
    await post({action:'append',token,index:index++,part:text.slice(i,end)})
    i=end
  }
  // Check browser storage before committing SQLite. Restore the old draft on rejection.
  if (typeof data.web.html!=='string' || typeof data.web.css!=='string' ||
      data.web.html.length>24000 || data.web.css.length>24000) throw Error('Invalid web draft.')
  localStorage.setItem('cq-web-draft', JSON.stringify({html:data.web.html,css:data.web.css}))
  try {
    await post({action:'restore',token,confirm:true})
  } catch (error) {
    if (prior===null) localStorage.removeItem('cq-web-draft')
    else localStorage.setItem('cq-web-draft',prior)
    throw error
  }
  location.reload()
}

async function exportProfile() {
  const data = await request('/api/profile')
  data.web = webDraft
  const link = document.createElement('a')
  link.href = URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  link.download = 'codequest-'+new Date().toISOString().slice(0,10)+'.json'
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}

main.addEventListener('click',async event=>{
  const button = event.target.closest('[data-profile]')
  if (!button) return
  const panel = button.closest('fieldset')
  panel.disabled = true
  const status = panel.querySelector('[role=status]')
  status.textContent = 'Saving pending projects…'
  try {
    await Promise.all([...workshopCache.values()].map(saveWorkshop))
    if (button.dataset.profile==='import')
      await importProfile(panel.querySelector('input').files[0])
    else await exportProfile()
    status.textContent = ''
  } catch(error) {
    status.textContent = error.message
  } finally {
    panel.disabled = false
  }
})

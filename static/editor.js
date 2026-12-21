// Textareas retain the existing draft and save interface.
const editors = new Set()
function disposeEditors() {
  for (const view of editors) view.destroy()
  editors.clear()
}

function cqTabIndentEnabled() {
  try { return localStorage.getItem('cq-tab-indent') === '1' } catch { return false }
}

function insertIndentSpaces(view) {
  const { state } = view
  const spaces = '    '
  const changes = state.changeByRange(range => ({
    changes: { from: range.from, to: range.to, insert: spaces },
    range: { anchor: range.from + spaces.length, head: range.from + spaces.length }
  }))
  view.dispatch(state.update(changes, { userEvent: 'input.indent', scrollIntoView: true }))
  return true
}

function enhanceEditor(field, language) {
  if (!field || !window.CodeMirror) return
  const { EditorView, EditorState, basicSetup, keymap, oneDark, modes } = window.CodeMirror
  const aliases = {
    py: 'python', js: 'javascript', ts: 'typescript', sh: 'bash',
    h: 'c', hpp: 'cpp', json: 'javascript'
  }
  const mode = aliases[language] || language
  const run = field.id === 'ws-source' ? '[data-ws=run]' :
    field.id === 'source-code' ? '[data-lab=run]' : '[data-web=preview]'
  const label = document.querySelector('label[for="' + field.id + '"]')
  const bindings = [{ key: 'Ctrl-Enter', run: () => { document.querySelector(run)?.click(); return true } }]
  if (cqTabIndentEnabled()) {
    bindings.push({ key: 'Tab', run: insertIndentSpaces })
  }
  const view = new EditorView({
    doc: field.value,
    extensions: [
      keymap.of(bindings),
      basicSetup,
      modes[mode]?.() || [],
      document.body.classList.contains('light') ? [] : oneDark,
      EditorView.contentAttributes.of({
        'aria-label': label?.textContent || 'Project source',
        'aria-keyshortcuts': 'Control+Enter',
        'aria-multiline': 'true'
      }),
      EditorState.changeFilter.of(tr => !tr.docChanged || tr.newDoc.length <= 24000),
      EditorView.updateListener.of(update => {
        if (!update.docChanged) return
        field.value = update.state.doc.toString()
        field.dispatchEvent(new Event('input', { bubbles: true }))
      })
    ]
  })
  editors.add(view)
  field.hidden = true
  field.after(view.dom)
  label?.addEventListener('click', () => view.focus())
  field.addEventListener('input', () => {
    const doc = view.state.doc
    if (field.value !== doc.toString())
      view.dispatch({ changes: { from: 0, to: doc.length, insert: field.value } })
  })
}

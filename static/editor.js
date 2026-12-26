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

// Remap CodeMirror's built-in defaultHighlightStyle rules to the strict teal/beige/lemon palette.
function recolorCodeMirrorTokens() {
  const map = new Map([
    ['rgb(119, 0, 136)', { color: '#96C0B7' }],                                   // keyword
    ['rgb(34, 17, 153)', { color: '#96C0B7' }],                                   // atom/bool
    ['rgb(17, 102, 68)', { color: '#FEF6C9', fontWeight: '700' }],                // numbers/literal
    ['rgb(170, 17, 17)', { color: '#D4DFC7' }],                                   // strings
    ['rgb(238, 68, 0)', { color: '#D4DFC7' }],                                    // escape/regexp
    ['rgb(0, 0, 255)', { color: '#96C0B7', textDecoration: 'underline' }],        // definitions/functions
    ['rgb(0, 0, 204)', { color: '#96C0B7', textDecoration: 'underline' }],        // property defs
    ['rgb(51, 0, 170)', { color: '#FEF6C9' }],                                    // local vars
    ['rgb(0, 136, 85)', { color: '#D4DFC7', fontStyle: 'italic' }],               // types/namespaces
    ['rgb(17, 102, 119)', { color: '#D4DFC7', fontStyle: 'italic' }],             // className
    ['rgb(34, 85, 102)', { color: '#96C0B7' }],                                   // special/macro
    ['rgb(153, 68, 0)', { color: '#7fa89e', fontStyle: 'italic' }],               // comments
    ['rgb(255, 0, 0)', { color: '#FEF6C9', textDecoration: 'underline wavy' }],   // invalid
  ])
  for (const sheet of document.styleSheets) {
    if (sheet.ownerNode?.tagName !== 'STYLE') continue
    let rules
    try { rules = sheet.cssRules } catch { continue }
    for (const rule of rules) {
      if (!rule.style?.color) continue
      const next = map.get(rule.style.color)
      if (!next) continue
      rule.style.color = next.color
      if (next.fontWeight) rule.style.fontWeight = next.fontWeight
      if (next.fontStyle) rule.style.fontStyle = next.fontStyle
      if (next.textDecoration) rule.style.textDecoration = next.textDecoration
    }
  }
}

function enhanceEditor(field, language) {
  if (!field || !window.CodeMirror) return
  const { EditorView, EditorState, basicSetup, keymap, modes } = window.CodeMirror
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
  // Strict palette: ink #1d3a35 bg, Lemon Chiffon #FEF6C9 text, Muted Teal #96C0B7 accents.
  const tealTheme = EditorView.theme({
    '&': { backgroundColor: '#1d3a35', color: '#FEF6C9' },
    '.cm-content': { caretColor: '#FEF6C9', color: '#FEF6C9' },
    '.cm-cursor, .cm-dropCursor': { borderLeftColor: '#FEF6C9' },
    '.cm-gutters': { backgroundColor: '#2b5a52', color: '#D4DFC7', borderRight: '1px solid #3f7a70' },
    '.cm-activeLine': { backgroundColor: 'rgba(43, 90, 82, 0.55)' },
    '.cm-activeLineGutter': { backgroundColor: '#1d3a35', color: '#FEF6C9' },
    '&.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground, .cm-selectionBackground, .cm-content ::selection': { backgroundColor: 'rgba(150, 192, 183, 0.35)' },
    '.cm-panels': { backgroundColor: '#2b5a52', color: '#FEF6C9' },
    '.cm-searchMatch': { backgroundColor: '#96C0B7', color: '#1d3a35' },
  }, { dark: true })
  const view = new EditorView({
    doc: field.value,
    extensions: [
      keymap.of(bindings),
      basicSetup,
      modes[mode]?.() || [],
      tealTheme,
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
  recolorCodeMirrorTokens()
  field.hidden = true
  field.after(view.dom)
  label?.addEventListener('click', () => view.focus())
  field.addEventListener('input', () => {
    const doc = view.state.doc
    if (field.value !== doc.toString())
      view.dispatch({ changes: { from: 0, to: doc.length, insert: field.value } })
  })
}

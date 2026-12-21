// Regenerate only when upgrading the vendored dependencies (see vendor notices).
import {basicSetup} from 'codemirror'
import {EditorView, keymap} from '@codemirror/view'
import {EditorState} from '@codemirror/state'
import {StreamLanguage} from '@codemirror/language'
import {oneDark} from '@codemirror/theme-one-dark'
import {python} from '@codemirror/lang-python'
import {javascript} from '@codemirror/lang-javascript'
import {css} from '@codemirror/lang-css'
import {html} from '@codemirror/lang-html'
import {java} from '@codemirror/lang-java'
import {php} from '@codemirror/lang-php'
import {rust} from '@codemirror/lang-rust'
import {go} from '@codemirror/lang-go'
import {sql} from '@codemirror/lang-sql'
import {cpp} from '@codemirror/lang-cpp'
import {c, csharp, kotlin, dart} from '@codemirror/legacy-modes/mode/clike'
import {shell} from '@codemirror/legacy-modes/mode/shell'
import {ruby} from '@codemirror/legacy-modes/mode/ruby'
import {lua} from '@codemirror/legacy-modes/mode/lua'
import {r} from '@codemirror/legacy-modes/mode/r'
const modes = {python, javascript, typescript:()=>javascript({typescript:true}),
  html, css, java, php, rust, go, sql, cpp}
for(const [name,parser] of Object.entries({c,csharp,kotlin,dart,bash:shell,ruby,lua,r}))
  modes[name]=()=>StreamLanguage.define(parser)
window.CodeMirror = {basicSetup, EditorView, EditorState, keymap, oneDark, modes}

import * as m from 'monaco-editor/esm/vs/editor/editor.api'
import 'monaco-editor/esm/vs/editor/contrib/find/browser/findController.js'
import 'monaco-editor/esm/vs/editor/contrib/bracketMatching/browser/bracketMatching.js'
import 'monaco-editor/esm/vs/editor/contrib/hover/browser/hoverContribution.js'
import 'monaco-editor/esm/vs/editor/contrib/suggest/browser/suggestController.js'
import Worker from 'monaco-editor/esm/vs/editor/editor.worker?worker'
;(self as any).MonacoEnvironment={getWorker:()=>new Worker()}
const words='debut fin var const fonction procedure lire ecrire si alors fin_si tantque faire fin_tantque retourne vrai faux'.split(' ')
m.languages.register({id:'lglo',extensions:['.lglo']})
m.languages.setLanguageConfiguration('lglo',{comments:{lineComment:'//'},brackets:[['(',')']],autoClosingPairs:[{open:'(',close:')'}]})
m.languages.setMonarchTokensProvider('lglo',{words,types:['entier','reel','bool'],tokenizer:{root:[
 [/\/\/.*/,'comment'],[/[a-zA-Z_]\w*/,{cases:{'@words':'keyword','@types':'type','@default':'identifier'}}],
 [/\d+(\.\d+)?/,'number'],[/[<>=!+\-*\/]+/,'operator']
]}})
m.languages.registerCompletionItemProvider('lglo',{provideCompletionItems(model,pos){
 const w=model.getWordUntilPosition(pos)
 return {suggestions:[...words,'entier','reel','bool'].map(label=>({label,insertText:label,kind:m.languages.CompletionItemKind.Keyword,range:new m.Range(pos.lineNumber,w.startColumn,pos.lineNumber,w.endColumn)}))}
}})
for(const dark of [true,false]){
 const bg=dark?'#12151e':'#ffffff'
 m.editor.defineTheme(dark?'night':'day',{base:dark?'vs-dark':'vs',inherit:true,
 rules:['keyword','type','identifier','number','operator','comment'].map((token,i)=>({token,foreground:(dark?['c8a3ff','64d6ff','74e3c2','ffb87b','ff8caf','8591a8']:['7436bd','0360a0','007364','ab4706','bb2855','707682'])[i]})),
 colors:{'editor.background':bg,'editorLineNumber.foreground':dark?'#646e85':'#8490a0','editor.lineHighlightBackground':dark?'#1c202e':'#f1f1fb','editor.lineHighlightBorder':'#00000000','editorCursor.foreground':'#9777ff','editorIndentGuide.background1':dark?'#282d3c':'#e6e7ef'}})
}
export {m}

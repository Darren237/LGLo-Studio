import {createRoot} from 'react-dom/client'
import {useState,useEffect,useRef} from 'react'
import {Files,FolderOpen,FilePlus2,Search,Settings2,Sun,Moon,Play,Hammer,Download,ChevronRight,ChevronDown,CodeXml,Terminal,Braces,Network,Table2,Layers,CheckCircle2,CircleX,PanelRight,X,HelpCircle,Keyboard,Copy,Square,SendHorizontal} from 'lucide-react'
import '@fontsource-variable/inter/index.css'
import '@fontsource/jetbrains-mono/latin-400.css'
import {m} from './editor'
import {Ast,Tree,flatten,names} from './Tree'
import './style.css'

type FilesMap=Record<string,string>
type Result={session?:string,waiting?:boolean,tree?:Ast,ir?:any,c?:string,exe?:string,suffix?:string,error:string,output?:string,ms?:number,exit?:number,action?:string}
const headers={'X-Studio':document.querySelector<HTMLMetaElement>('meta[name=lglo]')!.content,'Content-Type':'application/json'}
function save(name:string,content:BlobPart){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([content]));a.download=name;a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
const first='factorielle.lglo'
const fileIcon=<CodeXml size={16} className="violet"/>
const ls=localStorage
function Studio({examples}:{examples:FilesMap}){
 const [files,setFiles]=useState<FilesMap>(()=>({...examples,...JSON.parse(ls.drafts||'{}')}))
 const [file,choose]=useState(files[ls.active]!==undefined?ls.active:first)
 const [tabs,setTabs]=useState([...new Set([file,'test.lglo'])])
 const [dark,theme]=useState(ls.theme!=='day'),[font,size]=useState(Number(ls.font||16))
 const [left,showLeft]=useState(innerWidth>1030),[right,showRight]=useState(innerWidth>740)
 const [panel,setPanel]=useState('Console'),[view,setView]=useState('AST'),[popup,menu]=useState('')
 const [input,setInput]=useState(''),[busy,wait]=useState(''),[res,result]=useState<Result>({error:''})
 const [cursor,position]=useState([1,1]),[fold,collapse]=useState<string[]>([])
 const host=useRef<HTMLDivElement>(null),upload=useRef<HTMLInputElement>(null)
 const editor=useRef<m.editor.IStandaloneCodeEditor>(),seq=useRef(0),timer=useRef(0)
 const views=useRef(new Map<string,m.editor.ICodeEditorViewState|null>())
 const source=files[file]
 const errors=(res.error||(res.exit?res.output?.split('\n').find(line=>line.includes('erreur d'))||'':'')).split('\n').filter(s=>s.trim()&&!s.startsWith('Analyse refusée')).map(msg=>{
  const loc=msg.match(/(?:^|:)(\d+):(\d+)/)
  return {msg:msg.replace('<stdin>:',''),row:loc?+loc[1]:0,col:loc?+loc[2]:1}
 })
 const nodes=res.tree?flatten(res.tree):[]
 const declarations=nodes.filter(n=>['Function','Procedure','Variable','Parameter','Constant'].includes(n.kind))
 function go(row:number,col=1){
  if(!row)return
  const ed=editor.current!
  ed.setPosition({lineNumber:row,column:col});ed.revealLineInCenterIfOutsideViewport(row);ed.focus()
 }
 const jump=(a:Ast)=>go(a.span[0],a.span[1])
 function open(name:string){
  if(innerWidth<=1030)showLeft(false)
  if(file!==name){setInput('');setPanel('Console');choose(name);setTabs(old=>old.includes(name)?old:[...old,name])}
 }
 function add(name:string,code:string){
  if(!name.trim())return
  name=name.trim().replace(/\.lglo$/i,'')
  if(!name||/[\\/:*?"<>|]/.test(name))return alert('Nom de fichier invalide.')
  let key=name+'.lglo',i=2
  while(key in files)key=name+'-'+(i++)+'.lglo'
  setFiles({...files,[key]:code});open(key)
 }
 const create=()=>add(prompt('Nom du programme','programme.lglo')||'','debut\n    ecrire(42);\nfin\n')
 const connection=useRef<AbortController>()
 async function control(value?:string){
  const id=seq.current
  result(old=>({...old,waiting:false}))
  try{
   const r=await fetch('/api/control',{method:'POST',headers,body:JSON.stringify({session:res.session,value,stop:value===undefined})})
   if(!r.ok)throw Error((await r.json()).error)
  }catch(e){
   if(id===seq.current){
    result(old=>old.session?{...old,waiting:true}:old)
    alert(e instanceof Error?e.message:'Session interrompue.')
   }
  }
 }
 async function build(action:string,code=source){
  clearTimeout(timer.current)
  connection.current?.abort()
  connection.current=new AbortController()
  const id=++seq.current
  if(action!=='analyse')setPanel('Console')
  wait(action);result({error:''})
  try{
   const response=await fetch('/api/build',{method:'POST',headers,signal:connection.current.signal,body:JSON.stringify({source:code,input,action,interactive:true})})
   if(response.headers.get('Content-Type')==='application/x-ndjson'){
    const reader=response.body!.pipeThrough(new TextDecoderStream()).getReader()
    let buffer='',complete=false
    while(true){
     const {value,done}=await reader.read()
     if(id!==seq.current)return
     if(done)break
     const lines=(buffer+value).split('\n')
     buffer=lines.pop()!
     for(const line of lines){
      const {append,...part}=JSON.parse(line)
      if(part.waiting)setPanel('Console')
      if(part.ms!==undefined)complete=true
      result(old=>({...old,...part,action,output:(old.output||'')+(append||'').replaceAll('\r','')}))
     }
    }
    if(!complete)throw Error()
    return
   }
   const data=await response.json()
   if(id!==seq.current)return
   result({...data,action})

   if(data.error&&action!=='analyse'&&data.exit===undefined)setPanel('Diagnostics')
  }catch{if(id===seq.current)result({error:'Serveur indisponible. Relancez LGLo Studio puis actualisez la page.'})}
  finally{if(id===seq.current)wait('')}
 }
 function run(){
  build('run')
 }
 useEffect(()=>{
  const ed=editor.current=m.editor.create(host.current!,{model:null,automaticLayout:true,minimap:{enabled:false},fontFamily:'JetBrains Mono, Consolas, monospace',fontLigatures:true,lineNumbersMinChars:3,scrollBeyondLastLine:false,padding:{top:15},renderLineHighlight:'all',overviewRulerLanes:0,hideCursorInOverviewRuler:true,scrollbar:{verticalScrollbarSize:8,horizontalScrollbarSize:8},stickyScroll:{enabled:false},tabSize:4})
  ed.onDidChangeCursorPosition(({position:p})=>position([p.lineNumber,p.column]))
  document.fonts.ready.then(()=>m.editor.remeasureFonts())
  return ()=>ed.dispose()
 },[])
 useEffect(()=>{
  ls.theme=dark?'night':'day';ls.font=font
  m.editor.setTheme(ls.theme)
  editor.current!.updateOptions({fontSize:font,lineHeight:Math.round(font*1.7)})
 },[dark,font])
 useEffect(()=>{
  const ed=editor.current!,uri=m.Uri.from({scheme:'file',path:'/'+file})
  const model=m.editor.getModel(uri)||m.editor.createModel(source,'lglo',uri)
  ed.setModel(model);ed.restoreViewState(views.current.get(file)||null)
  const p=ed.getPosition()!;position([p.lineNumber,p.column])
  ls.active=file;document.title=file+' • LGLo Studio'
  build('analyse',model.getValue())
  const change=model.onDidChangeContent(()=>{
   const code=model.getValue()
   setFiles(old=>({...old,[file]:code}))
   seq.current++;connection.current?.abort();clearTimeout(timer.current);result({error:''});wait('analyse')
   timer.current=window.setTimeout(()=>build('analyse',code),450)
  })
  return ()=>{change.dispose();views.current.set(file,ed.saveViewState());clearTimeout(timer.current);seq.current++;connection.current?.abort()}
 },[file])
 useEffect(()=>{
  try{ls.drafts=JSON.stringify(Object.fromEntries(Object.entries(files).filter(([k,v])=>examples[k]!==v)))}
  catch{alert('Stockage saturé. Téléchargez votre fichier.')}
 },[files])
 useEffect(()=>{
  const model=editor.current!.getModel()!
  m.editor.setModelMarkers(model,'lglo',errors.filter(e=>e.row&&e.row<=model.getLineCount()).map(e=>({severity:m.MarkerSeverity.Error,message:e.msg,startLineNumber:e.row,startColumn:e.col,endLineNumber:e.row,endColumn:model.getWordAtPosition({lineNumber:e.row,column:e.col})?.endColumn||e.col+1})))
 },[res])
 const find=()=>editor.current?.getAction('actions.find')?.run()
 const download=()=>save(file,source)
 const compile=()=>build('compile')
 function inspect(){showRight(!right);if(innerWidth<=740)showLeft(false)}
 function explore(){showLeft(!left);if(innerWidth<=740)showRight(false)}
 useEffect(()=>{
  function keys(e:KeyboardEvent){
   if(e.key==='Escape')menu('')
   const key=e.key.toLowerCase()
   const act=key==='f5'?run:e.ctrlKey&&key==='s'?download:e.ctrlKey&&key==='b'&&e.shiftKey?compile:null
   if(act){e.preventDefault();e.stopPropagation();if(!busy||act===download)act()}
  }
  window.addEventListener('keydown',keys,true);return ()=>window.removeEventListener('keydown',keys,true)
 })
 const menus:Record<string,Record<string,()=>unknown>>={
  Fichier:{'Nouveau programme':create,'Ouvrir un fichier…':()=>upload.current?.click(),'Télécharger le fichier':download,...(file in examples?{'Restaurer cet exemple':()=>{if(confirm('Remplacer les modifications de cet exemple ?'))editor.current!.setValue(examples[file])}}:{})},
  Édition:{'Annuler':()=>editor.current!.trigger('menu','undo',null),'Rétablir':()=>editor.current!.trigger('menu','redo',null),'Rechercher':find},
  Affichage:{Explorateur:explore,Inspecteur:inspect,'Police plus grande':()=>size(Math.min(font+1,26)),'Police plus petite':()=>size(Math.max(font-1,11))},
  Aide:{'Guide rapide':()=>menu('guide')}
 }
 const status=res.waiting?'En attente de saisie':busy?busy==='analyse'?'Analyse…':busy==='run'?'Exécution…':'Compilation…':errors.length?'Échec':res.exit!==undefined?res.exit===0?'Exécution terminée':'Erreur d’exécution':res.exe?'Compilation réussie':res.tree?'Analyse réussie':'Prêt'
 const content=view==='IR'?JSON.stringify(res.ir,null,2):res.c
 function group(title:string,list:string[]){
  const closed=fold.includes(title)
  return list.length>0&&<><button className="folder" onClick={()=>collapse(closed?fold.filter(t=>t!==title):[...fold,title])}>{closed?<ChevronRight/>:<ChevronDown/>}{title}</button>
  {!closed&&list.map(k=><button key={k} title={k} className={'row '+(k===file?'active':'')} onClick={()=>open(k)}>{fileIcon}<span>{k}</span></button>)}</>
 }
 const invalid=['retour_incomplet.lglo','tests_semantiques.lglo']

 return <main className={dark?'':'light'} onClick={()=>menu('')}>
 <header>
 <strong><img src="/logo.svg"/>LGLo <span>Studio</span></strong>
 <nav>{Object.entries(menus).map(([title,items])=><div key={title}>
 <button onClick={e=>{e.stopPropagation();menu(title===popup?'':title)}}>{title}</button>
 {title===popup&&<section className="menu">{Object.entries(items).map(([item,fn])=><button key={item} onClick={e=>{e.stopPropagation();menu('');fn()}}>{item}</button>)}</section>}</div>)}</nav>
 <i/>
 <button className="compile" disabled={!!busy} onClick={compile}><Hammer/>Compiler</button>
 {res.session?<button className="stop" onClick={()=>control()}><Square fill="currentColor"/>Arrêter</button>:<button className="run" disabled={!!busy} onClick={run} title="Exécuter localement un programme de confiance"><Play fill="currentColor"/>Exécuter <kbd>F5</kbd></button>}
 <button title="Changer de thème" onClick={()=>theme(!dark)}>{dark?<Sun/>:<Moon/>}</button>
 <button title="Inspecteur" onClick={inspect}><PanelRight/></button>
 </header>
 <div className="workspace">
 <aside>
 <button title="Explorateur" className={left?'active':''} onClick={explore}><Files/></button>
 <button title="Rechercher" onClick={find}><Search/></button>
 <button title="Télécharger le fichier" onClick={download}><Download/></button>
 <i/>
 <button title="Guide rapide" onClick={e=>{e.stopPropagation();menu('guide')}}><HelpCircle/></button>
 <button title="Réglages d’affichage" onClick={e=>{e.stopPropagation();menu('Affichage')}}><Settings2/></button>
 </aside>
 <input hidden type="file" ref={upload} accept=".lglo,.txt" onChange={async e=>{const f=e.target.files?.[0];e.target.value='';if(f){if(f.size>131072)return alert('Fichier supérieur à 128 Kio.');add(f.name,await f.text())}}}/>
 {left&&<section className="explorer">
 <div className="heading">Explorateur<i/><button title="Nouveau programme" onClick={create}><FilePlus2/></button><button title="Ouvrir un fichier" onClick={()=>upload.current?.click()}><FolderOpen/></button></div>
 <div className="list">
 {group('Mes fichiers',Object.keys(files).filter(k=>!(k in examples)))}
 {group('Exemples',Object.keys(examples).filter(k=>!invalid.includes(k)))}
 {group('Cas d’erreur',invalid)}
 </div>
 <div className="outline"><div className="heading">Structure</div>
 {declarations.map((a,i)=><button className="row" key={i} onClick={()=>jump(a)}><b className={a.kind==='Function'?'blue':'gold'}>{a.kind==='Function'?'ƒ':'◆'}</b>{a.text}<small>{a.type}</small></button>)}</div>
 </section>}
 <section className="center">
 <div className="tabs" ref={el=>el?.querySelector(".current")?.scrollIntoView({block:"nearest",inline:"nearest"})}>{tabs.map(t=><div key={t} className={t===file?'current':''}><button onClick={()=>open(t)}>{fileIcon}{t}</button>{tabs.length>1&&<button title="Fermer l’onglet" onClick={()=>{const next=tabs.filter(x=>x!==t);setTabs(next);if(file===t){setInput("");setPanel("Console");choose(next[0])}}}><X size={14}/></button>}</div>)}</div>
 <div className="crumb">{file in examples?'Exemples':'Mes fichiers'}<ChevronRight size={14}/>{fileIcon}{file}<i/>{declarations.some(a=>a.kind==='Function'&&cursor[0]>=a.span[0]&&cursor[0]<=a.span[2])&&'ƒ Fonction'}</div>
 <div ref={host} className="editor"/>
 <div className="bottom">
 <div className="bar">{['Console','Diagnostics','Entrée'].map((t,i)=><button className={panel===t?'on':''} key={t} onClick={()=>setPanel(t)}>{[<Terminal/>,<CircleX/>,<Keyboard/>][i]}{t}{i===1&&<em className={errors.length?'pink':''}>{errors.length}</em>}</button>)}<i/>
 {res.exe&&<button className="green" title="Télécharger le programme compilé" onClick={()=>save(file.slice(0,-5)+res.suffix,Uint8Array.from(atob(res.exe!),c=>c.charCodeAt(0)))}><Download/>{res.suffix||'Binaire'}</button>}
 </div>
 <div className="output" aria-live="polite">
 {panel==='Entrée'?<><label>Valeurs pour lire(), une par ligne. Cliquez ensuite sur Exécuter.</label><textarea autoFocus placeholder="Saisissez vos valeurs ici…" value={input} onChange={e=>setInput(e.target.value)}/></>:panel==='Diagnostics'?errors.length?errors.map((e,i)=><button className="error" key={i} onClick={()=>go(e.row,e.col)}>{e.msg}</button>):busy?'Analyse en cours…':'Aucun diagnostic.':<>
 <div className="command"><span className="violet">❯</span> {(busy||res.action)==='run'?'Exécution':(busy||res.action)==='compile'?'Compilation':'Analyse'} · {file}</div>
 {res.output!==undefined&&<pre>{res.output}</pre>}
 {res.waiting&&<form className="prompt" onSubmit={e=>{e.preventDefault();const value=String(new FormData(e.currentTarget).get("value")).trim();if(value&&!/\s/.test(value))control(value);else alert("Saisissez une seule valeur.")}}>
 <label htmlFor="value">lire()</label><input name="value" id="value" ref={el=>{if(el&&document.activeElement!==el){el.focus();el.scrollIntoView({block:"nearest"})}}} required maxLength={127} placeholder="Valeur puis Entrée"/><button title="Envoyer"><SendHorizontal/></button></form>}
 {res.error&&<pre className="pink">{res.error}</pre>}
 <div className={'result '+(errors.length||res.exit?'pink':busy?'violet':'green')}>{busy?<Terminal/>:errors.length||res.exit?<CircleX/>:<CheckCircle2/>}{status}{res.exit!==undefined?' · code '+res.exit:''}<small>{res.ms!==undefined&&res.ms+' ms'}</small></div>
 </>}
 </div></div></section>
 {right&&<section className="inspect"><div className="bar">{['AST','Symboles','IR','C'].map((t,i)=><button key={t} onClick={()=>setView(t)} className={view===t?'on':''}>{[<Network/>,<Table2/>,<Layers/>,<Braces/>][i]}{t}</button>)}</div>
 {!res.tree?<div className="empty">{busy?status:'Consultez les diagnostics pour poursuivre.'}</div>:view==='AST'?<Tree key={file} root={res.tree} jump={jump}/>:view==='Symboles'?<div className="list"><div className="caption">Table des symboles<small>{declarations.length} déclarations</small></div>
 {declarations.map((a,i)=><button key={i} className="symbol" onClick={()=>jump(a)}><b className="blue">{a.text}</b>{names[a.kind]} · {a.type}<small>L {a.span[0]}</small></button>)}</div>:content?<><div className="caption">{view==='IR'?'Représentation intermédiaire':'Code C généré'}<i/><button title="Copier" onClick={()=>navigator.clipboard.writeText(content)}><Copy/></button><button title="Télécharger" onClick={()=>save(file.slice(0,-5)+(view==='IR'?'.json':'.c'),content)}><Download/></button></div><pre>{content}</pre></>:<div className="empty">Génération indisponible</div>}</section>}
 </div>
 <footer><span className={errors.length?'pink':'green'}>●</span>{status}<i/>Ln {cursor[0]}, Col {cursor[1]} <span>UTF-8</span><CodeXml/> LGLo</footer>
 {popup==='guide'&&<div className="overlay"><article><button onClick={()=>menu('')}><X/></button><h2>LGLo Studio</h2>
 <p>Les brouillons restent dans ce navigateur. Utilisez Ctrl + S pour télécharger une copie du fichier.</p>
 <p>Ctrl + Maj + B compile le programme. Le bouton de téléchargement dans la console récupère l’exécutable.</p>
 <p>F5 lance le programme sur ce PC. N’exécutez que du code de confiance. Pour lire(), saisissez chaque valeur dans la console ou préparez les valeurs dans Entrée.</p>
 <p>Cliquez sur un nœud, un symbole ou un diagnostic pour rejoindre la ligne. Les signes + et − déplient ou replient les branches.</p></article></div>}
 </main>
}
fetch('/api/examples',{headers}).then(r=>r.json()).then(examples=>createRoot(document.getElementById('root')!).render(<Studio examples={examples}/>)).catch(()=>document.body.innerText='Relancez LGLo Studio et actualisez la page.')

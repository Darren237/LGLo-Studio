import {useState,useRef,useLayoutEffect} from 'react'
import {Minus,Plus,Maximize,Network,ListTree} from 'lucide-react'
export type Ast={kind:string,type:string,text?:string,span:number[],children:Ast[]}
export const names:Record<string,string>={Program:'Programme',Block:'Bloc',Variables:'Déclaration',Variable:'Variable',Constant:'Constante',Function:'Fonction',Procedure:'Procédure',Parameter:'Paramètre',Assign:'Affectation',Read:'Lecture',Write:'Écriture',If:'Condition',While:'Boucle',Return:'Retour',Call:'Appel',Identifier:'Identifiant',Literal:'Valeur',Binary:'Opération'}
export const flatten=(a:Ast):Ast[]=>[a,...a.children.flatMap(flatten)]
const labels:Record<string,string>={Function:'ƒ ',Parameter:'',Write:'écrire',If:'si',Return:'retourne',Call:'',Binary:'',Program:'◇ Programme'}
const palette:Record<string,string>={Function:'blue',Procedure:'blue',Call:'blue',Parameter:'gold',Literal:'gold',Identifier:'gold',Write:'green',Read:'green',Return:'green',If:'pink',While:'pink'}
type Box={a:Ast,x:number,y:number,w:number,child:Box[],label:string,fold:boolean}
export function Tree({root,jump}:{root:Ast,jump:(a:Ast)=>void}){
 const [selected,select]=useState(root),[toggles,toggle]=useState(new Set<Ast>()),[zoom,setZoom]=useState(1)
 const area=useRef<HTMLDivElement>(null)
 const [size,resize]=useState([400,650])
 useLayoutEffect(()=>{const observer=new ResizeObserver(([e])=>resize([e.contentRect.width,e.contentRect.height]))
 observer.observe(area.current!);return ()=>observer.disconnect()},[])
 const boxes:Box[]=[]
 let height=0
 function layout(a:Ast,d=0,left=0):{node:Box,width:number}{
  const label=((labels[a.kind]??(a.text?'':names[a.kind]||a.kind))+(a.text||'')+(a.kind==='Call'?'()':'')).slice(0,21)
  const w=Math.max(53,label.length*7.3+27)
  const kids=a.children.flatMap(c=>c.kind==='Block'&&c.children.length?c.children:[c])
  const fold=(d>=4||kids.length>6||d===3&&a.kind==='Binary'&&a.text==='*')!==toggles.has(a)
  const node:Box={a,x:0,y:36+d*94,w,label,child:[],fold}
  boxes.push(node)
  height=Math.max(height,node.y+48)
  let width=0
  if(!fold)for(const k of kids){
   const sub=layout(k,d+1,left+width)
   node.child.push(sub.node)
   width+=sub.width
  }
  if(width<w+12){
   const shift=(b:Box)=>{b.x+=(w+12-width)/2;b.child.forEach(shift)}
   node.child.forEach(shift)
   width=w+12
  }
  node.x=left+width/2
  return {node,width}
 }
 const {width}=layout(root)
 const scale=Math.min(1.15,(size[0]-22)/width,(size[1]-20)/height)*zoom
 const [mode,setMode]=useState<'auto'|'list'|'graph'>('auto')
 const list=mode==='list'||(mode==='auto'&&scale<.68&&zoom===1)
 function outline(b:Box,depth=0):JSX.Element{
  const {a}=b
  function expand(){const next=new Set(toggles);next.has(a)?next.delete(a):next.add(a);toggle(next)}
  return <div key={boxes.indexOf(b)}>
   <div className={'branch '+(palette[a.kind]||'violet')+(a===selected?' picked':'')} style={{paddingLeft:10+depth*16}}>
   {a.children.length?<button title={b.fold?'Déplier':'Replier'} onClick={expand}>{b.fold?<Plus/>:<Minus/>}</button>:<span>·</span>}
   <button onClick={()=>{select(a);jump(a)}}>{b.label}<small>{names[a.kind]} · L {a.span[0]}</small></button></div>
   {b.child.map(c=>outline(c,depth+1))}
  </div>
 }
 const drag=useRef<number[]>([])
 return <div className="tree">
 <div className="caption">Arbre syntaxique abstrait <small>{flatten(root).length} nœuds</small></div>
 <div className={list?"canvas outlineTree":"canvas"} ref={area} onPointerDown={e=>{if(list)return;const p=e.currentTarget;if((e.target as Element).closest('g'))return;p.setPointerCapture(e.pointerId);drag.current=[e.clientX+p.scrollLeft,e.clientY+p.scrollTop]}}
 onPointerMove={e=>{if(e.currentTarget.hasPointerCapture(e.pointerId))e.currentTarget.scrollTo(drag.current[0]-e.clientX,drag.current[1]-e.clientY)}}>
 {list?outline(boxes[0]):<svg width={width*scale} height={height*scale} viewBox={'0 0 '+width+' '+height}>
 {boxes.map(({x,y,child},i)=>child.map((c,j)=><path key={i+'-'+j} stroke="var(--wire)" strokeWidth="1.7" fill="none" d={['M',x,y+16,'C',x,y+65,c.x,c.y-63,c.x,c.y-16].join(' ')}/>))}
 {boxes.map(({a,x,y,w,label,fold},i)=>{
 const pick=()=>{select(a);jump(a)}
 function expand(){const next=new Set(toggles);next.has(a)?next.delete(a):next.add(a);toggle(next)}
 return <g key={i} transform={'translate('+x+' '+y+')'} className={palette[a.kind]||'violet'} role="button" tabIndex={0} onKeyDown={e=>{if(e.key==='Enter')pick();if(e.key===' ')expand()}} onClick={pick}>
 <title>{(a.text||names[a.kind])+' · ligne '+a.span[0]}</title>
 <rect x={-w/2} y="-17" width={w} height="34" rx="9" stroke="currentColor" strokeWidth={selected===a?2.5:1} fill="var(--surface)"/>
 <rect x={-w/2} y="-17" width={w} height="34" rx="9" fill="currentColor" opacity={selected===a?.24:.1}/>
 <text textAnchor="middle" y="4.5" fontSize="13" fontWeight="600" fill="currentColor">{label}</text>
 {!!a.children.length&&<g onClick={e=>{e.stopPropagation();expand()}}><circle cy="20" r="9" fill="var(--surface)" stroke="currentColor"/><text y="24" textAnchor="middle" fontSize="14" fill="currentColor">{fold?'+':'−'}</text></g>}
 </g>})}</svg>}</div>
 <div className="zoom"><button onClick={()=>setMode(list?"graph":"list")}>{list?<><Network/>Graphique</>:<><ListTree/>Liste</>}</button>{!list&&<><button title="Réduire" onClick={()=>setZoom(Math.max(.5,zoom/1.25))}><Minus/></button>{Math.round(scale*100)}%<button title="Agrandir" onClick={()=>setZoom(zoom*1.25)}><Plus/></button><button title="Ajuster" onClick={()=>setZoom(1)}><Maximize/></button></>}</div>
 <button className="details" onClick={()=>jump(selected)}><Network/>{names[selected.kind]} · {selected.type}<small>L {selected.span[0]} &nbsp; Col {selected.span[1]}</small></button></div>
}

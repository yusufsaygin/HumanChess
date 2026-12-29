import {Chess} from './chess.js'
import {center,classify} from './review.mjs'
import {near,win} from './maia.mjs'
import {t} from './language.mjs'
const $=id=>document.getElementById(id)
const labels={best:'En iyi',excellent:'Mükemmel',good:'İyi',inaccuracy:'İsabetsiz',mistake:'Hata',blunder:'Büyük hata',brilliant:'Şahane',forced:'Zorunlu'}
const value={p:1,n:3,b:3,r:5,q:9,k:0}
function offered(m){
 if(!m||m.promotion||value[m.piece]-(value[m.captured]||0)<2)return false
 return new Chess(m.after).moves({verbose:true}).some(x=>x.to===m.to&&value[x.piece]<value[m.piece])
}
function mark(button,grade){
 if(!button||!grade)return
 button.dataset.grade=grade
 button.title=t(labels[grade])
 button.setAttribute('aria-label',button.textContent+' · '+button.title)
}
const symbols={brilliant:'!!',best:'★',excellent:'!',good:'✓',inaccuracy:'?!',mistake:'?',blunder:'??',forced:'→'}
export function showGrade(move,lines,index){
 $('moveBadge')?.remove()
 const caption=$('grade')
 caption.textContent=''
 if(!move||!lines)return
 const grade=classify(lines,move.lan,offered(move))
 if(!grade)return
 mark($('m'+index),grade)
 caption.textContent=move.san+' · '+t(labels[grade])
 caption.className=grade
 const badge=document.createElement('span')
 badge.id='moveBadge'
 badge.className=grade
 badge.textContent=symbols[grade]
 badge.setAttribute('role','img')
 badge.setAttribute('aria-label',caption.textContent)
 document.querySelector('[data-square="'+move.to+'"]').append(badge)
}
export function decorate(lines,flip,selected){
 const svg=$('arrows')
 svg.replaceChildren()
 if(!lines)return
 if(selected||$('toggleArrows').getAttribute('aria-pressed')==='false')return
 near(lines).slice(0,3).forEach((uci,i)=>{
  const [x,y]=center(uci.slice(0,2),flip),[a,b]=center(uci.slice(2,4),flip)
  const angle=Math.atan2(b-y,a-x)*180/Math.PI,length=Math.hypot(b-y,a-x)-.1
  const path=document.createElementNS(svg.namespaceURI,'path')
  path.setAttribute('transform','translate('+x+' '+y+') rotate('+angle+')')
  path.setAttribute('d',`M.19 -.067 H${length-.38} V-.22 L${length} 0 L${length-.38} .22 V.067 H.19Z`)
  path.setAttribute('fill',i?'#318bea':'#119962')
  path.setAttribute('opacity',i?'.68':'.92')
  svg.prepend(path)
 })
}
export function priorMoves(games,current,fen){
 const g=games[current]
 if(!g)return []
 const turn=fen.split(' ')[1]==='w'?0:1,name=g.names[turn]
 if(!name||name==='?')return []
 const key=fen.split(' ').slice(0,4).join(' ')
 const out=[]
 games.forEach((other,i)=>{
  if(i===current||other.names[turn]?.toLowerCase()!==name.toLowerCase())return
  if(g.stamp&&other.stamp?other.stamp>=g.stamp:i<=current)return
  const move=other.moves.find(m=>m.before.split(' ').slice(0,4).join(' ')===key)
  if(move)out.push(move.lan)
 })
 return out
}
let graphWorker,points=[],current=0
const chart=typeof document==='undefined'?null:$('graph')
export function cursor(i){
 current=i
 $('marker').setAttribute('x1',100*i/Math.max(1,points.length-1))
 $('marker').setAttribute('x2',$('marker').getAttribute('x1'))
}
export function graph(positions,go,cache){
 graphWorker?.terminate()
 points=Array(positions.length).fill(null)
 chart.toggleAttribute('hidden',positions.length<2)
 $('curve').setAttribute('d','')
 if(positions.length<2)return
 cursor(current)
 for(const b of document.querySelectorAll('[data-grade]'))mark(b,b.dataset.grade)
 const jump=i=>go(Math.max(0,Math.min(points.length-1,i)))
 chart.onclick=e=>jump(Math.round((points.length-1)*(e.clientX-chart.getBoundingClientRect().left)/chart.clientWidth))
 const w=graphWorker=new Worker('./stockfish-17.1-lite-single-03e3232.js')
 let j=0,last
 const send=s=>w.postMessage(s)
 function draw(){
  let d='M0 50'
  for(let k=0;k<j;k++)d+=' L'+100*k/(points.length-1)+' '+(100-100*points[k])
  $('curve').setAttribute('d',d+' V50 Z')
 }
 function step(){
  while(j<positions.length){
   const fen=positions[j],b=new Chess(fen)
   if(!cache.has(fen)&&!b.isGameOver()){
    last=null;send('position fen '+fen);send('go depth 10');return
   }
   const p=b.isGameOver()?Number(b.isCheckmate()?0:.5):win({value:cache.get(fen)})
   points[j]=b.turn()==='w'?p:1-p
   if(j>0){
    const loss=(points[j-1]-points[j])*(b.turn()==='b'?1:-1)
    const button=$('m'+j)
    if(!button?.dataset.grade)mark(button,loss<=.02?'excellent':loss<=.05?'good':loss<=.10?'inaccuracy':loss<=.20?'mistake':'blunder')
   }
   j++
   if(j%4===0)draw()
  }
  draw();w.terminate()
 }
 w.onmessage=({data:s})=>{
  if(w!==graphWorker)return
  if(s==='uciok')send('isready')
  if(s==='readyok')step()
  const m=s.match(/^info depth \d+ .*score (cp|mate) (-?\d+)/)
  if(m)last=m[1]==='mate'?Math.sign(+m[2])*10000:+m[2]
  if(s.startsWith('bestmove')){
   if(last===null){w.terminate();return}
   cache.set(positions[j],last);step()
  }
 }
 send('uci')
}

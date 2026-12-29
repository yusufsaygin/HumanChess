import {win} from './maia.mjs'

export function personalize(base,previous){
 const p={...base}
 let n=0
 for(const uci of previous.slice(-29)){
   if(!Object.hasOwn(base,uci))continue
   p[uci]+=1/5
   n++
 }
 for(const m of Object.keys(p))p[m]/=1+n/5
 return p
}
export function classify(lines,uci,sacrifice=false){
 const first=lines[0],played=lines.find(x=>x.uci===uci)
 if(!played)return ''
 if(lines.length===1)return 'forced'
 const loss=win(first)-win(played)
 if(first.uci===uci){
   if(sacrifice&&win(first)-win(lines[1])>.05&&win(first)>=.5)return 'brilliant'
   return 'best'
 }
 return loss<=.02?'excellent':loss<=.05?'good':loss<=.10?'inaccuracy':loss<=.20?'mistake':'blunder'
}
export function center(square,flip){
 const x=square.charCodeAt(0)-97+.5,y=8.5-Number(square[1])
 return flip?[8-x,8-y]:[x,y]
}

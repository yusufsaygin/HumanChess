// SPDX-License-Identifier: GPL-3.0-only
// HumanChess adaptation of CSSLab's tensor.ts and maia.ts. See MAIA.md.
export function tokens(fen){
 const [placement,side]=fen.split(' '), data=new Float32Array(768)
 placement.split('/').forEach((rank,r)=>{
   let sq=(side==='b'?r:7-r)*8
   for(const p of rank){
     if(+p){sq+=+p;continue}
     const channel=('PNBRQKpnbrqk'.indexOf(p)+(side==='b'?6:0))%12
     data[12*(sq++)+channel]=1
   }
 })
 return data
}
export async function predict(ort,session,map,fen,rating,legal){
 const elo=new ort.Tensor('float32',Float32Array.of(rating),[1])
 const output=await session.run({tokens:new ort.Tensor('float32',tokens(fen),[1,64,12]),elo_self:elo,elo_oppo:elo})
 return distribution(legal,indices(map,fen,legal).map(i=>output.logits_move.data[i]))
}
export function indices(map,fen,legal){
 const black=fen.split(' ')[1]==='b'
 return legal.map(u=>map[black?u.replace(/[1-8]/g,x=>9-x):u])
}
export function distribution(legal,logits){
 const max=Math.max(...logits)
 if(!Number.isFinite(max))throw Error('Invalid policy')
 const weights=logits.map(x=>Math.exp(x-max)), total=weights.reduce((a,b)=>a+b)
 return Object.fromEntries(legal.map((u,i)=>[u,weights[i]/total]))
}
// Lichess Win%, from the side to move. See MAIA.md for the threshold.
export const win=x=>x.mate?Number(x.value>0):1/(1+Math.exp(-0.00368208*x.value))
export function near(lines){
 const best=win(lines[0])
 return lines.filter(x=>best-win(x)<=0.05).map(x=>x.uci)
}
export function shortest(lines){
 const a=lines[0]
 return a.mate&&a.value>0?lines.filter(x=>x.mate&&x.value===a.value).map(x=>x.uci):[]
}
export const difficulty=p=>p>.6?'Kolay':p>=.3?'Orta':'Zor'

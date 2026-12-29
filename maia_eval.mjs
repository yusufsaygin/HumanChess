import * as ort from 'onnxruntime-web'
import {readFileSync as read} from 'node:fs'
import {predict,near} from './maia.mjs'
ort.env.wasm.numThreads=1
const session=await ort.InferenceSession.create(read(process.argv[2]),{executionProviders:['wasm']})
const map=JSON.parse(read('all_moves_maia3.json'))
const bins=Array.from({length:5},()=>({n:0,sum:0,hits:0,brier:0}))
for(const line of read(process.argv[3],'utf8').trim().split('\n')){
 const [fen,rating,played,g,rows]=JSON.parse(line)
 const lines=rows.map(([uci,m,cp])=>({uci,mate:m!==null,value:m??cp}))
 if(lines.length!==new Set(lines.map(x=>x.uci)).size||!lines.some(x=>x.uci===played))throw Error("Invalid moves")
 const policy=await predict(ort,session,map,fen,rating,lines.map(x=>x.uci))
 const good=near(lines),p=good.reduce((v,u)=>v+policy[u],0),hit=+good.includes(played)
 const b=bins[g]
 b.n++;b.sum+=p;b.hits+=hit;b.brier+=(hit-p)**2
}
if(bins.some(b=>b.n!==1000||!Number.isFinite(b.sum)))throw Error("Incomplete benchmark")
console.log(JSON.stringify(bins))

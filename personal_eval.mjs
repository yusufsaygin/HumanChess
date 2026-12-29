import * as ort from 'onnxruntime-web'
import {readFileSync as read} from 'node:fs'
import {predict} from './maia.mjs'
import {personalize} from './review.mjs'
ort.env.wasm.numThreads=1
const session=await ort.InferenceSession.create(read(process.argv[2]),{executionProviders:['wasm']})
const map=JSON.parse(read('all_moves_maia3.json'))
const metrics=[{hits:0,logLoss:0},{hits:0,logLoss:0}]
const rows=read(process.argv[3],'utf8').trim().split('\n')
for(const line of rows){
 const [fen,elo,played,history,legal]=JSON.parse(line)
 const base=await predict(ort,session,map,fen,elo,legal)
 for(const [i,p] of [base,personalize(base,history)].entries()){
  metrics[i].hits+=Number(legal.reduce((a,b)=>p[b]>p[a]?b:a)===played)
  metrics[i].logLoss-=Math.log(p[played])/rows.length
 }
}
console.log(JSON.stringify({n:rows.length,metrics}))

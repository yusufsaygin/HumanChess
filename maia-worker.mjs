// SPDX-License-Identifier: GPL-3.0-only
import {predict} from './maia.mjs'
const cdn='https://cdn.jsdelivr.net/npm/onnxruntime-web@1.23.2/dist/'
const url='https://raw.githubusercontent.com/CSSLab/maia-platform-frontend/53759b352ecfd128e6643cc67289c4bc4e107fd6/public/maia3/maia3_simplified.onnx'
const sha='47172964fecdc8ee8018e15059dc679baef550766bc7adacec227ada1288624b'
async function valid(bytes){
 const digest=await crypto.subtle.digest('SHA-256',bytes)
 return Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,'0')).join('')===sha
}
async function model(){
 let cache
 try{
   cache=await caches.open('humanchess-maia3')
   const bytes=await (await cache.match(url))?.arrayBuffer()
   if(bytes&&await valid(bytes))return bytes
 }catch{}
 const response=await fetch(url)
 if(!response.ok)throw Error('model '+response.status)
 const bytes=await response.arrayBuffer()
 if(!await valid(bytes))throw Error('SHA-256')
 try{await cache?.put(url,new Response(bytes))}catch{}
 return bytes
}
async function load(){
 const [ort,map,bytes,wasm]=await Promise.all([import(cdn+'ort.wasm.min.mjs'),
   fetch('./all_moves_maia3.json').then(r=>r.json()),model(),
   fetch(cdn+'ort-wasm-simd-threaded.wasm').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null)])
 if(wasm)ort.env.wasm.wasmBinary=wasm
 ort.env.wasm.numThreads=1
 ort.env.wasm.wasmPaths=cdn
 const session=await ort.InferenceSession.create(bytes,{executionProviders:['wasm']})
 return {ort,map,session}
}
let ready,pending,busy=false
self.onmessage=async({data})=>{
 pending=data
 if(busy)return
 busy=true
 while(pending){
   try{
     const {ort,map,session}=await (ready??=load())
     const {key,fen,rating,legal}=pending
     pending=null
     const policy=await predict(ort,session,map,fen,rating,legal)
     postMessage({key,policy})
   }catch(e){
     console.error(e)
     pending=ready=null
     postMessage({error:true})
   }
 }
 busy=false
}

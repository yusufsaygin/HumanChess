import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {difficulty,near,predict,tokens} from './maia.mjs'
import {Chess} from './chess.js'
const map=JSON.parse(readFileSync('all_moves_maia3.json'))
assert.equal(Object.keys(map).length,4352)
assert.deepEqual([.299,.3,.6,.601].map(difficulty),['Zor','Orta','Orta','Kolay'])
const line=(uci,value,mate=false)=>({uci,value,mate})
assert.deepEqual(near([line('a',18),line('b',-2),line('c',-3),line('d',2,true)]),['a','b'])
assert.deepEqual(near([2,2,-2,3].map((m,i)=>line(i,m,true))),[0,1])
const start=new Chess().fen()
assert.deepEqual(tokens(start),tokens(start.replace(' w ',' b ')))
assert.equal(tokens(start)[3],1)
const logits=new Float32Array(4352)
logits[map.a7a8n]=Math.log(3)
logits[map.a1a1]=500
const session={run:async()=>({logits_move:{data:logits}})}
const policy=await predict({Tensor:class{}},session,map,'8/8/8/8/8/8/p7/8 b',500,['a2a1n','a2a1q'])
assert.ok(Math.abs(policy.a2a1n-.75)<1e-6)

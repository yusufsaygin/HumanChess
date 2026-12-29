import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {difficulty,near,shortest,predict,tokens} from './maia.mjs'
import {Chess} from './chess.js'
const map=JSON.parse(readFileSync('all_moves_maia3.json'))
assert.equal(Object.keys(map).length,4352)
assert.deepEqual([.299,.3,.6,.601].map(difficulty),['Zor','Orta','Orta','Kolay'])
const line=(uci,value,mate=false)=>({uci,value,mate})
assert.deepEqual(near([line('a',0),line('b',-54),line('c',-55)]),['a','b'])
const winning=[line('a',1,true),line('b',5,true),line('c',900),line('d',0),line('e',-2,true)]
assert.deepEqual(near(winning),['a','b','c'])
assert.deepEqual(shortest(winning),['a'])
assert.deepEqual(shortest([line('a',-3,true)]),[])
assert.deepEqual(near([line('a',1500),line('b',900),line('c',400)]),['a','b'])
const start=new Chess().fen()
assert.deepEqual(tokens(start),tokens(start.replace(' w ',' b ')))
assert.equal(tokens(start)[3],1)
const logits=new Float32Array(4352)
logits[map.a7a8n]=Math.log(3)
logits[map.a1a1]=500
const session={run:async()=>({logits_move:{data:logits}})}
const policy=await predict({Tensor:class{}},session,map,'8/8/8/8/8/8/p7/8 b',500,['a2a1n','a2a1q'])
assert.ok(Math.abs(policy.a2a1n-.75)<1e-6)

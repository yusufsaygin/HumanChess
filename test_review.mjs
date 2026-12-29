import assert from 'node:assert/strict'
import {center,classify,personalize} from './review.mjs'
import {priorMoves} from './features.js'
assert.deepEqual(center('a1',false),[.5,7.5])
assert.deepEqual(center('a1',true),[7.5,.5])
const list=[0,-10,-40,-90,-200,-500].map((value,i)=>({uci:String(i),value}))
assert.deepEqual(list.map(x=>classify(list,x.uci)),['best','excellent','good','inaccuracy','mistake','blunder'])
assert.equal(classify([list[0],list[4]],'0',true),'brilliant')
assert.equal(classify([list[0]],'0'),'forced')
const p={e2e4:.4,d2d4:.6}
assert.deepEqual(personalize(p,[]),p)
const adjusted=personalize(p,['e2e4','x'])
assert.ok(Math.abs(adjusted.e2e4-.5)<1e-8)
const game=(stamp,lan,name='A')=>({stamp,names:[name,'B'],moves:[{before:'x w - - 0 1',lan}]})
assert.deepEqual(priorMoves([game('2','a'),game('3','b'),game('1','c'),game('1','d','D')],0,'x w - - 3 4'),['c'])

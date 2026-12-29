// node test_motifs.mjs
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Chess} from './chess.js'
import {assess,motif} from './motifs.js'
const db=JSON.parse(readFileSync('mate_models.json'))
for(const [fen,name] of [
 ['6rk/5Npp/8/8/8/8/8/K7 b - - 0 1','smother'],
 ['R5k1/5ppp/8/8/8/8/8/1K6 b - - 0 1','back'],
 ['7k/6Q1/5K2/8/8/8/8/8 b - - 0 1','contact']
])assert.equal(motif(new Chess(fen)),name)
for(const [d,fen,line] of [
 [1,'6k1/5ppp/8/8/8/8/R7/1K6 w - - 0 1','a2a8'],
 [2,'8/p3r1kp/5p2/1B3qp1/1pP5/6K1/P5P1/3R4 b - - 8 35','f5f4 g3h3 f4h4'],
 [3,'8/p3r1kp/5p2/1Bq3p1/1pP5/5K2/P5P1/3R4 b - - 6 34','c5e3 f3g4 e3f4 g4h5 f4h4'],
 [4,'8/p1p2Qpk/7p/8/3P2R1/3bqP2/P5K1/4r3 b - - 5 36','e3g1 g2h3 d3f1 g4g2 g1g2 h3h4 g2h3']
]){
 const b=new Chess(fen),choices=b.moves({verbose:true})
 const at=r=>assess(db,b,choices,d,line.split(' '),r,'blitz','')
 assert.equal(at(2501).prob,null)
 for(const mode of ['rapid','bullet','blitz','classical']){
   const result=assess(db,b,choices,d,line.split(' '),2500,mode,'')
   assert.ok(result.prob>0&&result.prob<1)
   console.log(d,mode,result.pooled?'all':'specific')
   assert.equal(result.pooled,mode==='classical')
 }
 console.log(d,at(500),at(1500))
 if(db.models[d].weights)assert.ok(at(1500).prob>0&&at(1500).prob<1)
 if(d===1)assert.notEqual(at(500).prob,at(501).prob)
}

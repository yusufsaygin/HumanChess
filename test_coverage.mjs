import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {reference} from './coverage.js'

const x={'rapid:0':[2,8],'rapid:200':[11,22],'rapid:400':[17,38],
 'rapid:0:low':[1,3],'blitz:0':[30,30],'rapid:2000':[40,41]}
assert.deepEqual(reference(x,101,'rapid'),{n:30,hits:13,label:'100–399 · rapid',wide:true})
assert.equal(reference(x,101,'rapid',':low'),null)
assert.equal(reference(x,450,'rapid').n,38)
assert.equal(reference(x,1200,'rapid').label,'Tüm puanlar · rapid')
assert.equal(reference(x,0,'rapid'),null)
assert.equal(reference(x,500,'bullet'),null)
function coverage(file,site){
 const data=JSON.parse(readFileSync(file))
 const main=site==='Lichess'?data.platforms.Lichess:data
 const mates=main.mates||JSON.parse(readFileSync('mate_models.json'))
 const modes=['bullet','blitz','rapid']
 if(site==='Lichess')modes.push('classical')
 for(const [kind,groups] of [['first',main.first],['equivalent',main.equivalent],...Object.entries(mates.models).map(([d,m])=>['M'+d,m.groups])]){
   let exact=0,covered=0,total=0,low=0,lowExact=0
   for(const mode of modes){
     for(let r=site==='Lichess'?500:100;r<=2500;r+=200){
       const ref=reference(groups,r,mode)
       total++
       if(ref)covered++
       if(ref&&!ref.wide)exact++
       if(r<800){low++;if(ref&&!ref.wide)lowExact++}
       if(ref)assert.ok(ref.hits<=ref.n&&ref.n>=30)
     }
   }
   assert.equal(covered,total)
   console.log(site,kind,{total,exact,covered,low,lowExact})
 }
}
coverage(process.argv[2]||'chesscom.json','Chess.com')
coverage(process.argv[3]||'human_stats.json','Lichess')

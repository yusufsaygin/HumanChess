import {Chess} from './chess.js'

const names={smother:'Boğmaca matı',back:'Son yatay matı',contact:'Vezirle temas matı',
 queen:'Vezir matı',rook:'Kale matı',bishop:'Fil matı',knight:'At matı',pawn:'Piyon matı',other:'Diğer mat'}
const distance=(a,b)=>Math.max(Math.abs(a.charCodeAt(0)-b.charCodeAt(0)),Math.abs(a[1]-b[1]))

export function motif(b){
 const side=b.turn(),pieces=b.board().flat().filter(Boolean)
 const king=pieces.find(p=>p.type==='k'&&p.color===side).square
 const attackers=b.attackers(king,side==='w'?'b':'w')
 if(attackers.length!==1)return 'other'
 const sq=attackers[0],piece=b.get(sq).type
 if(piece==='n'){
   const adjacent=('ah'.includes(king[0])?2:3)*('18'.includes(king[1])?2:3)-1
   if(pieces.filter(p=>p.color===side&&distance(king,p.square)===1).length===adjacent)return 'smother'
 }
 if(piece==='q'&&distance(king,sq)===1)return 'contact'
 if('rq'.includes(piece)&&sq[1]===king[1]&&king[1]===(side==='w'?'1':'8'))return 'back'
 return {q:'queen',r:'rook',b:'bishop',n:'knight',p:'pawn'}[piece]||'other'
}

export function assess(db,board,choices,d,pv,rating,mode,clock){
 let model=db?.models[d]
 if(!model)return null
 const mates=choices.filter(m=>m.san.endsWith('#')).map(m=>m.lan).sort()
 const line=d===1?[mates[0]]:pv
 if(line?.length!==2*d-1)return null
 const end=new Chess(board.fen())
 let first
 try{for(const u of line){const m=end.move(u);first??=m}}catch{return null}
 if(!end.isCheckmate())return null
 const kind=motif(end),checks=choices.filter(m=>/[+#]/.test(m.san)).length
 const explanation=[names[kind],d===1?mates.length+' mat hamlesi':/[+#]/.test(first.san)?'Şahla başlıyor':'Şahsız başlıyor',checks+' şah seçeneği'].join(' · ')
 if(!rating||rating>2500)return {explanation,prob:null}
 const bin=Math.floor(rating/100)
 function supported(model,mode){
 if(!model)return false
 const support=model.support[mode]||{}
 const nearby=[bin-1,bin,bin+1].reduce((sum,k)=>sum+(support[k]||0),0)
 const key=mode+':'+Math.floor(rating/200)*200
 const selected=model.groups[key+clock]?.[1]||0
 return model.weights&&support[bin]&&nearby>=30&&selected>=10&&(model.support.types[kind]||0)>=30
 }
 const pooled=!supported(model,mode)
 if(pooled){
   model=model.pooled
   mode='all'
   if(!supported(model,mode))return {explanation,prob:null}
 }
 const key=mode+':'+Math.floor(rating/200)*200
 const total=model.groups[key][1]
 const predict=low=>{
   const z=(rating-1500)/500
   const xs=[1,z,z*z,mode==='bullet',mode==='rapid',mode==='classical',low,z*low,
       Math.log(choices.length),checks/5,board.board().flat().filter(Boolean).length/16,
       Math.log(mates.length||1),!!first.captured,/[+#]/.test(first.san),...db.types.map(t=>t===kind)]
   const logit=xs.reduce((sum,x,i)=>sum+x*model.weights[i],0)
   return 1/(1+Math.exp(-logit))
 }
 const weight=clock?Number(clock===':low'):(model.groups[key+':low']?.[1]||0)/total
 return {explanation,pooled,prob:weight*predict(1)+(1-weight)*predict(0)}
}

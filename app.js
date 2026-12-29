import {language,t,phrase,english} from './language.mjs'
import {showGrade,decorate,graph,cursor,priorMoves} from './features.js?v=badge1'
import {personalize} from './review.mjs'
import {win,near,difficulty,shortest} from './maia.mjs?v=win1'
import {reference} from './coverage.js'
import {assess} from './motifs.js'
import {Chess} from './chess.js'
const $=id=>document.getElementById(id)
const demo='1. e4 e5 2. Nf3 d6 3. d4 Bg4 4. dxe5 Bxf3 5. Qxf3 dxe5 6. Bc4 Nf6 7. Qb3 Qe7 8. Nc3 c6 9. Bg5 b5 10. Nxb5 cxb5 11. Bxb5+ Nbd7 12. O-O-O Rd8 13. Rxd7 Rxd7 14. Rd1 Qe6 15. Bxd7+ Nxd7 16. Qb8+ Nxb8 17. Rd8#'
let positions,history,players,index,board,flipped=false,tab='engine',worker,timer,results,serial=0
const cache=new Map(),reviews=new Map()
let gradeWorker
function lastMove(){
 const move=history[index-1]
 showGrade(move,move&&(cache.get(move.before)||reviews.get(move.before)),index)
}
function reviewLast(){
 gradeWorker?.terminate()
 const move=history[index-1]
 lastMove()
 if(!move||cache.has(move.before)||reviews.has(move.before))return
 gradeWorker=search(move.before,9,(lines)=>{
   if(reviews.size>=128)reviews.delete(reviews.keys().next().value)
   reviews.set(move.before,lines)
   lastMove()
 })
}
let fromGame=false,rating=1500, accountData=null, lookupId=0
const refresh=()=>{if(board)render()}
function setRating(value,who,match=false){
 fromGame=match
 $('capNotice').textContent=value>2500?value+t(' puan, analiz için 2500 ile sınırlandı.'):''
 if(value>2500)value=2500
 rating=value
 $('identity').textContent=who
 $('scale').value=value||1500
 $('elo').value=value||''
 $('scale').style.opacity=value?1:.35
 refresh()
}
function selectPace(){
 if(!accountData){if(fromGame)manual(1500);else refresh();return}
 const mode=$('pace').value,score=accountData.ratings[mode]
 if(!score){if(!gameRating(accountData.name,$('network').value))setRating(null,accountData.name+' · '+t('Bu tempoda puan yok'));return}
 setRating(score,accountData.name+' · '+score)
}
function manual(v){
 lookupId++;accountData=null;$('lookupBtn').disabled=false
 setRating(v,t('Manuel puan'))
}
$('scale').oninput=e=>manual(+e.target.value)
$('elo').onchange=e=>manual(Math.max(100,Math.round(+e.target.value||1500)))
$('elo').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();e.target.blur()}}
$('account').oninput=()=>{if(accountData||$('lookupBtn').disabled||fromGame){lookupId++;accountData=null;$('lookupBtn').disabled=false;setRating(null,t('Yeni profil ara'))}}
$('pace').onchange=selectPace
function syncSpeed(site,select){
 const unsupported=site==='Chess.com'
 select.querySelector('[value="classical"]').disabled=unsupported
 if(unsupported&&select.value==='classical')select.value='rapid'
}
$('network').onchange=()=>{
 syncSpeed($('network').value,$('pace'))
 manual(accountData?1500:rating||1500)
}
$('platform').onchange=()=>syncSpeed($('platform').value,$('speed'))
$('why').onclick=()=>$('method').showModal()
$('dismiss').onclick=()=>$('method').close()
function gameRating(name,network){
 const g=library[+$('games').value]
 if(!g||!g.label||g.label.toLowerCase()!==$('pace').value||g.source!==network)return false
 const side=g.pair.findIndex(v=>v.toLowerCase()===name.toLowerCase())
 const value=g.ratings[side]
 if(!value||!Number.isFinite(value))return false
 setRating(value,name+' · '+t('Maç puanı'),true)
 return true
}
async function lookup(name,network){
 const id=++lookupId
 accountData=null;setRating(null,t('Puan aranıyor…'))
 $('lookupBtn').disabled=true
 try{
  if(!/^[a-z0-9_-]{2,40}$/i.test(name))throw Error()
  const li=network==='Lichess',user=encodeURIComponent(name.toLowerCase())
  const url=li?'https://lichess.org/api/user/'+user:'https://api.chess.com/pub/player/'+user+'/stats'
  const data=await (await request(url)).json()
  if(id!==lookupId)return
  const ratings={}
  for(const mode of ['rapid','blitz','bullet','classical']){
   const perf=data.perfs?.[mode]
   const v=li?(perf?.games?perf.rating:null):data['chess_'+mode]?.last?.rating
   if(Number.isFinite(v))ratings[mode]=v
  }
  if(!Object.keys(ratings).length)throw Error()
  accountData={name,ratings}

  selectPace()
 }catch{if(id===lookupId&&!gameRating(name,network))setRating(null,t('Puan alınamadı · Elle gir'))}
 finally{if(id===lookupId)$('lookupBtn').disabled=false}
}
$('lookup').onsubmit=e=>{e.preventDefault();lookup($('account').value.trim(),$('network').value)}
let gmRates
fetch('./gm_rates.json').then(r=>r.json()).then(db=>{gmRates=db;refresh()}).catch(()=>{gmRates=null;refresh()})
function compareGM(mate,mode,clock){
 const row=gmRates?.[mode+':'+mate+clock]
 const label=mode+' · M'+mate+' · '+$('clock').selectedOptions[0].text+' · '
 if(gmRates===undefined)return t('Yükleniyor…')
 if(!gmRates)return t('GM verisi yüklenemedi')
 if(!row||row[1]<30||row[2]<5)return label +t('Yetersiz veri')+' ('+(row?.[1]||0)+t(' karar)')
 const [hits,n,players]=row
 return label+pct(hits/n)+' · '+players+' GM · '+interval(hits,n)
}
let mateDB
fetch('./mate_models.json').then(r=>r.json()).then(db=>{mateDB=db;refresh()}).catch(()=>{mateDB=null;refresh()})
let chesscom
fetch('./chesscom.json?v=9').then(r=>{if(!r.ok)throw Error();return r.json()})
 .then(data=>{chesscom=data;refresh()}).catch(()=>{chesscom=null;refresh()})
let humanStats=null, loadFailed=false
fetch('./human_stats.json?v=9').then(r=>{if(!r.ok)throw Error();return r.json()})
 .then(d=>{humanStats=d;refresh()}).catch(()=>{loadFailed=true;refresh()})
$('clock').onchange=refresh
const pct=x=>x.toLocaleString(english?'en':'tr',{style:'percent',maximumFractionDigits:1})
function interval(h,n){
 const z=1.96,p=h/n,d=1+z*z/n,mid=(p+z*z/(2*n))/d
 const delta=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return h+'/'+n+' · '+t('%95 GA')+' '+pct(Math.max(0,mid-delta))+'–'+pct(Math.min(1,mid+delta))
}
const policies=new Map()
let maiaWorker,maiaKey,policy,maiaFailed=false
function failed(){
 maiaWorker?.terminate()
 maiaWorker=null
 maiaFailed=true
 render()
}
$('retryMaia').onclick=()=>{maiaFailed=false;maiaKey=null;render()}
function forecast(over){
 const fen=board.fen(),key=over||!rating?null:fen+'|'+rating
 const approx=$('network').value==='Chess.com'
 $('estimateTitle').textContent='Maia‑3 · '+(rating||'—')+(approx?' · '+t('yaklaşık'):'')
 $('maiaNote').textContent=(approx?t('Chess.com puanı yaklaşık kullanılır. '):'')+t('Lichess puanı · Tempo modele girmez.')
 if(key!==maiaKey){
   policy=policies.get(key)||null
   maiaKey=key
   if(key&&!policy&&!maiaFailed){
     try{
       if(!maiaWorker){
         maiaWorker=new Worker('./maia-worker.mjs?v=2',{type:'module'})
         maiaWorker.onerror=failed
         maiaWorker.onmessage=({data})=>{
           if(data.error)return failed()
           if(policies.size>=128)policies.delete(policies.keys().next().value)
           policies.set(data.key,data.policy)
           if(data.key===maiaKey){policy=data.policy;render()}
         }
       }
       maiaWorker.postMessage({key,fen,rating,legal:board.moves({verbose:true}).map(m=>m.from+m.to+(m.promotion||''))})
     }catch{failed()}
   }
 }
 const good=policy&&results?near(results):null
 const mass=moves=>moves.reduce((s,u)=>s+policy[u],0)
 const p=good?mass(good):null
 const prior=good?priorMoves(library,+$('games').value,fen):[]
 const personal=prior.length?personalize(policy,prior):null
 $('personal').textContent=personal?t('Kişisel')+' · '+pct(good.reduce((s,u)=>s+personal[u],0))+' · '+prior.length+' '+t('önceki oyun'):''
 const fast=good?shortest(results):[]
 $('fastMate').textContent=fast.length?t('En kısa mat (M')+results[0].value+') · '+pct(mass(fast)):''
 $('estimate').textContent=p===null?'—':pct(p)
 $('percent').style.width=(p||0)*100+'%'
 $('difficulty').textContent=p===null?'':t(difficulty(p))
 $('retryMaia').hidden=!maiaFailed||!key
 $('maiaStatus').textContent=!key?(over?t('Oyun sonu'):t('Puan seç')):maiaFailed?t('Maia yüklenemedi'):!policy?t('Maia yükleniyor…'):!results?t('Motor bekleniyor…'):
   (fast.length?t('Kazancı koruyan'):t('İyi hamle olasılığı'))
 const next=history[index]
 $('playedPolicy').textContent=policy&&next?t('Oynanan ')+next.san+' · '+pct(policy[next.from+next.to+(next.promotion||'')]):''
}
function hitRate(a,over){
 const mode=$('pace').value,low=Math.floor(rating/200)*200,key=mode+':'+low
 const site=$('network').value,cc=site==='Chess.com'
 const data=cc?chesscom:humanStats?.platforms?.[site]
 const db=cc?chesscom?.mates:mateDB
 const choices=over?[]:board.moves({verbose:true})
 const n=choices.length
 const mate=choices.some(m=>m.san.endsWith('#'))?1:a?.mate&&a.value>=2&&a.value<=4&&a.depth>=12?a.value:0
 const clock=$('clock').value
 let band=Math.max(100,low)+'–'+(low+199)+' · '+mode
 const missing=(cc?chesscom===null:loadFailed)?t('Veri yüklenemedi'):(cc?chesscom===undefined:!humanStats)?t('Yükleniyor…'):!rating?t('Puan seç'):!data?t('Bu platform için veri yok'):t('Yetersiz veri')
 const get=kind=>reference(data?.[kind],rating,mode)
 const book=rating&&baseFen===new Chess().fen()&&index<10&&data?.book?.[key+'|'+history.slice(0,index).map(m=>m.san).join(' ')]
 const opening=book&&book[0]>=30&&!mate&&!over
 let pooled=false,title=t('İlk tercih · grup oranı'),source=missing,info='',value=null,eq=null,basis=missing
 if(over){source=t('Oyun sonu');basis=''}
 else if(n===1){value=eq=1;source=basis=t('Tek yasal hamle')}
 else if(opening){
   const [total,top]=book
   title=t('En sık oynanan · ')+top[0][0]
   value=top[0][1]/total
   source=interval(top[0][1],total)
   info=top.map(([m,h])=>m+' '+pct(h/total)).join('  ·  ')
   basis=t('Açılış tercihleri')
 }else if(mate){
   const group=reference(db?.models[mate]?.groups,rating,mode,clock)
   if(group)band=group.label
   const pair=group?[group.hits,group.n]:null
   title=(english?'Mate in '+mate+' · ':mate+' hamlede mat · ')+(cc&&mate>1?t('şahlı diziler'):t('grup oranı'))
   if(group?.wide)title+=' · '+band
   if(pair&&pair[1]>=30){
     value=pair[0]/pair[1]
     source=interval(...pair)
   }else if(pair)source=pair[1]+t(' gözlem · oran için en az 30 gerekli')
   const quiet=cc&&mate>1&&!/[+#]/.test(a?.moves?.[0]||'')
   const result=quiet?null:assess(db,board,choices,mate,a?.pv,rating,mode,clock)
   pooled=!!result?.pooled
   eq=result?.prob??null
   info=result?.explanation||''
   basis=eq!==null?rating+(pooled?'':' · '+mode)+' · '+t('ilk hamle tahmini')+(pair&&pair[1]<100?' · '+t('az veri'):''):quiet?t('Şah çekmeyen ilk hamle için tahmin yok'):!data?missing:db===null?t('Model yüklenemedi'):!db?t('Yükleniyor…'):!result?t('Tam mat dizisi bekleniyor'):t('Model için yetersiz veri')

 }else{
   const first=get('first'),near=get('equivalent')
   if(first?.wide)title+=' · '+first.label
   if(first){band=first.label;value=first.hits/first.n;source=interval(first.hits,first.n)}
   if(near){eq=near.hits/near.n;basis=(near.wide?near.label+' · ':'')+interval(near.hits,near.n)}
 }
 $('eqTitle').textContent=mate&&n>1?t('Mat modeli · grup verisinden'):t('Yakın hamle dâhil · grup oranı')
 $('rateTitle').textContent=title
 $('rate').textContent=value===null?'—':pct(value)

 $('origin').textContent=source
 $('equivalent').textContent=eq===null?'—':pct(eq)
 $('equivalentCount').textContent=basis

 $('count').textContent=rating&&data&&!over?phrase(band):''
 $('count').title=t('Ölçümün kapsadığı puanlar ve tempo')
 $('equivalent').closest('.equiv').hidden=!!opening||over||!!(mate&&value!==null&&eq===null)
 if(mate&&eq===null&&info)info='M'+mate+' · '+info
 $('observed').textContent=phrase(info)
 $('clock').hidden=!mate||n<2
 $('gm').hidden=!mate||n<2||$('network').value!=='Lichess'
 $('gmResult').textContent=$('gm').hidden?'':compareGM(mate,mode,clock)
}

function init(text,sample=false){
 const game=new Chess(),fen=text.includes('/')&&/^[prnbqkPRNBQK1-8/]+ [wb] /.test(text)
 if(fen)game.load(text);else game.loadPgn(text)
 const moves=game.history({verbose:true})
 if(!fen&&!moves.length)throw Error()
 const hdr=game.getHeaders()
 original=moves.slice();baseFen=moves[0]?.before||game.fen();fork=null;history=moves;positions=[moves[0]?.before||game.fen(),...moves.map(m=>m.after)]
 players=sample?['Paul Morphy','Duke & Count']:[hdr.White==='?'?'Beyaz':hdr.White||'Beyaz',hdr.Black==='?'?'Siyah':hdr.Black||'Siyah']
 $('event').textContent=sample?t('Opera Oyunu · 1858'):fen?(text===new Chess().fen()?t('Başlangıç konumu'):'FEN'):moves.length+t(' yarım hamle')
 rebuild()
 show(sample?20:Math.max(0,moves.length-1))
}
function rebuild(){
 const moves=history
 positions=[baseFen,...moves.map(m=>m.after)]
 $('moves').closest('article').hidden=!moves.length
 $('moves').replaceChildren()
 if(!moves.length)$('moves').innerHTML='<p style="padding:16px">Henüz hamle yok</p>'
 let row
 moves.forEach((m,i)=>{
 if(!row||m.color==='w'){row=document.createElement('div');row.className='turn';row.innerHTML='<small>'+m.before.split(' ')[5]+'.</small>'; $('moves').append(row)}
 const b=document.createElement('button');b.textContent=m.san;b.style.gridColumn=m.color==='w'?2:3;b.id='m'+(i+1);b.onclick=()=>show(i+1);row.append(b)
 })
 graph(positions,show,scores)
}
function paint(){
 const last=history[index-1],squares=board.board().flat()
 if(flipped)squares.reverse()
 $('board').innerHTML=squares.map((p,i)=>{
 const j=flipped?63-i:i,file='abcdefgh'[j%8],rank=8-Math.floor(j/8),sq=file+rank
 return '<div data-square="'+sq+'" '+(p?.color===board.turn()?'data-own ':'')+'class="sq '+((j%8+rank)%2?'dark':'')+([last?.from,last?.to].includes(sq)?' last':'')+'">'+(i%8?'':'<b>'+rank+'</b>')+(i<56?'':'<i>'+file+'</i>')+(p?'<img draggable="false" alt="'+sq+' '+p.color+p.type+'" src="'+p.color+p.type.toUpperCase()+'.png">':'')+'</div>'
 }).join('')
 for(const [id,n] of [['top',flipped?0:1],['bottom',flipped?1:0]]){
 const el=$(id);el.innerHTML='<div class="avatar"></div><span></span><small>'+(n?t('Siyah'):t('Beyaz'))+'</small>';el.querySelector('span').textContent=t(players[n]);el.firstChild.classList.toggle('black',!!n);el.lastChild.hidden=t(players[n])===el.lastChild.textContent;el.classList.toggle('turnNow',!board.isGameOver()&&board.turn()===(n?'b':'w'))
 }
 $('fill').parentElement.style.alignItems=flipped?'start':'end'
}
function show(i){
 const previousFen=board?.fen()
 clearDrag();selected=null
 $('branch').hidden=fork===null
 $('branchMoves').textContent=fork===null?'':history.slice(fork).map(m=>m.before.split(' ')[5]+(m.color==='w'?'. ':'... ')+m.san).join('  ')
 $('branchMoves').scrollLeft=$('branchMoves').scrollWidth
 index=Math.max(0,Math.min(positions.length-1,i));board=new Chess(positions[index]);paint();cursor(index)
 document.querySelector('.here')?.classList.remove('here')
 const b=$('m'+index);b?.classList.add('here')
 $('moves').scrollTop=b?b.parentElement.offsetTop-$('moves').firstChild.offsetTop-$('moves').clientHeight/2+16:0
 for(const id of ['prev','start'])$(id).disabled=!index
 for(const id of ['next','end'])$(id).disabled=index===history.length
 $('side').textContent=board.turn()==='w'?t('Beyaz oynar'):t('Siyah oynar')
 if(results&&results[0].depth>=9&&history[index-1]?.before===previousFen){
   if(reviews.size>=128)reviews.delete(reviews.keys().next().value)
   reviews.set(previousFen,results)
 }
 results=null;serial++;clearTimeout(timer);worker?.terminate();reviewLast();render()
 if(board.isGameOver())return
 if(cache.has(board.fen())){results=cache.get(board.fen());render();return}
 timer=setTimeout(analyze,140)
}
function analyze(){
 const fen=board.fen()
 worker=search(fen,14,lines=>{
   if(cache.size>=128)cache.delete(cache.keys().next().value)
   cache.set(fen,lines)
 },lines=>{results=lines;render()})
}
function search(fen,limit,done,progress){
 const count=new Chess(fen).moves().length
 let complete
 const id=serial,w=new Worker('./stockfish-17.1-lite-single-03e3232.js'),lines={}
 const send=s=>w.postMessage(s)
 w.onerror=()=>{if(progress&&id===serial)$('detail').textContent=t('Motor başlatılamadı. Sayfayı yenileyin.')}
 w.onmessage=({data:s})=>{
 if(id!==serial)return
 if(s==='uciok'){send('setoption name MultiPV value '+count);send('isready')}
 if(s==='readyok'){send('position fen '+fen);send('go depth '+limit)}
 const m=s.match(/^info depth (\d+).*?multipv (\d+) score (cp|mate) (-?\d+).*? pv (.+)/)
 if(m){
 const [,depth,n,kind,v,pv]=m
 if(+depth<6)return
 const game=progress?new Chess(fen):null,moves=[]
 if(progress)for(const u of pv.trim().split(' ').slice(0,3)){try{moves.push(game.move(u).san)}catch{break}}
 lines[n]={pv:pv.trim().split(' '),uci:pv.split(' ')[0],depth:+depth,mate:kind==='mate',value:+v,moves}
 if(+n===count&&+depth>=6){
   const batch=Object.values(lines)
   if(batch.every(x=>x.depth===+depth)&&new Set(batch.map(x=>x.uci)).size===count){complete=batch;progress?.(batch)}
 }
 }
 if(s.startsWith('bestmove')){w.terminate();if(complete)done(complete)}
 }
 send('uci')
 return w
}
function fmt(x){let v=x.value*(board.turn()==='w'?1:-1);return x.mate?(v<0?'−':'')+'M'+Math.abs(v):(v>0?'+':'')+(v/100).toFixed(2)}
function render(){
 const d=$('detail'),over=board.isGameOver(),mate=board.isCheckmate(),a=results?.[0]
 decorate(results,flipped,selected)
 forecast(over)
 hitRate(a,over)
 $('score').textContent=over?(mate?t('Mat'):'½–½'):a?fmt(a):'…'
 $('best').textContent=a?t('En iyi hamle   ')+a.moves[0]:over?t('Oyun sonu'):t('Hesaplanıyor…')
 $('depth').textContent=a?t('Derinlik ')+a.depth:''
 const cp=mate?-10000:a?(a.mate?Math.sign(a.value)*10000:a.value):0
 $('fill').style.height=(50+49*Math.tanh(cp*(board.turn()==='w'?1:-1)/500))+'%'
 if(over){$('side').textContent=t('Oyun sonu');d.textContent=mate?(board.turn()==='w'?t('Siyah kazandı'):t('Beyaz kazandı')):t('Berabere');return}
 if(!a){d.textContent='';return}
 if(tab==='engine'){d.innerHTML=results.map(x=>'<button class="row line" data-uci="'+x.uci+'"><b>'+x.moves[0]+'</b><span>'+x.moves.slice(1).join(' ')+'</span><strong>'+(policy?pct(policy[x.uci]):'')+'</strong><em>'+fmt(x)+'</em></button>').join('');if(results.length>3){const more=document.createElement('button');more.textContent=d.classList.contains('expanded')?t('Daha az'):t('Tüm hamleler ↓');more.onclick=()=>{d.classList.toggle('expanded');render()};d.append(more)}return}

}
for(const name of ['engine','profile'])$(name).onclick=()=>{tab=name;$('stats').hidden=name!=='profile';$('detail').hidden=name==='profile';for(const t of ['engine','profile'])$(t).classList.toggle('active',t===tab);render()}
$('flip').onclick=()=>{flipped=!flipped;paint();lastMove();render()}
$('prev').onclick=()=>show(index-1);$('next').onclick=()=>show(index+1);$('start').onclick=()=>show(0);$('end').onclick=()=>show(history.length)
document.onkeydown=e=>{if(!document.querySelector('dialog[open]')&&!e.target.closest('input,select')&&['ArrowLeft','ArrowRight'].includes(e.key))show(index+(e.key==='ArrowLeft'?-1:1))}
$('open').onclick=()=>{$('speed').value=$('pace').value;$('platform').value=$('network').value;$('user').value=$('account').value;$('error').textContent='';syncSpeed($('platform').value,$('speed'));$('modal').showModal()}
$('close').onclick=()=>$('modal').close()
$('file').onchange=async e=>{const f=e.target.files[0];if(f)$('entry').value=await f.text()}
let library=[],reader,task=0
function stopScan(){
 task++;reader?.terminate();reader=null;$('run').textContent=t('Hesapla')
}
function openGame(n,ply){
 $('games').value=n
 const item=library[n]
 init(item.text,item.sample);if(item.label)$('event').textContent=item.label+' · '+item.moves.length+t(' yarım hamle')
 if(fromGame&&!gameRating($('account').value.trim(),$('network').value))setRating(null,t('Puan seç'))
 if(ply!=null)show(ply)
}
function archive(input,user='',sample=false,label=''){
 const items=[],names=new Map()
 for(const text of [...new Set(input)].slice(0,30)){
  try{
   const g=new Chess()
   if(/^[prnbqkPRNBQK1-8/]+ [wb] /.test(text))g.load(text)
   else g.loadPgn(text)
   const h=g.getHeaders(),moves=g.history({verbose:true})
   if(!moves.length&&!text.includes('/'))continue
   const n=items.length+1
   const pair=sample?['Paul Morphy','Duke & Count']:['White','Black'].map((c,i)=>h[c]&&h[c]!=='?'?h[c]:(i?'Siyah':'Beyaz')+' · '+n)
   const stamp=[h.UTCDate||h.Date,h.UTCTime||h.StartTime].filter(Boolean).join(' ')
   items.push({names:[h.White,h.Black],stamp:stamp.includes('?')?'':stamp,text,sample,pair,moves,label,source:label?$('platform').value:null,ratings:[Number(h.WhiteElo),Number(h.BlackElo)],result:h.Result||'*'})
   if(moves.length)for(const name of pair)names.set(name,(names.get(name)||0)+1)
  }catch{}
 }
 if(!items.length)throw Error(t('Geçerli standart maç bulunamadı. PGN veya FEN metnini kontrol et.'))
 stopScan();library=items
 $('games').replaceChildren(...items.map((g,i)=>new Option((i+1)+'.  '+g.pair.join('  –  ')+'   '+g.result,i)))
 $('games').hidden=items.length===1
 const sorted=[...names.keys()].sort((a,b)=>names.get(b)-names.get(a))
 $('person').replaceChildren(...sorted.map(n=>new Option(n+' ('+names.get(n)+')',n)))
 $('person').value=sorted.find(n=>n.toLowerCase()===user.toLowerCase())||sorted[0]||''
 $('run').disabled=!names.size
 resetReport();openGame(0);$('modal').close()
 $('engine').click()
}
function resetReport(){
 stopScan();$('report').textContent=$('person').value?'':t('Önce bir oyun ekle.')
}
$('person').onchange=resetReport
$('games').onchange=()=>openGame(+$('games').value)
const splitPGN=text=>text.trim().split(/\n(?=\s*\[Event\s+")/).map(s=>s.trim()).filter(Boolean)
$('load').onclick=()=>{try{archive(splitPGN($('entry').value))}catch(e){$('error').textContent=e.message}}
$('demo').onclick=()=>archive([demo],'',true)
async function request(url){
 const res=await fetch(url,{signal:AbortSignal.timeout(18000),credentials:'omit'})
 if(!res.ok)throw Error()
 return res
}
$('fetch').onclick=async()=>{
 const user=$('user').value.trim().toLowerCase()
 if(!/^[a-z0-9_-]{2,40}$/.test(user)){$('error').textContent=t('Kullanıcı adını kontrol et.');return}
 $('fetch').disabled=true;$('error').textContent=t('Maçlar aranıyor…')
 const source=$('platform').value,speed=$('speed').value,label=$('speed').selectedOptions[0].text,token=++loadId
 try{
  let games=[]
  if(source==='Lichess'){
   const res=await request('https://lichess.org/api/games/user/'+user+'?max=10&ongoing=false&perfType='+speed+'&clocks=false&evals=false')
   games=splitPGN(await res.text()).filter(s=>/\[Result "(1-0|0-1|1\/2-1\/2)"\]/.test(s))
  }else{
   const base='https://api.chess.com/pub/player/'+user+'/games/'
   const data=await (await request(base+'archives')).json()
   for(const url of data.archives.slice(-3).reverse()){
    if(!url.startsWith(base))continue
    const month=await (await request(url)).json()
    games.push(...month.games.reverse().filter(g=>g.rules==='chess'&&g.time_class===speed&&g.pgn).map(g=>g.pgn))
    if(games.length>=10)break
   }
  }
  if(token!==loadId||!$('modal').open)return
  if(!games.length){$('error').textContent=label+t(' maçı bulunamadı.')+(source==='Chess.com'?t(' Son üç aktif ay tarandı.'):'');return}
  syncSpeed(source,$('pace'));$('pace').value=speed;archive(games.slice(0,10),user,false,label);$('account').value=user;$('network').value=source;lookup(user,source)
 }catch{if(token!==loadId)return;$("error").textContent=source+t(' üzerinden maç alınamadı. Kullanıcı adını kontrol et veya PGN dosyasını yükle.')}
 finally{if(token===loadId)$("fetch").disabled=false}
}
const scores=new Map()
$('run').onclick=async()=>{
 if(reader){stopScan();$('report').textContent=t('Tarama durduruldu.');return}
 const id=++task,name=$('person').value,r=$('report'),jobs=[]
 library.forEach((g,n)=>g.moves.forEach((m,i)=>{
  if(g.pair[m.color==='w'?0:1]===name&&new Chess(m.before).moves().length>1)jobs.push({m,n,i})
 }))
 if(!jobs.length){r.textContent=t('İncelenecek karar yok.');return}
 $('run').textContent=t('Durdur')
 const w=reader=new Worker('./stockfish-17.1-lite-single-03e3232.js')
 let finish,fail,last,watch
 const send=s=>w.postMessage(s)
 w.onmessage=({data:t})=>{
  if(t==='uciok')send('isready')
  if(t==='readyok')finish()
  const match=t.match(/^info depth \d+ .*score (cp|mate) (-?\d+)/)
  if(match)last=match[1]==='mate'?Math.sign(+match[2])*10000:+match[2]
  if(t.startsWith('bestmove'))Number.isFinite(last)?finish(last):fail()
 }
 w.onerror=()=>fail?.()
 function wait(cmd){return new Promise((resolve,reject)=>{
  fail=reject;finish=val=>{clearTimeout(watch);resolve(val)};watch=setTimeout(reject,25000);send(cmd)
 })}
 async function score(fen){
  if(scores.has(fen))return scores.get(fen)
  const g=new Chess(fen)
  if(g.isGameOver())return g.isCheckmate()?-10000:0
  last=null;send('position fen '+fen)
  const val=await wait('go depth 10');scores.set(fen,val);return val
 }
 try{
  r.textContent=t('Motor hazırlanıyor…');await wait('uci')
  const misses=[]
  for(const [j,job] of jobs.entries()){
   if(id!==task)return
   const {m}=job
   r.textContent=(j+1)+' / '+jobs.length+t(' karar inceleniyor · ')+m.san
   const before=await score(m.before)
   if(id!==task)return
   const after=await score(m.after)
   if(id!==task)return
   if(win({value:before})-win({value:-after})>0.05)misses.push(job)
  }
  const correct=jobs.length-misses.length
  r.innerHTML='<div class="row between"><strong class="stat">'+pct(correct/jobs.length)+'</strong><span>'+correct+' / '+jobs.length+' '+t('iyi hamle')+'</span></div><div class="track"><div style="width:'+100*correct/jobs.length+'%"></div></div>'
  if(misses.length)r.append(t('İncelenecek hamleler '))
  for(const {m,i,n} of misses.slice(0,12)){
   const btn=document.createElement('button')
   btn.textContent=(n+1)+' · '+m.before.split(' ')[5]+(m.color==='b'?'...':'. ')+m.san
   btn.onclick=()=>openGame(n,i);r.append(btn)
  }
  if(misses.length>12)r.append(t(' İlk 12 konum gösteriliyor.'))
 }catch{if(id===task)r.textContent=t('Tarama tamamlanamadı. Yeniden dene.')}
 finally{clearTimeout(watch);if(id===task)stopScan()}
}
let original=[],baseFen,fork=null,selected=null,drag=null,loadId=0
$('modal').onclose=()=>{loadId++;$('fetch').disabled=false}
$('user').onkeydown=e=>{if(e.key==='Enter')$('fetch').click()}
for(const field of ['speed','platform','user'])$(field).oninput=()=>{loadId++;$('fetch').disabled=false;$('error').textContent=''}
function pick(sq){
 selected=sq
 decorate(results,flipped,selected)
 for(const el of $('board').children)el.classList.remove('picked','target')
 if(!sq)return
 const cell=s=>$('board').querySelector('[data-square="'+s+'"]')
 cell(sq).classList.add('picked')
 for(const m of board.moves({square:sq,verbose:true}))cell(m.to).classList.add('target')
}
function play(uci){
 if(board.isGameOver())return
 const game=new Chess(positions[index])
 let move
 try{move=game.move(uci)}catch{pick(null);return}
 if(history[index]?.lan===move.lan){show(index+1);return}
 if(fork===null||index<=fork){
  if(original[index]?.lan===move.lan){history=original.slice();fork=null;rebuild();show(index+1);return}
  fork=index
 }
 history=history.slice(0,index).concat(move)
 rebuild();show(index+1)
}
$('return').onclick=()=>{const back=fork;fork=null;history=original.slice();rebuild();show(back)}
$('detail').onclick=e=>{const el=e.target.closest('[data-uci]');if(el)play(el.dataset.uci)}
function moveTo(from,to){
 const moves=board.moves({square:from,verbose:true}).filter(m=>m.to===to)
 if(!moves.length){pick(null);return}
 if(moves.length===1){play(moves[0].lan);return}
 $('promos').replaceChildren()
 for(const m of moves){
  const button=document.createElement('button')
  button.innerHTML='<img alt="'+m.promotion+'" src="'+m.color+m.promotion.toUpperCase()+'.png">'
  button.onclick=()=>{$('promotion').close();play(m.lan)}
  $('promos').append(button)
 }
 $('promotion').showModal()
}
$('cancelPromo').onclick=()=>$('promotion').close()
function clearDrag(){
 $('ghost')?.remove()
 drag?.el.classList.remove('dragging')
 drag=null
}
const area=$('board')
area.onpointerdown=e=>{
 if(e.button!==0||!e.isPrimary||board.isGameOver())return
 const el=e.target.closest('.sq')
 if(!el)return
 const sq=el.dataset.square
 if(!el.hasAttribute('data-own')){
  if(selected)moveTo(selected,sq)
  return
 }
 drag={el,sq,x:e.clientX,y:e.clientY,id:e.pointerId,same:selected===sq}
 area.setPointerCapture(e.pointerId);pick(sq)
}
area.onpointermove=e=>{
 if(!drag||drag.id!==e.pointerId)return
 if(!drag.ghost&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>5){
  const img=drag.el.querySelector('img').cloneNode()
  img.id='ghost';img.style.width=drag.el.clientWidth+'px'
  document.body.append(img);drag.ghost=img;drag.el.classList.add('dragging')
 }
 if(drag.ghost){drag.ghost.style.left=e.clientX+'px';drag.ghost.style.top=e.clientY+'px'}
}
area.onpointerup=e=>{
 if(!drag||drag.id!==e.pointerId)return
 const {sq,ghost,same}=drag
 const target=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-square]')?.dataset.square
 clearDrag()
 if(ghost&&target&&target!==sq)moveTo(sq,target)
 else if(same||!target)pick(null)
}
area.onpointercancel=()=>{clearDrag();pick(null)}
for(const [id,path] of Object.entries({flip:'M4 8h16l-4-4m4 12H4l4 4',start:'M6 5v14m12-14-8 7 8 7',prev:'M15 5l-7 7 7 7',next:'M9 5l7 7-7 7',end:'M18 5v14M6 5l8 7-8 7'})){
 $(id).setAttribute('aria-label',$(id).title)
 $(id).innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><path d="'+path+'"/></svg>'
}

$('toggleArrows').onclick=()=>{
 const b=$('toggleArrows')
 b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true')
 render()
}
language($('lang'),()=>{
 for(const b of document.querySelectorAll('[data-grade]'))b.removeAttribute('data-grade')
 graph(positions,show,scores)
 if(fromGame)$('identity').textContent=$('identity').textContent.split(' · ')[0]+' · '+t('Maç puanı')
 if(['Manuel puan','Manual rating','Elle girildi'].includes($('identity').textContent))$('identity').textContent=t('Manuel puan')
 if($('capNotice').textContent)$('capNotice').textContent=parseInt($('capNotice').textContent)+t(' puan, analiz için 2500 ile sınırlandı.')
 paint();lastMove()
 $('side').textContent=board.turn()==='w'?t('Beyaz oynar'):t('Siyah oynar')
 $('event').textContent=library[+$('games').value]?.sample?t('Opera Oyunu · 1858'):history.length?history.length+t(' yarım hamle'):t('Başlangıç konumu')
 if(!reader)resetReport()
 render()
})
archive([new Chess().fen()])

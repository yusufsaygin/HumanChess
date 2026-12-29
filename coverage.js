// Never cross platforms, speeds or clock filters. Only widen the rating band.
export function reference(groups,rating,mode,clock=''){
 if(!groups||!rating)return null
 const target=Math.floor(rating/200)*200
 const rows=[]
 for(const [key,value] of Object.entries(groups)){
   const [speed,lo,condition]=key.split(':')
   if(speed!==mode||(condition?':'+condition:'')!==clock)continue
   const [hits,n]=Array.isArray(value)?value:[value.hits,value.n]
   rows.push({lo:+lo,hits,n})
 }
 for(const distance of [0,200,400,Infinity]){
   const part=rows.filter(r=>Math.abs(r.lo-target)<=distance)
   const n=part.reduce((sum,r)=>sum+r.n,0)
   if(n<30)continue
   const hits=part.reduce((sum,r)=>sum+r.hits,0)
   const lo=Math.min(...part.map(r=>r.lo)),hi=Math.max(...part.map(r=>r.lo))+199
   const label=distance===Infinity?'Tüm puanlar':Math.max(100,lo)+'–'+hi
   return {n,hits,label:label+' · '+mode,wide:distance>0}
 }
 return null
}

import arcana from '../../../seed/major-arcana.json';

const signs=['양','황소','쌍둥이','게','사자','처녀','천칭','전갈','사수','염소','물병','물고기'];
const positions=['현재','걸림돌','다음 선택'];

export default function ReadingSymbols({lens,tarot,sunSigns}:{lens:string;tarot?:string;sunSigns?:string[]|null}){
 const figures=lens==='paeseon'?(tarot||'').split(',').filter(pair=>/^[0-4]:\d{1,2}$/.test(pair)).map((pair,i)=>{
   const id=Number(pair.split(':')[1]);
   return arcana[id]?{file:'tarot-'+id,label:positions[i]+' · '+arcana[id].name}:null;
 }):lens==='seoyeok'?(sunSigns||[]).map(sign=>{
   const id=signs.findIndex(name=>sign.includes(name+'자리')||(name==='사수'&&sign.includes('궁수')));
   return id>=0?{file:'sign-'+id,label:sign}:null;
 }):[];
 if(!figures.some(Boolean))return null;
 return <div style={{display:'flex',gap:10,margin:'1rem 0'}}>{figures.map((f,i)=>f&&<figure key={i} style={{margin:0,minWidth:0,maxWidth:180,flex:1}}><img src={'/choices/reading/'+f.file+'.webp'} alt="" style={{width:'100%',borderRadius:8}}/><figcaption>{f.label}</figcaption></figure>)}</div>;
}

import data from "./gt.json" with {type:"json"};
import {cageCombos, liveCombos, pencilMask, PEERS, type Puzzle, type Difficulty, type Hint} from "./engine";

export const signs=["<","=",">","≤","≥"];
const flip=[2,1,0,4,3];
export function greaterPuzzle(level:number,difficulty:Difficulty,index?:number):Puzzle {
 const rows=data[level-4];
 const n=index??Math.floor(Math.random()*rows.length), row=rows[n];
 const ids=Array.from(row.slice(81,162),x=>x.charCodeAt(0)-65);
 const count=Math.max(...ids)+1;
 const cages=Array.from({length:count},(_,id)=>({cells:ids.flatMap((v,i)=>v===id?[i]:[]),sum:row.charCodeAt(162+id)-65}));
 const links:NonNullable<Puzzle["links"]>=[];
 for(let z=162+count;z<row.length;z+=3){
  const a=row.charCodeAt(z)-65,b=row.charCodeAt(z+1)-65,op=Number(row[z+2]);
  let found=false;
  for(let i=0;i<81&&!found;i++)for(const j of [i+1,i+9]){
   if(j===i+1&&i%9===8)continue;
   if(ids[i]===a&&ids[j]===b||ids[i]===b&&ids[j]===a){
    links.push({a:ids[i],b:ids[j],op:ids[i]===a?op:flip[op],i,j});found=true;break;
   }
  }
  if(!found)throw Error("Missing border");
 }
 return {id:"gt2-"+(level+1)+"-"+(n+1),difficulty,solution:Array.from(row.slice(0,81),Number),links,cages};
}
export function fits(a:number,b:number,o:number){
 return [a<b,a===b,a>b,a<=b,a>=b][o];
}
const cache=new WeakMap<Puzzle,{key:string,sets:number[][]}>();
export function domains(p:Puzzle,v:number[],houses=true){
 const key=String(houses)+v.join("");
 const prev=cache.get(p);if(prev?.key===key)return prev.sets;
 const sets=p.cages.map(c=>{
  const size=c.cells.length,low=size*(size+1)/2,high=size*(19-size)/2;
  const digits=c.cells.map(i=>v[i]).filter(Boolean);
  if(new Set(digits).size!==digits.length||houses&&c.cells.some(i=>v[i]&&PEERS[i].some(j=>v[i]===v[j])))return [];
  return (c.sum?[c.sum]:Array.from({length:high-low+1},(_,i)=>i+low)).filter(sum=>
   houses?liveCombos({...c,sum},v).length>0:cageCombos(sum,size).some(combo=>digits.every(d=>combo.includes(d))));
 });
 let changed=true;
 while(changed){
  changed=false;
  for(const {a,b,op} of p.links??[]){
   const old=sets[a].length+sets[b].length;
   sets[a]=sets[a].filter(x=>sets[b].some(y=>fits(x,y,op)));
   sets[b]=sets[b].filter(y=>sets[a].some(x=>fits(x,y,op)));
   if(old!==sets[a].length+sets[b].length)changed=true;
  }
 }
 cache.set(p,{key,sets});return sets;
}
export function allowed(p:Puzzle,v:number[],i:number,houses=true){
 if(v[i])return 0;
 const k=p.cages.findIndex(c=>c.cells.includes(i)),c=p.cages[k];
 const used=c.cells.map(j=>v[j]).filter(Boolean);
 let bits=0;
 for(const sum of domains(p,v,houses)[k]){
  if(houses)bits|=pencilMask({...c,sum},v,i);
  else for(const combo of cageCombos(sum,c.cells.length))if(used.every(d=>combo.includes(d)))
   for(const d of combo)if(!used.includes(d))bits|=1<<d;
 }
 return bits;
}
export function advice(p:Puzzle,v:number[]):Hint{
 const d=domains(p,v),bad=d.findIndex(a=>!a.length);
 if(bad>=0)return {type:"contradiction",title:"Check the chain",cells:p.cages.flatMap((c,i)=>!d[i].length?c.cells:[]),body:"These cages cannot all fit. Check the placed digits and the signs between totals."};
 let best=-1,least=Infinity;
 for(let k=0;k<d.length;k++){
  const c=p.cages[k];if(!c.cells.some(i=>!v[i]))continue;
  for(const i of c.cells)if(!v[i]){
   const m=allowed(p,v,i);
   if(m&&!(m&(m-1)))return {type:"place",title:"One digit fits",body:"Only "+Math.log2(m)+" fits the row, column, box and remaining cage totals here.",cell:i,digit:Math.log2(m),cells:[i]};
  }
  const cost=d[k].length+(c.sum?5:0);
  if(cost<least){best=k;least=cost}
 }
 if(best<0)return {type:"done",title:"Complete",body:"All totals agree."};
 const c=p.cages[best];
 return {type:"study",title:"Bound the total",cage:best,cells:c.cells,combos:d[best].flatMap(sum=>liveCombos({...c,sum},v)),body:"The highlighted cage can total "+d[best].join(", ")+". For a row or box, subtract only fully contained cage totals from 45. The rest belongs to the uncovered cells."};
}

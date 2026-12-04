/* Local numerical grid inspection. No registration, interpolation or inference. */
const BeneathGrid=(()=>{
 const MAX_CELLS=1000000,MAX_BYTES=24*1024*1024;
 const fail=s=>{throw new Error(s)};
 function validate(d){
  if(!d||typeof d!=="object"||d.schema!=="wondertime-grid-v1")fail("Unsupported grid schema");
  for(const k of ["title","site","quantity","unit","source","license","frame","kind"]){if(typeof d[k]!=="string"||!d[k].trim()||d[k].length>2048)fail("Missing or invalid "+k)}
  if(!["measured","processed","digitized","synthetic"].includes(d.kind))fail("Invalid data kind");
  if(d.kind!=="synthetic"&&!/^https:\/\/[^\s]+$/.test(d.source))fail("Scientific data require an HTTPS source");
  const a=d.axes;if(!Array.isArray(a)||a.length!==3)fail("Three axes required");
  const labels=new Set();
  for(const x of a){
   if(!x||typeof x.label!=="string"||!x.label.trim()||x.label.length>80||labels.has(x.label)||!Number.isSafeInteger(x.count)||x.count<1||x.count>256||!Number.isFinite(x.origin)||!Number.isFinite(x.step)||x.step<1e-9||x.step*x.count>1e9||Math.abs(x.origin)>1e12||!Number.isFinite(x.origin+x.step*(x.count-1)))fail("Invalid axis");
   labels.add(x.label);
  }
  const n=a.reduce((v,x)=>v*x.count,1);
  if(n>MAX_CELLS||!Array.isArray(d.values)||d.values.length!==n)fail("Invalid grid length or cell limit");
  let min=Infinity,max=-Infinity,valid=0;
  for(const v of d.values){if(v===null)continue;if(typeof v!=="number"||!Number.isFinite(v))fail("Non-finite sample");min=Math.min(min,v);max=Math.max(max,v);valid++}
  if(!valid)fail("No finite samples");
  if(!Number.isFinite(max-min))fail("Numeric range too large");
  return {data:d,min,max,valid,missing:n-valid};
 }
 function slice(g,axis,index){
  if(!Number.isInteger(axis)||axis<0||axis>2||!Number.isInteger(index)||index<0||index>=g.data.axes[axis].count)fail("Invalid slice");
  const [a,b]=[0,1,2].filter(i=>i!==axis),dims=g.data.axes.map(x=>x.count),w=dims[a],h=dims[b],values=[];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const p=[0,0,0];p[axis]=index;p[a]=x;p[b]=y;values.push(g.data.values[p[0]+dims[0]*(p[1]+dims[1]*p[2])])}
  return {width:w,height:h,axes:[a,b],values,coordinate:g.data.axes[axis].origin+index*g.data.axes[axis].step};
 }
 function color(v,min,max){
  if(v===null)return [35,43,52];
  const t=max===min?.5:Math.max(0,Math.min(1,(v-min)/(max-min)));
  const stops=[[18,35,70],[37,111,161],[39,184,171],[240,220,112]],p=t*3,i=Math.min(2,Math.floor(p)),f=p-i;
  return stops[i].map((v,k)=>Math.round(v+(stops[i+1][k]-v)*f));
 }
 function point(g,indices){
  if(!Array.isArray(indices)||indices.length!==3||indices.some((v,i)=>!Number.isInteger(v)||v<0||v>=g.data.axes[i].count))fail("Invalid cursor");
  const [x,y,z]=indices,[nx,ny]=g.data.axes.map(a=>a.count);
  return {indices:indices.slice(),coordinates:indices.map((v,i)=>g.data.axes[i].origin+v*g.data.axes[i].step),value:g.data.values[x+nx*(y+ny*z)]};
 }
 function profile(g,axis,indices){
  point(g,indices);if(!Number.isInteger(axis)||axis<0||axis>2)fail("Invalid profile axis");
  const a=g.data.axes[axis],p=indices.slice(),values=[];
  for(let i=0;i<a.count;i++){p[axis]=i;values.push(point(g,p).value)}
  return {axis,coordinates:values.map((_,i)=>a.origin+i*a.step),values};
 }
 function histogram(g,bins=32){
  if(!Number.isInteger(bins)||bins<2||bins>256)fail("Invalid histogram bins");
  const counts=Array(bins).fill(0),span=g.max-g.min;
  for(const v of g.data.values)if(v!==null)counts[span===0?0:Math.min(bins-1,Math.floor((v-g.min)/span*bins))]++;
  return {counts,min:g.min,max:g.max,missing:g.missing};
 }
 function cursorCell(fraction,count){if(!Number.isFinite(fraction)||!Number.isInteger(count)||count<1)fail("Invalid cursor fraction");return Math.max(0,Math.min(count-1,Math.floor(fraction*count)))}
 function demo(){
  const axes=[{label:"X east",origin:0,step:1,count:32},{label:"Y north",origin:0,step:1,count:24},{label:"Z depth",origin:0,step:1,count:16}],values=[];
  for(let z=0;z<16;z++)for(let y=0;y<24;y++)for(let x=0;x<32;x++)values.push(x<2&&y<4?null:Math.round(100+900*Math.exp(-((x-15)**2/35+(y-12)**2/25+(z-8)**2/12))));
  return {schema:"wondertime-grid-v1",title:"Synthetic Gaussian test field",site:"No archaeological site",quantity:"Arbitrary scalar",unit:"a.u.",source:"Generated mathematical example",license:"Original demonstration; no external data",frame:"Synthetic local Cartesian coordinates; metres",kind:"synthetic",axes,values};
 }
 return {validate,slice,color,point,profile,histogram,cursorCell,demo,MAX_CELLS,MAX_BYTES};
})();
if(typeof module!=="undefined")module.exports=BeneathGrid;

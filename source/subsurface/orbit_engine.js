/* Comparative coordinates: local depth in metres; horizontal lanes are schematic. */
const Beneath3D=(()=>{
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  function clipRange(range,near,far){
    if(!range||near>far)return null;
    const a=Math.max(range[0],near),b=Math.min(range[1],far);
    return a<=b?[a,b]:null;
  }
  function clipSegment(a,b,near,far){
    if(near>far)return null;
    if(a[1]===b[1])return a[1]>=near&&a[1]<=far?[a.slice(),b.slice()]:null;
    const t0=(near-a[1])/(b[1]-a[1]),t1=(far-a[1])/(b[1]-a[1]);
    const lo=Math.max(0,Math.min(t0,t1)),hi=Math.min(1,Math.max(t0,t1));
    if(lo>hi)return null;
    const at=t=>a.map((v,i)=>v+(b[i]-v)*t);
    return [at(lo),at(hi)];
  }
  function projection(azimuth,elevation,near,far){
    const a=azimuth*Math.PI/180,e=elevation*Math.PI/180,scale=330/Math.max(1,far-near);
    return ([x,d,z])=>{
      const u=x*Math.cos(a)-z*Math.sin(a),v=x*Math.sin(a)+z*Math.cos(a);
      return [380+u*scale,256+(d-(near+far)/2)*Math.cos(e)*scale-v*Math.sin(e)*scale,v*Math.cos(e)+d*Math.sin(e)];
    };
  }
  function lanes(features,site,span){
    const ids=features.filter(f=>f.site===site&&f.depth!==null).map(f=>f.id);
    return Object.fromEntries(ids.map((id,i)=>[id,((i+.5)/ids.length-.5)*span]));
  }
  function helix(x,z,r,depth,turns=9,count=240){
    return Array.from({length:count+1},(_,i)=>{const t=i/count,a=t*turns*2*Math.PI;return [x+r*Math.cos(a),depth*t,z+r*Math.sin(a)]});
  }
  function segments(points,near,far){const out=[];for(let i=1;i<points.length;i++){const c=clipSegment(points[i-1],points[i],near,far);if(c)out.push(c)}return out}
  return {clamp,clipRange,clipSegment,projection,lanes,helix,segments};
})();
if(typeof module!=="undefined")module.exports=Beneath3D;

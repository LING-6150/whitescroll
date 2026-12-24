// Board coordinates only. Pointer capture, SVG previews and undo belong to the caller.
export function startStroke(id,type,p){
  return {kind:'draw',p,last:p,id,type,points:[p.x,p.y]};
}

function sample(d,p,final){
  d.last=p;
  if(d.type!=='pen'&&d.type!=='marker')return;
  // Small moves accumulate relative to the last retained sample.
  const a=d.points,dx=p.x-a.at(-2),dy=p.y-a.at(-1);
  if(dx*dx+dy*dy>(final?0:1))a.push(p.x,p.y);
}

export function moveStroke(d,p){
  sample(d,p,false);
}

// Squared distance from this point to the segment that would replace it.
// Clamp to the segment so doubling back along a line still counts as a turn.
function errorAt(a,i){
  const x=a[i]-a[i-2],y=a[i+1]-a[i-1];
  const dx=a[i+2]-a[i-2],dy=a[i+3]-a[i-1];
  const len=dx*dx+dy*dy;
  const t=len?Math.max(0,Math.min(1,(x*dx+y*dy)/len)):0;
  return (x-t*dx)**2+(y-t*dy)**2;
}

// Class files allow 16,384 coordinate pairs per stroke. Keep both endpoints
// and the four extrema, then remove the least visible bends first.
const maxPoints=16384;
function simplify(a){
  while(a.length>2*maxPoints){
    let left=0,right=0,top=0,bottom=0;
    for(let i=2;i<a.length;i+=2){
      if(a[i]<a[left])left=i;
      if(a[i]>a[right])right=i;
      if(a[i+1]<a[top+1])top=i;
      if(a[i+1]>a[bottom+1])bottom=i;
    }
    const candidates=[];
    for(let i=2;i<a.length-2;i+=2){
      if(i!==left&&i!==right&&i!==top&&i!==bottom)candidates.push({i,error:errorAt(a,i)});
    }
    candidates.sort((u,v)=>u.error-v.error);
    // Simplify disjoint triples, recomputing the errors before considering
    // sharper turns. Ties can be taken anywhere along a straight line.
    let excess=a.length/2-maxPoints;
    const cutoff=candidates[excess-1].error;
    const drop=new Uint8Array(a.length);
    for(const {i,error} of candidates){
      if(error>cutoff)break;
      if(drop[i-4]||drop[i-2]||drop[i+2]||drop[i+4])continue;
      drop[i]=drop[i+1]=1;
      if(--excess===0)break;
    }
    a=a.filter((_,i)=>!drop[i]);
  }
  return a;
}

// Commit the release position exactly and tell the caller if we reduced detail.
export function finishStroke(d,p){
  sample(d,p,true);
  if(d.points.length<=2*maxPoints)return false;
  d.points=simplify(d.points);
  return true;
}

export function dragRect({p,last}){
  return {x:Math.min(p.x,last.x),y:Math.min(p.y,last.y),w:Math.abs(last.x-p.x),h:Math.abs(last.y-p.y)};
}

export function strokeObject(d,color,ink){
  let {x,y,w,h}=dragRect(d);
  const fields={id:d.id,type:d.type,color:d.type==='marker'&&color===ink?'#f6cf25':color};
  if(d.type==='box')return {...fields,x,y,w,h};
  if(d.type==='arrow')return {...fields,x,y,w,h,ax:d.p.x-x,ay:d.p.y-y,bx:d.last.x-x,by:d.last.y-y};
  let r=x,b=y;
  for(let i=0;i<d.points.length;i+=2){
    x=Math.min(x,d.points[i]);y=Math.min(y,d.points[i+1]);
    r=Math.max(r,d.points[i]);b=Math.max(b,d.points[i+1]);
  }
  return {...fields,x,y,w:r-x,h:b-y,points:d.points.map((v,i)=>v-(i%2?y:x))};
}

// Board coordinates only. Pointer capture, SVG previews and undo belong to the caller.
export function startStroke(id,type,p){
  return {kind:'draw',p,last:p,id,type,points:[p.x,p.y]};
}

export function moveStroke(d,p){
  // Compare with the previous pointer event, even when it did not add a point.
  if(Math.hypot(p.x-d.last.x,p.y-d.last.y)>1)d.points.push(p.x,p.y);
  d.last=p;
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

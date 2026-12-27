function pinch(board,pointers){
  const rect=board.getBoundingClientRect();
  const [a,b]=[...pointers.values()].map(p=>({x:p.x-rect.left,y:p.y-rect.top}));
  return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)||1};
}

export function capturePointer(e,board,pointers){
  board.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
}

export function beginPinch(board,pointers,camera){
  return {kind:'pinch',start:pinch(board,pointers),base:{...camera}};
}

export function moveGesture(e,d,pointers,board,camera,point){
  if(!pointers.has(e.pointerId)||!d)return null;
  const x=e.clientX,y=e.clientY;
  pointers.set(e.pointerId,{x,y});
  if(d.kind==='pinch'){
    if(pointers.size<2)return null;
    const q=pinch(board,pointers),z=Math.min(5,Math.max(.08,d.base.z*q.d/d.start.d));
    return {camera:{
      x:q.x-(d.start.x-d.base.x)*z/d.base.z,
      y:q.y-(d.start.y-d.base.y)*z/d.base.z,
      z
    }};
  }
  if(d.kind==='pan'){
    camera.x=d.base.x+x-d.x;
    camera.y=d.base.y+y-d.y;
    return {camera};
  }
  if(d.kind==='erase')return {erase:true};
  const p=point(x,y);
  if(d.question&&!d.moved&&Math.hypot(p.x-d.p.x,p.y-d.p.y)*camera.z<3)return null;
  const clearTarget=d.kind==='move'&&(p.x!==d.p.x||p.y!==d.p.y);
  if(clearTarget)d.moved=true;
  if(d.kind==='draw')return {strokePoint:p};
  d.last=p;
  return {clearTarget};
}

export function isDoubleTap(e,target,o,lastTap){
  // A quick second tap can choose a different term on the same line.
  return !target.closest('[data-formula-part]')&&o.text!==undefined&&o.id===lastTap?.id&&
    e.timeStamp-lastTap.time<430&&Math.hypot(e.clientX-lastTap.x,e.clientY-lastTap.y)<6;
}

export function wheelZoom(z,deltaY){
  return z*Math.exp(-Math.max(-200,Math.min(200,deltaY))*.0018);
}

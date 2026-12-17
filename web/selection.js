import {bounds, footprint, linkPath} from './scene.js';

// Keep selection feedback above the drawing, outside saved and exported objects.
export function selectionMarkup(objects,ids,area,zoom){
  const rect=({x,y,w,h},gap,cls)=>'<rect class="'+cls+'" x="'+(x-gap)+'" y="'+(y-gap)+
    '" width="'+(w+gap*2)+'" height="'+(h+gap*2)+'" rx="4"/>';
  let html=area?rect(area,0,'marquee'):'';
  if(ids.size)for(const o of objects)if(ids.has(o.id))html+=rect(bounds([o]),5/zoom,'outline');
  return html;
}

function intersects(o,{x,y,w,h}){
  return footprint(o).some(b=>b.x<=x+w&&b.x+b.w>=x&&b.y<=y+h&&b.y+b.h>=y);
}

export function pointerTarget(e,world){
  if(!e.target.classList.contains('forceHit'))return e.target;
  // The arrows share an origin. A wider touch target must never cover
  // another arrow's visible stroke, even when zoomed far out.
  return document.elementsFromPoint(e.clientX,e.clientY).find(node=>
    world.contains(node)&&node.matches('[data-force-part="arrow"] > path:not(.forceHit)'))??e.target;
}

export function hitObject(target,p,objects,selected,tool,zoom){
  const node=target.closest('[data-id],[data-link]');
  const id=node?.dataset.id||node?.dataset.link;
  if(id)return objects.find(o=>o.id===id);
  // Grab thin strokes and hollow shapes anywhere inside their selection outline.
  if(tool!=='select'||!selected.size)return;
  const gap=5/zoom,area={x:p.x-gap,y:p.y-gap,w:2*gap,h:2*gap};
  return objects.findLast(o=>selected.has(o.id)&&intersects(o,area));
}

export function marqueeSelection(objects,selected,area,add,zoom){
  const ids=new Set(add?selected:[]);
  // A click on empty space clears the selection, even next to an object.
  const moved=Math.hypot(area.w,area.h)*zoom>=3;
  if(moved)for(const o of objects){
    if(o.type!=='link'&&intersects(o,area))ids.add(o.id);
  }
  return {ids,moved};
}

export function moveSelection(objects,moving,world,p,o){
  if(objects.some(v=>moving.has(v.id)&&v.locked))return null;
  const nodes=new Map([...world.children].map(node=>[node.dataset.id||node.dataset.link,node]));
  const byId=new Map(objects.map(item=>[item.id,item]));
  const items=objects.filter(item=>moving.has(item.id));
  const links=objects.filter(item=>item.type==='link'&&(moving.has(item.a)||moving.has(item.b)));
  return {kind:'move',p,last:p,o,nodes,byId,items,links};
}

export function paintSelectionMove(d,world,selection){
  const dx=d.last.x-d.p.x,dy=d.last.y-d.p.y;
  selection.setAttribute('transform',world.getAttribute('transform')+' translate('+dx+' '+dy+')');
  for(const o of d.items){
    const x=o.x+dx,y=o.y+dy;
    d.nodes.get(o.id).setAttribute('transform','translate('+x+' '+y+')');
    d.byId.set(o.id,{...o,x,y});
  }
  for(const link of d.links)d.nodes.get(link.id).innerHTML=linkPath(link,d.byId);
}

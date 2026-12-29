// Constraints are live links over two or three non-link objects. Keeping
// only IDs and parameters means a drag, undo or export has no cached path.
import {affine, between, crossSection, descends, onScreen} from '../storage/constraint-rules.js';

export const touches=(edge,ids)=>ids.has(edge.a)||ids.has(edge.b)||edge.screen!==undefined&&ids.has(edge.screen);
export const complete=(edge,ids)=>ids.has(edge.a)&&ids.has(edge.b)&&(edge.screen===undefined||ids.has(edge.screen));

function upright(o){
  const p=o?.points;
  return o?.type==='pen'&&o.w===0&&o.h>0&&p?.length===4&&p[0]===0&&p[2]===0&&
    Math.min(p[1],p[3])===0&&Math.max(p[1],p[3])===o.h;
}

function midpoint(o){
  return affine(o.x,o.w,.5);
}

// Invalid proposals have no path during a drag. They cannot be committed.
export function segment(edge,byId){
  const {constraint:kind,at}=edge,a=byId.get(edge.a),b=byId.get(edge.b);
  if(!a||!b||edge.arrow!==false||edge.via||edge.wire||edge.label||edge.undirected)return null;
  if(kind==='hanging'){
    if(edge.screen!==undefined||at!==undefined||!['circle','box'].includes(a.type)||b.type!=='box'||
        !(a.w>0&&a.h>0&&b.w>0&&b.h>0))return null;
    const y=affine(a.y,a.h,a.type==='circle' ? .5 : 1);
    return descends(y,b.y)?[midpoint(a),y,midpoint(b),b.y]:null;
  }
  const screen=byId.get(edge.screen);
  if(a.type!=='circle'||!upright(b)||!upright(screen))return null;
  const x=midpoint(a),y=affine(a.y,a.h,.5),rx=screen.x;
  if(!between(x,b.x,rx))return null;
  const section=t=>crossSection(x,y,b.x,b.y,b.y+b.h,rx,t);
  const [,top,bottom]=section(1);
  if(!(top<bottom)||![top,bottom].every(v=>onScreen(screen.y,screen.y+screen.h,v)))return null;
  if(kind==='section'){
    if(!Number.isFinite(at)||!(at>0&&at<=1))return null;
    const [u,high,low]=section(at);
    return [u,low,u,high];
  }
  if(at!==undefined||!['upper','lower'].includes(kind))return null;
  return [x,y,rx,kind==='upper'?top:bottom];
}

export function checkConstraints(objects){
  let byId;
  for(const o of objects){
    if(o.constraint===undefined&&o.screen===undefined&&o.at===undefined)continue;
    byId??=new Map(objects.map(v=>[v.id,v]));
    if(o.type!=='link'||!segment(o,byId))throw Error(o.constraint==='hanging'?
      'Keep the hanging object below its parent.':'Keep the blocker between the source and screen with both rays on the screen.');
  }
}

export function bindSegment(stroke,subjects,objects,scale){
  const edge={type:'link',a:subjects.get(stroke.a),b:subjects.get(stroke.b),arrow:false,
    constraint:stroke.constraint};
  if(stroke.screen!==undefined){
    edge.screen=subjects.get(stroke.screen);
    if(!edge.screen)throw Error('Missing projection screen.');
  }
  if(stroke.at!==undefined)edge.at=stroke.at;
  const p=segment(edge,new Map(objects.map(o=>[o.id,o])));
  // The drawing protocol rounds its initial witness to 0.001 board units.
  if(stroke.type!=='line'||!p||stroke.points?.length!==4||
     !p.every((v,i)=>Number.isFinite(stroke.points[i])&&Math.abs(v/scale-stroke.points[i])<=.000500001))
    throw Error('Invalid derived line or endpoints.');
  return edge;
}

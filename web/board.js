import {apiFetch} from './runtime.js';
// The browser owns object identity, history and the actual SVG text metrics.
import {draw, linkPath, resizeFollowUp, uid} from './scene.js';
import {placeRelative, repair} from './repair.js';

export const canvas={x:0,y:0,w:1050,h:640};
const rigid=new Set(['moves_with','attached_to']);
const keys=['id','type','x','y','w','h','text','detail','icon','name','layout','diagramId','vectorSource',
  'sketch','labelFor','a','b','arrow','ax','ay','bx','by','relations','locked'];
const fail=message=>{throw Error(message);};
const same=(a,b)=>Math.abs(a-b)<1e-7;
const index=list=>new Map(list.map(o=>[o.id,o]));

export function dependents(objects,roots){
  const ids=new Set(roots),children=new Map();
  function attach(id,other){
    if(!children.has(other))children.set(other,[]);
    children.get(other).push(id);
  }
  for(const o of objects){
    if(o.labelFor)attach(o.id,o.labelFor);
    for(const {kind,other} of o.relations||[])if(rigid.has(kind)||kind==='inside')attach(o.id,other);
  }
  // Set iteration includes later insertions and terminates even for a cycle.
  for(const id of ids)for(const child of children.get(id)||[])ids.add(child);
  return ids;
}

export function withoutObjects(objects,ids){
  return objects.filter(o=>!ids.has(o.id)&&!ids.has(o.a)&&!ids.has(o.b)).map(o=>{
    if(ids.has(o.labelFor))o={...o,labelFor:undefined};
    // Detached tutor strokes remain private when sharing an editable class.
    if(ids.has(o.sketch))o={...o,sketch:undefined,privateSketch:true};
    if(!o.relations?.some(r=>ids.has(r.other)))return o;
    return {...o,relations:o.relations.filter(r=>!ids.has(r.other))};
  });
}

function tip(o,b){
  if(o.type!=='arrow'||!b.w||!b.h)fail('points_to needs an arrow and a rectangular destination.');
  const x=o.x+o.ax,y=o.y+o.ay,dx=b.x+b.w/2-x,dy=b.y+b.h/2-y;
  const sx=Math.abs(2*dx/b.w),sy=Math.abs(2*dy/b.h);
  const scale=1-1/Math.max(sx,sy);
  if(!(scale>0))fail('The arrow tail must be outside its destination.');
  const u=sx>=sy?b.x+(dx>0?0:b.w):x+dx*scale;
  const v=sy>=sx?b.y+(dy>0?0:b.h):y+dy*scale;
  const left=Math.min(x,u),top=Math.min(y,v);
  if(same(o.x+o.bx,u)&&same(o.y+o.by,v))return o;
  return {...o,x:left,y:top,w:Math.abs(x-u),h:Math.abs(y-v),ax:x-left,ay:y-top,bx:u-left,by:v-top};
}

// Use actual browser glyph bounds, independent of zoom and scroll.
function metrics(group,o){
  let left=Infinity,top=Infinity,right=-Infinity,bottom=-Infinity,size=Infinity,overflow=false;
  const inverse=group.getCTM().inverse();
  for(const node of group.querySelectorAll('text')){
    if(!node.textContent)continue;
    const matrix=inverse.multiply(node.getCTM());
    const box=node.getBBox();
    const a=new DOMPoint(box.x,box.y).matrixTransform(matrix);
    const b=new DOMPoint(box.x+box.width,box.y+box.height).matrixTransform(matrix);
    left=Math.min(left,a.x);right=Math.max(right,b.x);top=Math.min(top,a.y);bottom=Math.max(bottom,b.y);
    const font=parseFloat(getComputedStyle(node).fontSize)*Math.hypot(matrix.c,matrix.d);
    size=Math.min(size,font);
    overflow ||= node.hasAttribute('textLength');
  }
  if(!Number.isFinite(size))return null;
  // Timeline markers are intentionally outside the card.
  const margin=o.layout==='timeline'?68:2;
  const round=n=>Math.round(n*1000)/1000;
  return {bounds:{x:o.x+round(left),y:o.y+round(top),w:round(right-left),h:round(bottom-top)},minFontSize:round(size),
    overflow:overflow||left < -margin||top < -margin||right>o.w+margin||bottom>o.h+margin};
}

function measure(o){
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.style.cssText='position:fixed;visibility:hidden;pointer-events:none;top:0;left:0';
  svg.innerHTML='<g>'+draw(o)+'</g>';
  document.body.append(svg);
  try{return metrics(svg.firstElementChild,o);}finally{svg.remove();}
}

function readable(o,size){
  const m=measure(o);
  return !m||(!m.overflow&&m.minFontSize+1e-6>=size);
}

function grow(o,size,area){
  if(!size||o.type!=='card'||readable(o,size))return o;
  let lo=0,hi=Math.floor(area.h-o.h);
  if(hi<=0||!readable(resize(o,o.w,o.h+hi),size))fail('Cannot fit readable card '+o.id+' inside the canvas.');
  while(lo+1<hi){
    const mid=Math.floor((lo+hi)/2);
    if(readable(resize(o,o.w,o.h+mid),size))hi=mid;else lo=mid;
  }
  return resize(o,o.w,o.h+hi);
}

export function scene(page,revision,world,selected){
  const nodes=new Map([...world.children].map(n=>[n.dataset.id,n]));
  return {page:page.id,name:page.name,revision,canvas,objects:page.objects.map(o=>{
    const item=Object.fromEntries(keys.filter(k=>o[k]!=null).map(k=>[k,o[k]]));
    if(selected.has(o.id))item.selected=true;
    const node=nodes.get(o.id);
    if(node&&o.text!=null){
      const render=metrics(node,o);
      if(render)item.render=render;
    }
    return item;
  })};
}

function resize(o,w,h){
  if(same(w,o.w)&&same(h,o.h))return o;
  if(['card','text','note','box','node','bar','dot','art','picture','vector','circle','title','hub'].includes(o.type)){
    if(['circle','dot','vector'].includes(o.type)&&w!==h)fail('Keep a square aspect ratio.');
    const next={...o,w,h};
    if(o.port)next.port=o.vertical?[-38,h/2]:[w/2,o.index%2?-46:h+46];
    return next;
  }
  if(['arrow','pen','marker'].includes(o.type)&&o.w&&o.h){
    const sx=w/o.w,sy=h/o.h;
    if(o.points)return {...o,w,h,points:o.points.map((p,i)=>p*(i%2?sy:sx))};
    return {...o,w,h,ax:o.ax*sx,bx:o.bx*sx,ay:o.ay*sy,by:o.by*sy};
  }
  fail('This object has fixed or derived dimensions.');
}

function editText(o,{text,detail}){
  const limit={card:80,label:40,title:110,followup:600}[o.type]||200;
  const length=o.type==='title'?Array.from(text).length:text.length;
  if(typeof o.text!=='string'||!text.trim()||length>limit)fail('Expected editable text up to '+limit+' characters.');
  if(detail!==undefined&&(typeof o.detail!=='string'||detail.length>(o.type==='followup'?5000:210)))
    fail('This detail is unsupported or too long.');
  if(text===o.text&&(detail===undefined||detail===o.detail))return o;
  const next={...o,text,detail:detail??o.detail};
  return o.type==='followup'?resizeFollowUp({...next,source:undefined}):next;
}

function relate(o,{relation:kind,other,enabled=true},lookup){
  if(kind==='locked')return !!o.locked===enabled?o:{...o,locked:enabled};
  if(other===o.id)fail('An object cannot depend on itself.');
  const anchor=lookup(other);
  const list=o.relations||[],has=r=>r.kind===kind&&r.other===other;
  if(list.some(has)===enabled)return o;
  if(enabled&&kind==='points_to'&&(anchor.type==='arrow'||list.some(r=>r.kind===kind)))
    fail('Choose one rectangular destination for an arrow.');
  return {...o,relations:enabled?[...list,{kind,other}]:list.filter(r=>!has(r))};
}

function checkRelations(before,next){
  const after=index(next);
  for(const o of next){
    // A label can change its own offset. Moving its subject must carry it.
    if(o.labelFor){
      const a=after.get(o.labelFor),base=before.get(o.labelFor),old=before.get(o.id);
      if(!a)fail('Missing label subject.');
      if((a.x!==base.x||a.y!==base.y)&&(!same(o.x-a.x,old.x-base.x)||!same(o.y-a.y,old.y-base.y)))
        fail('Move the icon and its label together with wb_move_group.');
    }
    for(const r of o.relations||[]){
      const a=after.get(r.other);
      if(!a)fail('Missing relation endpoint.');
      if(o===before.get(o.id)&&a===before.get(a.id))continue;
      const old=before.get(o.id),base=before.get(a.id);
      let ok;
      switch(r.kind){
        case 'inside':ok=o.x>=a.x&&o.y>=a.y&&o.x+o.w<=a.x+a.w&&o.y+o.h<=a.y+a.h;break;
        case 'below':ok=o.y>=a.y+a.h;break;
        case 'aligned_with':ok=same(o.y+o.h/2,a.y+a.h/2);break;
        case 'points_to':ok=tip(o,a)===o;break;
        default:ok=rigid.has(r.kind)&&same(o.x-a.x,old.x-base.x)&&same(o.y-a.y,old.y-base.y);
      }
      if(!ok)fail('Cannot preserve '+r.kind+' between '+o.id+' and '+a.id+'.');
    }
  }
}

// Produce a complete proposal before touching the application or its undo stack.
export function propose(objects,name,args){
  const before=index(objects);
  if(before.size!==objects.length)fail('Duplicate object IDs in this section.');
  const lookup=(id,link=false)=>{
    const o=before.get(id);
    if(!o)fail('Unknown object '+id+'. Read the current scene.');
    if(!link&&o.type==='link')fail('Move the endpoints of a link.');
    return o;
  };
  let next=objects,allowed;
  const target=args.target&&lookup(args.target,name==='wb_delete');
  const replace=o=>objects.map(v=>v===target?o:v);
  switch(name){
    case 'wb_move':
    case 'wb_move_group':{
      const {dx,dy}=args;
      const roots=[target.id,...(args.members||[])];
      roots.forEach(id=>lookup(id));
      const ids=name==='wb_move_group'&&args.preserveRelations!==false?dependents(objects,roots):new Set(roots);
      if(dx||dy)next=objects.map(o=>ids.has(o.id)?{...o,x:o.x+dx,y:o.y+dy}:o);
      break;
    }
    case 'wb_resize':next=replace(resize(target,args.width,args.height));break;
    case 'wb_update_text':next=replace(editText(target,args));break;
    case 'wb_connect':{
      const {a,b,arrow=true}=args;
      lookup(a);lookup(b);
      if(a===b||objects.some(o=>o.type==='link'&&o.a===a&&o.b===b))fail('Choose two distinct, unconnected endpoints.');
      const edge={type:'link',id:uid(),a,b,arrow,color:'#526d68'};
      if(!linkPath(edge,before))fail('The endpoints leave no space for a visible link.');
      next=[edge,...objects];
      break;
    }
    case 'wb_delete':next=withoutObjects(objects,new Set([target.id]));break;
    case 'wb_relate':next=replace(relate(target,args,lookup));break;
    case 'wb_place_relative':
      allowed=new Set([target.id]);
      next=placeRelative(objects,target,lookup(args.anchor),args,args.canvas||canvas);
      break;
    case 'wb_repair_layout':{
      allowed=new Set(args.movable);
      for(const id of allowed)lookup(id);
      // A connector has no box of its own. Lock its rendered path for this repair.
      const lockedLinks=(args.locked||[]).map(id=>lookup(id,true)).filter(o=>o.type==='link');
      const area=args.canvas||canvas;
      const size=args.constraints?.minFontSize;
      const fitted=objects.map(o=>{
        if(!allowed.has(o.id)||!size||o.text==null||o.locked)return o;
        const result=grow(o,size,area);
        if(!readable(result,size))fail('Cannot satisfy minFontSize on '+o.id+'.');
        return result;
      });
      next=repair(fitted,allowed,area,args.constraints?.gap??0,candidate=>{
        try{checkRelations(before,candidate);}catch{return false;}
        if(!lockedLinks.length)return true;
        const after=index(candidate);
        return lockedLinks.every(edge=>linkPath(edge,before)===linkPath(edge,after));
      });
      break;
    }
    default:fail('Unsupported board operation.');
  }
  if(!allowed){
    const after=index(next);
    next=next.map(o=>{
      const r=o.relations?.find(r=>r.kind==='points_to');
      return r&&(o!==before.get(o.id)||after.get(r.other)!==before.get(r.other))?tip(o,after.get(r.other)):o;
    });
  }
  checkRelations(before,next);
  const after=index(next),changed=[],affectedLinks=[];
  let movement=0;
  for(const id of new Set([...before.keys(),...after.keys()])){
    const a=before.get(id),b=after.get(id);
    if(a===b)continue;
    if(a?.locked&&!(name==='wb_relate'&&args.relation==='locked'&&args.enabled===false&&args.target===id))
      fail('Locked object '+id+'.');
    if(allowed&&!allowed.has(id))fail('Unexpected change outside movable.');
    if(b&&b.type!=='link'){
      if(![b.x,b.y,b.w,b.h].every(n=>Number.isFinite(n)&&Math.abs(n)<=10000000))fail('Invalid board geometry.');
      if(a)movement+=Math.abs(b.x-a.x)+Math.abs(b.y-a.y);
      if(['wb_resize','wb_update_text'].includes(name)&&['card','text','note','node','title','label','hub'].includes(b.type)
          &&!readable(b,12))fail('Text does not fit at 12 board units. Enlarge the object first.');
    }
    changed.push(id);
  }
  const ids=new Set(changed);
  for(const o of [...objects,...next.filter(v=>!before.has(v.id))])
    if(o.type==='link'&&(ids.has(o.id)||ids.has(o.a)||ids.has(o.b)))affectedLinks.push(o.id);
  return {objects:next,changed,affectedLinks,movement};
}

export function shareSection(run,stop){
  const session=uid(),abort=new AbortController();
  const send=async(op,extra={})=>{
    const r=await apiFetch('/api/board/exchange',{method:'POST',headers:{'Content-Type':'application/json'},
      signal:op==='close'?undefined:abort.signal,keepalive:op==='close',
      body:JSON.stringify({op,session,...extra})});
    const result=await r.json();
    if(!r.ok)fail(result.error||'Board sharing ended.');
    return result;
  };
  async function listen(){
    await send('open');
    while(!abort.signal.aborted){
      const message=await send('poll');
      if(!message.id||abort.signal.aborted)continue;
      let reply;
      try{
        if(Date.now()>message.deadline)fail('Expired board operation.');
        reply={result:run(message.name,message.arguments,message.deadline)};
      }catch(error){reply={error:error.message,details:error.details};}
      await send('reply',{id:message.id,...reply});
    }
  }
  listen().catch(e=>{if(!abort.signal.aborted)stop(e.message);});
  return ()=>{abort.abort();send('close').catch(()=>{});};
}

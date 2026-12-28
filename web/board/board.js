import {apiFetch} from '../shared/runtime.js';
import {object_kind, reversed_direction} from '../storage/guard-rules.js';
// The browser owns object identity, history and the actual SVG text metrics.
import {draw, linkPath, resizeFollowUp, uid, waypoints} from './scene.js';
import {isEditText, placementPair, placeRelative, repair} from './repair.js';

export const canvas={x:0,y:0,w:1050,h:640};
const rigid=new Set(['moves_with','attached_to']);
const keys=['id','type','x','y','w','h','text','detail','icon','name','layout','diagramId','vectorSource',
  'sketch','labelFor','a','b','arrow','label','ax','ay','bx','by','relations','locked'];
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
    if(!object_kind(['selection'],[o.type]))fail('Unknown board object type.');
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
  const next=detail===undefined?{...o,text}:{...o,text,detail};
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

// Local Edit is a narrower capability than whole-section Edit or MCP.
// Keep the allowlist here alongside propose(), including in the offline bundle.
const movable=new Set(['box','circle','arrow','pen','marker','picture','art']);
export function editTarget(page,selected){
  if(selected.size!==1)fail('Select one independent object to edit.');
  const [id]=selected,items=page.objects.filter(o=>o.id===id);
  if(typeof id!=='string'||!id.trim()||id.length>128||items.length!==1)
    fail('The selected object has no unique ID.');
  const [o]=items;
  if(o.locked)fail('Unlock this object before editing it.');
  const legacyArt=o.type==='art'&&page.objects[page.objects.indexOf(o)-1]?.type==='title';
  if(!(isEditText(o.type)||movable.has(o.type))||legacyArt||o.layout||o.gridColumns!=null||o.parts||o.vectorSource!=null||o.vectorStep!=null||
     o.diagramId!=null||o.step!=null||o.group!=null||o.groupId!=null||o.sketch!=null||
     o.privateSketch||o.labelFor!=null||o.relations?.length||page.graphic?.ids?.includes(id)||
     page.objects.some(v=>v.a===id||v.b===id||v.labelFor===id||v.sketch===id||
       v.diagramId===id||v.vectorSource===id||v.relations?.some(r=>r.other===id)))
    fail('Only independent objects can be edited. Select plain text or a note to rewrite, or an unconnected shape to move.');
  if(![o.x,o.y,o.w,o.h].every(Number.isFinite)||o.w<0||o.h<0)fail('Invalid object geometry.');
  return o;
}

export function editScope(page,selected){
  if(selected.size!==2)return {target:editTarget(page,selected)};
  const pair=page.objects.filter(o=>selected.has(o.id));
  if(pair.length!==2||pair[0].id===pair[1].id)fail('Choose two distinct objects with unique IDs.');
  const [text,anchor]=placementPair(pair[0].type,pair[1].type)?pair:[pair[1],pair[0]];
  if(!placementPair(text.type,anchor.type))
    fail('Select one independent text or note and one reference card or shape.');
  const target=editTarget(page,new Set([text.id]));
  if(typeof anchor.id!=='string'||!anchor.id.trim()||anchor.id.length>128||
     anchor.vectorSource!=null||anchor.vectorStep!=null||page.graphic?.ids?.includes(anchor.id)||
     ![target,anchor].every(o=>[o.x,o.y,o.w,o.h].every(Number.isFinite)&&o.w>0&&o.h>0))
    fail('Choose a reference with fixed bounds outside the source graphic.');
  return {target,anchor};
}

// Projection for one request. Page IDs, dependencies, answer fields and
// unselected obstacles stay local. The revision is an opaque board token.
export function placementRequest(target,anchor,revision){
  // Neither alias should tell the independent reader which item can move.
  const placement={target:uid().slice(0,8),anchor:uid().slice(0,8)};
  const item=({type,x,y,w,h,text},id)=>({id,type,x,y,w,h,text,selected:true});
  const objects=[item(target,placement.target),item(anchor,placement.anchor)];
  return {placement,scene:{page:'selection',name:'',revision,canvas,objects}};
}

export function localInstruction(o,prompt){
  const tools=isEditText(o.type)?'wb_update_text(target,text) or wb_move(target,dx,dy)':'wb_move(target,dx,dy)';
  const reverse=o.type==='arrow'?', wb_reverse(target)':'';
  const instruction='Only edit selected target '+JSON.stringify(o.id)+'. Use only '+tools+reverse+
    ' or wb_delete(target) when explicitly requested. Request: '+prompt;
  if(instruction.length>600)fail('Shorten the edit request and try again.');
  return instruction;
}

function exact(value,keys){
  return value&&typeof value==='object'&&!Array.isArray(value)&&
    Object.keys(value).length===keys.length&&keys.every(k=>Object.hasOwn(value,k));
}

export function localProposal(page,selected,call){
  const {target:o,anchor}=editScope(page,selected);
  if(!exact(call,['name','arguments'])||call.arguments?.target!==o.id)
    fail('The proposed edit does not match your selection.');
  const {name,arguments:args}=call;
  let patch,difference,proposal;
  if(anchor){
    if(name!=='wb_place_relative'||args.anchor!==anchor.id||
       Object.keys(args).some(k=>!['target','anchor','side','align','gap'].includes(k))||
       !['above','below','left','right'].includes(args.side)||
       ('align' in args&&!['start','center','end'].includes(args.align))||
       ('gap' in args&&(!Number.isFinite(args.gap)||args.gap<0||args.gap>1e6)))
      fail('Only relative placement of the selected text is allowed.');
    proposal=propose(page.objects,name,args);
    const {x,y}=proposal.objects[page.objects.indexOf(o)];
    patch={x,y};
    difference='('+o.x+', '+o.y+') → ('+x+', '+y+') · Dashed outline shows the original position.';
  }else if(name==='wb_update_text'&&isEditText(o.type)&&exact(args,['target','text'])){
    if(typeof args.text!=='string'||!args.text.trim()||args.text.length>200)
      fail('Use non-empty text of up to 200 characters.');
    // Keep new text portable under the existing class-file restrictions.
    if(/[\x00-\x08\x0b\x0c\x0e-\x1f\uD800-\uDFFF]/u.test(args.text)||
       /<\/?(?:svg|script|iframe|img|object|embed|style|image|foreignObject)\b|javascript:|data:(?:image|text)\//i.test(args.text))
      fail('Use plain text without embedded markup.');
    patch={text:args.text};
    difference=JSON.stringify(o.text)+' → '+JSON.stringify(args.text);
  }else if(name==='wb_reverse'&&o.type==='arrow'&&exact(args,['target'])){
    patch={ax:o.bx,ay:o.by,bx:o.ax,by:o.ay};
    difference='Reverse arrow direction';
  }else if(name==='wb_delete'&&exact(args,['target'])){
    patch=null;
    difference='Delete this '+o.type+(o.text?' · '+JSON.stringify(o.text):'');
  }else if(name==='wb_move'&&exact(args,['target','dx','dy'])){
    if(![args.dx,args.dy].every(n=>Number.isFinite(n)&&Math.abs(n)<=1000000))
      fail('Invalid move distance.');
    patch={x:o.x+args.dx,y:o.y+args.dy};
    if(Math.abs(patch.x)>1e6||Math.abs(patch.y)>1e6)fail('Invalid board position.');
    if((args.dx&&patch.x===o.x)||(args.dy&&patch.y===o.y))fail('Move distance is too small.');
    difference=(o.text?JSON.stringify(o.text)+' · ':'')+'('+o.x+', '+o.y+') → ('+patch.x+', '+patch.y+')';
  }else fail('This operation is unavailable for this selection.');

  // Check every slot, not just changed. propose() is copy-on-write, so
  // unrelated items must be identical, even for large pictures and pen paths.
  if(patch&&Object.keys(patch).every(k=>o[k]===patch[k]))return null;
  const expected={...o,...patch},after=JSON.stringify(patch);
  proposal??=propose(page.objects,name,args);
  const kept=patch?page.objects:page.objects.filter(item=>item!==o);
  const matches=kept.every((item,i)=>{
    const next=proposal.objects[i];
    if(item!==o)return next===item;
    return exact(next,Object.keys(expected))&&Object.keys(expected).every(k=>next[k]===expected[k]);
  });
  if(!matches||proposal.objects.length!==kept.length||proposal.affectedLinks.length||
     proposal.changed.length!==1||proposal.changed[0]!==o.id)
    fail('This edit would affect more than the selected object.');
  // Legacy tutor frames derive illustrations from any overlapping shape.
  // Their stored objects and link lists can stay unchanged as the SVG changes.
  if(name!=='wb_update_text'&&o.type!=='text'){
    const frames=page.objects.filter(v=>v.type==='box'&&v.sketch);
    if(frames.length){
      const from=index(page.objects),to=index(proposal.objects);
      if(frames.some(frame=>draw(frame,from)!==draw(frame,to)))
        fail('This move would change a tutor illustration.');
    }
  }
  const subject=anchor?'Move '+o.type+' '+args.side+' '+anchor.type:'1 object affected · '+o.type+' '+o.id;
  return {proposal,after,summary:subject+' · '+difference};
}

function reverseObject(target,before){
  const {type}=target;
  if(target.relations?.some(r=>r.kind==='points_to'))
    fail('Detach the arrow tip before reversing it.');
  const link=type==='link';
  const endpoints=o=>link?[o.a,o.b]:[[o.ax,o.ay],[o.bx,o.by]].map(p=>JSON.stringify(p));
  let next;
  if(link){
    const {a,b}=target,from=before.get(a),to=before.get(b);
    if(!from||!to||target.arrow===false||target.undirected||target.wire||
       [...before.values()].some(o=>o.type==='link'&&o.a===b&&o.b===a))
      fail('Choose a directed link with no existing reverse connection.');
    next={...target,a:b,b:a};
    if(target.via?.length){
      // Waypoints are stored relative to the tail. Keep each bend in board coordinates.
      const points=waypoints(target,from,to);
      if(!points.length||points.length%2||!points.every(Number.isFinite))fail('Invalid link route.');
      next.via=[];
      for(let i=points.length-2;i>=0;i-=2)next.via.push(points[i]-to.x,points[i+1]-to.y);
      next.dx=from.x-to.x;next.dy=from.y-to.y;
    }
    if(!linkPath(next,before))fail('The reversed link is not visible.');
  }else{
    if(![target.ax,target.ay,target.bx,target.by].every(Number.isFinite))
      fail('Choose a directed link or a free arrow.');
    next={...target,ax:target.bx,ay:target.by,bx:target.ax,by:target.ay};
  }
  const [a,b]=endpoints(target),[u,v]=endpoints(next);
  if(!reversed_direction([type],[a],[b],[u],[v]))fail('Invalid reversal of direction.');
  return next;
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
  const target=args.target&&lookup(args.target,name==='wb_delete'||name==='wb_reverse');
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
    case 'wb_reverse':next=replace(reverseObject(target,before));break;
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

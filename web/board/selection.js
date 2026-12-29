import {touches} from './constraints.js';
import {arrowWings, bounds, footprint, inkTail, linkPath, strokeWidth} from './scene.js';
import {touchesStroke} from './repair.js';
import {projectLayers,paintLayers} from './viewport.js';
import {trackEdits} from './edits.js';

// Inspection never rewrites the section. A nested part selects its editable
// illustration, while connector paths follow their existing endpoints.
export async function inspectLayers(dialog,world,objects,select,priorPages=[]){
  const node=id=>dialog.querySelector('#'+id);
  const body=node('layersBody'),status=node('layersStatus'),canvas=node('layerPreview');
  const list=node('layerList'),pairs=node('layerPairs');
  const abort=new AbortController(),options={signal:abort.signal};
  const mark=node('markLayers'),reverse=node('reverseLayers');
  const button=(text,action)=>{
    const b=document.createElement('button');
    b.type='button';b.textContent=text;b.onclick=action;
    return b;
  };
  body.hidden=true;
  status.textContent='Measuring visible objects…';
  dialog.addEventListener('close',()=>{
    abort.abort();
    list.replaceChildren();pairs.replaceChildren();
    canvas.width=canvas.height=0;
  },{once:true});
  node('closeLayers').addEventListener('click',()=>dialog.close(),options);
  dialog.showModal();
  try{
    const projection=await projectLayers(world,objects,abort.signal);
    if(!dialog.open||abort.signal.aborted)return;
    const original=projection.layers;
    trackEdits(original,objects,priorPages);
    const label=l=>l.number+' · '+(l.name.length>46?l.name.slice(0,45)+'…':l.name);
    let highlight=true,reversed=false;
    const rows=new Map();
    function show(...only){
      for(const l of original)l.hidden=only.length>0&&!only.includes(l);
      redraw();
    }
    function redraw(){
      mark.setAttribute('aria-pressed',String(highlight));
      reverse.setAttribute('aria-pressed',String(reversed));
      const hits=paintLayers(canvas,projection,highlight);
      const count=original.filter(l=>!l.hidden).length;
      status.textContent=count+' of '+original.length+' layers enabled · '+hits.length+
        (hits.length===1?' overlapping pair':' overlapping pairs');
      for(const [l,{input,details}] of rows){
        input.checked=!l.hidden;
        const covered=!l.hidden&&l.covered;
        details.textContent=l.type+' · '+l.area.toLocaleString()+' px'+
          (covered?(l.covered===l.area?' · fully covered':' · '+l.covered.toLocaleString()+' covered'):'');
        details.classList.toggle('covered',!!covered);
      }
      pairs.replaceChildren();
      if(!hits.length)pairs.textContent='No overlapping paint in this view.';
      for(const {under,over,pixels} of hits){
        const b=button('',()=>show(under,over));
        const names=document.createElement('span'),size=document.createElement('b');
        names.textContent=label(over)+' over '+label(under);
        size.textContent=pixels.toLocaleString()+' px';
        b.append(names,size);pairs.append(b);
      }
    }
    function order(){
      // Keep the illustration paper behind its contents in both previews.
      projection.layers=reversed?[...original.filter(l=>l.backdrop),...original.filter(l=>!l.backdrop).reverse()]:original;
      list.replaceChildren(...projection.layers.slice().reverse().map(l=>rows.get(l).row));
      redraw();
    }
    for(const l of original){
      const row=document.createElement('div'),name=document.createElement('label');
      const input=document.createElement('input'),details=document.createElement('small');
      const text=document.createElement('span');
      row.className='layerRow';
      input.type='checkbox';
      input.onchange=()=>{l.hidden=!input.checked;redraw();};
      text.textContent=label(l);
      text.append(details);
      if(l.objectHash){
        row.dataset.objectHash=l.objectHash;
        if(l.textHash)row.dataset.textHash=l.textHash;
        const hashes=document.createElement('small');
        hashes.textContent='Object '+l.objectHash.slice(0,8)+(l.textHash?' · Text '+l.textHash.slice(0,8):'');
        hashes.title='SHA-256 object '+l.objectHash+(l.textHash?'\nSHA-256 text '+l.textHash:'');
        text.append(hashes);
      }
      if(l.simHash){
        row.dataset.simHash=l.simHash;
        row.dataset.edits=l.edits;
        const edits=document.createElement('small');
        edits.title='SimHash '+l.simHash+' · Changed bits since the last edit to this object';
        const prefix='SimHash '+l.simHash.slice(0,8)+' · ';
        if(l.edits){
          row.dataset.distance=l.distance;
          edits.textContent=prefix+l.edits+' edit'+(l.edits===1?'':'s')+' · '+l.changes.join(', ')+' · '+l.distance+'/64 bits changed';
        }else edits.textContent=prefix+(l.added?'Added':'No edits in history');
        text.append(edits);
      }
      if(l.duplicatePair!=null){
        const warning=document.createElement('small');
        row.dataset.duplicatePair=l.duplicatePair;
        warning.className='covered';
        warning.textContent='Same directed pair as layer '+l.duplicatePair;
        text.append(warning);
      }
      if(l.closestLabel){
        const info=document.createElement('small'),near=l.closestLabel;
        row.dataset.labelHash=l.labelHash;
        row.dataset.labelDistance=near.bits;
        info.textContent=near.identical?'Same exit label as layer '+near.number:
          'Distinct exit label · '+near.bits+'/64 bits from layer '+near.number;
        info.title='Label SimHash '+l.labelHash+' · Compared with exits from the same source';
        text.append(info);
      }
      name.append(input,text);
      row.append(name,button('Solo',()=>show(l)));
      if(l.type!=='link'||l.id!==l.owner){
        const pick=button('Select',()=>{dialog.close();select(l.owner);});
        if(l.id!==l.owner)pick.title='Select the containing illustration';
        row.append(pick);
      }
      rows.set(l,{row,input,details});
    }
    node('allLayers').addEventListener('click',()=>show(),options);
    mark.addEventListener('click',()=>{highlight=!highlight;redraw();},options);
    reverse.addEventListener('click',()=>{reversed=!reversed;order();},options);
    order();
    body.hidden=false;
  }catch(error){
    if(!abort.signal.aborted)status.textContent='Cannot inspect this view. '+error.message;
  }
}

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

// A segment crossing a closed box has distance zero. Otherwise the nearest
// pair includes a segment endpoint or a box corner. Work in stroke-local
// coordinates, without reading the DOM on every pointer event.
function strokeIntersects(o,area){
  const l=area.x-o.x,t=area.y-o.y,r=l+area.w,b=t+area.h,radius=strokeWidth(o)/2;
  const pointGap=(x,y)=>Math.max(l-x,0,x-r)**2+Math.max(t-y,0,y-b)**2;
  function segment(x,y,u,v){
    const left=Math.min(x,u),right=Math.max(x,u),top=Math.min(y,v),bottom=Math.max(y,v);
    if(left>r+radius||right<l-radius||top>b+radius||bottom<t-radius)return false;
    const dx=u-x,dy=v-y,length2=dx*dx+dy*dy;
    if(!length2)return touchesStroke(pointGap(x,y),radius);
    if(left<=r&&right>=l&&top<=b&&bottom>=t){
      // Test the remaining separating axis, perpendicular to the stroke.
      const cross=(a,c)=>dx*(c-y)-dy*(a-x);
      const lo=cross(dy>0?r:l,dx>0?t:b),hi=cross(dy>0?l:r,dx>0?b:t);
      if(lo<=0&&hi>=0)return true;
    }
    const cornerGap=(a,c)=>{
      const s=Math.max(0,Math.min(1,((a-x)*dx+(c-y)*dy)/length2));
      return (a-x-s*dx)**2+(c-y-s*dy)**2;
    };
    return touchesStroke(Math.min(pointGap(x,y),pointGap(u,v),
      cornerGap(l,t),cornerGap(l,b),cornerGap(r,t),cornerGap(r,b)),radius);
  }
  if(o.type==='arrow'){
    if(segment(o.ax,o.ay,o.bx,o.by))return true;
    return arrowWings(o).some(([x,y])=>segment(o.bx,o.by,x,y));
  }
  const p=o.points;
  for(let i=2;i<p.length;i+=2)if(segment(p[i-2],p[i-1],p[i],p[i+1]))return true;
  const x=p.at(-2),y=p.at(-1);
  return segment(x,y,x+inkTail,y+inkTail);
}

export function marqueeSelection(objects,selected,area,add,zoom){
  const ids=new Set(add?selected:[]);
  // A click on empty space clears the selection, even next to an object.
  const moved=Math.hypot(area.w,area.h)*zoom>=3;
  if(moved)for(const o of objects){
    if(o.type==='link')continue;
    const stroke=o.type==='arrow'||o.type==='marker'||o.type==='pen';
    if(stroke?strokeIntersects(o,area):intersects(o,area))ids.add(o.id);
  }
  return {ids,moved};
}

export function moveSelection(objects,moving,world,p,o){
  if(objects.some(v=>moving.has(v.id)&&v.locked))return null;
  const nodes=new Map([...world.children].map(node=>[node.dataset.id||node.dataset.link,node]));
  const byId=new Map(objects.map(item=>[item.id,item]));
  const items=objects.filter(item=>moving.has(item.id));
  const links=objects.filter(item=>item.type==='link'&&touches(item,moving));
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

// A vector child belongs to one parent. IDs can repeat in copied vectors or
// pages. Never use a text node's offset (a matrix row has several of them).
const clip=(s,n)=>typeof s==='string'?Array.from(s.trim()).slice(0,n).join(''):'';
function unique(list,id){
  if(typeof id!=='string'||!id)return;
  const matches=list.filter(o=>o.id===id);
  if(matches.length===1)return matches[0];
}
function visible(node){
  if(!node?.isConnected||node.closest('.upcoming,.folded'))return false;
  const style=getComputedStyle(node);
  return style.visibility==='visible'&&style.display!=='none'&&Number(style.opacity)>0;
}

export function objectFocus(owner,page,pages,hit,layer){
  const root=hit.closest('[data-id],[data-link]');
  if(!root||root.parentNode!==layer)return;
  const parent=unique(page.objects,root.dataset.id||root.dataset.link);
  const child=hit.closest('[data-part-id]');
  const node=child||root;
  if(!visible(root)||!visible(node))return;
  if(!parent||unique(pages,page.id)!==page||!owner.id)return {ambiguous:'object'};
  const item=child?unique(parent.parts||[],child.dataset.partId):parent;
  // A missing or duplicate child ID still leaves a movable parent.
  if(!item)return {ambiguous:'part'};
  const type=item.type;
  const scope=child?parent.parts:page.objects;
  const nodes=child?root.querySelectorAll('.slideIllustration > g'):layer.children;
  const displayed=new Map(Array.from(nodes,n=>[n.dataset.partId||n.dataset.id,n]));
  // Only explicit, visible links in this namespace can disambiguate a
  // repeated label. Ungrouping may leave IDs from the old vector behind.
  const byId=new Map(),labels=new Map();
  const inScope=o=>child||!o.vectorSource||o.entityId||o.labelFor&&scope.some(p=>p.id===o.labelFor&&p.entityId);
  for(const o of scope){
    byId.set(o.id,byId.has(o.id)?null:o);
    if(inScope(o)&&o.labelFor){
      if(!labels.has(o.labelFor))labels.set(o.labelFor,[]);
      labels.get(o.labelFor).push(o.id);
    }
  }
  const name=o=>clip(o.text||(!o.krea&&o.name),160);
  function relations(o){
    const result=[];
    function include(id,prefix){
      const other=byId.get(id);
      if(!other||other===o||!visible(displayed.get(id)))return;
      const text=clip(name(other),100);
      if(text)result.push(prefix+text);
    }
    if(inScope(o)&&o.labelFor)include(o.labelFor,'Label for: ');
    if(inScope(o)&&o.type==='link'){
      include(o.a,'From: ');
      include(o.b,o.screen?'Through: ':'To: ');
      if(o.screen)include(o.screen,'Screen: ');
    }
    for(const id of labels.get(o.id)||[]){
      if(result.length===4)break;
      include(id,'Label: ');
    }
    return result;
  }
  const label=name(item),related=relations(item);
  const key=text=>text.normalize().replace(/\s+/g,' ');
  const matches=label?scope.filter(o=>o.type===type&&key(name(o))===key(label)&&visible(displayed.get(o.id))):[];
  const repeated=matches.length>1;
  // The ordinal is a local UI cue only. Neither order nor geometry is evidence.
  let caption=label,unlinked=false;
  if(repeated){
    const shared=new Set(matches.filter(o=>o!==item).flatMap(relations).map(key));
    const binding=related.find(text=>!shared.has(key(text)));
    unlinked=!binding;
    caption=label+' · '+(matches.indexOf(item)+1)+'/'+matches.length+' · '+(binding||'No link');
  }
  const target={type,label:label||({pen:child?'Line':'Handwriting',marker:'Highlight',picture:'Image',
    art:'Illustration',vector:'Diagram',link:'Connection'}[type]||type)};
  const detail=clip(item.detail||item.description,320);
  if(detail&&item.layout!=='recall'&&!node.querySelector('.answerLines .upcoming'))target.detail=detail;
  if(related.length)target.related=related;
  // Snapshot the visible background before pause restores all reveal classes.
  // Other labels are context only, never an inferred binding or a teaching step.
  const context=[];
  if(child&&!repeated){
    for(const n of nodes){
      if(n===child||!visible(n))continue;
      const other=byId.get(n.dataset.partId);
      if(other?.type==='text'&&other.text)context.push(clip(other.text,100));
      if(context.length===12)break;
    }
  }
  // Include only a currently spoken, exact reveal cue as background. Never
  // reconstruct it from estimated timings, regrouped parts or a DOM index.
  let step;
  const steps=page.lesson?.steps;
  if(child&&!repeated&&parent.diagramId&&steps?.length&&steps.at(-1).strokes===scope.length&&
     steps.every((s,i)=>Number.isInteger(s.strokes)&&s.strokes>=(steps[i-1]?.strokes??0))&&
     !scope.some(o=>o.step!=null)&&page.objects.filter(o=>o.type==='vector').length===1){
    const index=scope.indexOf(item);
    const cue=steps.find(s=>s.strokes>index);
    const spoken=layer.closest('.section')?.querySelector('.narrative .spoken');
    if(spoken&&visible(spoken)&&spoken.textContent.trim()===cue?.text?.trim())step=clip(cue.text,320);
  }
  let limitation;
  if(child&&type==='pen')limitation='This line has no reliable label. Please describe what it represents.';
  else if(type==='pen'||type==='marker')limitation='I can locate this stroke, but cannot read handwriting. Please type what it says.';
  else if(item.krea||type==='picture')
    limitation='I can locate the image, but cannot see its pixels. Please describe the part you mean.';
  else if(!label&&!related.length&&!target.detail)
    limitation='This object has no reliable label. Please describe what it represents.';
  else if(unlinked)
    limitation='Several visible objects share this label. There is no clear link to a specific word or object. Tell me which one it belongs to, or choose Explain term for the general meaning.';
  return {owner,page,bookId:owner.id,pageId:page.id,objectId:parent.id,partId:child?item.id:null,
    parent,item,nodes:[node],label:caption||target.label,object:target,step,limitation,
    concept:unlinked&&!item.krea&&type!=='picture',history:[],
    context:context.length?'Other visible diagram labels (not linked): '+context.join(' · '):''};
}

export function sameFocus(focus,owner,page,pages){
  if(owner!==focus.owner||owner.id!==focus.bookId||page!==focus.page||page.id!==focus.pageId||
     unique(pages,page.id)!==page||!visible(focus.nodes[0]))return false;
  const parent=unique(page.objects,focus.objectId);
  return parent===focus.parent&&(!focus.partId||unique(parent.parts,focus.partId)===focus.item);
}

// Follow only explicit, visible connectors within this object's own ID
// namespace. A fork has no single continuation and an idle wire has no flow.
export function traceSelection(focus,evidence){
  if(focus.limitation||focus.visibleSteps!==undefined)return [];
  const parts=focus.partId?focus.parent.parts:focus.page.objects;
  const layer=focus.nodes[0].parentElement;
  if(!layer)return [];
  const groups=new Map(),objects=new Map();
  for(const node of layer.children){
    const id=focus.partId?node.dataset.partId:node.dataset.id||node.dataset.link;
    if(id)groups.set(id,groups.has(id)?null:node);
  }
  for(const part of parts)objects.set(part.id,objects.has(part.id)?null:part);
  const shown=id=>objects.get(id)&&visible(groups.get(id));
  const item=focus.item;
  const start=item.labelFor||item.id;
  if(!shown(start)||objects.get(item.id)!==item||groups.get(item.id)!==focus.nodes[0])return [];
  const paths=parts.filter(o=>o.type==='link'&&o.arrow!==false&&o.wire!=='cell'&&
    shown(o.id)&&shown(o.a)&&shown(o.b)&&groups.get(o.id).querySelector('path'));
  const links=new Set();
  if(item.type==='link'){
    if(paths.includes(item))links.add(item);
  }else{
    for(const [from,to] of [['a','b'],['b','a']]){
      let id=start;
      const visited=new Set();
      while(!visited.has(id)){
        visited.add(id);
        const candidates=paths.filter(o=>o[from]===id);
        if(candidates.length!==1)break;
        const link=candidates[0];
        links.add(link);
        id=link[to];
      }
    }
  }
  if(evidence&&links.size){
    // Use the same visible endpoint bindings as the highlight. Expose no
    // object IDs, coordinates, hidden captions or unrelated board history.
    const caption=id=>{
      const o=objects.get(id);
      const attached=parts.filter(p=>p.labelFor===id&&p.text&&shown(p.id));
      return clip((attached.length===1&&attached[0].text)||o.text||(!o.krea&&o.name)||o.type,64);
    };
    for(const link of links){
      if(evidence.length===8)break;
      evidence.push({from:caption(link.a),to:caption(link.b),...(link.label?{label:clip(link.label,24)}:{})});
    }
  }
  return [...links].map(link=>groups.get(link.id));
}

import {icon} from './icons.js';
import {library} from './library.js';
import {generate as renderImage,embedImages} from './krea.js';
import {ink, uid, escape as esc, starter, diagram, draw, illustration, bounds, linkPath, followUp, resizeFollowUp} from './scene.js';

import {book, shelf, saveBooks, classroom, stream, notesHTML, modelHeaders} from './classroom.js';
const $ = id => document.getElementById(id);
const menu=$('menu'),scrollArea=$('scroll');
let board, world, activeView;
const layouts=await fetch('/api/resources').then(r=>r.json());
const tools=[
  ['select','Select','V'],['hand','Pan','H'],null,['pen','Pen','P'],['marker','Highlighter','M'],
  ['eraser','Eraser','E'],null,['text','Text','T'],['box','Rectangle','R'],['arrow','Arrow','A'],['note','Sticky note','N']
];
const colors=[ink,'#71838d','#d15345','#e18a24','#efc835','#148463','#297cd6','#8d55be'];
let tool='select',color=ink,selected=null,drag=null,space=false;
let camera={x:0,y:0,z:1};
let undo=[],redo=[],saveTimer,toastTimer,frame,autoFit=true;
const page=(name,objects=[])=>({id:uid(),name,objects});
let state=book().state;
const current=()=>state.pages[state.index];
const objects=()=>current().objects;
const find=id=>objects().find(o=>o.id===id);
const views=new Map();
function toast(text){
  $('toast').textContent=text;$('toast').hidden=false;
  clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,3100);
}
function persist(){
  clearTimeout(saveTimer);
  try{
    book().expanded=[...views.values()].filter(v=>v.expanded).map(v=>v.page.id);
    saveBooks(state,activeView?scrollArea.scrollTop-activeView.section.offsetTop:0);
    $('saved').innerHTML=icon('cloud',18);
    $('saved').title='Saved in this browser';
  }catch{
    $('saved').title='Not saved';
    toast('Browser storage full or unavailable. Export your page to keep a copy.');
  }
}
function saveSoon(){
  clearTimeout(saveTimer);$('saved').innerHTML=icon('save',17);
  saveTimer=setTimeout(persist,300);
}
window.addEventListener('pagehide',persist);

function record(next){
  undo.push(state);if(undo.length>75)undo.shift();
  redo=[];state=next;
  $('undo').disabled=false;$('redo').disabled=true;
}
function commit(next,fit=false){
  const offset=scrollArea.scrollTop-activeView.section.offsetTop;
  const height=activeView.section.offsetHeight;
  record(next);refresh(fit);
  if(!fit&&activeView.section.offsetHeight<height)jump(offset);
  saveSoon();
}
function change(changes,fit=false){
  const pages=state.pages.slice();
  pages[state.index]={...current(),...changes};commit({...state,pages},fit);
}
function update(list){change({objects:list});}
function history(from,to){
  if(!from.length)return;
  const offset=scrollArea.scrollTop-activeView.section.offsetTop;
  const before=current();to.push(state);state=from.pop();selected=null;
  refresh(false);
  jump(before.id===current().id?offset:0);
  saveSoon();
}
function navigation(){
  $('classTitle').textContent=book().topic;
  $('classTitle').hidden=book().topic===current().name;
  $('classTitle').title=book().topic;
  $('title').innerHTML='<span>'+esc(current().name)+'</span>'+icon('down',14);
  $('title').title=book().topic+' · '+current().name;
  document.title=(book().topic===current().name?'':book().topic+' · ')+current().name+' | Whitescroll';
  $('pages').innerHTML=(state.index+1)+' <span>/</span> '+state.pages.length;
  $('prev').disabled=!state.index;$('next').disabled=state.index===state.pages.length-1;
  $('undo').disabled=!undo.length;$('redo').disabled=!redo.length;
  const expand=$('expandBoard'),label=activeView.expanded?'Collapse board':'Expand board';
  expand.title=label;
  expand.setAttribute('aria-label',label);
  expand.setAttribute('aria-pressed',String(activeView.expanded));
  expand.innerHTML=icon(activeView.expanded?'collapse':'expand')+'<span>'+label+'</span>';
  teacher.focusLabel();
  promptHint();
}
function refresh(fit=false){
  closeMenu();syncSections();navigation();drawAll();if(fit)fitPage();
}
function go(index){
  if(index<0||index>=state.pages.length)return;
  closeMenu();activate(index);jump();saveSoon();
}
function insert(p,replaceEmpty=false){
  selected=null;choose('select');
  if(replaceEmpty&&!objects().length&&!current().lesson)change(p,true);
  else commit({pages:[...state.pages,p],index:state.pages.length},true);
}

// Each arriving section gets its own SVG. Do not repaint the current drawing,
// change its camera, or drop the incoming lesson when a manual edit is undone.
function appendSection(p){
  const append=s=>({...s,pages:[...s.pages,p]});
  state=append(state);undo=undo.map(append);redo=redo.map(append);
  syncSections();navigation();saveSoon();
}
function openBook(next){
  state=next;undo=[];redo=[];selected=null;
  refresh();choose('select');jump(book().offset||0);
  $('prompt').value='';setMode('chat');
}
function remove(ids){
  const list=objects().filter(o=>!ids.has(o.id)&&!ids.has(o.a)&&!ids.has(o.b));
  if(list.length!==objects().length){selected=null;update(list);}
}
function duplicate(o){
  selected=uid();update([...objects(),{...o,id:selected,x:o.x+24,y:o.y+24}]);
}
function selection(o){
  const gap=5/camera.z;
  return '<rect x="'+(-gap)+'" y="'+(-gap)+'" width="'+(o.w+gap*2)+'" height="'+(o.h+gap*2)+
    '" rx="4" vector-effect="non-scaling-stroke" fill="none" stroke="#138b77" stroke-width="1.6" pointer-events="none"/>';
}

const revealed=new Set();
function element(o,byId,live,interactive=true){
  if(o.type==='link')return '<g data-link="'+o.id+'" pointer-events="none">'+linkPath(o,byId)+'</g>';
  const hit=(live||interactive&&o.type==='followup')&&!['pen','marker','curve','arrow','box'].includes(o.type)
    ?'<rect width="'+o.w+'" height="'+o.h+'" fill="transparent"/>':'';
  const attrs=interactive&&o.layout==='recall'?' role="button" tabindex="0" aria-expanded="'+revealed.has(o.id)+'"':'';
  return '<g data-id="'+o.id+'" data-type="'+o.type+'"'+attrs+' transform="translate('+o.x+' '+o.y+')"'+(o.type==='marker'?' opacity=".36"':'')+'>'+
    hit+draw(o)+(live&&selected===o.id?selection(o):'')+'</g>';
}
function markup(list,live=false,interactive=true){
  const byId=new Map(list.map(o=>[o.id,o]));
  return list.map(o=>element(o,byId,live,interactive)).join('');
}
function drawAll(){world.innerHTML=markup(objects(),true);}
function toggleCard(node){
  const id=node.dataset.id;
  if(revealed.has(id))revealed.delete(id);else revealed.add(id);
  node.setAttribute('aria-expanded',revealed.has(id));
}
function growing(view){
  return view.expanded||!!view.draft||view.page.objects.some(o=>o.type==='followup');
}
function sizeBoard(view){
  const large=growing(view);
  view.section.classList.toggle('growing',large);
  if(!large){view.svg.style.minHeight='';return;}
  const area=bounds(view.page.objects),d=view.draft;
  const bottom=Math.max(area.y+area.h,d?d.y+d.h:-Infinity);
  const room=view.expanded?scrollArea.clientHeight*.8:84;
  const height=view.camera.y+bottom*view.camera.z+room;
  view.svg.style.minHeight=Math.ceil(Math.max(view.baseHeight,height))+'px';
}
function applyCamera(view) {
  const {x,y,z}=view.camera;
  const transform='translate('+x+' '+y+') scale('+z+')';
  view.layer.setAttribute('transform',transform);
  view.preview?.setAttribute('transform',transform);
  sizeBoard(view);
  const spacing=22*z*2**Math.round(Math.log2(1/z));
  view.svg.style.backgroundPosition=x+'px '+y+'px';
  view.svg.style.backgroundSize=spacing+'px '+spacing+'px';
  if(view===activeView)$('scale').textContent=Math.round(100*z)+'%';
}
function position(){
  activeView.camera=camera;
  activeView.autoFit=autoFit;
  applyCamera(activeView);
}
const leftMargin=()=>innerWidth<=540?12:innerWidth<=800?65:96;
function fitView(view){
  // Measure the slide without the extra writing space. A growing board fits
  // across the screen and scrolls vertically, even after many questions.
  view.svg.style.minHeight='';
  view.baseHeight=view.svg.clientHeight;
  const scene=view.page.objects;
  const {w,h,x,y}=bounds(view.draft?[...scene,view.draft]:scene);
  const left=leftMargin();
  const width=view.svg.clientWidth-left-14,height=view.baseHeight-20;
  const fitHeight=growing(view)?Infinity:height/(h+10);
  const z=scene.length||view.draft?Math.max(.08,Math.min(1.24,width/(w+14),fitHeight)):1;
  view.camera={x:left+width/2-(x+w/2)*z,y:10+Math.max(0,(height-h*z)/2)-y*z,z};
  view.autoFit=true;
  if(view===activeView){camera=view.camera;autoFit=true;}
  applyCamera(view);
}
function fitPage(){fitView(activeView);jump();}
function zoom(z,x,y){
  const rect=board.getBoundingClientRect();
  x=x===undefined?rect.width/2:x-rect.left;
  if(y===undefined){
    const pane=scrollArea.getBoundingClientRect();
    y=(Math.max(rect.top,pane.top)+Math.min(rect.bottom,pane.bottom))/2-rect.top;
  }else y-=rect.top;
  z=Math.max(.08,Math.min(z,5));
  camera.x=x-(x-camera.x)*z/camera.z;camera.y=y-(y-camera.y)*z/camera.z;
  camera.z=z;autoFit=false;position();
}
function point(x,y){
  const rect=board.getBoundingClientRect();
  return {x:Math.round((x-rect.left-camera.x)/camera.z),y:Math.round((y-rect.top-camera.y)/camera.z)};
}

function focusSurface(index){
  const view=views.get(state.pages[index].id);
  if(view===activeView)return;
  if(activeView){
    if(selected){selected=null;world.innerHTML=markup(activeView.page.objects);}
    board.removeAttribute('id');world.removeAttribute('id');
  }
  activeView=view;board=view.svg;world=view.layer;
  board.id='board';world.id='world';
  board.dataset.mode=tool;camera=view.camera;autoFit=view.autoFit;
  position();
}
function activate(index){
  if(state.index===index||drag)return;
  state={...state,index};focusSurface(index);navigation();saveSoon();
}
const rendering=new WeakMap();
function rememberImage(id,name){
  shelf.imageNames??={};
  shelf.imageNames[id]=name;
  saveSoon();
}
function illustrate(view){
  const artwork=view.page.objects.find(o=>o.krea?.scene);
  if(!artwork)return;
  const task=artwork.krea;
  if(!rendering.has(task))rendering.set(task,resumeIllustration(view,task));
  return rendering.get(task);
}
async function resumeIllustration(view,task){
  const show=text=>{
    const label=views.get(view.page.id)?.section.querySelector('.renderState');
    if(label)label.textContent=text;
  };
  try{
    const id=await renderImage(task.scene,show);
    task.id=id;
    delete task.scene;
    rememberImage(id,view.page.name);
    // Only replace the icon. User ink, zoom, scroll and the other nodes stay put.
    for(const v of views.values())for(const obj of v.page.objects){
      if(obj.krea!==task)continue;
      const art=v.layer.querySelector('[data-id="'+obj.id+'"] > svg');
      if(art)art.outerHTML=draw(obj);
    }
    show('Illustrated with Krea2');
  }catch(error){
    show(error.message+' The original diagram is still available.');
  }finally{
    rendering.delete(task);
  }
}
function createView(p){
  const section=document.createElement('article');
  const expanded=book().expanded?.includes(p.id)??false;
  section.className='section'+(p.lesson?' taught':'');
  section.classList.toggle('expanded',expanded);
  section.innerHTML='<svg class="surface" role="application"><g class="layer"></g></svg>'+notesHTML(p,book().topic);
  const svg=section.querySelector('svg');
  const layer=svg.firstElementChild;
  const view={section,svg,layer,page:p,camera:{x:0,y:0,z:1},autoFit:true,expanded};
  const activateThis=()=>activate(state.pages.findIndex(v=>v.id===p.id));
  svg.dataset.mode=tool;
  layer.innerHTML=markup(p.objects);
  svg.onpointerdown=e=>{activateThis();if(svg===board)startGesture(e);};
  svg.onpointermove=move;
  svg.onpointerup=svg.onpointercancel=end;
  svg.oncontextmenu=e=>{activateThis();contextMenu(e);};
  svg.onkeydown=e=>{
    if(!e.target.hasAttribute('aria-expanded')||!['Enter',' '].includes(e.key))return;
    e.preventDefault();e.stopPropagation();
    activateThis();toggleCard(e.target);
  };
  svg.addEventListener('wheel',e=>{
    if(drag){e.preventDefault();return;}
    if(!e.ctrlKey&&!e.metaKey&&!e.shiftKey)return;
    e.preventDefault();activateThis();closeMenu();
    if(e.shiftKey){camera.x-=e.deltaY||e.deltaX;autoFit=false;position();}
    else zoom(camera.z*Math.exp(-Math.max(-200,Math.min(200,e.deltaY))*.0018),e.clientX,e.clientY);
  },{passive:false});
  if(p.lesson){
    section.querySelector('.discuss').onclick=()=>{activateThis();teacher.showChat();};
    section.querySelector('.storyBar').onclick=e=>{
      const button=e.target.closest('button');
      if(!button)return;
      activateThis();
      teacher.storyControl(button);
      if(button.dataset.view&&view.autoFit)fitView(view);
    };
  }
  return view;
}
function syncSections(){
  const ids=new Set(state.pages.map(p=>p.id));
  for(const [id,view] of views){
    if(!ids.has(id)){view.section.remove();views.delete(id);}
  }
  const added=[];
  state.pages.forEach((p,i)=>{
    let v=views.get(p.id);
    if(!v){v=createView(p);views.set(p.id,v);added.push(v);}
    if(scrollArea.children[i]!==v.section)scrollArea.insertBefore(v.section,scrollArea.children[i]||null);
    if(v.page.name!==p.name&&p.lesson)v.section.querySelector('h2').textContent=p.name;
    const changed=v.page.objects!==p.objects;
    v.page=p;
    if(changed){
      if(v!==activeView)v.layer.innerHTML=markup(p.objects);
      sizeBoard(v);
    }
    v.svg.setAttribute('aria-label','Section '+(i+1)+' · '+p.name);
  });
  for(const v of added){fitView(v);if(v.page.lesson)illustrate(v);}
  focusSurface(state.index);
}
function jump(offset=0){
  const section=activeView.section;
  // The board can be shorter after resizing, undoing or reopening a class.
  scrollArea.scrollTop=section.offsetTop+Math.min(offset,section.offsetHeight-scrollArea.clientHeight);
}

// A live reply is a separate SVG layer. It never enters a save, export or
// undo snapshot until the tutor has returned a complete answer.
function beginFollowUp(id,question){
  const view=views.get(id);
  if(view.expanded||!view.page.lesson||innerWidth<=980)$('chat').hidden=true;
  const initial=scrollArea.scrollTop-view.section.offsetTop;
  view.preview=document.createElementNS('http://www.w3.org/2000/svg','g');
  view.preview.setAttribute('pointer-events','none');
  view.preview.setAttribute('transform',view.layer.getAttribute('transform'));
  view.svg.append(view.preview);
  let content=view.page.objects;
  view.draft=followUp(content,question,'',1);
  const left=camera.x+view.draft.x*camera.z;
  if(left<leftMargin()-4||left+view.draft.w*camera.z>board.clientWidth-8||camera.z<.3)fitView(view);
  // Aim for a 17px answer font on smaller screens.
  const scale=Math.min(2,Math.max(1,.68/view.camera.z));
  let following=true,lastScroll=scrollArea.scrollTop;
  function clearDraft(){
    view.preview.remove();view.preview=null;view.draft=null;
  }
  function resize(){
    const offset=scrollArea.scrollTop-activeView.section.offsetTop;
    sizeBoard(view);
    if(view!==activeView)jump(offset);
  }
  function write(answer,done=false){
    if(views.get(id)!==view)return;
    // Take new ink and moved objects into account without moving the diagram.
    if(content!==view.page.objects){
      content=view.page.objects;
      view.draft=followUp(content,question,answer,scale);
    }else view.draft=resizeFollowUp({...view.draft,scale,detail:answer});
    const note=view.draft;
    if(done){
      const page={...view.page,objects:[...content,note]};
      record({...state,pages:state.pages.map(p=>p.id===id?page:p)});
      view.page=page;
      clearDraft();
      view.layer.insertAdjacentHTML('beforeend',element(note,null,true));
    }else view.preview.innerHTML=element(note,null,false);
    resize();
    // Leave the reader in place if they scrolled away during generation.
    following=following&&view===activeView&&!drag&&Math.abs(lastScroll-scrollArea.scrollTop)<2;
    if(following){
      const y=view.camera.y+note.y*view.camera.z;
      const height=scrollArea.clientHeight;
      const bottom=y+note.h*view.camera.z;
      jump(Math.max(0,y-height*.48,bottom-height+64));
      lastScroll=scrollArea.scrollTop;
    }
  }
  write('');
  return {
    write,
    cancel(){
      const restore=following&&view===activeView&&Math.abs(scrollArea.scrollTop-lastScroll)<2;
      clearDraft();resize();
      if(restore)jump(initial);
    }
  };
}
let scrollFrame;
scrollArea.onscroll=()=>{
  if(scrollFrame)return;
  scrollFrame=requestAnimationFrame(()=>{
    scrollFrame=0;if(drag)return;
    closeMenu();
    const mid=scrollArea.scrollTop+scrollArea.clientHeight*.45;
    let i=0;
    while(i+1<state.pages.length && scrollArea.children[i+1].offsetTop<=mid)i++;
    activate(i);
    clearTimeout(saveTimer);saveTimer=setTimeout(persist,300);
  });
};
window.addEventListener('resize',()=>{
  closeMenu();
  for(const v of views.values())if(v.autoFit)fitView(v);
  jump();
});

function closeMenu(){menu.hidden=true;menu.className='dock';}
document.addEventListener('pointerdown',e=>{
  if(!menu.contains(e.target)&&!e.target.closest('#title,#pages,#layout,#library,#export,#model,#color'))closeMenu();
});
const row=(id,text,glyph,active=false)=>'<button data-choice="'+id+'" class="'+(active?'active':'')+'">'+
  (glyph?icon(glyph,17):'')+'<span>'+esc(text)+'</span></button>';
function popup(anchor,content,onPick,cls=''){
  if(!menu.hidden&&menu.dataset.from===anchor.id&&anchor.id){closeMenu();return;}
  const rect=anchor.getBoundingClientRect?.()??anchor;
  menu.className='dock '+cls;menu.dataset.from=anchor.id||'';
  menu.innerHTML=content;menu.hidden=false;
  let x=rect.left,y=rect.bottom+8;
  if(anchor.id==='color'){x=rect.right+16;y=rect.top;}
  if(y+menu.offsetHeight>innerHeight-8)y=rect.top-menu.offsetHeight-8;
  menu.style.left=Math.max(9,Math.min(innerWidth-menu.offsetWidth-9,x))+'px';
  menu.style.top=Math.max(9,Math.min(innerHeight-menu.offsetHeight-9,y))+'px';
  menu.onclick=e=>{
    const item=e.target.closest('[data-choice]');if(!item)return;
    closeMenu();onPick(item.dataset.choice);
  };
}
function edit(heading,value,detail,done,limit=180,exchange=false){
  const dlg=$('dialog'),field=$('value'),extra=$('detail');
  dlg.querySelector('h2').textContent=heading;field.value=value;field.maxLength=limit;
  field.previousElementSibling.textContent=exchange?'Question':'Text';
  extra.previousElementSibling.textContent=exchange?'Answer':'Detail';
  extra.maxLength=exchange?Math.max(5000,detail.length):210;
  extra.rows=exchange?8:3;
  extra.parentElement.hidden=detail===undefined;extra.value=detail||'';
  $('cancel').onclick=()=>dlg.close();
  $('editor').onsubmit=e=>{
    e.preventDefault();if(!field.value.trim())return;
    dlg.close();done(field.value.trim(),extra.value.trim());
  };
  dlg.showModal();field.focus();field.select();
}
function headingObject(list){
  return list.find(o=>o.type==='title');
}
function renamed(list,name){
  const heading=headingObject(list);
  return list.map(o=>o===heading?{...o,text:name}:o);
}
function renameSection(name){
  name=name.replace(/\s+/g,' ');
  change({name,objects:renamed(objects(),name)});
}
function editObject(o){
  if(o?.text===undefined)return;
  if(o===headingObject(objects()))return edit('Rename section',current().name,undefined,renameSection,110);
  if(o.type==='followup')return edit('Edit follow-up',o.text,o.detail,(text,detail)=>{
    const next=resizeFollowUp({...o,text,detail});
    const growth=Math.max(0,next.h-o.h);
    update(objects().map(v=>v===o?next:
      v.type==='followup'&&v.y>=o.y+o.h?{...v,y:v.y+growth}:v));
  },600,true);
  edit('Edit '+(o.type==='card'?'card':'text'),o.text,o.detail,(text,detail)=>{
    update(objects().map(v=>v===o?{...v,text,...(o.detail===undefined?{}:{detail})}:v));
  },o.type==='card'?80:o.type==='label'?40:o.type==='title'?80:200);
}
function choose(value){
  tool=value;for(const v of views.values())v.svg.dataset.mode=tool;selected=null;closeMenu();
  document.querySelectorAll('[data-tool]').forEach(b=>{
    const active=tool===b.dataset.tool;
    b.classList.toggle('active',active);b.setAttribute('aria-pressed',String(active));
  });
  drawAll();
}
$('tools').innerHTML=tools.map(t=>t?'<button data-tool="'+t[0]+'" title="'+t[1]+' ('+t[2]+')">'+icon(t[0])+'</button>':'<i></i>').join('')+
  '<i></i><button id="color" title="Ink color"><b></b></button>';
$('tools').onclick=e=>{
  const target=e.target.closest('button');if(!target)return;
  if(target.dataset.tool)return choose(target.dataset.tool);
  popup(target,colors.map(c=>'<button class="'+(color===c?'active':'')+'" data-choice="'+c+'" title="'+c+'"><b class="swatch" style="background:'+c+'"></b></button>').join(''),c=>{
    color=c;$('color').firstElementChild.style.background=c;
    if(find(selected)?.color)update(objects().map(o=>o.id===selected?{...o,color:c}:o));
  },'colors');
};
$('color').firstElementChild.style.background=color;

function addText(type,p){
  const w=type==='note'?200:244,h=type==='note'?180:88;
  edit(type==='note'?'Sticky note':'Add text','',undefined,text=>{
    choose('select');selected=uid();
    update([...objects(),{type,text,id:selected,x:p.x-w/2,y:p.y-h/2,w,h,color}]);
  });
}
const hit=e=>e.target.closest('[data-id]')?.dataset.id;
const pointers=new Map();
let lastTap=null;
function pinch(){
  const rect=board.getBoundingClientRect();
  const [a,b]=[...pointers.values()].map(p=>({x:p.x-rect.left,y:p.y-rect.top}));
  return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)||1};
}
function startGesture(e){
  if(e.button===2)return;
  const x=e.clientX,y=e.clientY,p=point(x,y),o=find(hit(e));
  closeMenu();board.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x,y});
  if(pointers.size>=2){
    drawAll();drag={kind:'pinch',start:pinch(),base:{...camera}};return;
  }
  if(tool==='hand'||space||e.button===1){
    drag={kind:'pan',x,y,base:{...camera}};return;
  }
  if(tool==='select'){
    const twice=o?.text!==undefined&&o.id===lastTap?.id&&e.timeStamp-lastTap.time<430&&
      Math.hypot(x-lastTap.x,y-lastTap.y)<6;
    lastTap=o?{id:o.id,time:e.timeStamp,x,y}:null;
    if(twice){lastTap=null;editObject(o);return;}
    selected=o?.id;drawAll();
    if(o)drag={kind:'move',p,o,last:p,node:world.querySelector('[data-id="'+o.id+'"]')};
    return;
  }
  if(tool==='eraser'){
    drag={kind:'erase',ids:new Set()};eraseAt(e);return;
  }
  if(['note','text'].includes(tool)){addText(tool,p);return;}
  drag={kind:'draw',p,last:p,id:uid(),type:tool,points:[p.x,p.y],
    node:document.createElementNS('http://www.w3.org/2000/svg','g')};
  world.append(drag.node);paint();
}
function eraseAt(e){
  const node=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-id]');
  if(node&&world.contains(node)){drag.ids.add(node.dataset.id);node.style.visibility='hidden';}
}
function drawn(d){
  let x=Math.min(d.p.x,d.last.x),y=Math.min(d.p.y,d.last.y);
  let w=Math.abs(d.p.x-d.last.x),h=Math.abs(d.p.y-d.last.y);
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
function paint(){
  frame=0;const d=drag;if(!d)return;
  if(d.kind==='draw'){
    // During inking, update just the active stroke once per frame.
    d.node.innerHTML=element(drawn(d),null,false);
  }else if(d.kind==='move'){
    const x=d.o.x+d.last.x-d.p.x,y=d.o.y+d.last.y-d.p.y;
    d.node.setAttribute('transform','translate('+x+' '+y+')');
    for(const link of objects())if(link.a===d.o.id||link.b===d.o.id){
      const lookup={get:id=>id===d.o.id?{...d.o,x,y}:find(id)};
      world.querySelector('[data-link="'+link.id+'"]').innerHTML=linkPath(link,lookup);
    }
  }else position();
}
function move(e){
  if(!pointers.has(e.pointerId)||!drag)return;
  const x=e.clientX,y=e.clientY,d=drag;
  pointers.set(e.pointerId,{x,y});
  if(d.kind==='pinch'){
    if(pointers.size<2)return;
    const q=pinch(),z=Math.min(5,Math.max(.08,d.base.z*q.d/d.start.d));
    camera={x:q.x-(d.start.x-d.base.x)*z/d.base.z,y:q.y-(d.start.y-d.base.y)*z/d.base.z,z};autoFit=false;
  }else if(d.kind==='pan'){
    camera.x=d.base.x+x-d.x;camera.y=d.base.y+y-d.y;autoFit=false;
  }else if(d.kind==='erase')return eraseAt(e);
  else {
    const p=point(x,y);
    if(d.kind==='draw'&&Math.hypot(p.x-d.last.x,p.y-d.last.y)>1)d.points.push(p.x,p.y);
    d.last=p;
  }
  if(!frame)frame=requestAnimationFrame(paint);
}
function end(e){
  const d=drag;
  if(!pointers.delete(e.pointerId)||!d)return;
  if(frame){cancelAnimationFrame(frame);frame=0;}
  drag=null;position();
  if(e.type==='pointercancel'){drawAll();return;}
  if(d.kind==='draw'){
    const o=drawn(d);
    if(['box','arrow'].includes(o.type)&&o.w+o.h<5){drawAll();return;}
    update([...objects(),o]);
  }else if(d.kind==='move'){
    const dx=d.last.x-d.p.x,dy=d.last.y-d.p.y;
    if(dx||dy){lastTap=null;update(objects().map(o=>o===d.o?{...o,x:o.x+dx,y:o.y+dy}:o));}
    else if(d.o.layout==='recall')toggleCard(d.node);
  }else if(d.kind==='erase')remove(d.ids);
}
function contextMenu(e){
  e.preventDefault();const o=find(hit(e));if(!o)return;
  selected=o.id;drawAll();
  popup({left:e.clientX,top:e.clientY,bottom:e.clientY},(o.text!==undefined?row('edit','Edit text','edit'):'')+
    row('copy','Duplicate','copy')+row('remove','Delete','trash'),id=>{
      if(id==='copy')duplicate(o);else if(id==='edit')editObject(o);else remove(new Set([o.id]));
    });
};

$('undo').onclick=()=>history(undo,redo);$('redo').onclick=()=>history(redo,undo);
$('expandBoard').onclick=()=>{
  const v=activeView;
  const offset=scrollArea.scrollTop-v.section.offsetTop;
  const top=(offset-camera.y)/camera.z;
  v.expanded=!v.expanded;
  v.section.classList.toggle('expanded',v.expanded);
  $('chat').hidden=true;
  fitView(v);navigation();
  jump(offset>0&&growing(v)?Math.max(0,top*camera.z+camera.y):0);
  saveSoon();
};
$('prev').onclick=()=>go(state.index-1);$('next').onclick=()=>go(state.index+1);
$('add').onclick=()=>insert(page('Untitled '+(state.pages.length+1)));
$('pages').onclick=()=>popup($('pages'),'<h3>'+esc(book().topic)+'</h3>'+
  state.pages.map((p,i)=>row(i,(i+1)+'. '+p.name,'file',i===state.index)).join('')+
  '<hr>'+row('add','Append blank section','plus'),id=>id==='add'?$('add').click():go(Number(id)));
$('title').onclick=()=>popup($('title'),'<h3 class="full-title">'+esc(book().topic)+'</h3><p>'+esc(current().name)+'</p><hr>'+
  row('rename','Rename section','edit')+row('duplicate','Duplicate page','copy')+
  row('clear','Clear page','eraser')+(state.pages.length>1?row('delete','Delete page','trash'):'')+
  '<hr><p>Saved in this browser. Double-click text to edit. Right-click an object for more options.</p>',id=>{
  if(id==='rename')edit('Rename section',current().name,undefined,renameSection,110);
  if(id==='duplicate'){
    const name=current().name.slice(0,105)+' copy';
    insert(page(name,renamed(objects(),name)));
  }
  if(id==='clear'){selected=null;change({objects:[]},true);}
  if(id==='delete'){
    selected=null;commit({pages:state.pages.filter(p=>p!==current()),index:Math.max(0,state.index-1)},true);
  }
});
$('minus').onclick=()=>zoom(camera.z/1.2);$('plus').onclick=()=>zoom(camera.z*1.2);
$('scale').onclick=()=>zoom(1);$('fit').onclick=fitPage;
function importPlan(){
  edit('Paste diagram JSON','',undefined,async value=>{
    try{
      const res=await fetch('/api/validate',{method:'POST',headers:{'Content-Type':'application/json'},body:value});
      const plan=await res.json();
      if(!res.ok)return toast(plan.error);
      insert(page(plan.title,diagram(plan)),true);
    }catch{toast('Could not reach the local validator.');}
  },12000);
  $('value').rows=8;
  $('dialog').addEventListener('close',()=>{$('value').rows=2;},{once:true});
}
const openLibrary=library({shelf,layouts,markup:list=>markup(list,false,false),onPick:pickResource});
$('library').onclick=()=>{
  closeMenu();menu.replaceChildren();
  openLibrary();
};
function pickResource(id){
  if(id==='volcanicLesson')return teacher.openExample();
  if(id==='createImage'){
    const origin=current(),owner=book();
    return edit('Create with Krea2',current().name,undefined,async scene=>{
      $('createImage').disabled=true;
      $('library').classList.add('rendering');
      toast('Krea2 is rendering locally. You can keep working.');
      try{
        const key=await renderImage(scene);
        rememberImage(key,scene.slice(0,70));
        if(book()===owner&&current().id===origin.id&&!drag&&!document.querySelector('dialog[open]')&&$('chat').hidden){
          pickResource('png-'+key);
        }else toast('Krea2 image saved in Library.');
      }catch(error){toast(error.message);}
      finally{$('createImage').disabled=false;$('library').classList.remove('rendering');}
    },600);
  }
  if(/^book\d+$/.test(id))return teacher.switchBook(Number(id.slice(4)));
  if(id==='starter')return insert(page('Photosynthesis',starter()),true);
  if(id==='import')return importPlan();
  if(layouts[id]){
    const plan={...layouts[id].example,layout:id};
    return insert(page(plan.title,diagram(plan)),true);
  }
  $('chat').hidden=true;
  const o=id.startsWith('png-')?{type:'picture',id:uid(),w:320,h:320,krea:{id:id.slice(4)}}:
    illustration(id,0,0,id==='plant'?190:122);
  // Stay inside the visible portion of the drawing when partway through a scroll.
  const pane=scrollArea.getBoundingClientRect();
  let r=board.getBoundingClientRect();
  if(Math.min(r.bottom,pane.bottom)-Math.max(r.top,pane.top)<Math.min(o.h*camera.z+30,r.height*.8)){
    jump();r=board.getBoundingClientRect();
  }
  const start=point(r.left+(innerWidth<=540?12:82),Math.max(r.top,pane.top)+10);
  const end=point(r.right-12,Math.min(r.bottom,pane.bottom)-10);
  const factor=Math.min(1,(end.y-start.y)/o.h,(end.x-start.x)/o.w);
  o.h*=factor;o.w*=factor;
  // Sample a small grid in board coordinates. Prefer empty space near the middle.
  let best=Infinity;
  for(let i=0;i<=10;i++)for(let j=0;j<=10;j++){
    const x=start.x+(end.x-start.x-o.w)*i/10,y=start.y+(end.y-start.y-o.h)*j/10;
    let score=(i-5)**2+(j-5)**2;
    for(const v of objects()){
      if(v.type==='link')continue;
      const dx=Math.min(x+o.w,v.x+v.w)-Math.max(x,v.x);
      const dy=Math.min(y+o.h,v.y+v.h)-Math.max(y,v.y);
      if(dx>-6&&dy>-6)score+=60+(dx+6)*(dy+6);
    }
    if(score<best){best=score;o.x=x;o.y=y;}
  }
  choose('select');selected=o.id;update([...objects(),o]);
}

function download(blob,ext){
  const a=document.createElement('a');
  a.download=current().name.replace(/[^\p{L}\d _-]/gu,'').trim()+'.'+ext;
  a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000);
}
async function exportPage(format){
  const {x,y,w,h}=bounds(objects()),width=w+80,height=h+80;
  const scale=Math.min(2,4096/Math.max(width,height));
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+Math.ceil(width*scale)+'" height="'+Math.ceil(height*scale)+
    '" viewBox="'+(x-40)+' '+(y-40)+' '+width+' '+height+'"><rect x="'+(x-40)+'" y="'+(y-40)+
    '" width="'+width+'" height="'+height+'" fill="white"/>'+markup(objects(),false,false)+'</svg>';
  let embedded;
  try{embedded=await embedImages(svg,objects());}catch(error){return toast(error.message);}
  const blob=new Blob([embedded],{type:'image/svg+xml;charset=utf-8'});
  if(format==='svg')return download(blob,'svg');
  const img=new Image();img.src=URL.createObjectURL(blob);
  try{
    await img.decode();const c=document.createElement('canvas');c.width=img.width;c.height=img.height;
    c.getContext('2d').drawImage(img,0,0);
    c.toBlob(data=>data?download(data,'png'):toast('Could not render image.'));
  }catch{toast('Could not render image. Try SVG.');}finally{URL.revokeObjectURL(img.src);}
}
$('export').onclick=()=>popup($('export'),'<h3>Export current page</h3>'+row('png','PNG image','export')+
  row('svg','SVG vector','export'),exportPage);

document.addEventListener('keydown',e=>{
  if(e.target.matches('input,textarea,select')||document.querySelector('dialog[open]')||drag)return;
  const k=e.key.toLowerCase(),o=find(selected);
  if(e.metaKey||e.ctrlKey){
    if(k==='z'||k==='y'){e.preventDefault();$(k==='y'||e.shiftKey?'redo':'undo').click();}
    if(k==='d'&&o){e.preventDefault();duplicate(o);}
    return;
  }
  if(k===' '&&!e.target.matches('button')){e.preventDefault();space=true;board.dataset.mode='hand';}
  if(k==='escape'){if(controller)controller.abort();else $('chat').hidden=true;choose('select');}
  if(k==='pagedown'||k==='pageup'){e.preventDefault();go(state.index+(k==='pagedown'?1:-1));}
  if(k==='f')fitPage();
  if((k==='backspace'||k==='delete')&&o)remove(new Set([o.id]));
  if(k==='enter'&&o){e.preventDefault();editObject(o);}
  if(k==='/'){e.preventDefault();$('prompt').focus();}
  const next=tools.find(t=>t&&t[2].toLowerCase()===k);if(next)choose(next[0]);
});
window.onblur=()=>{space=false;board.dataset.mode=tool;};
window.onkeyup=e=>{if(e.key===' '){space=false;board.dataset.mode=tool;}};

let layout='auto',controller=null,status={},stats,includeContext=false;
function layoutButton(){
  $('layout').innerHTML=icon(layout,15)+(layouts[layout]?.name||'Auto layout')+icon('down',13);
}
$('layout').onclick=()=>popup($('layout'),'<h3>Diagram layout</h3>'+
  ['auto',...Object.keys(layouts)].map(id=>row(id,layouts[id]?.name||'Auto layout',id,id===layout)).join('')+
  '<hr>'+row('context','Use current page text',includeContext?'check':'file',includeContext),id=>{
    if(id==='context')includeContext=!includeContext;
    else layout=id;
    layoutButton();$('hint').textContent=includeContext?'Using page text':'';
});
let checking=0;
const apiProvider=()=>status.providers?.[status.provider];
const askTitle=()=>'Ask '+(apiProvider()?.name||'Qwen');
async function ping(){
  const request=++checking;
  let result;
  try{result=await fetch('/api/status',{headers:modelHeaders()}).then(r=>r.json());}
  catch{result={state:'failed'};}
  if(request!==checking)return;
  status=result;
  const api=apiProvider();
  const name=api?.name||status.model?.replace(/-Q\d.*$/i,'').replace(/\.gguf$/i,'')||'Qwen';
  $('modelName').textContent=name;
  $('model').title='Model settings · '+(status.model||'Server unavailable');
  $('classEngine').textContent=api?name+' API · '+status.model+' · Each slide sends class context to the provider.':
    name+(status.detailed?' · Detailed lessons with worked examples. Each section can take several minutes.':' · Fast drafting.');
  if(!controller&&mode==='chat')$('send').title=askTitle();
  $('autoArt').disabled=!status.krea;
  $('createImage').disabled=!status.krea||$('library').classList.contains('rendering');
  $('model').className=status.state;
  $('model').querySelector('span').textContent=({ready:api?'API':'Local',loading:'Loading',failed:'Offline',off:'Off',
    key_required:'Add key'})[status.state]||'Offline';
  if(status.state==='loading')setTimeout(ping,1200);
}
function cacheStatus(){
  const cache=status.ssd_kv;
  if(!cache)return '';
  const storage=(cache.bytes/1073741824).toFixed(2);
  return 'SSD KV · '+storage+' GiB · '+cache.profiles.length+' prefixes'+
    '<br>Active task · '+esc(cache.active||'idle')+
    (cache.last_ms==null?'':'<br>Last restore · '+cache.last_ms+' ms')+
    (cache.failures?'<br>Using live prefill after a cache miss':'');
}
$('model').onclick=()=>{
  ping().then(()=>{
    const line=$('ssdCache');
    if(line)line.innerHTML=cacheStatus();
  });
  const api=apiProvider();
  let copy=row('settings','Model settings','settings')+'<hr><h3>'+(api?esc(api.name)+' API':'Local inference')+
    '</h3><p>'+esc(status.model||'Server unavailable')+'</p>';
  if(api)copy+='<p>'+(api.key_source?'Key configured':'API key required')+' · Prompts and context go to the provider.</p>';
  if(status.route)copy+='<p>GPU layers · '+esc(status.route.layers)+'<br>CPU threads · '+status.route.threads+
    '<br>Prompt cache · '+status.route.cache_mib+' MiB'+(status.route.draft_tokens?
      '<br>Speculative decoding · '+status.route.draft_tokens+' draft tokens':'')+'</p>';
  copy+='<p>Krea2 Turbo · '+(status.krea?'Installed':'Unavailable')+
    (api?'':'<br>Startup KV · '+esc(status.kv_prefix||'unknown'))+'</p>';
  if(status.ssd_kv)copy+='<p id="ssdCache">'+cacheStatus()+'</p>';
  if(stats)copy+='<hr><h3>Last diagram</h3><p>'+(stats.source==='memory'?'Plan cache hit':
    (stats.source==='qwen'?'Qwen · '+(stats.cache_n??'—')+' reused tokens<br>':'')+'First card · '+(stats.card_ms??'—')+' ms')+
    '<br>Total · '+stats.ms+' ms</p>';
  popup($('model'),copy+'<hr><p>Chat includes the current section and recent questions automatically. Draw adds a diagram below the current work. Check generated facts before teaching.</p>',async()=>{
    if(controller||teacher.generating())return toast('Finish your request or pause the class before switching models.');
    await ping();
    if(!status.providers)return toast('Restart Whitescroll to load model settings.');
    const {openSettings}=await import('./model-settings.js');
    openSettings(status,()=>{stats=null;return ping();});
  });
};
function preview(plan){
  const lines=plan.items.map(o=>o.label);
  $('progress').innerHTML='<strong>'+esc(plan.title)+'</strong>'+
    (lines.length?'<br>'+esc(lines.join(' · '))+'<br>'+esc(plan.items.at(-1).detail):'');
}
let mode='chat';
function promptHint(){
  $('hint').textContent=mode==='draw'?(includeContext?'Using section text':''):
    ($('prompt').value?'':state.index===0&&state.pages.length>1?'Scroll down for more':'');
}
function setMode(next){
  mode=next;
  const chat=mode==='chat';
  $('chatMode').classList.toggle('active',chat);
  $('drawMode').classList.toggle('active',!chat);
  $('layout').hidden=chat;
  $('prompt').placeholder=chat?'Ask a question on this board…':'Describe a diagram to draw…';
  if(!controller)$('send').title=chat?askTitle():'Draw a diagram';
  promptHint();
  if(!chat)$('chat').hidden=true;
}
const teacher=classroom({page:current,state:()=>state,save:persist,toast,open:openBook,beginFollowUp,
  append:appendSection,prepare:page=>illustrate({page}),chatMode:()=>setMode('chat'),busy:()=>Boolean(controller)});
$('chatMode').onclick=()=>teacher.showChat();
$('drawMode').onclick=()=>{if(!controller){setMode('draw');$('prompt').focus();}};
$('ask').onsubmit=async e=>{
  e.preventDefault();closeMenu();
  if(controller){controller.abort();return;}
  const prompt=$('prompt').value.trim();
  if(!prompt){$('prompt').focus();return;}
  const origin=current(),requestMode=mode;
  controller=new AbortController();
  $('send').innerHTML=icon('stop');$('send').title='Cancel';
  $('drawMode').disabled=true;$('chatMode').disabled=requestMode==='draw';
  try{
    if(requestMode==='chat'){
      $('prompt').value='';
      await teacher.chat(prompt,controller.signal);
    }else{
      const context=includeContext?[origin.name,...origin.objects.map(o=>[o.text,o.detail].filter(Boolean).join(' '))].join(' ').slice(0,600):'';
      $('progress').hidden=false;$('progress').textContent='Planning your diagram…';
      await teacher.waitForLesson(controller.signal);
      const answer=await stream('plan',{layout,context,prompt},controller.signal,
        event=>{if(event.event==='preview')preview(event.plan);});
      stats=answer.stats;
      const result=page(answer.plan.title,diagram(answer.plan));
      if(current()!==origin||drag||$('dialog').open){
        appendSection(result);toast('Diagram added in section '+state.pages.length);
      }else{
        insert(result,true);
        $('hint').textContent=stats.source==='memory'?'Plan cache hit':(stats.ms/1000).toFixed(1)+' s · Check facts';
      }
      if($('prompt').value.trim()===prompt)$('prompt').value='';
    }
  }catch(err){
    if(requestMode==='chat'&&!$('prompt').value)$('prompt').value=prompt;
    toast(err.name==='AbortError'?'Request cancelled':err.message);
  }finally{
    $('progress').hidden=true;$('send').innerHTML=icon('send');$('drawMode').disabled=false;$('chatMode').disabled=false;
    $('send').title=mode==='chat'?askTitle():'Draw a diagram';controller=null;ping();
  }
};
$('prompt').oninput=promptHint;
document.querySelectorAll('[data-icon]').forEach(b=>{
  b.insertAdjacentHTML('afterbegin',icon(b.dataset.icon,b.id==='saved'?18:20));
});
layoutButton();openBook(state);ping();


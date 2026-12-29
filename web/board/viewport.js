import {bounds} from './scene.js';
import {firstMark,lessonFrame} from './lesson-view.js';
import {embedImages} from '../models/krea.js';

function growing(view){
  if(view.playingLesson)return false;
  return !!view.draft||view.page.objects.some(o=>o.type==='followup'||o.sketch);
}

export function expanded(view){
  if(view.playingLesson)return false;
  return view.draft?.expand===true||view.page.objects.some(o=>o.sketch||(o.type==='followup'&&o.expand===true));
}

export const leftMargin=()=>innerWidth<=540?12:innerWidth<=800?65:96;

export function boardPoint(board,camera,x,y){
  const rect=board.getBoundingClientRect();
  return {x:Math.round((x-rect.left-camera.x)/camera.z),y:Math.round((y-rect.top-camera.y)/camera.z)};
}

export function zoomAt(board,scrollArea,camera,z,x,y){
  const rect=board.getBoundingClientRect();
  x=x===undefined?rect.width/2:x-rect.left;
  if(y===undefined){
    const pane=scrollArea.getBoundingClientRect();
    y=(Math.max(rect.top,pane.top)+Math.min(rect.bottom,pane.bottom))/2-rect.top;
  }else y-=rect.top;
  z=Math.max(.08,Math.min(z,5));
  camera.x=x-(x-camera.x)*z/camera.z;camera.y=y-(y-camera.y)*z/camera.z;
  camera.z=z;
}

// Read the actual SVG text metrics in board units, independent of camera zoom.
function smallestLabel(layer,selector,root=layer){
  const matrix=layer.getScreenCTM();
  if(!matrix)return Infinity;
  const scale=Math.hypot(matrix.c,matrix.d);
  let minimum=Infinity;
  for(const text of root.querySelectorAll(selector)){
    const m=text.getScreenCTM();
    if(!m||!text.textContent.trim())continue;
    const size=parseFloat(getComputedStyle(text).fontSize)*Math.hypot(m.c,m.d)/scale;
    if(size>0)minimum=Math.min(minimum,size);
  }
  return minimum;
}

// Derive the range from the beginning even after a seek or a resumed lesson.
// A saved view never supplies coordinates or indexes into another diagram.
function lessonRange(page,id){
  const {index,steps}=page.lesson;
  let start=0,end=0;
  for(const [i,step] of steps.entries()){
    if(step.stepId!==(index+1)+'.'+(i+1)||!['figure','change','keep'].includes(step.view)||
       !Number.isInteger(step.strokes)||step.strokes<end)return;
    const previous=end;
    start=firstMark(start,end,step.view==='figure',step.view==='keep',step.strokes===end);
    end=step.strokes;
    if(step.stepId===id)return {start,end,previous};
  }
}

// Measure the rendered groups in layer coordinates. Include the owners of
// captions, both ends of links and their labels, but only in the public prefix.
function lessonArea(view,primary){
  const {start,end,previous}=view.lessonRange;
  const parts=primary.parts.slice(0,end);
  const node=Array.from(view.layer.children).find(n=>n.dataset.id===primary.id);
  const groups=node?.querySelectorAll('.slideIllustration > g');
  const inverse=view.layer.getScreenCTM()?.inverse();
  if(!end||!inverse||groups?.length!==primary.parts.length||
     view.page.lesson.steps.at(-1).strokes!==groups.length)return;
  const ids=new Set();
  for(const p of parts.slice(start)){
    for(const id of [p.id,p.a,p.b,p.screen,p.labelFor])if(id)ids.add(id);
  }
  let x=Infinity,y=Infinity,right=-Infinity,bottom=-Infinity,size=Infinity,anchor;
  for(const [i,p] of parts.entries()){
    if(i<start&&!ids.has(p.id)&&!ids.has(p.labelFor))continue;
    const group=groups[i],box=group.getBBox(),matrix=group.getScreenCTM();
    if(!matrix)continue;
    const m=inverse.multiply(matrix);
    // If the whole relationship needs several windows, open on the
    // new caption. An earlier endpoint should not take its place.
    if(i>=previous&&(!anchor||p.type==='text'))
      anchor=new DOMPoint(box.x+box.width/2,box.y+box.height/2).matrixTransform(m);
    for(const u of [box.x,box.x+box.width])for(const v of [box.y,box.y+box.height]){
      const point=new DOMPoint(u,v).matrixTransform(m);
      x=Math.min(x,point.x);y=Math.min(y,point.y);
      right=Math.max(right,point.x);bottom=Math.max(bottom,point.y);
    }
    size=Math.min(size,smallestLabel(view.layer,'text',group));
  }
  if(Number.isFinite(x+y+right+bottom))return {x,y,w:right-x,h:bottom-y,size,anchor};
}

// On a short screen keep the vertical space for the diagram. Leave room for
// a 156px navigation panel, a gap, and at least 260px of readable content.
const sideMap=(width,height)=>height<250&&width>=432;

// Give neighboring windows enough overlap for a label crossing a boundary.
// The overview uses the live SVG layer, so edits and selection keep the same coordinates.
function detailWindows(view,area,width,height,left,zoom,anchor){
  const side=sideMap(width,height),mapLeft=left;
  const top=side?0:92,room=height-top;
  if(side){left+=172;width-=172;}
  function stops(span,available,center){
    const overflow=span*zoom-available;
    if(overflow<=0)return [overflow/2];
    const count=Math.ceil(overflow/(available*.62));
    const values=Array.from({length:count+1},(_,i)=>overflow*i/count);
    if(Number.isFinite(center)){
      const offset=Math.min(overflow,Math.max(0,center*zoom-available/2));
      if(values.every(v=>Math.abs(v-offset)>12))values.push(offset);
      values.sort((a,b)=>a-b);
    }
    return values;
  }
  const cols=stops(area.w,width,anchor?.x-area.x),rows=stops(area.h,room,anchor?.y-area.y);
  const total=cols.length*rows.length;
  const map=document.createElement('nav');
  map.className='detailMap';
  map.setAttribute('aria-label','Diagram detail');
  map.style.left=mapLeft+'px';
  if(side)map.classList.add('beside');
  else if(view.page.lesson){
    map.style.width=width+'px';
    map.style.right='auto';
  }
  map.innerHTML='<button aria-label="Previous detail">‹</button>'+
    '<button class="diagramOverview" title="Show the full board" aria-label="Show the full board">'+
    '<svg aria-hidden="true"><use href="#world"/><rect/></svg></button>'+
    '<output aria-live="polite"></output><button aria-label="Next detail">›</button>';
  view.section.append(map);
  const [prev,overview,next]=map.querySelectorAll('button');
  const svg=overview.querySelector('svg'),rect=svg.querySelector('rect');
  function select(index,manual=false){
    view.detailIndex=index;
    prev.disabled=!index;
    next.disabled=index===total-1;
    map.querySelector('output').textContent=(index+1)+' / '+total;
    const dx=cols[index%cols.length],dy=rows[Math.floor(index/cols.length)];
    if(manual)view.detailCenter={x:area.x+(dx+width/2)/zoom,y:area.y+(dy+room/2)/zoom};
    const x=left-dx,y=10+top-dy,w=area.w*zoom,h=area.h*zoom;
    svg.setAttribute('viewBox',[x-8,y-8,w+16,h+16].join(' '));
    const box={x:Math.max(x,left),y:Math.max(y,top+10),width:Math.min(width,w),height:Math.min(room,h)};
    for(const [key,value] of Object.entries(box))rect.setAttribute(key,value);
    view.camera={x:x-area.x*zoom,y:y-area.y*zoom,z:zoom};
  }
  if(view.detailCount!==total)view.detailIndex=0;
  view.detailCount=total;
  const center=view.detailCenter||anchor;
  function nearest(stops,offset){
    return stops.reduce((best,v,i)=>Math.abs(v-offset)<Math.abs(stops[best]-offset)?i:best,0);
  }
  select(center?nearest(cols,(center.x-area.x)*zoom-width/2)+
    cols.length*nearest(rows,(center.y-area.y)*zoom-room/2):Math.min(view.detailIndex||0,total-1));
  return {map,prev,overview,next,select};
}

export function createViewport({scrollArea,current,onCamera,jump}){
  function sizeBoard(view){
    const large=growing(view);
    view.section.classList.toggle('growing',large);
    if(!large){view.svg.style.minHeight='';return;}
    const area=bounds(view.page.objects),d=view.draft;
    const bottom=Math.max(area.y+area.h,d?d.y+d.h:-Infinity,view.sketchBottom??-Infinity);
    const room=view.section.classList.contains('expanded')?scrollArea.clientHeight*.4:84;
    const height=view.camera.y+bottom*view.camera.z+room;
    view.svg.style.minHeight=Math.ceil(Math.max(view.baseHeight,height))+'px';
  }

  function applyCamera(view) {
    if(!view.autoFit)view.section.querySelector('.detailMap')?.remove();
    const {x,y,z}=view.camera;
    const transform='translate('+x+' '+y+') scale('+z+')';
    view.layer.setAttribute('transform',transform);
    view.selection.setAttribute('transform',transform);
    view.preview?.setAttribute('transform',transform);
    sizeBoard(view);
    const spacing=22*z*2**Math.round(Math.log2(1/z));
    view.svg.style.backgroundPosition=x+'px '+y+'px';
    view.svg.style.backgroundSize=spacing+'px '+spacing+'px';
    if(view===current())onCamera(view);
  }

  function fitView(view,advance=false){
    // Explicit Fit may return to automatic mode. A playback cue may not.
    const automatic=!advance||view.autoFit;
    // Measure the slide without the extra writing space. Long conversations
    // fit across the screen and scroll vertically.
    view.section.classList.toggle('expanded',expanded(view));
    // Apply the lesson's sticky surface before measuring its visible height.
    view.section.classList.toggle('growing',growing(view));
    view.svg.style.minHeight='';
    const scene=view.playingLesson?view.page.objects.filter(o=>o.type!=='followup'&&!o.sketch&&!o.privateSketch):view.page.objects;
    let {w,h,x,y}=bounds(view.draft?[...scene,view.draft]:scene);
    const left=leftMargin();
    const large=growing(view);
    // Reframe the projection only. Hit testing, pen and selection share this transform.
    view.section.querySelector('.detailMap')?.remove();
    const slide=view.page.lesson&&!large&&scene.every(o=>o.diagramId||o.type==='link'||
      o.type==='pen'||o.type==='marker');
    const primary=(view.playingLesson||slide)&&scene.find(o=>
      (o.type==='vector'||view.playingLesson&&o.type==='art'&&o.krea)&&!o.privateSketch);
    // Landscape layout changes both dimensions. Measure after it takes effect.
    view.section.classList.toggle('figureLayout',!!primary);
    let width=view.svg.clientWidth-left-14;
    const height=view.svg.clientHeight-20;
    const range=view.lessonRange;
    const selector=range?'.slideIllustration > g:nth-of-type(-n+'+range.end+') text':'.slideIllustration text';
    const labelSize=primary&&smallestLabel(view.layer,selector);
    const figureSize=Number.isFinite(labelSize)?labelSize:primary?.w*19/420;
    const overviewScale=Math.min(width/(w+14),height/(h+10),1.24);
    const focus=automatic?!!primary&&!view.wholeLesson&&(view.svg.clientHeight>scrollArea.clientHeight||
      overviewScale*figureSize<14):!!view.focusFigure;
    view.section.classList.toggle('followFigure',focus);
    view.layer.classList.toggle('readingFigure',focus);
    if(focus||view.focusFigure)for(const node of view.layer.children)
      node.classList.toggle('focusFigure',focus&&node.dataset.id===primary.id);
    view.focusFigure=focus?primary.id:null;
    // A short landscape display moves notes alongside the focused figure.
    width=view.svg.clientWidth-left-14;
    view.baseHeight=view.svg.clientHeight;
    if(focus){
      ({x,y,w,h}=primary);
    }
    // A single illustrated reply can fit in one view. Include its bottom
    // labels when fitting, while keeping the tutor's 17px reading target.
    const note=scene[0];
    const singleSketch=large&&!view.draft&&note?.type==='followup'&&scene.length>1&&
      scene.every(o=>o===note||o.sketch===note.id);
    let fitHeight=(view.baseHeight-20)/(h+10);
    if(large&&(!singleSketch||fitHeight*note.scale*25<17))fitHeight=Infinity;
    // In landscape the toolbars can leave less room than one equation.
    // Replay scrolls between lines and needs 8 px clear on each side.
    if(!large&&view.page.lesson?.completeSquare){
      for(const o of scene)if(o.layout==='completeSquare'&&o.h>0)
        fitHeight=Math.min(fitHeight,(scrollArea.clientHeight-16)/o.h);
    }
    let z=scene.length||view.draft?Math.max(.08,Math.min(1.24,width/(w+14),fitHeight)):1;
    let action,readingSize,anchor;
    const room=view.baseHeight-20;
    if(primary?.type==='vector'){
      const fits=!focus||figureSize*z>=14||width<180||room<150;
      const area=automatic&&!fits&&range&&lessonArea(view,primary);
      const old=view.camera;
      readingSize=Number.isFinite(area?.size)?area.size:figureSize;
      const fit=area&&Math.min(width/(area.w+16),room/(area.h+16),5);
      const stable=advance&&area&&readingSize*old.z>=14&&
        old.x+area.x*old.z>=left+4&&old.x+(area.x+area.w)*old.z<=left+width-4&&
        old.y+area.y*old.z>=14&&old.y+(area.y+area.h)*old.z<=room+6;
      action=lessonFrame(automatic,view.wholeLesson,fits,stable,area&&readingSize*fit>=14);
      if(action==='manual')return;
      if(action==='target'||action==='detail'&&area){
        ({x,y,w,h,anchor}=area);
        if(action==='target')z=Math.min(fit,Math.max(z,14.25/readingSize));
      }
    }
    if(action!=='retain')
      view.camera={x:left+width/2-(x+w/2)*z,y:10+Math.max(0,(room-h*z)/2)-y*z,z};
    const standalone=!large&&!view.page.lesson&&width>=260&&room>=130&&(room>=250||sideMap(width,room))&&
      (view.page.graphic||scene.some(o=>o.type==='node'));
    const smallest=standalone?smallestLabel(view.layer,'[data-type=node] text,[data-type=text] text,[data-link] text'):Infinity;
    view.hasDetail=action==='detail'||smallest*z<14;
    if(view.hasDetail&&!view.wholeBoard){
      const readingZoom=action==='detail'?Math.min(5,14.25/readingSize):Math.min(2,14.25/smallest);
      const nav=detailWindows(view,{x,y,w,h},width,room,left,readingZoom,anchor);
      const move=step=>{nav.select(view.detailIndex+step,true);applyCamera(view);};
      nav.prev.onclick=()=>move(-1);
      nav.next.onclick=()=>move(1);
      nav.overview.onclick=()=>fitPage(true);
    }
    view.autoFit=true;
    applyCamera(view);
  }

  function fitPage(toggle=false){
    const view=current();
    if(toggle){
      if(view.playingLesson||view.page.lesson)view.wholeLesson=view.autoFit&&!!view.focusFigure;
      else if(view.hasDetail)view.wholeBoard=view.autoFit&&!view.wholeBoard;
    }else{
      view.wholeBoard=view.wholeLesson=false;
      view.detailIndex=0;
      delete view.detailCenter;
    }
    fitView(view);
    jump();
  }

  // The tutor's sketches can push the lesson several screens below its diagram.
  // Temporarily fit the original lesson while those replies are hidden by Replay.
  function frameLesson(start=0){
    const view=current();
    if(view.draft||(!growing(view)&&!view.page.objects.some(o=>
      o.type==='vector'||o.type==='art'&&o.krea)))return;
    view.playingLesson=true;
    const steps=view.page.lesson?.steps;
    if(steps?.[0]?.view){
      const prior=steps[Math.min(start,steps.length)-1];
      view.lessonRange=prior?lessonRange(view.page,prior.stepId):{start:0,end:0,previous:0};
    }
    const previousCenter=view.detailCenter;
    delete view.detailCenter;
    if(!view.page.lesson?.completeSquare&&view.page.objects.some(o=>o.type==='vector'||o.type==='art'&&o.krea))
      view.section.classList.add("figureReplay");
    function reveal(event){
      const range=lessonRange(view.page,event.detail);
      if(!range||range.start===view.lessonRange?.start&&range.end===view.lessonRange.end)return;
      view.lessonRange=range;
      view.detailIndex=0;
      delete view.detailCenter;
      fitView(view,true);
    }
    view.section.addEventListener('lessonframe',reveal);
    if(view.autoFit)fitView(view);
    else applyCamera(view);
    jump();
    return ()=>{
      view.playingLesson=false;
      view.section.removeEventListener('lessonframe',reveal);
      delete view.lessonRange;
      view.detailCenter=previousCenter;
      view.section.classList.remove("figureReplay");
      if(!view.section.isConnected)return;
      const offset=scrollArea.scrollTop-current().section.offsetTop;
      if(view.autoFit)fitView(view);
      else applyCamera(view);
      if(view!==current())jump(offset);
    };
  }

  // Width follows the teacher's writing on this slide, including undo and redo.
  function layoutBoard(view){
    const classes=view.section.classList;
    const restoreSquare=view.autoFit&&view.page.lesson?.completeSquare&&classes.contains('growing')&&!growing(view);
    const wide=expanded(view);
    if(restoreSquare||view.autoFit&&wide!==classes.contains('expanded'))fitView(view);
    else{
      // A reply can change the available writing area without resetting a manual camera.
      classes.toggle('expanded',wide);
      sizeBoard(view);
    }
  }

  return {applyCamera,fitView,fitPage,frameLesson,layoutBoard};
}

// Take a local snapshot only when inspecting a section. Crop each group in
// screen coordinates before rasterizing it. This preserves the camera, nested
// SVG view boxes and scroll offset without storing a full screen per object.
function intersection(a,b,pad=0){
  const left=Math.max(a.left,Math.floor(b.left-pad)),top=Math.max(a.top,Math.floor(b.top-pad));
  const right=Math.min(a.right,Math.ceil(b.right+pad)),bottom=Math.min(a.bottom,Math.ceil(b.bottom+pad));
  if(left<right&&top<bottom)return {left,top,right,bottom,width:right-left,height:bottom-top};
}

// Fingerprints are local diagnostics for the source layer. They deliberately
// exclude the camera, transient reveal state and the preview stacking order.
async function digest(source){
  if(!globalThis.crypto?.subtle)return;
  const bytes=new TextEncoder().encode(source);
  const sum=await crypto.subtle.digest('SHA-256',bytes);
  return Array.from(new Uint8Array(sum),n=>n.toString(16).padStart(2,'0')).join('');
}

function snapshot(node,clip,item,parent,backdrop=false){
  if(!node.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))return;
  const m=node.parentElement.getScreenCTM();
  const pad=Math.ceil(Math.max(10,(item.weight||0)/2+2)*Math.hypot(m.a,m.b));
  const rect=intersection(clip,node.getBoundingClientRect(),pad);
  if(!rect)return;
  const copy=node.cloneNode(true);
  // Do not serialize unrevealed flashcard answers or future lesson strokes.
  for(const hidden of copy.querySelectorAll('.upcoming,[aria-expanded=false] .answer,.folded text:not(.foldMarker)'))hidden.remove();
  if(node.getAttribute('aria-expanded')==='false'){
    copy.querySelector('.answer')?.remove();
    copy.querySelector('.reveal')?.removeAttribute('display');
  }
  copy.classList.remove('questionFocus','forceTarget','focusFigure','currentCard');
  const xml=new XMLSerializer().serializeToString(copy);
  const pose=[parent.x,parent.y,parent.w,parent.h];
  // Wrapped SVG text can lose source whitespace. Include the exact source
  // string when present, and never serialize a concealed answer.
  const text=item.type==='text'?item.text:copy.textContent;
  const hashes=Promise.all([digest(JSON.stringify([pose,xml,text])),text?digest(text):undefined]);
  const transform=[m.a,m.b,m.c,m.d,m.e-rect.left,m.f-rect.top].join(' ');
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+rect.width+'" height="'+rect.height+
    '"><g transform="matrix('+transform+')">'+xml+'</g></svg>';
  const name=backdrop?'Illustration background':item.label||item.text||item.name||item.type;
  return {...rect,id:item.id,owner:parent.id,type:item.type,name,backdrop,svg,hashes};
}

async function raster(tile,signal){
  const image=new Image();
  const url=URL.createObjectURL(new Blob([tile.svg],{type:'image/svg+xml;charset=utf-8'}));
  try{
    image.src=url;
    await image.decode();
    signal.throwIfAborted();
    const canvas=document.createElement('canvas');
    canvas.width=tile.width;canvas.height=tile.height;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    ctx.drawImage(image,0,0);
    const data=ctx.getImageData(0,0,tile.width,tile.height).data;
    const mask=new Uint8Array(tile.width*tile.height);
    // Highlighters are deliberately translucent even at full coverage.
    const threshold=tile.type==='marker'?Math.round(128*.36):128;
    let area=0;
    for(let p=0;p<mask.length;p++){
      if(data[p*4+3]<threshold)continue;
      mask[p]=1;
      area++;
    }
    delete tile.svg;
    Object.assign(tile,{canvas,mask,area});
  }finally{URL.revokeObjectURL(url);}
}

export async function projectLayers(world,objects,signal){
  await document.fonts.ready;
  signal.throwIfAborted();
  const pane=world.closest('#scroll').getBoundingClientRect();
  const screen={left:Math.ceil(pane.left),top:Math.ceil(pane.top),
    right:Math.floor(pane.right),bottom:Math.floor(pane.bottom)};
  const view=intersection(screen,world.ownerSVGElement.getBoundingClientRect());
  if(!view)throw Error('Scroll to the section before inspecting it.');
  const items=new Map(objects.map(o=>[o.id,o])),layers=[];
  let pixels=0;
  function add(tile,parent){
    if(!tile)return;
    pixels+=tile.width*tile.height;
    if(pixels>16000000||view.width*view.height>12000000)
      throw Error('This view is too large to inspect. Zoom out or use a smaller window.');
    tile.number=layers.length+1;
    if(parent.krea?.id)tile.image=parent;
    layers.push(tile);
  }
  for(const node of world.children){
    const item=items.get(node.dataset.id||node.dataset.link);
    if(!item)continue;
    const svg=item.type==='vector'&&node.querySelector('.slideIllustration');
    if(!svg){
      add(snapshot(node,view,item,item),item);
      continue;
    }
    const clip=intersection(view,svg.getBoundingClientRect());
    if(!clip)continue;
    const frame=svg.querySelector(':scope > rect');
    if(frame)add(snapshot(frame,clip,item,item,true),item);
    const parts=new Map(item.parts.map(p=>[p.id,p]));
    for(const child of svg.querySelectorAll(':scope > [data-part-id]')){
      const part=parts.get(child.dataset.partId);
      if(part)add(snapshot(child,clip,part,item),item);
    }
  }
  if(!layers.length)throw Error('No visible objects here. Try fitting the section first.');
  for(const tile of layers){
    signal.throwIfAborted();
    [tile.objectHash,tile.textHash]=await tile.hashes;
    delete tile.hashes;
    if(tile.image)tile.svg=await embedImages(tile.svg,[tile.image]);
    await raster(tile,signal);
  }
  return {view,layers};
}

// Intersect painted pixels, not DOM hit rectangles. Count every pair in a
// stack, but count each covered pixel only once against the lower object.
export function paintLayers(canvas,{view,layers},highlight){
  canvas.width=view.width;canvas.height=view.height;
  const ctx=canvas.getContext('2d');
  const active=layers.filter(l=>!l.hidden);
  const overlay=highlight?ctx.createImageData(view.width,view.height):null;
  const pairs=[];
  for(const [i,a] of active.entries()){
    ctx.drawImage(a.canvas,a.left-view.left,a.top-view.top);
    if(a.backdrop)continue;
    a.covered=0;
    const seen=new Uint8Array(a.mask.length);
    for(let j=i+1;j<active.length;j++){
      const b=active[j];
      if(b.backdrop)continue;
      const box=intersection(a,b);
      if(!box)continue;
      let pixels=0;
      for(let y=box.top;y<box.bottom;y++){
        let u=(y-a.top)*a.width+box.left-a.left,v=(y-b.top)*b.width+box.left-b.left;
        for(let x=box.left;x<box.right;x++,u++,v++){
          if(!a.mask[u]||!b.mask[v])continue;
          pixels++;
          if(!seen[u]){seen[u]=1;a.covered++;}
          if(overlay){
            const k=((y-view.top)*view.width+x-view.left)*4;
            overlay.data[k]=232;overlay.data[k+1]=24;overlay.data[k+2]=105;overlay.data[k+3]=255;
          }
        }
      }
      if(pixels)pairs.push({under:a,over:b,pixels});
    }
  }
  if(overlay&&pairs.length){
    const tint=document.createElement('canvas');
    tint.width=view.width;tint.height=view.height;
    tint.getContext('2d').putImageData(overlay,0,0);
    ctx.drawImage(tint,0,0);
  }
  return pairs.sort((a,b)=>b.pixels-a.pixels);
}

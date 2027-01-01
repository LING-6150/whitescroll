import {complete} from './board/constraints.js';
import {apiFetch, demo, examples} from './shared/runtime.js';
import {withShelfLock, saveRecoveryCopy} from './storage/shelf.js';
import {startStroke, moveStroke, finishStroke, strokeObject, dragRect} from './board/stroke.js';
import {icon} from './shared/icons.js';
import {changeRamp} from './labs/ramp-change.js';
import {boardPoint, createViewport, expanded, leftMargin, zoomAt} from './board/viewport.js';
import {inspectLayers, objectFocus, sameFocus, traceSelection, hitObject, marqueeSelection, moveSelection, paintSelectionMove,
        pointerTarget, selectionMarkup} from './board/selection.js';
import {beginPinch, capturePointer, isDoubleTap, moveGesture, wheelZoom} from './board/gestures.js';
import {exploreSquare, graphNotes} from './labs/square-lab.js';
import {predictFriction} from './labs/ramp-prediction.js';
import {dependents, editScope, localInstruction, localProposal, placementRequest, propose, scene, shareSection, withoutObjects} from './board/board.js';
import {draftDialog} from './storage/draft-transfer.js';
import {SECTION_NAME_LIMIT, sectionName, lessonText, boardText, draftOutline, decodeClass} from './storage/class-file.js';
import {capacityError, checkFileStatus, showExportResult} from './storage/class-capacity.js';
import {classPicker, downloadClass, checkClassEdit} from './storage/class-transfer.js';
import {library} from './library/library.js';
import {generate as renderImage,imageURL,embedImages,configureImages,engineName,
        imageSelection,resetImageSelection} from './models/krea.js';
import {chooseModel,onModelChange,modelHeaders,imagePreference,openSettings,imageLoginLabel} from './models/model-settings.js';
import {ink, uid, intactSquare, escape as esc, starter, diagram, draw, illustration, bounds, linkPath, followUp,
        resizeFollowUp, tutorSketch, publicSketch, art, arrangements, ungroupVector, inclineForce} from './board/scene.js';

import {book, shelf, firstDemoVisit, excerpt, shelfError, saveBooks, classroom, chatContext, stream, stepPacer, notesHTML, liveImages, illustrationStatus, replayControls, refreshLesson, visibleSteps, measuredTarget, compareReading} from './lessons/classroom.js';
const $ = id => document.getElementById(id);
const menu=$('menu'),scrollArea=$('scroll');
let board, world, activeView;
const layouts=await apiFetch('/api/resources').then(r=>r.json());
const tools=[
  ['select','Select','V'],['hand','Pan','H'],null,['pen','Pen','P'],['marker','Highlighter','M'],
  ['eraser','Eraser','E'],null,['text','Text','T'],['box','Rectangle','R'],['arrow','Arrow','A'],['note','Sticky note','N']
];
const colors=[ink,'#71838d','#d15345','#e18a24','#efc835','#148463','#297cd6','#8d55be'];
let tool='select',color=ink,selected=new Set(),drag=null,space=false;
let camera={x:0,y:0,z:1};
let undo=[],redo=[],toastTimer,frame,autoFit=true;
const page=(name,objects=[])=>({id:uid(),name,objects});
let state=book().state;
let editEpoch=0,localEdit=false,linkEpoch;
let shared,revision,revisionPage;
const current=()=>state.pages[state.index];
const objects=()=>current().objects;
const find=id=>objects().find(o=>o.id===id);
const views=new Map();
function toast(text){
  $('toast').textContent=text;$('toast').hidden=false;
  clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,3100);
}
let dirty=false,saving,changingClass=false,discarding=false;
let memoryDemo=demo&&firstDemoVisit;
// A failed background append can leave a second class in memory. Make
// that exact class reachable without flushing or switching the active one.
const backgroundEdits=new Set();
let editRevision=0;
function backgroundEdit(owner){
  if(owner!==book())backgroundEdits.add(owner);
}
function warnOnExit(event){
  event.preventDefault();
  event.returnValue=true;
}
function saveFailure(error){
  $('saved').innerHTML=icon('save',17);
  $('saved').title='Not saved';
  $('saveHeading').textContent='Not saved';
  $('discardUnsaved').textContent='Discard & reload';
  $('saveReason').textContent=error.message;
  $('saveAdvice').hidden=false;
  $('saveAdvice').textContent=backgroundEdits.size?
    'Background work is also unsaved. Recover each background class separately before reloading.':
    'Keep this tab open until you have a copy. Check your download before reloading.';
  $('saveCopy').textContent=backgroundEdits.size?'Copy current class':'Save a copy';
  $('saveCopy').hidden=error.code!=='conflict';
  $('retrySave').hidden=error.code==='conflict';
  $('backgroundDraft').hidden=!backgroundEdits.size;
  $('saveIssue').hidden=false;
  $('saveIssue').open=true;
}
function offerSlide(page){
  const button=$('saveSlide');
  if($('saveIssue').hidden)saveFailure(Error('Keep this tab open and retry saving the new slide.'));
  button.hidden=false;
  button.title=page.name;
  button.onclick=()=>exportPage('svg',false,page);
}
function writeCurrent(){
  saveBooks(state,activeView?scrollArea.scrollTop-activeView.section.offsetTop:0);
  dirty=false;
  memoryDemo=false;
  backgroundEdits.clear();
  window.removeEventListener('beforeunload',warnOnExit);
  $('saved').innerHTML=icon('cloud',18);
  $('saved').title='Saved in this browser';
  $('saveSlide').hidden=true;
  $('saveSlide').onclick=null;
  $('saveIssue').hidden=true;
}
// Read the current state only once the lock is ours. No await between
// flushing the last edit and committing a change of class.
async function transaction(change,{background=false,dialog,confirmed,trial=false}={}){
  // A second click while queued must not create a duplicate class. An
  // editor opened during the wait still belongs to the original class.
  const foreground=change&&!background;
  if(foreground&&changingClass)return false;
  if(foreground)changingClass=true;
  try{
    return await withShelfLock(()=>{
      if(discarding||(confirmed&&!confirmed()))return false;
      if(foreground&&(drag||(document.querySelector('dialog[open]')&&!dialog?.open))){
        toast('Finish the current interaction before changing classes.');
        return false;
      }
      writeCurrent();
      // Save a proposed edit before publishing it or changing the undo stack.
      function saveProposal(candidate){
        const owner=book(),before=owner.state;
        try{saveBooks(candidate,owner.offset);}
        catch(error){
          owner.state=before;
          saveFailure(error);
          $('saveReason').textContent+=' Edit not applied. Submit it again after saving works.';
          return false;
        }
        return true;
      }
      return change?change(saveProposal):true;
    });
  }catch(error){
    if(!error.code){toast(error.message);return false;}
    saveFailure(error);
    // A fresh offline trial can switch examples without storage. Never
    // bypass a conflict or use this path for imports, edits or removals.
    if(memoryDemo&&trial&&['quota','permission','unavailable'].includes(error.code)&&
       !discarding&&!drag&&!document.querySelector('dialog[open]')){
      book().state=state;
      return change(undefined,true);
    }
    return false;
  }finally{
    if(foreground)changingClass=false;
  }
}
function persist(){
  if(discarding)return;
  editRevision++;
  checkFileStatus(book(),state,()=>drag);
  dirty=true;
  window.addEventListener('beforeunload',warnOnExit);
  if(saving)return saving;
  $('saved').innerHTML=icon('save',17);
  $('saved').title='Saving…';
  // Start on commit. A new asynchronous lock request at pagehide alone
  // could be abandoned before it ever runs.
  saving=transaction().then(ok=>{
    saving=null;
    if(ok&&dirty)return persist();
    return ok;
  });
  return saving;
}
window.addEventListener('pagehide',()=>{
  if(dirty&&!saving&&!discarding)persist();
});
$('retrySave').onclick=()=>persist();
$('exportUnsaved').onclick=exportEditable;
$('saveCopy').onclick=async()=>{
  const owner=book();
  $('saveCopy').disabled=true;
  try{
    await withShelfLock(()=>{
      if(discarding||book()!==owner)return;
      if(drag||controller)return toast('Finish the current interaction before saving a copy.');
      // Keep this tab on its old baseline. Retrying a stale whole-library
      // write must still fail even after saving this one class separately.
      saveRecoveryCopy(owner,state);
      $('saveCopy').hidden=true;
      if(backgroundEdits.size){
        // The copy above contains only the active book. A paused class
        // can still be lost even when the current book fits on disk.
        $('saved').title=$('saveHeading').textContent='Not saved';
        $('saveReason').textContent='Only the current class was copied. Background classes still need a backup.';
        $('backgroundDraft').hidden=false;
        $('saveIssue').open=true;
        return;
      }
      $('saveAdvice').hidden=true;
      $('saved').title=$('saveHeading').textContent='Copy saved';
      $('discardUnsaved').textContent='Reload library';
      $('saveReason').textContent='Reload to find it in Library. Further edits stay in this tab.';
    });
  }catch(error){
    saveFailure(error);
    $('saveReason').textContent='Could not save a separate copy. '+error.message;
    $('retrySave').hidden=true;
    $('saveCopy').hidden=false;
  }finally{$('saveCopy').disabled=false;}
};
$('discardUnsaved').onclick=()=>{
  const warning=backgroundEdits.size?'Discard unsaved edits and background classes in this tab and reload the saved library?':
    'Discard unsaved changes in this tab and reload the saved library?';
  if(!confirm(warning))return;
  discarding=true;
  window.removeEventListener('beforeunload',warnOnExit);
  location.reload();
};

// Motion changes also replace the class context used for narration and chat.
// Keep it alongside just that undo entry, outside the saved page data.
function snapshot(withRamp){
  if(!withRamp)return {state};
  const {incline,outline,history}=book();
  return {state,ramp:{incline,outline,history}};
}
function restore({state:next,ramp}){
  editEpoch++;
  state=next;
  if(!ramp)return;
  // An answer can be stale even when the slide text is identical (μₖ = 0).
  controller?.abort();
  Object.assign(book(),ramp);
  for(const p of state.pages)if(p.lesson?.index===2)revealedCards(p).clear();
  teacher.resetRamp(state.pages.find(p=>p.lesson?.index===0));
}
function record(next,ramp){
  undo.push(snapshot(ramp));if(undo.length>75)undo.shift();
  redo=[];restore({state:next,ramp});
  $('undo').disabled=false;$('redo').disabled=true;
}
function commit(next,fit=false){
  const problem=capacityError(book(),state,next);
  if(problem){
    selected.clear();drawAll();toast(problem);
    return false;
  }
  const offset=scrollArea.scrollTop-activeView.section.offsetTop;
  const height=activeView.section.offsetHeight;
  record(next);refresh(fit);
  if(!fit&&activeView.section.offsetHeight<height)jump(offset);
  persist();
  return true;
}
function changedState(changes){
  const pages=state.pages.slice();
  pages[state.index]=refreshLesson(current(),{...current(),...changes});
  return {...state,pages};
}
function change(changes,fit=false){return commit(changedState(changes),fit);}
function update(list){return change({objects:list});}
function history(from,to){
  if(!from.length)return;
  // A diagram arriving in the background also extends earlier snapshots.
  // Keep both stacks intact if that would restore an unexportable board.
  const entry=from.at(-1);
  const problem=capacityError(entry.ramp?{...book(),...entry.ramp}:book(),state,entry.state);
  if(problem)return toast((from===undo?'Cannot undo. ':'Cannot redo. ')+problem);
  const offset=scrollArea.scrollTop-activeView.section.offsetTop;
  const before=current();
  from.pop();
  to.push(snapshot(entry.ramp));restore(entry);selected.clear();
  refresh(false);
  jump(before.id===current().id?offset:0);
  persist();
}
function isAlgebra(owner){
  return owner.state.pages.some(page=>page.lesson?.completeSquare);
}
function navigation(){
  if(demo){
    const algebra=isAlgebra(book());
    $('demoSamples').value=book().exampleId??'';
    document.documentElement.toggleAttribute('data-example',!!book().exampleId);
    $('demoSwitch').textContent=algebra?'Try ramp':'Try algebra';
    $('demoSwitch').title=algebra?'Explore friction on a ramp':'Complete the square';
  }
  if(shared&&shared.page!==current().id)stopSharing('Section changed. MCP sharing stopped.');
  $('classTitle').textContent=book().topic;
  $('classTitle').hidden=book().topic===current().name;
  $('classTitle').title=book().topic;
  $('title').innerHTML='<span>'+esc(current().name)+'</span>'+icon('down',14);
  $('title').title=book().topic+' · '+current().name;
  document.title=(book().topic===current().name?'':book().topic+' · ')+current().name+' | Whitescroll';
  $('pages').innerHTML=(state.index+1)+' <span>/</span> '+state.pages.length;
  $('prev').disabled=!state.index;$('next').disabled=state.index===state.pages.length-1;
  $('undo').disabled=!undo.length;$('redo').disabled=!redo.length;
  teacher.focusLabel();
  promptHint();
}
function refresh(fit=false){
  closeMenu();syncSections();navigation();drawAll();if(fit)fitPage();
}
function go(index){
  if(index<0||index>=state.pages.length)return;
  closeMenu();activate(index);jump();
}
function insert(p,replaceEmpty=false){
  choose('select');
  if(replaceEmpty&&!objects().length&&!current().lesson)return change(p,true);
  return commit({pages:[...state.pages,p],index:state.pages.length},true);
}

function checkAppend(owner,page,nextOwner=owner){
  const before=owner===book()?state:owner.state;
  const problem=capacityError(owner,before,{...before,pages:[...before.pages,page]},nextOwner);
  if(problem)throw Error(problem);
}
// Each arriving section gets its own SVG. Do not repaint the current drawing,
// change its camera, or drop the incoming lesson when a manual edit is undone.
function appendSection(p){
  const append=s=>({...s,pages:[...s.pages,p]});
  const extend=entry=>({...entry,state:append(entry.state)});
  state=append(state);undo=undo.map(extend);redo=redo.map(extend);
  syncSections();navigation();persist();
}
function openBook(next){
  editEpoch++;
  // A page ID is local to its class. Never carry a grant or a view across books.
  stopSharing();
  for(const view of views.values()){
    view.reply?.abort();
    view.section.remove();
  }
  views.clear();
  revisionPage=null;
  drag=null;lastTap=null;pointers.clear();
  cancelAnimationFrame(frame);frame=0;
  state=next;undo=[];redo=[];selected.clear();
  checkFileStatus(book(),state,()=>drag,true);
  refresh();choose('select');jump(book().offset||0);
  restoredScroll=scrollArea.scrollTop;
  $('prompt').value='';setMode('chat');
}
function remove(ids){
  const list=withoutObjects(objects(),ids);
  if(list.length!==objects().length){selected.clear();update(list);}
}
// A copy can keep the local fallback drawing, never a live generation job.
function copyArtwork(o){
  if(!o.krea?.scene)return o;
  const {krea,...fallback}=o;
  return fallback;
}
function copyGroup(list){
  const ids=new Map(list.map(o=>[o.id,uid()]));
  const remap=key=>{
    if(!ids.has(key))ids.set(key,uid());
    return ids.get(key);
  };
  return list.map(source=>{
    const copy={...copyArtwork(source),id:ids.get(source.id)};
    if(copy.entityId)copy.entityId=uid();
    if(copy.parts)copy.parts=copyGroup(copy.parts);
    for(const key of ['labelFor','a','b','screen','diagramId','vectorSource','sketch'])
      if(copy[key])copy[key]=remap(copy[key]);
    if(copy.relations)copy.relations=copy.relations.map(r=>({...r,other:remap(r.other)}));
    return copy;
  });
}
// A compressed image can fit the byte budget but exceed the aggregate
// decoded pixel limit. Check the real image before placing another copy.
async function canAddPicture(list){
  const owner=book(),source=state;
  try{
    await checkClassEdit(owner,source,changedState({objects:list}),undefined,{allowRecovery:true});
    if(owner!==book()||source!==state||drag||document.querySelector('dialog[open]'))
      throw Error('The board changed. Try adding the picture again.');
    return true;
  }catch(error){
    toast(error.message);
    return false;
  }
}
async function duplicate(){
  const ids=new Map([...selected].map(id=>[id,uid()]));
  const copies=[];
  for(const o of objects()){
    if(o.type==='link'){
      if(complete(o,ids))copies.push({...o,id:uid(),a:ids.get(o.a),b:ids.get(o.b),
        ...(o.screen?{screen:ids.get(o.screen)}:{}),
        diagramId:ids.get(o.diagramId),sketch:ids.get(o.sketch),privateSketch:o.privateSketch||!!o.sketch});
    }else if(ids.has(o.id)){
      const copy={...copyArtwork(o),id:ids.get(o.id),x:o.x+24,y:o.y+24};
      if(o.diagramId)copy.diagramId=ids.get(o.diagramId);
      if(o.type==='vector')copy.parts=copyGroup(o.parts);
      if(o.entityId)copy.entityId=uid();
      // A duplicated stroke no longer belongs to the original force diagram.
      if(o.vectorSource&&book().incline&&current().lesson?.index===0)copy.vectorSource=ids.get(o.vectorSource)??copy.id;
      if(o.sketch){copy.sketch=ids.get(o.sketch);copy.privateSketch=true;}
      if(o.labelFor)copy.labelFor=ids.get(o.labelFor);
      if(o.relations)copy.relations=o.relations.filter(r=>ids.has(r.other)).map(r=>({...r,other:ids.get(r.other)}));
      copies.push(copy);
    }
  }
  const list=[...objects(),...copies];
  if(copies.some(o=>o.krea)&&!await canAddPicture(list))return;
  selected=new Set(ids.values());
  update(list);
}
function drawSelection(ids=selected,area=null){
  if(mode==='edit'){
    if(selected.size)localEdit=true;
    promptHint();
  }
  activeView.selection.innerHTML=selectionMarkup(objects(),ids,area,camera.z);
  activeView.selectionZoom=camera.z;
}

// Copies share object IDs. Page IDs survive redraws and undo, while the
// owning book keeps this UI state separate even across older saved classes.
const revealedByBook=new WeakMap();
function revealedCards(page){
  const owner=book();
  if(!revealedByBook.has(owner))revealedByBook.set(owner,new Map());
  const pages=revealedByBook.get(owner);
  if(!pages.has(page.id))pages.set(page.id,new Set());
  return pages.get(page.id);
}
function element(o,byId,live,page){
  if(o.type==='link')return '<g data-link="'+o.id+'" pointer-events="'+(live&&o.editable?'stroke':'none')+'">'+linkPath(o,byId)+'</g>';
  // Some interrupted legacy illustration jobs have no fallback icon.
  // The board must open so its remaining content can still be recovered.
  if(o.type==='art'&&!Object.hasOwn(art,o.name)&&!o.krea?.png&&!imageURL(o.krea?.id))
    o={...o,name:'lens'};
  const hit=(live||page&&o.type==='followup')&&!['pen','marker','curve','arrow','box','circle'].includes(o.type)
    ?'<rect width="'+o.w+'" height="'+o.h+'" fill="transparent"/>':'';
  const attrs=page&&o.layout==='recall'?' role="button" tabindex="0" aria-expanded="'+revealedCards(page).has(o.id)+'"':'';
  return '<g data-id="'+o.id+'" data-type="'+o.type+'"'+attrs+' transform="translate('+o.x+' '+o.y+')"'+(o.type==='marker'?' opacity=".36"':'')+'>'+
    hit+draw(o,byId,live)+'</g>';
}
function markup(list,live=false,page){
  const byId=new Map(list.map(o=>[o.id,o]));
  return list.map(o=>element(o,byId,live,page)).join('');
}
function drawAll(){
  clearTarget();teacher.stopReading();
  world.innerHTML=markup(objects(),true,current());
  bindTargets(activeView);
  promptHint();drawSelection();
}

// Hit targets live on the displayed SVG only. Both lessons share the
// selection, pause, cancellation and board revision lifecycle.
const questionHits=new WeakMap();
let activeTarget=null,highlightTimer,focusEpoch=0;
function bindTargets(view){
  const {page,layer}=view;
  // Rebuilding the SVG on load or undo replaces the focused group.
  if(view.focusFigure){
    const primary=Array.from(layer.children).find(node=>node.dataset.id===view.focusFigure);
    if(primary)primary.classList.add('focusFigure');
    else{
      view.focusFigure=null;
      layer.classList.remove('readingFigure');
      view.section.classList.remove('followFigure','figureLayout');
    }
  }
  for(const node of layer.querySelectorAll('[data-formula-part]')){
    const {formulaStep:stepId,formulaPart:part}=node.dataset;
    const lineId=node.closest('[data-id]').dataset.id;
    const expression=page.objects.find(o=>o.id===lineId).text;
    const whole=part==='line',label=whole?expression:node.textContent;
    const id=whole?lineId:lineId+':'+part;
    questionHits.set(node,{page,stepId,nodes:[node],label,color:whole?ink:node.querySelector('text').getAttribute('fill'),
      shortcut:whole?'Why this step?':'Why this term?',objects:[{id,type:'formula',label,expression,part}]});
  }
  bindForces(view);
}

// Only the first incline slide has the three physical forces. Resolve its
// labelled strokes in board coordinates, including previously saved lessons.
// Only the diagram that owns the lesson cards keeps its part IDs when
// ungrouped. Older copies can share the original vector's nested IDs.
function forceDiagram(page){
  if(book().incline&&page.lesson?.index===0)
    return page.objects.find(o=>o.type==='card'&&o.diagramId)?.diagramId;
}
function bindForces({page,layer}){
  const diagramId=forceDiagram(page);
  if(!diagramId)return;
  const nodes=new Map([...layer.children].map(node=>[node.dataset.id,node]));
  const vector=page.objects.find(o=>o.type==='vector'&&o.diagramId===diagramId);
  const parts=vector?ungroupVector(vector,page.lesson.steps,true):page.objects;
  const groups=vector&&nodes.get(vector.id).querySelectorAll('.slideIllustration > g');
  const nodeFor=o=>groups?groups[parts.indexOf(o)]:nodes.get(o.id);
  for(const arrow of parts){
    if(arrow.type!=='arrow'||arrow.vectorSource!==diagramId)continue;
    const step=arrow.vectorStep;
    const label=parts.find(o=>o.type==='text'&&o.vectorSource===arrow.vectorSource&&
      o.vectorStep===step&&o.color===arrow.color);
    if(!label||label.text!==inclineForce(arrow))continue;
    const card=page.objects.find(o=>o.type==='card'&&o.diagramId===arrow.vectorSource&&(o.storyIndex??o.index)===step);
    if(!card)continue;
    const shaft=nodeFor(arrow),caption=nodeFor(label);
    const {id,x,y,ax,ay,bx,by}=arrow;
    const force={page,stepId:'step-'+(step+1),nodes:[shaft,caption],label:label.text,color:arrow.color,
      objects:[{id,type:'arrow',label:label.text,points:[x+ax,y+ay,x+bx,y+by]},
        {id:card.id,type:'card',text:Array.from(card.text).slice(0,100).join(''),
         detail:Array.from(card.detail).slice(0,300).join('')}]};
    // Anchor the student's dashed guess at the block, even at zero friction.
    // It is feedback, never a selectable force or a second measured vector.
    const guess=page.lesson.prediction;
    if(label.text==='Weight'&&(guess==='up'||guess==='down')){
      const {ax,ay}=vector?vector.parts[parts.indexOf(arrow)]:arrow;
      shaft.insertAdjacentHTML('beforeend','<g class="predictionArrow" pointer-events="none" aria-hidden="true" '+
        'transform="translate('+ax+' '+ay+') rotate('+(guess==='up'?-150:30)+')" '+
        'fill="none" stroke="#7144ad" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'+
        '<path d="M0 0H84" stroke-dasharray="7 9"/><path d="M72 -7L85 0L72 7"/></g>');
    }
    // Widen the pointer target without thickening the printed stroke.
    const hit=shaft.querySelector('path').cloneNode();
    hit.classList.add('forceHit');
    shaft.prepend(hit);
    if(vector){
      const part=vector.parts[parts.indexOf(label)];
      caption.insertAdjacentHTML('afterbegin','<rect width="'+part.w+'" height="'+part.h+'" fill="transparent"/>');
      groups[0].parentElement.setAttribute('role','group');
    }
    for(const node of [shaft,caption]){
      questionHits.set(node,force);
      node.dataset.force=label.text;
      node.dataset.forcePart=node===shaft?'arrow':'label';
    }
    caption.setAttribute('role','button');
    caption.setAttribute('tabindex','0');
    caption.setAttribute('aria-label','Ask here about '+label.text);
  }
}
function removeTargetHighlight(){
  clearTimeout(highlightTimer);highlightTimer=null;
  for(const node of world.querySelectorAll('.forceTarget'))node.classList.remove('forceTarget');
}
function clearTarget(answered=false){
  if(!activeTarget&&!highlightTimer)return;
  if(answered)highlightTimer=setTimeout(removeTargetHighlight,1500);
  else removeTargetHighlight();
  if(!activeTarget)return;
  if(activeTarget.object){
    focusEpoch++;
    if($('readingDialog').open)$('readingDialog').close();
    $('tryReading').hidden=true;
    $('objectReading').hidden=true;
    $('objectReading').textContent='';
    for(const turn of $('messages').querySelectorAll('.objectTurn'))turn.remove();
    for(const node of activeTarget.nodes)node.classList.remove('questionFocus');
    for(const node of activeTarget.trace||[])node.classList.remove('questionPath');
    $('askHere').classList.remove('objectFocus');
    $('forceName').removeAttribute('title');
  }
  if(!answered)activeTarget.request?.abort();
  activeTarget=null;
  $('askHere').hidden=true;
  setMode('chat');
}
function askHere(target){
  if(controller&&!controller.signal.aborted&&!activeTarget?.request)return;
  if(target===activeTarget&&target.object)return;
  if(activeTarget!==target)clearTarget();
  if(target.ambiguous)return toast('This selection is ambiguous. Choose a distinct label.');
  if(target.object){
    if(!sameFocus(target,book(),current(),state.pages))return;
    target.visibleSteps=visibleSteps(activeView.section,current());
    const measurement=measuredTarget(target);
    $('tryReading').hidden=!measurement;
    $('tryReading').textContent=measurement?.switches?'Try switch':'Try value';
    target.epoch=++focusEpoch;
    $('askHere').classList.add('objectFocus');
    $('forceName').title=target.label;
  }
  teacher.pauseReading();
  activeTarget=target;
  for(const node of target.nodes)node.classList.add(target.object?'questionFocus':'forceTarget');
  $('forceName').textContent=target.label;
  $('forceName').style.color=target.color||'';
  $('askDirection').textContent=target.concept?'Explain term':target.object?'Explain':target.shortcut||'Why this direction?';
  $('askDirection').setAttribute('aria-label',target.concept?'Explain this term in general':target.object?'Explain this object':target.shortcut||'Why does it point this way?');
  $('askHere').hidden=false;
  setMode('chat');
  if(demo&&target.object&&!$('tryReading').hidden)$('tryReading').click();
}
function questionSelection({page,stepId,objects}){
  return {pageId:page.id,stepId,selectedIds:[objects[0].id],revision:boardRevision(),requestId:uid(),objects};
}
$('clearForce').onclick=()=>clearTarget();
$('tryReading').onclick=()=>{
  const focus=activeTarget;
  if(focus&&!controller)compareReading(focus,()=>focus===activeTarget&&sameFocus(focus,book(),current(),state.pages));
};
$('askDirection').onclick=()=>{
  if(!activeTarget||controller)return;
  const draft=$('prompt').value;
  $('prompt').value=$('askDirection').getAttribute('aria-label');
  submitQuestion('shortcut');
  $('prompt').value=draft;
};

function boardRevision(){
  if(revisionPage!==current()){revisionPage=current();revision=uid();}
  return revision;
}
function boardCall(name,args,deadline){
  if(drag||activeView.preview||document.querySelector('dialog[open]'))throw Error('Finish the current interaction first.');
  if(args.revision&&args.revision!==boardRevision())throw Error('Section changed. Read the scene again.');
  if(name==='wb_get_scene')return scene(current(),boardRevision(),world,selected);
  return applyProposal(name,args,propose(objects(),name,args),{deadline});
}
function applyProposal(name,args,result,{deadline,save}){
  const {objects:list,changed,affectedLinks,movement}=result;
  if(changed.length){
    const page=refreshLesson(current(),{...current(),objects:list});
    const byId=new Map(list.map(o=>[o.id,o]));
    if(name==='wb_update_text'&&byId.get(args.target)?.type!=='followup'){
      boardText(args.text);
      if(args.detail!==undefined)boardText(args.detail,true);
    }
    if(name==='wb_update_text'&&byId.get(args.target)?.type==='title'){
      const text=sectionName(args.text);
      if(headingObject(list)?.id===args.target)page.name=text;
    }
    const pages=state.pages.slice();
    pages[state.index]=page;
    const problem=capacityError(book(),state,{...state,pages});
    if(problem)throw Error(problem);
    // Render before committing so drawing errors leave the undo stack intact.
    const dirty=new Set([...changed,...affectedLinks]);
    // Even a single edited premise can invalidate all later formula targets.
    for(const o of list)if(o.layout==='completeSquare')dirty.add(o.id);
    // A single patched card, label or arrow can change the entire hit pair.
    for(const node of world.querySelectorAll('[data-force]'))dirty.add(node.closest('[data-id]').dataset.id);
    const patches=new Map();
    for(const id of dirty)patches.set(id,byId.has(id)?element(byId.get(id),byId,true,page):null);
    if(deadline&&Date.now()>deadline)throw Error('Edit expired. Read the scene again.');
    const next={...state,pages};
    if(save&&!save(next))return false;
    clearTarget();teacher.stopReading();
    record(next);
    syncSections();navigation();
    // Keep unrelated SVG nodes alive, including any decoded image and local UI state.
    const nodes=new Map([...world.children].map(n=>[n.dataset.id||n.dataset.link,n]));
    for(const [id,html] of patches){
      const node=nodes.get(id);
      if(html===null){node?.remove();selected.delete(id);continue;}
      if(node)node.outerHTML=html;else world.insertAdjacentHTML('afterbegin',html);
    }
    bindTargets(activeView);promptHint();drawSelection();
    if(save)checkFileStatus(book(),state,()=>drag);
    else persist();
  }
  return {page:current().id,revision:boardRevision(),changed,affectedLinks,movement};
}
function stopSharing(message){
  shared?.close();shared=null;
  $('sharing').hidden=true;
  if(message)toast(message);
}
function startSharing(){
  const owner=book(),page=current().id;
  const close=shareSection((name,args,deadline)=>{
    if(book()!==owner||current().id!==page||shared?.close!==close)throw Error('Section changed.');
    const result=boardCall(name,args,deadline);
    if(result.changed?.length)toast('MCP edited this section. Use Undo to revert.');
    return result;
  },stopSharing);
  shared={page,close};
  $('sharing').hidden=false;
}
$('sharing').onclick=()=>stopSharing();
window.addEventListener('pagehide',()=>stopSharing());
function toggleCard(page,node){
  const id=node.dataset.id,revealed=revealedCards(page);
  if(revealed.has(id))revealed.delete(id);else revealed.add(id);
  node.setAttribute('aria-expanded',revealed.has(id));
}
const {applyCamera,fitView,fitPage,frameLesson,layoutBoard}=createViewport({
  scrollArea,current:()=>activeView,jump,
  onCamera(view){
    camera=view.camera;
    autoFit=view.autoFit;
    $('scale').textContent=Math.round(100*camera.z)+'%';
    $('fit').title=!view.autoFit?'Fit to content (F)':view.focusFigure||view.hasDetail&&!view.wholeBoard?
      'Show full board (F)':view.wholeLesson||view.hasDetail?'Read diagram (F)':'Fit to content (F)';
    if(selected.size&&view.selectionZoom!==camera.z)drawSelection();
  }
});
function position(){
  activeView.camera=camera;
  activeView.autoFit=autoFit;
  applyCamera(activeView);
}
function zoom(z,x,y){
  zoomAt(board,scrollArea,camera,z,x,y);
  autoFit=false;
  position();
}
function point(x,y){
  return boardPoint(board,camera,x,y);
}

function focusSurface(index){
  const view=views.get(state.pages[index].id);
  if(view===activeView)return;
  lastTap=null; // Count double taps only within the same page.
  editEpoch++;
  clearTarget();
  if(activeView){
    selected.clear();activeView.selection.replaceChildren();
    board.removeAttribute('id');world.removeAttribute('id');
  }
  activeView=view;board=view.svg;world=view.layer;
  board.id='board';world.id='world';
  board.dataset.mode=tool;camera=view.camera;autoFit=view.autoFit;
  position();
}
function activate(index){
  if(state.index===index||drag)return;
  clearTarget();
  state={...state,index};focusSurface(index);navigation();
  checkFileStatus(book(),state,()=>drag);
}
// The server has a single image worker. Keep the backlog in the saved class
// instead of filling the server's queue as text pages arrive.
let illustrationTail=Promise.resolve();
function rememberImage(id,name){
  shelf.imageNames??={};
  shelf.imageNames[id]=name;
  persist();
}
function illustrate(page,owner=book()){
  const artwork=page.objects.find(o=>o.krea?.scene);
  if(!artwork)return;
  const task=artwork.krea;
  if(liveImages.has(task))return;
  const mountedStatus=()=>{
    const view=owner===book()&&views.get(page.id);
    if(view&&view.page.objects.some(o=>o.krea===task))return view.section.querySelector('.renderState');
  };
  const refreshStatus=()=>{
    const label=mountedStatus();
    if(label)label.outerHTML=illustrationStatus(task);
  };
  liveImages.add(task);
  refreshStatus();
  illustrationTail=illustrationTail.then(()=>resumeIllustration(page,task,owner,mountedStatus))
    .catch(()=>toast('Could not display the illustration.'))
    .finally(()=>{
      liveImages.delete(task);
      refreshStatus();
    });
}
async function resumeIllustration(page,task,owner,status){
  const target=()=>shelf.books.includes(owner)&&(owner===book()?state:owner.state).pages
    .find(p=>p.id===page.id&&p.objects.some(o=>o.krea===task));
  if(!target())return;
  const show=text=>{
    const label=status();
    if(label)label.textContent=text;
  };
  try{
    const id=await renderImage(task.scene,{progress:show,engine:owner.imageEngine,imageModel:owner.imageModel,
      onSubmitted:jobId=>{if(target()){task.jobId=jobId;persist();}}});
    if(!target())return;
    task.id=id;
    rememberImage(id,target().name);
  }catch(error){
    if(!target())return;
    task.error=error.message;
  }
  if(activeTarget?.object&&activeTarget.page.objects.some(o=>o.krea===task))clearTarget();
  delete task.scene;
  delete task.jobId;
  backgroundEdit(owner);
  persist();
  // Only replace the icon and its status. Keep user ink, zoom and scroll.
  if(task.id){
    for(const v of views.values())for(const obj of v.page.objects){
      if(obj.krea!==task)continue;
      const art=v.layer.querySelector('[data-id="'+obj.id+'"] > svg');
      if(art)art.outerHTML=draw(obj);
    }
  }
}
function createView(p){
  const section=document.createElement('article');
  section.className='section'+(p.lesson?' taught':'');
  section.innerHTML='<svg class="surface" role="application"><g class="layer"></g>'+
    '<g class="selection" pointer-events="none" aria-hidden="true"></g></svg>'+notesHTML(p,book().topic);
  const svg=section.querySelector('svg');
  const layer=svg.firstElementChild;
  const view={section,svg,layer,selection:layer.nextElementSibling,page:p,camera:{x:0,y:0,z:1},autoFit:true};
  const activateThis=()=>activate(state.pages.findIndex(v=>v.id===p.id));
  svg.dataset.mode=tool;
  layer.innerHTML=markup(p.objects,true,p);
  bindTargets(view);
  svg.onpointerdown=e=>{activateThis();if(svg===board)startGesture(e);};
  svg.onpointermove=move;
  svg.onpointerup=svg.onpointercancel=svg.onlostpointercapture=end;
  svg.oncontextmenu=e=>{activateThis();contextMenu(e);};
  svg.onkeydown=e=>{
    if(!['Enter',' '].includes(e.key))return;
    const question=questionHits.get(e.target);
    if(question){
      e.preventDefault();e.stopPropagation();
      activateThis();askHere(question);$('prompt').focus();return;
    }
    if(!e.target.hasAttribute('aria-expanded'))return;
    e.preventDefault();e.stopPropagation();
    activateThis();toggleCard(view.page,e.target);
  };
  svg.addEventListener('wheel',e=>{
    if(drag){e.preventDefault();return;}
    if(!e.ctrlKey&&!e.metaKey&&!e.shiftKey)return;
    e.preventDefault();activateThis();closeMenu();
    if(e.shiftKey){camera.x-=e.deltaY||e.deltaX;autoFit=false;position();}
    else zoom(wheelZoom(camera.z,e.deltaY),e.clientX,e.clientY);
  },{passive:false});
  if(p.lesson)section.addEventListener('change',e=>{
    if(!e.target.matches('.seekCue')||!e.target.value)return;
    const cue=e.target.value;
    e.target.selectedIndex=0;
    activateThis();
    teacher.storyControl(section.querySelector('.replay'),null,false,cue);
  });
  if(p.lesson)section.addEventListener('click',e=>{
    const button=e.target.closest('.storyBar button,.discuss,.reverseRamp,.exploreSquare');
    if(!button)return;
    activateThis();
    if(button.matches('.exploreSquare'))return openSquareGraph();
    if(button.matches('.discuss'))return teacher.showChat();
    if(button.matches('.reverseRamp'))return reverseRamp();
    teacher.storyControl(button);
    if(button.dataset.view&&view.autoFit)fitView(view);
  });
  return view;
}
async function openSquareGraph(){
  const page=current();
  if(!page.lesson?.completeSquare||drag)return;
  if(controller)return toast('Finish or stop the current request first.');
  teacher.pauseReading();
  const squareGraph=await exploreSquare(page);
  if(!squareGraph||current()!==page)return;
  if(!change({squareGraph}))return;
  activeView.section.querySelector('.savedSquare').scrollIntoView({block:'nearest'});
}
function syncSections(){
  const ids=new Set(state.pages.map(p=>p.id));
  for(const [id,view] of views){
    if(!ids.has(id)){view.reply?.abort();view.section.remove();views.delete(id);}
  }
  const added=[];
  state.pages.forEach((p,i)=>{
    let v=views.get(p.id);
    if(!v){v=createView(p);views.set(p.id,v);added.push(v);}
    if(scrollArea.children[i]!==v.section)scrollArea.insertBefore(v.section,scrollArea.children[i]||null);
    if(v.page.name!==p.name&&p.lesson)v.section.querySelector('h2').textContent=p.name;
    const changed=v.page.objects!==p.objects;
    if(v.reply&&v.page!==p&&(v.page.name!==p.name||v.page.squareGraph!==p.squareGraph||
      chatContext(v.page)!==chatContext(p)))v.reply.abort();
    const picture=page=>page.objects.find(o=>o.type==='art'&&o.krea)?.krea;
    const squareChanged=changed&&p.lesson?.completeSquare&&intactSquare(v.page.objects)!==intactSquare(p.objects);
    if(p.lesson&&(v.page.lesson!==p.lesson||squareChanged||changed&&picture(v.page)!==picture(p))){
      teacher.stopReading();
      v.section.querySelector('.lesson').outerHTML=notesHTML(p,book().topic);
    }else if(p.lesson?.completeSquare&&v.page.squareGraph!==p.squareGraph){
      v.section.querySelector('.squarePreview').innerHTML=graphNotes(p);
    }
    v.page=p;
    if(changed){
      if(p.lesson)v.section.querySelector('.replayBar').outerHTML=replayControls(p);
      if(i!==state.index){v.layer.innerHTML=markup(p.objects,true,p);bindTargets(v);}
      layoutBoard(v);
    }
    v.svg.setAttribute('aria-label','Section '+(i+1)+' · '+p.name);
  });
  for(const v of added)fitView(v);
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
  const view=views.get(id),request=controller;
  view.reply=request;
  const initial=scrollArea.scrollTop-view.section.offsetTop;
  let following=true,lastScroll=scrollArea.scrollTop,content,scale;
  function start(expand){
    view.preview=document.createElementNS('http://www.w3.org/2000/svg','g');
    view.preview.setAttribute('pointer-events','none');
    view.preview.setAttribute('transform',view.layer.getAttribute('transform'));
    view.svg.append(view.preview);
    content=view.page.objects;
    view.draft=followUp(content,question,'',1);
    view.draft.expand=expand===true;
    if(view===activeView&&(expanded(view)||!view.page.lesson||innerWidth<=980))$('chat').hidden=true;
    const {x,z}=view.camera;
    const left=x+view.draft.x*z;
    if(following&&view.autoFit&&(left<leftMargin()-4||left+view.draft.w*z>view.svg.clientWidth-8||z<.3))fitView(view);
    else resize();
    // Aim for a 17px answer font on smaller screens.
    scale=Math.min(2,Math.max(1,.68/view.camera.z));
  }
  function clearDraft(){
    view.preview.remove();view.preview=null;view.draft=null;view.sketchBottom=null;
  }
  function resize(){
    const offset=scrollArea.scrollTop-activeView.section.offsetTop;
    layoutBoard(view);
    if(view!==activeView)scrollArea.scrollTop=activeView.section.offsetTop+offset;
  }
  function write(answer,{done=false,source,expand=false,drawing=[]}={}){
    request.signal.throwIfAborted();
    if(views.get(id)!==view||view.reply!==request)throw Error('The original section was cleared or removed.');
    // Wait for the teacher's first words before changing the slide layout.
    following=following&&view===activeView&&!drag&&Math.abs(lastScroll-scrollArea.scrollTop)<2;
    if(!view.preview)start(expand||drawing.length>0);
    // Take new ink and moved objects into account without moving the diagram.
    const wide=expand===true||view.draft.expand||drawing.length>0;
    if(content!==view.page.objects){
      content=view.page.objects;
      view.draft=followUp(content,question,answer,scale,source);
    }else view.draft=resizeFollowUp({...view.draft,scale,detail:answer,source});
    const note=view.draft;
    note.expand=wide;
    const items=[note,...tutorSketch(note,drawing)];
    const bottomY=Math.max(...items.filter(o=>o.type!=='link').map(o=>o.y+o.h));
    if(wide&&view===activeView&&!view.section.classList.contains('expanded'))$('chat').hidden=true;
    if(done){
      view.reply=null;
      if(book().incline)note.rampMotion=book().incline.motion;
      const page={...view.page,objects:[...content,...items]};
      record({...state,pages:state.pages.map(p=>p.id===id?page:p)});
      view.page=page;
      clearDraft();
      view.layer.insertAdjacentHTML('beforeend',markup(items,true,view.page));
      warnHiddenLinks(view.layer);
      // The completed sketch now has measurable bounds. Fit the first reply as a
      // whole while preserving manual zoom, earlier boards and scrolled views.
      if(following&&view.autoFit&&!content.length&&drawing.length)fitView(view);
    }else{
      view.sketchBottom=bottomY;
      view.preview.innerHTML=markup(items,false,view.page);
    }
    resize();
    if(following){
      const y=view.camera.y+note.y*view.camera.z;
      const height=scrollArea.clientHeight;
      const bottom=view.camera.y+bottomY*view.camera.z;
      // Give up the extra bottom margin before scrolling the question out of view.
      const margin=drawing.length?Math.min(64,Math.max(0,(height-(bottom-y))/2)):64;
      jump(Math.max(0,y-height*.48,bottom-height+margin));
      lastScroll=scrollArea.scrollTop;
    }
  }
  return {
    write,
    cancel(){
      if(view.reply!==request)return;
      view.reply=null;
      if(!view.preview)return;
      const restore=following&&view===activeView&&Math.abs(scrollArea.scrollTop-lastScroll)<2;
      clearDraft();resize();
      if(restore)jump(initial);
    }
  };
}
// A read-only tab must never write its copy of the shelf just to remember
// a scroll position. Keep that position in this navigation entry instead.
let scrollFrame,positionTimer,restoredScroll;
function rememberPosition(){
  const view={book:book().id,page:current().id,offset:scrollArea.scrollTop-activeView.section.offsetTop};
  try{window.history.replaceState({...window.history.state,view},'');}catch{} // Optional in restricted browsers.
}
scrollArea.onscroll=()=>{
  if(scrollFrame)return;
  scrollFrame=requestAnimationFrame(()=>{
    scrollFrame=0;if(drag)return;
    // Restoring the saved position must not write a migrated or repaired shelf.
    const restored=scrollArea.scrollTop===restoredScroll;
    restoredScroll=undefined;
    if(restored)return;
    closeMenu();
    const mid=scrollArea.scrollTop+scrollArea.clientHeight*.45;
    let i=0;
    while(i+1<state.pages.length && scrollArea.children[i+1].offsetTop<=mid)i++;
    activate(i);
    clearTimeout(positionTimer);positionTimer=setTimeout(rememberPosition,250);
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
function editFeedback(form,message){
  function clear(){
    const field=form.querySelector('[aria-invalid]');
    field?.removeAttribute('aria-invalid');
    field?.removeAttribute('aria-describedby');
    message.hidden=true;
    message.textContent='';
  }
  clear();
  form.oninput=clear;
  return (field,error)=>{
    clear();
    message.textContent=error.message;
    message.hidden=false;
    if(!field)return message.focus();
    field.setAttribute('aria-invalid','true');
    field.setAttribute('aria-describedby',message.id);
    field.focus();
  };
}
// Loading a local illustration can outlive the draft that requested it.
// Never apply results to a new dialog, changed input or another page.
function checkedEditor(form,report){
  const dialog=form.closest('dialog'),apply=form.querySelector('.primary');
  let pending;
  function cancel(){
    pending?.abort();
    pending=null;
    apply.disabled=false;
  }
  form.addEventListener('input',cancel);
  dialog.addEventListener('close',()=>{
    cancel();
    form.removeEventListener('input',cancel);
  },{once:true});
  return async(changes,field)=>{
    if(pending)return;
    const before=state,owner=book(),page=current(),after=changedState(changes);
    pending=new AbortController();
    const {signal}=pending;
    apply.disabled=true;
    try{
      await checkClassEdit(owner,before,after,signal);
      if(signal.aborted||!dialog.open)return;
      if(state!==before||book()!==owner||current()!==page)throw Error('The section changed. Review your edit and try again.');
    }catch(error){
      if(!signal.aborted&&dialog.open)report(field,error);
      return;
    }finally{
      if(!signal.aborted)cancel();
    }
    const problem=capacityError(owner,before,after);
    if(problem)return report(field,Error(problem));
    dialog.close();
    commit(after);
  };
}
function edit(heading,value,detail,done,{limit=180,exchange=false,title=false,boardItem=false}={}){
  const dlg=$('dialog'),field=$('value'),extra=$('detail');
  $('cardIcon').parentElement.hidden=true;
  const report=editFeedback($('editor'),$('editorError'));
  dlg.querySelector('h2').textContent=heading;field.value=value;
  // Native maxlength counts UTF-16 code units and cuts off pasted titles.
  if(title||boardItem)field.removeAttribute('maxlength');
  else field.maxLength=limit;
  field.previousElementSibling.textContent=exchange?'Question':'Text';
  extra.previousElementSibling.textContent=exchange?'Answer':'Detail';
  if(boardItem)extra.removeAttribute('maxlength');
  else extra.maxLength=exchange?Math.max(5000,detail.length):210;
  extra.rows=exchange?8:3;
  extra.parentElement.hidden=detail===undefined;extra.value=detail||'';
  $('cancel').onclick=()=>dlg.close();
  const applyTitle=title&&checkedEditor($('editor'),report);
  $('editor').onsubmit=e=>{
    e.preventDefault();
    if(title){
      try{sectionName(field.value);}
      catch(error){return report(field,error);}
      return applyTitle(done(field.value.trim()),field);
    }
    if(!field.value.trim())return;
    if(boardItem){
      const text=field.value.trim(),description=extra.value.trim();
      try{
        boardText(text);
        const max=Math.max(limit,Array.from(value).length);
        if(Array.from(text).length>max)throw Error('Use up to '+max+' characters.');
      }catch(error){return report(field,error);}
      if(detail!==undefined){
        try{
          boardText(description,true);
          const max=Math.max(210,Array.from(detail).length);
          if(Array.from(description).length>max)throw Error('Use up to '+max+' characters.');
        }catch(error){return report(extra,error);}
      }
      const list=done(text,description);
      const problem=capacityError(book(),state,changedState({objects:list}));
      if(problem)return report(field,Error(problem));
      dlg.close();
      if(list.length>objects().length){choose('select');selected.add(list.at(-1).id);}
      update(list);
      return;
    }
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
function renameSection(){
  edit('Rename section',current().name,undefined,value=>{
    const name=value.replace(/\s+/g,' ');
    return {name,objects:renamed(objects(),name)};
  },{title:true});
}
function editLesson(){
  teacher.stopReading();
  const lesson=current().lesson,fields=$('lessonFields');
  fields.replaceChildren();
  function field(label,text,optional=false){
    const row=document.createElement('label'),input=document.createElement('textarea');
    input.value=text||'';input.rows=3;input.required=!optional;
    row.append(label,input);fields.append(row);
    return input;
  }
  const cues=lesson.steps?.map((s,i)=>field('Step '+(i+1),s.text));
  const story=cues?null:field('Narrative',lesson.narrative,!lesson.narrative);
  const notes=field('Summary',lesson.notes),example=field('Worked example',lesson.example,true);
  const question=field('Quick check',lesson.question),answer=field('Answer',lesson.answer);
  const report=editFeedback($('lessonForm'),$('lessonError'));
  const applyLesson=checkedEditor($('lessonForm'),report);
  $('cancelLessonEdit').onclick=()=>$('lessonEditor').close();
  $('lessonForm').onsubmit=e=>{
    e.preventDefault();
    let target,next;
    function read(key,input,index){
      target=input;
      const value=lessonText(key,input.value,index).trim();
      if(key==='narrative'&&input.required&&!value)throw Error('Enter the narrative before applying.');
      return value;
    }
    try{
      const steps=cues?.map((input,i)=>({...lesson.steps[i],text:read('step',input,i)}));
      // Spaces between cues also count toward the stored narrative.
      const narrative=steps?steps.map(s=>s.text).join(' '):read('narrative',story);
      if(steps){
        target=null;
        lessonText('narrative',narrative);
      }
      next={...lesson,steps,narrative,notes:read('notes',notes),example:read('example',example),
        question:read('question',question),answer:read('answer',answer)};
    }catch(error){
      if(target)return report(target,error);
      return report(cues.at(-1),Error(error.message+' Shorten the steps. Spaces between them count too.'));
    }
    return applyLesson({lesson:next});
  };
  $('lessonEditor').showModal();
  fields.scrollTop=0;
}
function editObject(o){
  if(o?.text===undefined)return;
  if(o===headingObject(objects()))return renameSection();
  if(o.type==='title')return edit('Edit title',o.text,undefined,text=>({
    objects:objects().map(v=>v===o?{...o,text}:v)
  }),{title:true});
  if(o.type==='followup')return edit('Edit follow-up',o.text,o.detail,(text,detail)=>{
    if(text===o.text&&detail===o.detail)return;
    const next=resizeFollowUp({...o,text,detail,source:undefined});
    const growth=Math.max(0,next.h-o.h);
    update(objects().map(v=>v===o?next:
      (v.type==='followup'||v.sketch)&&v.y>=o.y+o.h?{...v,y:v.y+growth}:v));
  },{limit:600,exchange:true});
  edit('Edit '+(o.type==='card'?'card':'text'),o.text,o.detail,(text,detail)=>{
    const next={...o,text};
    if(o.detail!==undefined)next.detail=detail;
    if(o.type==='card')next.icon=$('cardIcon').value||undefined;
    return objects().map(v=>v===o?next:v);
  },{boardItem:true,limit:o.type==='card'?80:o.type==='label'?40:200});
  if(o.type==='card'){
    const select=$('cardIcon');
    select.replaceChildren(new Option('No icon',''));
    for(const [id,item] of Object.entries(art))select.add(new Option(item.name,id));
    select.value=o.icon||'';
    select.parentElement.hidden=false;
  }
}
function choose(value){
  editEpoch++;
  tool=value;for(const v of views.values())v.svg.dataset.mode=tool;selected.clear();closeMenu();
  document.querySelectorAll('[data-tool]').forEach(b=>{
    const active=tool===b.dataset.tool;
    b.classList.toggle('active',active);b.setAttribute('aria-pressed',String(active));
  });
  drawAll();
}
$('tools').innerHTML=tools.map(t=>t?'<button data-tool="'+t[0]+'" title="'+t[1]+' ('+t[2]+')">'+icon(t[0])+'</button>':'<i></i>').join('')+
  '<i></i><button id="color" title="Ink color"><b></b></button>';
$('tools').querySelector('[data-tool="select"]').title+=' · Drag on empty space to select multiple objects. Shift-click to add or remove one.';
$('tools').onclick=e=>{
  const target=e.target.closest('button');if(!target)return;
  if(target.dataset.tool)return choose(target.dataset.tool);
  popup(target,colors.map(c=>'<button class="'+(color===c?'active':'')+'" data-choice="'+c+'" title="'+c+'"><b class="swatch" style="background:'+c+'"></b></button>').join(''),c=>{
    color=c;$('color').firstElementChild.style.background=c;
    const recolor=o=>selected.has(o.id)&&o.color&&o.color!==c;
    if(objects().some(recolor))update(objects().map(o=>recolor(o)?{...o,color:c}:o));
  },'colors');
};
$('color').firstElementChild.style.background=color;

function addText(type,p){
  const w=type==='note'?200:244,h=type==='note'?180:88;
  edit(type==='note'?'Sticky note':'Add text','',undefined,text=>{
    const id=uid();
    return [...objects(),{type,text,id,x:p.x-w/2,y:p.y-h/2,w,h,color}];
  },{boardItem:true});
}
function hit(target,p){
  return hitObject(target,p,objects(),selected,tool,camera.z);
}
const pointers=new Map();
let lastTap=null;
function marquee(d,done=false){
  const area=dragRect(d);
  const {ids,moved}=marqueeSelection(objects(),selected,area,d.add,camera.z);
  if(moved&&activeTarget?.object)clearTarget();
  if(done)selected=ids;
  drawSelection(ids,moved&&!done?area:null);
}
function startMove(p,o){
  if(!selected.has(o.id))selected=new Set([o.id]);
  const moving=dependents(objects(),selected);
  drawSelection(moving);
  const move=moveSelection(objects(),moving,world,p,o);
  if(!move){
    drawSelection();return toast('This selection includes a locked object.');
  }
  drag=move;
}
function questionFocus(hit){
  // Reuse the original reveal snapshot, history and request epoch only while
  // the same live object (or part) is still mounted in this page.
  const node=hit.closest('[data-part-id],[data-id],[data-link]');
  if(activeTarget?.object&&node===activeTarget.nodes[0]&&sameFocus(activeTarget,book(),current(),state.pages))
    return activeTarget;
  const focus=objectFocus(book(),current(),state.pages,hit,world);
  if(demo&&(!book().exampleId||visibleSteps(activeView.section,current())!==undefined||!measuredTarget(focus)))return;
  return focus;
}
function startGesture(e){
  if(e.button===2)return;
  const x=e.clientX,y=e.clientY,p=point(x,y);
  closeMenu();
  capturePointer(e,board,pointers);
  if(pointers.size>=2){
    // Stopping a replay can restore the lesson camera. Measure the pinch afterwards.
    drawAll();
    drag=beginPinch(board,pointers,camera);
    return;
  }
  if(tool==='hand'||space||e.button===1){
    drag={kind:'pan',x,y,base:{...camera}};return;
  }
  if(tool==='select'){
    const target=pointerTarget(e,world);
    editEpoch++;
    const question=!e.shiftKey&&(questionHits.get(target.closest('[data-force],[data-formula-part]'))||
      (mode==='chat'&&!book().inclineDemo&&questionFocus(target)));
    const o=hit(target,p);
    // A blank tap deselects board handles without closing an object chat.
    const blankTap=!o&&!question&&!e.shiftKey&&activeTarget?.object;
    if(!blankTap&&question!==activeTarget)clearTarget();
    if(o?.type==='link'){
      e.stopPropagation(); // Keep the document's outside-click handler from closing this menu.
      return contextMenu(e);
    }
    if(!o){
      lastTap=null;
      if(e.pointerType==='mouse'&&e.button===0){
        drag={kind:'marquee',p,last:p,add:e.shiftKey};marquee(drag);
      }else{selected.clear();drawSelection();}
      return;
    }
    if(e.shiftKey){
      lastTap=null;
      if(!selected.delete(o.id))selected.add(o.id);
      drawSelection();return;
    }
    const twice=isDoubleTap(e,target,o,lastTap);
    lastTap={id:o.id,time:e.timeStamp,x,y};
    if(twice){lastTap=null;editObject(o);return;}
    if(question&&(o.locked||question.ambiguous==='object')){
      selected=new Set([o.id]);drawSelection();
      askHere(question);return;
    }
    startMove(p,o);
    if(question&&drag)drag.question=question;
    return;
  }
  if(tool==='eraser'){
    drag={kind:'erase',ids:new Set()};eraseAt(e);return;
  }
  if(['note','text'].includes(tool)){addText(tool,p);return;}
  drag=startStroke(uid(),tool,p);
  drag.node=document.createElementNS('http://www.w3.org/2000/svg','g');
  world.append(drag.node);paint();
}
function eraseAt(e){
  const node=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-id],[data-link]');
  if(node&&world.contains(node)){drag.ids.add(node.dataset.id||node.dataset.link);node.style.visibility='hidden';}
}
function paint(){
  frame=0;const d=drag;if(!d)return;
  if(d.kind==='draw'){
    // During inking, update just the active stroke once per frame.
    d.node.innerHTML=element(strokeObject(d,color,ink),null,false);
  }else if(d.kind==='marquee'){
    marquee(d);
  }else if(d.kind==='move'){
    paintSelectionMove(d,world,activeView.selection);
  }else position();
}
function move(e){
  const result=moveGesture(e,drag,pointers,board,camera,point);
  if(!result)return;
  if(result.erase)return eraseAt(e);
  if(result.camera){
    camera=result.camera;
    autoFit=false;
  }
  if(result.clearTarget)clearTarget();
  if(result.strokePoint)moveStroke(drag,result.strokePoint);
  if(!frame)frame=requestAnimationFrame(paint);
}
function end(e){
  const d=drag;
  if(!pointers.delete(e.pointerId)||!d)return;
  if(frame){cancelAnimationFrame(frame);frame=0;}
  drag=null;position();
  if(e.type!=='pointerup'){drawAll();return;}
  if(d.kind==='marquee'){
    d.last=point(e.clientX,e.clientY);marquee(d,true);
  }else if(d.kind==='draw'){
    const simplified=finishStroke(d,point(e.clientX,e.clientY));
    const o=strokeObject(d,color,ink);
    if(['box','arrow'].includes(o.type)&&o.w+o.h<5){drawAll();return;}
    if(update([...objects(),o])&&simplified)toast('Long stroke simplified to fit the class file.');
  }else if(d.kind==='move'){
    const p=point(e.clientX,e.clientY),dx=p.x-d.p.x,dy=p.y-d.p.y;
    if(d.question&&!d.moved&&Math.hypot(dx,dy)*camera.z<3){
      selected=new Set([d.o.id]);drawSelection();
      if(d.o.layout==='recall')toggleCard(current(),d.nodes.get(d.o.id));
      askHere(d.question);
    }else if(dx||dy){
      lastTap=null;
      try{
        const [target,...members]=selected;
        update(propose(objects(),'wb_move_group',{target,members,dx,dy}).objects);
        if(d.links.length)warnHiddenLinks(world);
      }catch(error){drawAll();toast(error.message);}
    }else if(d.moved){
      lastTap=null;drawAll();
    }else{
      selected=new Set([d.o.id]);drawSelection();
      if(d.o.layout==='recall')toggleCard(current(),d.nodes.get(d.o.id));
    }
  }else if(d.kind==='erase')remove(d.ids);
}
function cancelGesture(){
  if(!drag)return false;
  drag=null;lastTap=null;pointers.clear();
  cancelAnimationFrame(frame);frame=0;
  position();drawAll();
  return true;
}
function warnHiddenLinks(layer){
  if(layer.querySelector('[data-link]:empty'))toast('A connection is hidden. Move its endpoints farther apart.');
}
function contextMenu(e){
  editEpoch++;
  e.preventDefault();if(drag)return;
  const o=hit(pointerTarget(e,world),point(e.clientX,e.clientY));if(!o)return;
  if(o.type==='link'){
    selected.clear();drawSelection();
    linkEpoch=editEpoch;
    if(mode==='edit'){localEdit=true;promptHint();}
    const note=find(o.sketch);
    const focus=!demo&&!book().inclineDemo&&questionFocus(e.target);
    if(focus!==activeTarget)clearTarget();
    return popup({left:e.clientX,top:e.clientY,bottom:e.clientY},
      (focus?row('ask','Ask about connection','spark'):'')+
      (note?row('replay','Replay answer','replay'):'')+row('remove','Delete connection','trash'),id=>{
        if(id==='ask')return askHere(focus);
        if(id==='remove')remove(new Set([o.id]));
        else teacher.replayAnswer(world,note,objects());
      });
  }
  clearTarget();
  if(!selected.has(o.id))selected=new Set([o.id]);
  drawSelection();
  const heading=selected.size>1?'<h3>'+selected.size+' selected</h3>':o.text!==undefined?row('edit','Edit text','edit'):'';
  const card=activeView.section.querySelector('.replayBar [data-object="'+CSS.escape(o.id)+'"]');
  const answer=o.type==='followup'?o:o.sketch&&find(o.sketch);
  const unit=o.layout==='completeSquare'?'line':'card';
  const replay=selected.size===1&&(card||answer)?row('replay',card?'Replay '+unit:'Replay answer','replay'):'';
  popup({left:e.clientX,top:e.clientY,bottom:e.clientY},replay+heading+
    (!demo&&selected.size===1&&o.symbol==='resistor'&&current().graphic?.ids.includes(o.id)?
      row('compareResistance',current().graphic.seriesLanguage==='zh'?'比较电阻变化…':'Compare resistance…','edit'):'')+
    (selected.size===1&&o.type==='vector'?row('ungroup','Ungroup illustration','auto'):'')+
    (selected.size===1?row('lock',o.locked?'Unlock object':'Lock position','check',!!o.locked):'')+
    row('repair','Repair selection','auto')+
    row('copy','Duplicate','copy')+row('remove','Delete','trash'),id=>{
      if(id==='compareResistance')return compareResistance(o);
      if(id==='lock'||id==='repair'){
        try{
          if(id==='lock')boardCall('wb_relate',{target:o.id,relation:'locked',enabled:!o.locked});
          else{
            if(selected.size>24)return toast('Select up to 24 objects for repair.');
            const result=boardCall('wb_repair_layout',{movable:[...selected]});
            toast(result.changed.length?'Repaired selection. Use Undo to revert.':'No changes needed.');
          }
        }catch(error){toast(error.message);}
        return;
      }
      if(id==='ungroup'){
        if(o.locked||o.relations?.length||objects().some(v=>v.relations?.some(r=>r.other===o.id)))
          return toast('Remove the lock or object relations before ungrouping.');
        const keepIds=!!o.diagramId&&o.diagramId===forceDiagram(current())&&
          !o.parts.some(part=>find(part.id));
        const parts=ungroupVector(o,current().lesson?.steps,keepIds);
        // Keep the outline as an editable link endpoint on mind maps.
        if(objects().some(v=>v.a===o.id||v.b===o.id))
          parts.unshift({id:o.id,type:'box',x:o.x,y:o.y,w:o.w,h:o.h,color:'#cee4dc'});
        selected.clear();
        return update(objects().flatMap(v=>v===o?parts:[v]));
      }
      if(id==='replay'){
        selected.clear();drawSelection();
        $('chat').hidden=true;
        if(card)card.click();else teacher.replayAnswer(world,answer,objects());
        return;
      }
      if(id==='copy')duplicate();else if(id==='edit')editObject(o);else remove(selected);
    });
};

$('undo').onclick=()=>history(undo,redo);$('redo').onclick=()=>history(redo,undo);
$('prev').onclick=()=>go(state.index-1);$('next').onclick=()=>go(state.index+1);
$('add').onclick=()=>insert(page('Untitled '+(state.pages.length+1)));
$('pages').onclick=()=>popup($('pages'),'<h3>'+esc(book().topic)+'</h3>'+
  state.pages.map((p,i)=>row(i,(i+1)+'. '+p.name,'file',i===state.index)).join('')+
  '<hr>'+row('add','Append blank section','plus'),id=>id==='add'?$('add').click():go(Number(id)));
$('title').onclick=()=>{
  const options=arrangements(objects(),layouts);
  popup($('title'),'<h3 class="full-title">'+esc(book().topic)+'</h3><p>'+esc(current().name)+'</p><hr>'+
  (demo?'':row('shareBoard',shared?'Stop MCP sharing':'Allow MCP edits','spark',!!shared)+
  '<p>Local MCP clients can read and edit this section while sharing is on.</p>')+
  (objects().length?row('layers','Inspect layers','copy'):'')+
  (options.length?row('arrange','Arrange diagram','auto'):'')+
  (current().lesson?row('editLesson','Edit lesson text','edit'):'')+
  (!demo&&current().graphic?row('editGraph','Edit graph data','edit'):'')+
  row('rename','Rename section','edit')+row('duplicate','Duplicate page','copy')+
  row('clear','Clear page','eraser')+(state.pages.length>1?row('delete','Delete page','trash'):'')+
  '<hr><p>Double-click text to edit. Right-click an object for more options.</p>',async id=>{
  if(id==='shareBoard')return shared?stopSharing():startSharing();
  if(id==='layers'){
    if(drag||activeView.preview||controller)return toast('Finish the current action before inspecting layers.');
    const source=current();
    return inspectLayers($('layersDialog'),world,objects(),target=>{
      if(source!==current()||!find(target))return toast('The section changed. Inspect the layers again.');
      choose('select');
      selected.add(target);
      drawSelection();
    },undo.slice().reverse().map(entry=>entry.state.pages.find(page=>page.id===source.id)));
  }
  if(id==='editGraph')return graphicEditor(current().graphic);
  if(id==='editLesson')return editLesson();
  if(id==='arrange')return popup($('title'),'<h3>Arrange diagram</h3>'+
    options.map(({layout,current})=>row(layout,layouts[layout].name,layout,current)).join('')+
    '<hr><p>Select the current layout to reset positions. Ink and notes stay in place.</p>',layout=>{
      selected.clear();
      change({objects:options.find(o=>o.layout===layout).apply()},true);
    });
  if(id==='rename')renameSection();
  if(id==='duplicate'){
    const original=current().name;
    try{sectionName(original);}
    catch(error){return toast(error.message);}
    const proposed=original+' copy';
    const name=Array.from(proposed).length<=SECTION_NAME_LIMIT?proposed:original;
    const before=state,source=current(),owner=book(),copy=page(name,renamed(copyGroup(objects()),name));
    const after={pages:[...state.pages,copy],index:state.pages.length};
    try{await checkClassEdit(owner,before,after);}
    catch(error){return toast(error.message);}
    if(state!==before||owner!==book()||current()!==source||drag||document.querySelector('dialog[open]'))
      return toast('The board changed. Try copying the page again.');
    if(!insert(copy))return;
    if(name===original)toast('Page copied with its original title. Adding “copy” would exceed the title limit.');
  }
  if(id==='clear'){activeView.reply?.abort();selected.clear();change({objects:[],graphic:undefined},true);}
  if(id==='delete'){
    selected.clear();commit({pages:state.pages.filter(p=>p!==current()),index:Math.max(0,state.index-1)},true);
  }
  });
};
$('minus').onclick=()=>zoom(camera.z/1.2);$('plus').onclick=()=>zoom(camera.z*1.2);
$('scale').onclick=()=>zoom(1);$('fit').onclick=()=>fitPage(true);
function compareResistance(o){
  const origin=current(),{graph,ids,seriesLanguage:language='en'}=origin.graphic;
  const zh=language==='zh',items=ids.map(find);
  const nodes=items.filter(item=>item?.type==='node');
  const part=graph.nodes?.[nodes.indexOf(o)];
  const stale=zh?'图中元件已变动，请先重新预览电路。':'The circuit changed. Preview its graph data again first.';
  if(!part||nodes.length!==graph.nodes.length||graph.circuit?.components[part.id]!=='resistor')
    return toast(stale);
  const old=graph.circuit.ohms?.[part.id];
  if(old===undefined)return toast(zh?'请提供电阻值。':'A rated resistor is required.');
  edit((zh?'比较电阻变化 · ':'Compare resistance · ')+part.label+' (Ω)',String(old),undefined,async raw=>{
    const ohms=Number(raw);
    if(!Number.isFinite(ohms)||ohms<=0)return toast(zh?'请输入正电阻值。':'Enter a positive resistance in ohms.');
    try{
      const editor=await import('./board/graphics.js');
      const res=await apiFetch('/api/graphic',{method:'POST',headers:{'Content-Type':'application/json',...modelHeaders()},
        body:JSON.stringify({graph,series:{target:part.id,ohms,language}})});
      const prepared=await res.json();
      if(!res.ok||!prepared.series?.proposed)throw Error(prepared.error||'Could not compare these circuits.');
      if(current()!==origin||drag||document.querySelector('dialog[open]')||!editor.matchesCircuit(ids.map(find),prepared.marks))
        return toast(stale);
      editor.openGraphic({prepared,prompt:'',readOnly:true});
    }catch(error){toast(error.message);}
  });
  $('value').previousElementSibling.textContent=zh?'新阻值 (Ω)':'New resistance (Ω)';
}

async function graphicEditor(previous,prompt='',prepared,responseReview){
  const origin=current();
  let editor;
  try{editor=await import('./board/graphics.js');}
  catch{return toast('Restart Whitescroll to load the graph editor.');}
  const source=previous?{...previous.graph,title:origin.name}:null;
  editor.openGraphic({source,prompt,prepared,responseReview,save:(graph,items,language)=>{
    const graphic={graph,ids:items.map(o=>o.id),...(language?{seriesLanguage:language}:{})};
    $('chat').hidden=true;
    if(previous&&current().id===origin.id){
      const keep=objects().filter(o=>!previous.ids.includes(o.id)&&!previous.ids.includes(o.a)&&!previous.ids.includes(o.b)&&!previous.ids.includes(o.screen));
      choose('select');
      change({name:graph.title,objects:[...items,...keep],graphic},true);
    }else insert({...page(graph.title,items),graphic},true);
    if(prompt&&$('prompt').value===prompt)$('prompt').value='';
  }});
}
function importPlan(){
  edit('Paste diagram JSON','',undefined,async value=>{
    try{
      const res=await apiFetch('/api/validate',{method:'POST',headers:{'Content-Type':'application/json'},body:value});
      const plan=await res.json();
      if(!res.ok)return toast(plan.error);
      insert(page(plan.title,diagram(plan)),true);
    }catch{toast('Could not reach the local validator.');}
  },{limit:12000});
  $('value').rows=8;
  $('dialog').addEventListener('close',()=>{$('value').rows=2;},{once:true});
}
const openLibrary=library({shelf,layouts,markup:list=>markup(list,false,false),onPick:pickResource,
  onRemove:async(owner,confirmed)=>{
    const removed=await teacher.removeBook(owner,confirmed);
    if(!confirmed())return false;
    if(!removed)$('removeError').textContent='The class is still in your library. '+
      ($('saveIssue').hidden?'Please try again.':$('saveReason').textContent);
    return removed;
  }});
$('library').onclick=()=>{
  closeMenu();menu.replaceChildren();
  openLibrary();
};
function imageEditor(prompt=''){
  if($('createImage').disabled)return toast('An illustration is already in progress.');
  const dialog=$('imageDialog'),field=$('imageScene'),origin=current(),owner=book();
  field.value=prompt;
  resetImageSelection($('imageEngine'));
  checkImageLogin();
  $('cancelImage').onclick=()=>dialog.close();
  $('imageToGraph').onclick=()=>{
    dialog.close();
    graphicEditor(null,field.value.trim());
  };
  $('imageForm').onsubmit=async e=>{
    e.preventDefault();
    const scene=field.value.trim(),{engine,imageModel}=imageSelection($('imageEngine'));
    if(!scene)return field.focus();
    if(!engine)return;
    dialog.close();
    $('chat').hidden=true;
    $('createImage').disabled=true;
    $('library').classList.add('rendering');
    toast(engineName(engine)+' is rendering. You can keep working.');
    try{
      const key=await renderImage(scene,{engine,imageModel});
      rememberImage(key,scene.slice(0,70));
      if(prompt&&$('prompt').value===prompt)$('prompt').value='';
      if(book()===owner&&current().id===origin.id&&!drag&&!document.querySelector('dialog[open]')&&$('chat').hidden){
        if(await pickResource('png-'+key))toast('Illustration added to the board.');
      }else toast('Illustration saved in Library → Resources.');
    }catch(error){toast(error.message);}
    finally{$('createImage').disabled=false;$('library').classList.remove('rendering');}
  };
  dialog.showModal();
  field.focus();
}
async function pickResource(id){
  if(id==='graphic')return graphicEditor();
  if(id==='completeSquare')return teacher.openSquare();
  if(id==='inclineLesson')return teacher.openIncline();
  if(id==='inclineDemo')return teacher.openInclineDemo();
  if(id==='volcanicLesson')return teacher.openExample();
  if(id==='createImage')return imageEditor();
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
  // An unobstructed grid position scores at most 50. Expand the drawing when a PNG
  // would cover a label, a chart mark or an existing picture at every position.
  const expand=o.type==='picture'&&best>50;
  if(expand){
    const area=bounds(objects());
    o.x=area.x+area.w+32;
    o.y=area.y+(area.h-o.h)/2;
  }
  const list=[...objects(),o];
  if(o.krea&&!await canAddPicture(list))return false;
  choose('select');selected.add(o.id);
  return change({objects:list},expand);
}

function download(blob,ext,name=current().name){
  const a=document.createElement('a');
  a.download=(name.replace(/[^\p{L}\d _-]/gu,'').trim().slice(0,80)||'Whitescroll')+'.'+ext;
  a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000);
}
function questionsOnlyView(list,revealed){
  return list.map(o=>o.layout==='recall'&&!revealed?.has(o.id)?{...o,questionsOnly:true}:o);
}
async function exportPage(format,questionsOnly=false,source=current()){
  const list=questionsOnly?questionsOnlyView(source.objects):source.objects;
  const {x,y,w,h}=bounds(list),width=w+80,height=h+80;
  const scale=Math.min(2,4096/Math.max(width,height));
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+Math.ceil(width*scale)+'" height="'+Math.ceil(height*scale)+
    '" viewBox="'+(x-40)+' '+(y-40)+' '+width+' '+height+'"><rect x="'+(x-40)+'" y="'+(y-40)+
    '" width="'+width+'" height="'+height+'" fill="white"/>'+markup(list,false,false)+'</svg>';
  let embedded;
  try{embedded=await embedImages(svg,list);}catch(error){return toast(error.message);}
  const blob=new Blob([embedded],{type:'image/svg+xml;charset=utf-8'});
  if(format==='svg')return download(blob,'svg',source.name);
  const img=new Image();img.src=URL.createObjectURL(blob);
  try{
    await img.decode();const c=document.createElement('canvas');c.width=img.width;c.height=img.height;
    c.getContext('2d').drawImage(img,0,0);
    c.toBlob(data=>data?download(data,'png',source.name):toast('Could not render image.'));
  }catch{toast('Could not render image. Try SVG.');}finally{URL.revokeObjectURL(img.src);}
}
const showDraft=draftDialog(download);
function recoverDraft(background=false){
  if(drag)return toast('Finish the current gesture before reviewing the draft.');
  showDraft([book(),...[...backgroundEdits].filter(o=>o!==book()&&shelf.books.includes(o))],
    owner=>owner===book()?state:shelf.books.includes(owner)?owner.state:null,()=>editRevision,background);
}
$('recoverDraft').onclick=()=>recoverDraft();
$('backgroundDraft').onclick=()=>recoverDraft(true);
async function exportEditable(){
  if(controller||drag)return toast('Finish the current interaction before saving a class.');
  const owner=book(),source=state;
  try{
    const reason=await downloadClass(owner,source,(...args)=>{
      if(owner!==book()||source!==state)throw Error('The class changed. Export again to include the latest edits.');
      download(...args);
    });
    showExportResult(reason);
  }catch(error){
    if(owner!==book()||source!==state)return toast('The class changed. Export again to include the latest edits.');
    showExportResult(error.message,true);
    recoverDraft();
  }
}
$('export').onclick=()=>{
  const recall=objects().some(o=>o.layout==='recall');
  const choices=suffix=>row('png'+suffix,'PNG image','export')+row('svg'+suffix,'SVG vector','export');
  const images=recall?'<h3>Omit flashcard answers</h3>'+choices('-questions')+
    '<hr><h3>Include flashcard answers</h3>'+choices(''):'<h3>Export current page</h3>'+choices('');
  popup($('export'),row('classFile','Save editable class','file')+
    row('draft','Recover editable draft','save')+
    '<p>Use a draft for unfinished classes, missing images or split files.</p>'+
    '<p>Includes notes, ink, pictures, quiz answers and original chart data. Excludes chat, tutor replies and predictions.</p><hr>'+images,id=>{
    if(id==='draft')return recoverDraft();
    if(id!=='classFile')return exportPage(id.split('-')[0],id.endsWith('-questions'));
    exportEditable();
  });
};

document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&cancelGesture())return;
  if(e.key==='Escape'&&activeTarget&&!document.querySelector('dialog[open]'))return clearTarget();
  if(e.target.matches('input,textarea,select')||document.querySelector('dialog[open]')||drag)return;
  const k=e.key.toLowerCase();
  if(e.metaKey||e.ctrlKey){
    if(k==='z'||k==='y'){e.preventDefault();$(k==='y'||e.shiftKey?'redo':'undo').click();}
    if(k==='d'&&selected.size){e.preventDefault();duplicate();}
    return;
  }
  if(k===' '&&!e.target.matches('button')){e.preventDefault();space=true;board.dataset.mode='hand';}
  if(k==='escape'){teacher.stopReading();if(controller)controller.abort();else $('chat').hidden=true;choose('select');}
  if(k==='pagedown'||k==='pageup'){e.preventDefault();go(state.index+(k==='pagedown'?1:-1));}
  if(k==='f')fitPage(true);
  if((k==='backspace'||k==='delete')&&selected.size){e.preventDefault();remove(selected);}
  if(k==='enter'&&selected.size===1&&!e.target.closest('button')){e.preventDefault();editObject(find([...selected][0]));}
  if(k==='/'){e.preventDefault();$('prompt').focus();}
  const next=tools.find(t=>t&&t[2].toLowerCase()===k);if(next)choose(next[0]);
});
window.onblur=()=>{cancelGesture();space=false;board.dataset.mode=tool;};
window.onkeyup=e=>{if(e.key===' '){space=false;board.dataset.mode=tool;}};

let layout='auto',controller=null,status={},stats,includeContext=false;
function layoutButton(){
  $('layout').innerHTML=icon(layout,15)+(layouts[layout]?.name||'Auto layout')+icon('down',13);
}
$('layout').onclick=()=>popup($('layout'),'<h3>Diagram layout</h3>'+
  ['auto',...Object.keys(layouts)].map(id=>row(id,layouts[id]?.name||'Auto layout',id,id===layout)).join('')+
  '<hr>'+row('graphic','Chart or graph…','map')+row('image','Illustration…','spark')+
  row('context','Use current page text',includeContext?'check':'file',includeContext),id=>{
    if(id==='graphic')return graphicEditor(null,$('prompt').value);
    if(id==='image')return imageEditor($('prompt').value);
    if(id==='context')includeContext=!includeContext;
    else layout=id;
    layoutButton();$('hint').textContent=includeContext?'Using page text':'';
});
let checking=0;
onModelChange(()=>{
  // Discard any status response for the previous choice. Clearing focus also
  // invalidates a delayed object answer, even if the same model is reselected.
  checking++;
  clearTarget();
});
let imageCheck;
function checkImageLogin(){
  // The server asks the local Codex client about image access, independently of
  // the instruction model. Do not wait for it before displaying local choices.
  if(imageCheck)return imageCheck;
  imageCheck=apiFetch('/api/status',{headers:{'X-Whitescroll-Image-Auth':'codex-plan'}})
    .then(response=>response.ok?response.json():Promise.reject())
    .then(result=>result.codex_plan||{state:'unavailable'})
    .catch(()=>({state:'unavailable'}))
    .then(plan=>{
      if('codex_plan' in status){
        status.codex_plan=plan;
        configureImages(status);
      }
      return plan;
    }).finally(()=>{imageCheck=null;});
  return imageCheck;
}
const apiProvider=()=>status.provider==='codex-plan'?{name:'Codex',plan:true}:status.providers?.[status.provider];
const askTitle=()=>demo||book().inclineDemo?'Ask using local rules':'Ask '+(apiProvider()?.name||'Qwen');
async function ping(){
  if(demo)return;
  const request=++checking;
  let result;
  const headers=modelHeaders();
  if(imagePreference().engine==='codex-plan')headers['X-Whitescroll-Image-Auth']='codex-plan';
  try{result=await apiFetch('/api/status',{headers}).then(r=>r.json());}
  catch{result={state:'failed'};}
  if(request!==checking)return;
  status=result;
  if(status.provider)chooseModel(status.provider,status.model,false);
  const api=apiProvider();
  const name=api?.name||status.model?.replace(/-Q\d.*$/i,'').replace(/\.gguf$/i,'')||'Qwen';
  $('modelName').textContent=name;
  $('model').title='Model settings · '+(status.model||'Server unavailable');
  $('classEngine').textContent=api?name+(api.plan?' plan':' API')+' · '+status.model+' · Each slide sends class context to the provider.':
    name+(status.detailed?' · Detailed lessons with worked examples. Each section can take several minutes.':' · Fast drafting.');
  if(!controller&&mode==='chat')$('send').title=askTitle();
  configureImages(status);
  $('model').className=status.state;
  $('model').querySelector('span').textContent=({ready:api?.plan?'Plan':api?'API':'Local',loading:'Loading',failed:'Offline',off:'Off',
    login_required:'Sign in',key_required:'Add key'})[status.state]||'Offline';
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
  const login=checkImageLogin();
  ping().then(()=>{
    const line=$('ssdCache');
    if(line)line.innerHTML=cacheStatus();
  });
  const api=apiProvider();
  let copy=row('settings','Model settings','settings')+'<hr><h3>'+(api?.plan?'Codex · ChatGPT plan':api?esc(api.name)+' API':'Local inference')+
    '</h3><p>'+esc(status.model||'Server unavailable')+'</p>';
  if(api?.plan)copy+='<p>'+(status.state==='ready'?'Signed in with ChatGPT':'Check your local Codex login')+'</p>';
  else if(api)copy+='<p>'+(api.key_source?'Key configured':'API key required')+' · Prompts and context go to the provider.</p>';
  if(status.route)copy+='<p>GPU layers · '+esc(status.route.layers)+'<br>CPU threads · '+status.route.threads+
    '<br>Prompt cache · '+status.route.cache_mib+' MiB'+(status.route.draft_tokens?
      '<br>Speculative decoding · '+status.route.draft_tokens+' draft tokens':'')+'</p>';
  const image=imagePreference();
  const useImageGen=image.engine==='imagegen'||(image.engine==='auto'&&status.imagegen);
  copy+='<h3>Image model</h3><p>'+esc(image.engine==='codex-plan'?'ImageGen · ChatGPT login':useImageGen?image.model||status.image_model||'ImageGen':
    status.krea||image.engine==='krea2'?'Krea2 Turbo':'Unavailable')+'</p>'+
    '<p><span id="imageLoginSummary">'+esc(imageLoginLabel(status.codex_plan))+'</span>'+
    '<br>ImageGen API · '+(status.imagegen?'Key configured':status.imagegen===false?'No key':'Restart to enable')+
    '<br>Krea2 Turbo · '+(status.krea?'Installed':'Unavailable')+
    (api?'':'<br>Startup KV · '+esc(status.kv_prefix||'unknown'))+'</p>';
  if(status.ssd_kv)copy+='<p id="ssdCache">'+cacheStatus()+'</p>';
  if(stats)copy+='<hr><h3>Last diagram</h3><p>'+(stats.source==='memory'?'Plan cache hit':
    (stats.source==='qwen'?'Qwen · '+(stats.cache_n??'—')+' reused tokens<br>':'')+'First card · '+(stats.card_ms??'—')+' ms')+
    '<br>Total · '+stats.ms+' ms</p>';
  popup($('model'),copy+'<hr><p>Chat includes the current section and recent questions automatically. Draw adds a diagram below the current work. Check generated facts before teaching.</p>',async()=>{
    if(controller||teacher.generating())return toast('Finish your request or pause the class before switching models.');
    await ping();
    if(!status.providers)return toast('Restart Whitescroll to load model settings.');
    openSettings(status,()=>{stats=null;return ping();},login);
  });
  const summary=$('imageLoginSummary');
  if(summary)login.then(plan=>{summary.textContent=imageLoginLabel(plan);});
};
function diagramPreview(plan,count=plan.items.length){
  if(!plan.items.length||plan.layout==='recall')return '';
  // Keep space for upcoming cards. A connector needs both endpoints to draw.
  const items=plan.items.slice();
  while(items.length<count)items.push({label:'',detail:''});
  const frame=diagram({...plan,items},'',null,[],{preview:true}).filter(o=>o.type!=='title');
  const {x,y,w,h}=bounds(frame);
  const visible=frame.filter(o=>o.type!=='card'||o.index<plan.items.length);
  return '<svg class="liveDiagram" aria-hidden="true" viewBox="'+[x-16,y-16,w+32,h+32].join(' ')+'">'+
    markup(visible,false,false)+'</svg>';
}
function drawProgress(signal){
  const pace=stepPacer(signal);
  let count=0;
  return async plan=>{
    if(!plan.items.length)$('progress').textContent=plan.title;
    while(count<plan.items.length){
      await pace(240);
      const items=plan.items.slice(0,++count);
      const {label,detail}=items.at(-1);
      $('progress').innerHTML='<strong>'+esc(plan.title)+'</strong>'+
        diagramPreview({...plan,items},plan.items.length)+
        '<b>'+count+'. '+esc(label)+'</b> · '+esc(detail);
    }
  };
}
let mode='chat';
function promptHint(){
  if(mode==='edit'){
    const pair=selected.size===2;
    $('hint').textContent=pair?'Place text by reference':localEdit?(selected.size===1?'Selected object only':'Select an object'):'Whole section';
    $('prompt').placeholder=pair?'Where should the text go relative to the reference?':
      localEdit?'Describe a change to one object…':'Describe an edit to this section…';
    return;
  }
  $('hint').textContent=mode==='draw'?(includeContext?'Using section text':''):
    ($('prompt').value||activeTarget?'':world?.querySelector('[data-formula-part]')?'Tap a line or term to ask':
      world?.querySelector('[data-force]')?'Click a force to ask':state.index===0&&state.pages.length>1?'Scroll down for more':'');
}
function setMode(next){
  if(next==='edit'){
    // M1 keeps a question reference after a blank tap clears the handles.
    if(!selected.size&&activeTarget?.object&&activeTarget.parent.type!=='link'&&sameFocus(activeTarget,book(),current(),state.pages)){
      selected.add(activeTarget.objectId);
      drawSelection();
    }
    localEdit=Boolean(selected.size||activeTarget||linkEpoch===editEpoch);
  }
  if(mode!==next){
    const link=linkEpoch===editEpoch;
    editEpoch++;
    if(link&&next==='edit')linkEpoch=editEpoch;
  }
  if(next!=='chat')clearTarget();
  mode=next;
  const chat=mode==='chat';
  $('chatMode').classList.toggle('active',chat);
  $('drawMode').classList.toggle('active',mode==='draw');
  $('editMode').classList.toggle('active',mode==='edit');
  $('layout').hidden=mode!=='draw';
  const chatHint=demo?'Tap a label to ask why…':book().inclineDemo?'Ask about a force or switch direction…':'Ask a question or request a sketch…';
  const describing=activeTarget?.needsDescription;
  $('askDirection').hidden=Boolean(describing&&!activeTarget.concept);
  $('prompt').placeholder=describing?'Your description and question…':chat?activeTarget?'Ask about '+activeTarget.label+'…':chatHint:'Describe a diagram, chart or illustration…';
  if(!controller)$('send').title=mode==='edit'?'Preview board edit':chat?askTitle():'Draw a diagram';
  promptHint();
  if(!chat)$('chat').hidden=true;
}
// Older completed courses can add a generated narrative. Check the
// returned text and file size with the same rules as a typed narrative.
async function checkNarrative(owner,page,text,signal){
  lessonText('narrative',text);
  const before=state;
  const stale='The lesson changed. Try adding the narrative again.';
  if(owner!==book()||!before.pages.includes(page))throw Error(stale);
  const pages=before.pages.map(p=>p===page?{...p,lesson:{...p.lesson,narrative:text}}:p);
  await checkClassEdit(owner,before,{...before,pages},signal);
  signal.throwIfAborted();
  if(owner!==book()||state!==before)throw Error(stale);
}
const teacher=classroom({clearTarget,page:current,state:()=>state,frameLesson,save:persist,transaction,offerSlide,toast,open:openBook,beginFollowUp,checkImageLogin,diagramPreview,
  confirmDescription:focus=>submitQuestion('confirm',focus),
  checkNarrative,checkAppend,backgroundEdit,draftOutline,append:appendSection,prepare:illustrate,chatMode:()=>setMode('chat'),busy:()=>Boolean(controller)});
classPicker(async(owner,temporary,confirmed)=>{
  if(drag)throw Error('Finish the current gesture before importing.');
  // Exercise the real renderer before committing imported data to storage.
  for(const page of owner.state.pages)markup(page.objects,false,false);
  if(!await teacher.importBook(owner,temporary,confirmed))throw Error($('saveIssue').hidden?'Could not import the class.':$('saveReason').textContent);
  if(!temporary)toast('Class imported. The original is still in Library.');
});
$('chatMode').onclick=()=>teacher.showChat();
$('drawMode').onclick=()=>{if(!controller){setMode('draw');$('prompt').focus();}};
$('editMode').onclick=()=>{if(!controller){setMode('edit');$('prompt').focus();}};
// Bind both phases to the same interaction. Undo can restore the exact page
// reference, and a new selection can have exactly the same IDs.
function captureEdit(){
  if(drag||activeView.preview||changingClass||document.querySelector('dialog[open]'))
    throw Error('Finish the current interaction first.');
  const owner=book(),page=current(),epoch=editEpoch,revision=boardRevision();
  const ownerId=owner.id,pageId=page.id,source=JSON.stringify(page);
  const model=JSON.stringify(modelHeaders());
  const {target,anchor}=selected.size?editScope(page,selected):{};
  if(!target&&linkEpoch===epoch)throw Error('Connections cannot be edited here. Select an independent object.');
  if(!target&&localEdit)throw Error('Select an object again, or tap Edit with nothing selected for a section edit.');
  if(target&&(!ownerId||!pageId||state.pages.filter(p=>p.id===pageId).length!==1))
    throw Error('Cannot identify a unique section.');
  function check(){
    if(JSON.stringify(modelHeaders())!==model)throw Error('The model changed. Request the edit again.');
    const scope=selected.size?editScope(current(),selected):{};
    if(epoch!==editEpoch||mode!=='edit'||owner!==book()||ownerId!==owner.id||
       page!==current()||pageId!==page.id||revision!==boardRevision()||drag||activeView.preview||
       document.querySelector('dialog[open]')||JSON.stringify(page)!==source||
       scope.target!==target||scope.anchor!==anchor)
      throw Error('The section or selection changed. Request the edit again.');
  }
  if(anchor)return {target,anchor,check,...placementRequest(target,anchor,revision)};
  const snapshot=scene(target?{...page,objects:[target]}:page,revision,world,selected);
  snapshot.objects=snapshot.objects.map(({render,diagramId,sketch,vectorSource,...o})=>o);
  if(target)snapshot.name='';
  return {target,scene:snapshot,check};
}
async function editBoard(prompt,signal){
  const {target,anchor,scene:snapshot,placement,check}=captureEdit();
  const instruction=target&&!anchor?localInstruction(target,prompt):prompt;
  $('progress').hidden=false;$('progress').textContent='Preparing an edit with '+(apiProvider()?.name||'Qwen')+'…';
  const response=await apiFetch('/api/board/edit',{method:'POST',signal,
    headers:{'Content-Type':'application/json',...modelHeaders()},body:JSON.stringify({prompt:instruction,scene:snapshot,placement})});
  const call=await response.json();
  if(!response.ok)throw Error(call.error);
  signal.throwIfAborted();
  check();
  const {revision,...args}=call.arguments;
  if(revision!==snapshot.revision)throw Error('The section changed. Request the edit again.');
  if(placement){
    if(args.target!==placement.target||args.anchor!==placement.anchor)
      throw Error('The proposed placement does not match this selection.');
    args.target=target.id;args.anchor=anchor.id;
    call.arguments={...args,revision};
  }
  const prepare=()=>target?localProposal(current(),selected,{...call,arguments:args}):
    {proposal:propose(objects(),call.name,call.arguments)};
  const review=prepare();
  if(!review?.proposal.changed.length)return toast('No changes needed.');
  const preview=review.proposal,after=review.after??JSON.stringify(preview.objects);
  const dialog=$('boardEdit');
  const area=bounds(anchor?[...preview.objects,target]:preview.objects);
  const svg=$('editPreview');
  svg.setAttribute('viewBox',[area.x-18,area.y-18,area.w+36,area.h+36].join(' '));
  svg.innerHTML=markup(questionsOnlyView(preview.objects,revealedCards(current())));
  if(anchor){
    for(const o of [target,preview.objects.find(v=>v.id===target.id)]){
      const rect=document.createElementNS(svg.namespaceURI,'rect');
      for(const [key,value] of Object.entries({x:o.x,y:o.y,width:o.w,height:o.h,fill:'none',
        stroke:o===target?'#995421':'#087560','stroke-width':2,'vector-effect':'non-scaling-stroke'}))
        rect.setAttribute(key,value);
      if(o===target)rect.setAttribute('stroke-dasharray','6 4');
      svg.append(rect);
    }
  }
  const n=preview.changed.length;
  $('editSummary').textContent=review.summary??(n+(n===1?' object':' objects')+' affected'+
    (preview.movement?' · Total movement '+Number(preview.movement.toFixed(2))+' board units':''));
  dialog.querySelector('details').open=false;
  $('editArgs').textContent=JSON.stringify(call,null,2);
  dialog.returnValue='cancel';
  dialog.onclose=async()=>{
    dialog.onclose=null;
    svg.replaceChildren();
    if(dialog.returnValue!=='apply')return;
    try{
      // Validate again after waiting for the shelf lock. No await between
      // checking the visible proposal, saving and recording one undo entry.
      const saved=await transaction(save=>{
        check();
        // Section tools such as wb_connect allocate IDs. Reuse that exact
        // preview after checking the snapshot instead of allocating twice.
        const next=target?prepare():review;
        if(!next||(next.after??JSON.stringify(next.proposal.objects))!==after)
          throw Error('The proposal changed. Request the edit again.');
        if(!applyProposal(call.name,call.arguments,next.proposal,{save}))return false;
        if($('prompt').value===prompt)$('prompt').value='';
        return true;
      });
      if(saved&&$('saveIssue').hidden)toast('Edit applied. Use Undo to revert.');
    }catch(error){toast(error.message);}
  };
  dialog.showModal();
}
async function reviewVisual(proposal,origin,prompt,responseReview=proposal.responseReview){
  if(current()!==origin||drag||document.querySelector('dialog[open]'))
    return toast('The board changed. Submit again to review the proposal.');
  if(proposal.motion&&book().incline)return reverseRamp(proposal.motion,prompt);
  if(proposal.image)return imageEditor(prompt);
  if(proposal.graphic)return graphicEditor(null,prompt,proposal.graphic,responseReview);
}
async function reverseRamp(requested,prompt){
  const owner=book(),motion=owner.incline.motion==='down'?'up':'down';
  if(requested&&requested!==motion)return toast('The block is already sliding '+requested+'hill.');
  if(drag||owner.completed<3)return toast('Wait for all three ramp slides to finish.');
  teacher.pauseReading();
  const incline={...owner.incline,motion};
  let pages;
  try{pages=changeRamp(state.pages,incline);}
  catch(error){return toast(error.message);}
  if(!pages)return toast('Restore the three original ramp slides before switching direction.');
  clearTarget();
  controller?.abort();
  const original=state.pages;
  const result=await predictFriction(incline);
  if(!result||book()!==owner||state.pages!==original)return;
  const index=pages.findIndex(p=>p.lesson?.index===0);
  if(!result.correct)pages[index].lesson.prediction=result.guess;
  // The tutor receives the motion even on a student's added section.
  // Retire its old answers and associated sketches, keeping personal ink.
  const extra=pages.filter(p=>!p.lesson);
  const retired=new Set();
  for(const page of extra){
    const ids=new Set();
    for(const o of page.objects){
      if(o.type!=='followup')continue;
      // Old classes saved the same exchange on the board and in chat,
      // without a page ID or a motion tag. Leave unmatched notes alone.
      if(!o.rampMotion){
        const turn=owner.history.find(t=>!retired.has(t)&&t.question===o.text&&t.answer===o.detail);
        if(!turn)continue;
        retired.add(turn);
      }
      ids.add(o.id);
    }
    if(!ids.size)continue;
    for(const o of page.objects)if(ids.has(o.sketch))ids.add(o.id);
    pages[pages.indexOf(page)]={...page,objects:withoutObjects(page.objects,ids)};
  }
  const history=owner.history.filter(turn=>!turn.rampMotion&&!retired.has(turn)&&extra.some(p=>
    turn.pageId ? turn.pageId===p.id : turn.page===excerpt(p.name,SECTION_NAME_LIMIT)));
  const outline=owner.outline.map((name,i)=>pages.find(p=>p.lesson?.index===i)?.name??name);
  selected.clear();
  const problem=capacityError({...owner,incline,outline},state,{...state,pages,index});
  if(problem)return toast(problem);
  record({...state,pages,index},{incline,outline,history});
  refresh(true);
  if(owner.inclineDemo)toast('Use Undo to restore the previous motion.');
  if(prompt&&$('prompt').value===prompt)$('prompt').value='';
  persist();
}

$('ask').onsubmit=e=>{e.preventDefault();return submitQuestion();};
$('prompt').onkeydown=e=>{
  if(e.key!=='Enter'||e.shiftKey||e.isComposing||e.keyCode===229)return;
  e.preventDefault();
  if(!e.repeat)$('ask').requestSubmit();
};
function askBoardQuestion(question,original,signal){
  const dialog=$('boardClarification'),form=$('boardClarificationForm'),answer=$('boardAnswer');
  const submit=$('continueBoard');
  $('boardQuestion').textContent=question;
  $('boardOriginal').textContent=original;
  answer.value='';
  submit.disabled=true;
  answer.oninput=()=>{submit.disabled=!answer.value.trim();};
  answer.onkeydown=event=>{
    if(event.key==='Enter'&&!event.shiftKey&&!event.isComposing){
      event.preventDefault();
      if(!submit.disabled)form.requestSubmit(submit);
    }
  };
  return new Promise((resolve,reject)=>{
    const cancel=()=>dialog.close('cancel');
    $('cancelBoard').onclick=cancel;
    dialog.returnValue='';
    dialog.onclose=()=>{
      signal.removeEventListener('abort',cancel);
      dialog.onclose=null;
      if(dialog.returnValue==='continue'&&answer.value.trim())resolve(answer.value);
      else reject(new DOMException('Request cancelled','AbortError'));
    };
    dialog.showModal();
    signal.addEventListener('abort',cancel,{once:true});
  });
}

async function resumeBoardRequest(send,original,origin,signal){
  const owner=book(),turns=[];
  for(;;){
    const reply=await send(turns);
    signal.throwIfAborted();
    const question=reply?.clarification??reply?.plan?.clarification;
    if(question===undefined)return reply;
    if(typeof question!=='string'||!question.trim()||Array.from(question).length>160)
      throw Error('Invalid clarification question.');
    if(turns.length===4)throw Error('More detail is needed. Please revise the original request.');
    if(owner!==book()||current()!==origin)throw Error('Page changed. Submit again.');
    const answer=await askBoardQuestion(question,original,signal);
    signal.throwIfAborted();
    if(owner!==book()||current()!==origin)throw Error('Page changed. Submit again.');
    turns.push({question,answer});
  }
}

async function submitQuestion(action,focus){
  const confirming=action==='confirm';
  if(confirming&&(controller||mode!=='chat'||focus!==activeTarget||!focus.needsDescription))return;
  closeMenu();
  if(controller){controller.abort();return;}
  // Confirmation uses the original message, never an unsent draft.
  const prompt=confirming?focus.unanswered:$('prompt').value;
  if(!prompt.trim()){$('prompt').focus();return;}
  const origin=current(),requestMode=mode,target=activeTarget;
  const shown=requestMode==='chat'&&!target?visibleSteps(activeView.section,origin):undefined;
  if(requestMode==='chat')teacher.pauseReading();
  controller=new AbortController();
  teacher.updatePlayback();
  $('send').innerHTML=icon('stop');$('send').title='Cancel';
  $('drawMode').disabled=true;$('editMode').disabled=true;$('chatMode').disabled=requestMode!=='chat';
  try{
    if(requestMode==='edit'){
      await editBoard(prompt,controller.signal);
    }else if(requestMode==='chat'){
      if(!confirming)$('prompt').value='';
      if(target){
        target.request=controller;
        $('askDirection').disabled=true;
      }
      if(target?.object){
        const requestId=uid();
        target.requestId=requestId;
        const valid=()=>target===activeTarget&&target.epoch===focusEpoch&&target.requestId===requestId&&
          sameFocus(target,book(),current(),state.pages);
        if(!valid()){
          clearTarget();
          if(!confirming)$('prompt').value=prompt;
          return toast('Selection changed. Select the object again.');
        }
        const highlightedLinks=[];
        const path=traceSelection(target,highlightedLinks);
        await teacher.askObject(prompt,controller.signal,target,requestId,valid,action,highlightedLinks);
        if(valid()&&!target.needsDescription&&!target.description&&!controller.signal.aborted){
          for(const node of target.trace||[])node.classList.remove('questionPath');
          target.trace=path;
          for(const node of target.trace)node.classList.add('questionPath');
        }
      }else{
        const selection=target?questionSelection(target):undefined;
        const proposal=await resumeBoardRequest(
          turns=>teacher.chat(prompt,controller.signal,selection,shown,turns),prompt,origin,controller.signal);
        controller.signal.throwIfAborted();
        if(proposal&&!target)return await reviewVisual(proposal,origin,prompt);
        if(target&&target===activeTarget)clearTarget(true);
      }
    }else{
      const context=includeContext?excerpt([origin.name,...origin.objects.map(o=>[o.text,o.detail].filter(Boolean).join(' '))].join(' '),600):'';
      $('progress').hidden=false;$('progress').textContent='Planning your diagram…';
      await teacher.waitForLesson(controller.signal);
      const preview=drawProgress(controller.signal);
      const visuals=layout==='auto'&&!demo&&!target;
      const data={layout,context,prompt,...(visuals?{visuals:true}:{})};
      const answer=await resumeBoardRequest(turns=>stream('plan',
        turns.length?{...data,clarifications:turns}:data,controller.signal,
        event=>event.event==='preview'?preview(event.plan):undefined),prompt,origin,controller.signal);
      controller.signal.throwIfAborted();
      if(visuals&&(answer.plan.graphic||answer.plan.image))
        return await reviewVisual(answer.plan,origin,prompt,answer.stats?.responseReview);
      const sketch=visuals&&answer.plan.drawing;
      if(sketch&&(current()!==origin||drag||document.querySelector('dialog[open]')))
        return toast('Board changed. Please draw again.');
      if(!sketch)await preview(answer.plan);
      controller.signal.throwIfAborted();
      stats=answer.stats;
      const result=page(answer.plan.title,sketch?publicSketch(answer.plan):diagram(answer.plan));
      if(current()!==origin||drag||$('dialog').open){
        checkAppend(book(),result);
        appendSection(result);toast('Diagram added in section '+state.pages.length);
      }else{
        if(!insert(result,true))return;
        $('hint').textContent=stats.source==='memory'?'Plan cache hit':(stats.ms/1000).toFixed(1)+' s · Check facts';
      }
      if($('prompt').value===prompt)$('prompt').value='';
    }
  }catch(err){
    if(target&&target!==activeTarget)return;
    if(requestMode==='chat'&&!confirming&&!$('prompt').value)$('prompt').value=prompt;
    toast(err.name==='AbortError'?'Request cancelled':err.message);
  }finally{
    if(target){
      target.request=null;
      $('askDirection').disabled=false;
    }
    $('progress').hidden=true;$('send').innerHTML=icon('send');$('drawMode').disabled=false;$('chatMode').disabled=false;
    $('editMode').disabled=false;
    $('send').title=mode==='edit'?'Preview board edit':mode==='chat'?askTitle():'Draw a diagram';controller=null;teacher.updatePlayback();ping();
  }
}
$('prompt').oninput=promptHint;
document.querySelectorAll('[data-icon]').forEach(b=>{
  b.insertAdjacentHTML('afterbegin',icon(b.dataset.icon,b.id==='saved'?18:20));
});
const lastView=window.history.state?.view;
const resumeIndex=lastView?.book&&lastView.book===book().id&&Number.isFinite(lastView.offset)
  ?state.pages.findIndex(p=>p.id===lastView.page):-1;
if(resumeIndex>=0)state={...state,index:resumeIndex};
layoutButton();openBook(state);ping();
if(resumeIndex>=0)jump(lastView.offset);
if(shelfError)saveFailure(shelfError);
if(demo){
  $('demoLabel').textContent='No AI';
  $('readingSource').hidden=false;
  $('listenReading').hidden=true;
  const samples=$('demoSamples');
  const sampleId=sample=>sample.file.book.state.pages[0].id;
  for(const sample of examples)samples.add(new Option(sample.label,sampleId(sample)));
  samples.hidden=!examples.length;
  samples.value=book().exampleId??'';
  samples.onchange=async()=>{
    const sample=examples.find(entry=>sampleId(entry)===samples.value);
    try{
      if(!sample)return;
      const index=shelf.books.findIndex(owner=>owner.exampleId===samples.value);
      if(index!==-1)await teacher.switchBook(index);
      else{
        const owner=decodeClass(JSON.stringify(sample.file));
        owner.exampleId=sampleId(sample);
        await teacher.openTrial(owner);
      }
    }catch(error){toast(error.message);}
    finally{samples.value=book().exampleId??'';}
  };
  // The mobile answer view hides chat and its motion shortcut.
  const predict=document.createElement('button');
  predict.id='demoPredict';
  predict.type='button';
  predict.textContent='Predict friction';
  predict.setAttribute('aria-haspopup','dialog');
  predict.onclick=()=>{
    if(!controller&&!drag&&book().inclineDemo)activeView.section.querySelector('.reverseRamp')?.click();
  };
  $('hint').after(predict);
  $('demoSwitch').hidden=false;
  $('demoSwitch').onclick=()=>{
    $('toast').hidden=true;
    const ramp=isAlgebra(book());
    const last=ramp?shelf.lastRamp:shelf.lastAlgebra;
    const matches=owner=>ramp?owner.inclineDemo:isAlgebra(owner);
    let index=shelf.books.findIndex(owner=>owner.id===last&&matches(owner));
    if(index===-1)index=shelf.books.findIndex(matches);
    if(index!==-1)return teacher.switchBook(index);
    if(ramp)teacher.openInclineDemo();
    else teacher.openSquare();
  };
  if(firstDemoVisit){
    // Use the existing force binding even before the animated label appears.
    // Resolve it on each click because edits can replace the SVG nodes.
    const intro=activeView,guide=intro.section.querySelector('.rampGuide');
    const friction='[data-force="Friction"][data-force-part="label"]';
    if(guide&&intro.layer.querySelector(friction)){
      guide.innerHTML='<button type="button" class="demoFriction">Friction</button>'+
        '<span>Start here, then choose <b>Why this direction?</b></span>';
      guide.querySelector('button').onclick=()=>{
        if(controller||drag)return;
        const target=questionHits.get(intro.layer.querySelector(friction));
        if(!target)return toast('Restore the original ramp to ask about friction.');
        const index=state.pages.indexOf(intro.page);
        if(index<0||target.page.id!==intro.page.id)return;
        activate(index);
        askHere(target);
        $('askDirection').focus({preventScroll:true});
      };
    }
    if(!shelfError)persist();
    if(!document.getElementById('demoData'))predict.click();
    else if(!document.hidden&&!matchMedia('(prefers-reduced-motion: reduce)').matches)
      teacher.storyControl($('scroll').querySelector('.replay'));
  }
}


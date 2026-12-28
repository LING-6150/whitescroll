// Read and migrate a course library without owning classroom UI or playback.
import {apiFetch, demo} from '../shared/runtime.js';
import {checkpointsSaved, checkpointsSettled, hasStagedCheckpoints} from './checkpoints.js';
import {imageURL} from '../models/krea.js';
import {art, bounds, title, uid} from '../board/scene.js';

const key = demo?'whitescroll.demo.v1':'whitescroll.classes.v2';
// Saved classes from before the tutor chose a length used ten slides,
// even when only the first few headings had been generated.
export const legacyCount=10;
export function validCount(n){
  return Number.isInteger(n)&&n>=3&&n<=12;
}

const legacyKey='whitescroll.v1';
const errors={
  conflict:'Another tab changed the library. Save a copy or export before reloading.',
  quota:'Browser storage is full. Free up space and retry.',
  permission:'Browser storage access was denied. Allow site data and retry.',
  corrupt:'The saved class library could not be read. Its contents have been left untouched.',
  unavailable:'A safe browser storage lock is unavailable. Retry or export your class.'
};
function failure(code){
  return Object.assign(Error(errors[code]),{code});
}
function storageError(error){
  if(error.name==='QuotaExceededError'||error.name==='NS_ERROR_DOM_QUOTA_REACHED')return failure('quota');
  if(error.name==='SecurityError'||error.name==='NotAllowedError')return failure('permission');
  return failure('unavailable');
}

// Checking a raw snapshot only works if no other writer can slip between
// getItem and setItem. A lock request may wait behind a suspended tab.
let locked=false;
export async function withShelfLock(change){
  let entered=false;
  try{
    return await navigator.locks.request(key,{signal:AbortSignal.timeout(2500)},async()=>{
      entered=locked=true;
      try{return change();}
      finally{
        locked=false;
        // Finish the browser cache in shelf commit order, even across tabs.
        if(!demo)await checkpointsSettled();
      }
    });
  }catch(error){
    if(entered)throw error;
    throw storageError(error);
  }
}

function read(key){
  try{return localStorage.getItem(key);}
  catch(error){throw storageError(error);}
}

// Check the containers used by migration, the board and the class picker.
// Saved books may include private or incomplete content absent from class files.
const labels=new Set(['text','note','card','node','label','equation','title','hub','followup']);
const drawable=new Set([...labels,'art','vector','picture','link','curve','box','circle','bar','dot','arrow','pen','marker']);
function validObject(o){
  if(!drawable.has(o?.type))return false;
  if(labels.has(o.type)&&typeof o.text!=='string')return false;
  if(o.type==='card'&&(!Number.isInteger(o.index)||o.index<0))return false;
  if(['card','label','followup'].includes(o.type)&&typeof o.detail!=='string')return false;
  if(o.type==='picture'||o.type==='art'){
    if(o.krea?.png)return typeof o.krea.png==='string'&&o.krea.png.startsWith('data:image/png;base64,');
    if(o.krea?.id)return typeof o.krea.id==='string'&&!!imageURL(o.krea.id);
    return o.type==='art'&&Object.hasOwn(art,o.name);
  }
  if(o.type==='vector')return Array.isArray(o.parts)&&o.parts.every(validObject);
  if(o.type==='pen'||o.type==='marker')return Array.isArray(o.points)&&o.points.every(Number.isFinite);
  return true;
}
function validState(state){
  return Array.isArray(state?.pages)&&Number.isInteger(state.index)&&state.pages[state.index]&&
    state.pages.every(p=>typeof p?.name==='string'&&Array.isArray(p.objects)&&
      p.objects.every(validObject)&&(!p.lesson||Number.isInteger(p.lesson.index)));
}

function parseShelf(saved){
  let shelf;
  try{shelf=JSON.parse(saved);}
  catch{throw failure('corrupt');}
  if(!Array.isArray(shelf?.books)||!shelf.books.length||
    !shelf.books.every(b=>typeof b?.topic==='string'&&Array.isArray(b.history)&&validState(b.state)&&
      (b.outline==null||Array.isArray(b.outline)&&b.outline.every(name=>typeof name==='string'))))
    throw failure('corrupt');
  // A stale selection does not invalidate any of the books.
  if(!Number.isInteger(shelf.active)||!shelf.books[shelf.active])shelf.active=0;
  return shelf;
}

export function checkedVersion(owner){
  return parseShelf(JSON.stringify({books:[owner],active:0})).books[0];
}

function write(text){
  try{localStorage.setItem(key,text);}
  catch(error){throw storageError(error);}
}

// Explicit conflict recovery appends to the latest library, without
// migrating it or advancing the stale tab's baseline for ordinary saves.
export function saveRecoveryCopy(owner,state){
  if(!locked)throw failure('unavailable');
  const latest=parseShelf(read(key));
  const ids=new Map();
  function pageId(id){
    if(!ids.has(id))ids.set(id,uid());
    return ids.get(id);
  }
  const pages=state.pages.map(page=>({...page,id:pageId(page.id)}));
  const history=owner.history.map(turn=>turn.pageId?{...turn,pageId:pageId(turn.pageId)}:turn);
  const {topic,level,outline,completed,slideCount,example,volcanic,incline,inclineDemo,draft,resumedDraft,
    svgOnly,autoArt,artScope,imageEngine,imageModel,offset}=owner;
  latest.books.push({id:uid(),recovered:true,topic,level,outline,completed,slideCount,example,
    volcanic,incline,inclineDemo,draft,resumedDraft,svgOnly,autoArt,artScope,imageEngine,imageModel,offset,
    history,state:{index:state.index,pages}});
  write(JSON.stringify(latest));
  if(!demo)checkpointsSaved({books:[]},{books:[latest.books.at(-1)]});
}

function loadBooks(saved,legacy,example,ramp) {
  if(saved!==null)return parseShelf(saved);
  if(demo)return {active:0,books:[ramp()]};
  const books = [example()];
  if(legacy!==null){
    const state=JSON.parse(legacy);
    if(!validState(state))throw failure('corrupt');
    const first=state.pages[0];
    const sameArt = list => JSON.stringify(list.map(({id,...content})=>content));
    if (state.pages.length === 1 && first.name === 'Photosynthesis' &&
        sameArt(first.objects) === sameArt(books[0].state.pages[0].objects)) {
      books[0].state.pages[0].objects = first.objects;
    } else {
      books.unshift({id:uid(),topic:'My whiteboard',level:'Beginner',history:[],state});
    }
  }
  return {active:0,books};
}

// Old Qwen outlines sometimes contained only "title1", "title2", etc.
// Use existing lesson material offline. Keep authored names, ink and chat text.
function repairOutline(owner){
  if(!owner.outline)return;
  const placeholder=/^(?:(?:page|section|lesson|chapter|slide|topic|part)?[\s_-]*(?:title|heading)?[\s_#.:：-]*\d*|第?\d*[页章节课]?标题\d*|第?\d+[页章节课])$/i;
  const strip=s=>s.trim().replace(/^(?:title|heading|标题)\s*\d*\s*[:：]\s*/i,'');
  const roles=/\p{Script=Han}/u.test(owner.topic)?
    ['引入问题','核心术语','过程','对比','实例','应用','常见误区','练习','预测','复习']:
    ['Opening question','Key terms','How it works','Comparison','Worked example','Applications','Common mistakes','Practice','Prediction','Review'];
  const used=new Set();
  owner.outline=owner.outline.map((old,i)=>{
    const page=owner.state.pages.find(p=>p.lesson?.index===i);
    let name=strip(old);
    if(placeholder.test(name)){
      const labels=page?.objects.filter(o=>o.type==='card').map(o=>o.text.replace(/^[\s:：]+/,'')).filter(Boolean)||[];
      const lead=page?.lesson.notes.replace(/^[\s:：]+/,'').split(/[。！？!?]|\.\s/)[0];
      name=[labels.join(' · '),lead,labels[0]].find(s=>s&&s.length<=68&&!placeholder.test(s)&&!used.has(s.toLowerCase()))
        ||Array.from(owner.topic).slice(0,60).join('')+' · '+(roles[i]||String(i+1));
    }
    used.add(name.toLowerCase());
    if(old!==name&&page){
      if(page.name===old)page.name=name;
      for(const o of page.objects){
        if(o.text===old&&o.type==='title')o.text=page.name;
        if(o.text===old&&o.type==='hub')o.text=Array.from(owner.topic).slice(0,68).join('');
      }
      for(const turn of owner.history)if(turn.page===old)turn.page=page.name;
    }
    return name;
  });
}

async function migrate(shelf,sample){
  // Add the new text to previously opened starter classes without replacing user edits.
  for(const owner of shelf.books){
    owner.id??=uid();
    for(const page of owner.state.pages)page.id??=uid();
    if(owner.outline&&!validCount(owner.slideCount))owner.slideCount=legacyCount;
    if(!owner.example&&!owner.volcanic)continue;
    for(const {lesson} of owner.state.pages){
      if(!lesson||lesson.narrative)continue;
      if(owner.example)lesson.narrative=sample[lesson.index]?.narrative;
      else if(lesson.index===0){
        try{
          const starter=await apiFetch('/api/volcanic-islands').then(r=>r.json());
          lesson.narrative=starter.lesson.narrative;
        }catch{} // The original notes still work offline.
      }
    }
  }
  if(!shelf.checkedHeadings){
    shelf.books.forEach(repairOutline);
    shelf.checkedHeadings=true;
  }
  // Before separate map headings, the central concept was the only title.
  // Leave all existing art, ink, and coordinates intact when opening old books.
  if (!shelf.separateHeadings) {
    for (const owner of shelf.books) for (const page of owner.state.pages) {
      if (page.objects.some(o=>o.type==='hub') && !page.objects.some(o=>o.type==='title')) {
        const {x,y,w}=bounds(page.objects);
        page.objects.unshift(title(page.name,x+w/2-445,y-128,890));
      }
    }
    shelf.separateHeadings = true;
  }
}

// Migrate a private copy. Until the first explicit save, compare against
// the exact original text, including any legacy source used for migration.
export async function openShelf({example,ramp,sample}){
  let saved=null,legacy=null,shelf,shelfError=null;
  try{
    saved=read(key);
    if(!demo&&saved===null)legacy=read(legacyKey);
    shelf=loadBooks(saved,legacy,example,ramp);
    await migrate(shelf,sample);
  }catch(error){
    shelfError=errors[error.code]?error:failure('corrupt');
    shelf=loadBooks(null,null,example,ramp);
    await migrate(shelf,sample);
  }

  const book=()=>shelf.books[shelf.active];
  let baseline=saved??JSON.stringify(shelf);
  function writeShelf(changes){
    if(!locked)throw failure('unavailable');
    if(shelfError?.code==='corrupt')throw shelfError;
    if(read(key)!==saved||(!demo&&saved===null&&read(legacyKey)!==legacy))
      throw failure('conflict');
    if(demo){
      const active=(changes.books??shelf.books)[changes.active??shelf.active];
      if(active.inclineDemo)changes.lastRamp=active.id;
      if(active.state.pages.some(p=>p.lesson?.completeSquare))changes.lastAlgebra=active.id;
    }
    const text=JSON.stringify({...shelf,...changes});
    if(text!==saved){
      write(text);
      saved=text;
    }
    if(!demo&&(baseline!==text||hasStagedCheckpoints()))
      checkpointsSaved(JSON.parse(baseline),JSON.parse(text));
    baseline=text;
    // Commit membership and selection only after the write succeeds.
    Object.assign(shelf,changes);
  }
  function saveBooks(state,scrollOffset){
    book().state=state;
    book().offset=scrollOffset;
    writeShelf({});
  }
  return {shelf,book,saveBooks,writeShelf,shelfError};
}

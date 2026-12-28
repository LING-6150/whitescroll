// Persistent, content-addressed snapshots of committed browser state.
// The live shelf is authoritative. Only successful saves enter the cache.
import {digest} from '../shared/digest.js';
import {ordered_rows} from './guard-rules.js';

const databaseName='whitescroll.checkpoints.v1';
const stores=['blocks','versions'];
const pending=new Map(),lastSaved=new Map();
let opening,tail=Promise.resolve(),problem;
const unavailable='Checkpoint storage is unavailable. The current class is still saved separately.';
const corrupt='This checkpoint is incomplete or damaged. The current class was not changed.';
const range=id=>IDBKeyRange.bound([id],[id,[]]);

function database(){
  if(!opening){
    opening=new Promise((resolve,reject)=>{
      const request=indexedDB.open(databaseName,1);
      request.onupgradeneeded=()=>{
        for(const name of stores)request.result.createObjectStore(name);
      };
      request.onsuccess=()=>{
        const db=request.result;
        db.onversionchange=()=>{db.close();opening=null;};
        resolve(db);
      };
      request.onerror=()=>reject(request.error);
    }).catch(error=>{opening=null;throw error;});
  }
  return opening;
}

async function transact(mode,run){
  const db=await database();
  return new Promise((resolve,reject)=>{
    const tx=db.transaction(stores,mode);
    let result;
    tx.oncomplete=()=>resolve(result());
    tx.onabort=()=>reject(tx.error||Error(unavailable));
    try{result=run(tx.objectStore('blocks'),tx.objectStore('versions'));}
    catch(error){tx.abort();reject(error);}
  });
}

export function checkpointText(owner,state=owner.state){
  // Scrolling and selection alone are not edits. Keep the page cursor on
  // the version record so an otherwise identical board shares its root.
  const {offset,...book}=owner;
  return JSON.stringify({...book,state:{...state,index:0}});
}

function frame(owner,state=owner.state){
  return {text:checkpointText(owner,state),index:state.index,time:performance.timeOrigin+performance.now()};
}

function describe(previous,current,index){
  if(!previous)return '';
  const before=JSON.parse(previous);
  if(current.completed>before.completed)return 'Generated slide '+current.completed;
  if(current.completed<before.completed)return 'Earlier slide';
  if(current.state.pages.length!==before.state.pages.length)
    return current.state.pages.length>before.state.pages.length?'Page added':'Page removed';
  const page=current.state.pages[index];
  const old=before.state.pages.find(p=>p.id===page.id);
  if(!old)return 'Page changed';
  if(page.name!==old.name)return 'Renamed';
  const prior=new Map(old.objects.map(o=>[o.id,o]));
  const changed=page.objects.filter(o=>JSON.stringify(o)!==JSON.stringify(prior.get(o.id)));
  if(page.objects.length<old.objects.length)return 'Removed objects';
  if(changed.length===1)return (prior.has(changed[0].id)?'Edited ':'Added ')+changed[0].type;
  if(changed.length)return 'Changed '+changed.length+' objects';
  if(JSON.stringify(old.lesson)!==JSON.stringify(page.lesson))return 'Lesson edited';
  if(current.history.length!==before.history.length)return 'Conversation';
  return '';
}

// Rapid edits can share a single shelf lock. Retain the intermediate
// commits in order, but do not persist them before that save succeeds.
export function stageCheckpoint(owner,state){
  if(!owner.id)return;
  const list=pending.get(owner.id)??[];
  list.push(frame(owner,state));
  pending.set(owner.id,list);
}

async function pack(text){
  const {state,history,...meta}=JSON.parse(text);
  const {pages,...layout}=state;
  const blocks=new Map();
  async function add(kind,value){
    const bytes=JSON.stringify([kind,value]);
    const hash=await digest(bytes);
    if(!hash)throw Error(unavailable);
    blocks.set(hash,bytes);
    return hash;
  }
  const pageIds=await Promise.all(pages.map(async page=>{
    const {objects,lesson,...fields}=page;
    const ids=await Promise.all(objects.map(o=>add('object',o)));
    const teaching=lesson===undefined?null:await add('lesson',lesson);
    return add('page',[fields,ids,teaching]);
  }));
  const turns=await Promise.all(history.map(t=>add('turn',t)));
  const hash=await add('class',[meta,layout,pageIds,turns]);
  return {hash,blocks};
}

async function remember(id,snapshot){
  const {hash,blocks}=await pack(snapshot.text);
  const current=JSON.parse(snapshot.text);
  const {state,completed,slideCount}=current;
  const page=state.pages[snapshot.index];
  const change=describe(lastSaved.get(id),current,snapshot.index);
  const entry={hash,index:snapshot.index,time:snapshot.time,title:page.name,change,
    completed,slideCount,pages:state.pages.length,objects:page.objects.length};
  await transact('readwrite',(data,versions)=>{
    // A block shared by many versions occupies one key. Write immutable
    // data and its root atomically, and keep the original creation date.
    const known=versions.getKey([id,hash]);
    known.onsuccess=()=>{
      if(known.result)return;
      for(const [key,bytes] of blocks){
        const found=data.getKey([id,key]);
        found.onsuccess=()=>{if(!found.result)data.add(bytes,[id,key]);};
      }
      versions.add(entry,[id,hash]);
    };
    return ()=>{};
  });
  return hash;
}

function clear(id){
  lastSaved.delete(id);
  return transact('readwrite',(data,versions)=>{
    data.delete(range(id));
    versions.delete(range(id));
    return ()=>{};
  });
}

function schedule(work){
  const task=tail.then(work);
  tail=task.catch(error=>{
    problem=error.name==='QuotaExceededError'?'Checkpoint storage is full. Clear earlier checkpoints to free space.':unavailable;
    window.dispatchEvent(new Event('checkpointfailure'));
  });
  return task;
}

export function checkpointsSaved(before,after){
  const prior=new Map(before.books.map(b=>[b.id,b]));
  const jobs=[];
  for(const owner of after.books){
    if(!owner.id)continue;
    const old=prior.get(owner.id);
    prior.delete(owner.id);
    const edits=pending.get(owner.id)??[];
    pending.delete(owner.id);
    const latest=frame(owner);
    const earlier=old&&frame(old);
    if(!edits.length&&earlier?.text===latest.text)continue;
    if(earlier&&lastSaved.get(owner.id)!==earlier.text){
      // The page that existed before the first staged edit is older than
      // every entry in this batch, even when the shelf lock was delayed.
      earlier.time=(edits[0]??latest).time-1;
      jobs.push([owner.id,earlier]);
    }
    for(const change of edits)jobs.push([owner.id,change]);
    jobs.push([owner.id,latest]);
  }
  for(const id of prior.keys()){
    pending.delete(id);
    if(id)schedule(()=>clear(id));
  }
  if(jobs.length)schedule(async()=>{
    for(const [id,change] of jobs){
      if(change.text===lastSaved.get(id))continue;
      await remember(id,change);
      lastSaved.set(id,change.text);
    }
  });
}

export function hasStagedCheckpoints(){return pending.size>0;}
export function checkpointsSettled(){return tail;}
export function checkpointProblem(){return problem;}

export async function versionsFor(owner){
  const snapshot=frame(owner);
  return schedule(async()=>{
    const hash=await remember(owner.id,snapshot);
    lastSaved.set(owner.id,snapshot.text);
    const items=await transact('readonly',(_,versions)=>{
      const request=versions.getAll(range(owner.id));
      return ()=>request.result;
    });
    return {hash,items:items.sort((a,b)=>b.time-a.time)};
  });
}

export function clearVersions(id){
  return schedule(async()=>{await clear(id);problem=undefined;});
}

// Read from the selected class only. Verify every referenced block before
// parsing it and never share mutable object instances across restorations.
export async function readVersion(id,hash){
  const entry=await transact('readonly',(_,versions)=>{
    const request=versions.get([id,hash]);
    return ()=>request.result;
  });
  if(!entry||entry.hash!==hash)throw Error(corrupt);
  async function load(keys,kind){
    const rows=await transact('readonly',data=>{
      const requests=keys.map(key=>data.get([id,key]));
      return ()=>requests.map(r=>r.result);
    });
    if(rows.some(s=>typeof s!=='string')||
       !ordered_rows(await Promise.all(rows.map(digest)),keys))throw Error(corrupt);
    return rows.map(s=>{
      const [tag,value]=JSON.parse(s);
      if(tag!==kind)throw Error(corrupt);
      return value;
    });
  }
  const [[meta,layout,refs,turns]]=await load([hash],'class');
  if(meta.id!==id||!Number.isInteger(entry.index)||!refs[entry.index])throw Error(corrupt);
  const records=await load(refs,'page');
  const pages=await Promise.all(records.map(async ([fields,objects,lesson])=>{
    const page={...fields,objects:await load(objects,'object')};
    if(lesson!==null)[page.lesson]=await load([lesson],'lesson');
    return page;
  }));
  return {...meta,history:await load(turns,'turn'),state:{...layout,pages,index:entry.index}};
}

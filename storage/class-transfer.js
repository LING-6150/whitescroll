import {RECOVERY_FILE_LIMIT, reviewClass, encodeBackup, encodeDraft, privateMarks, cleanDraftPng} from './class-file.js';
import {imageURL} from '../models/krea.js';
import {apiFetch} from '../shared/runtime.js';

const $=id=>document.getElementById(id);

class IllustrationError extends Error {}

export async function raster(id,signal){
  const url=imageURL(id);
  if(!url)throw Error('Invalid local illustration.');
  const timeout=AbortSignal.timeout(8000);
  const response=await apiFetch(url,{signal:signal?AbortSignal.any([signal,timeout]):timeout});
  if(!response.ok)throw Error('An illustration is missing from the local library.');
  // Copy visible pixels only, dropping any metadata in the source PNG.
  const bitmap=await createImageBitmap(await response.blob());
  try{
    if(bitmap.width>4096||bitmap.height>4096)throw Error('The illustration is larger than 4,096 pixels.');
    const canvas=document.createElement('canvas');
    canvas.width=bitmap.width;
    canvas.height=bitmap.height;
    canvas.getContext('2d').drawImage(bitmap,0,0);
    return canvas.toDataURL('image/png');
  }finally{bitmap.close();}
}

// Materialize the same snapshot for downloads, draft checks and capacity
// checks. Never include private drawings in the image budget.
function materialize(owner,state,images){
  const snapshot={...owner};
  if(owner.volcanic&&owner.completed===1){
    delete snapshot.outline;
    delete snapshot.slideCount;
  }
  let bytes=0;
  const pages=state.pages.map(page=>{
    if(!page.objects.some(o=>o.krea?.id))return page;
    const omit=privateMarks(page.objects);
    const objects=page.objects.map(o=>{
      if(!o.krea?.id||omit.has(o.id))return o;
      const png=images.get(o.krea.id);
      if(!png)throw new IllustrationError('An illustration is missing from the local library.');
      bytes+=png.length;
      if(bytes>RECOVERY_FILE_LIMIT)throw Object.assign(Error('Images exceed the 16 MiB recovery file limit.'),{code:'fileSize'});
      return {...o,krea:{png}};
    });
    return {...page,objects};
  });
  const ready={index:state.index,pages};
  try{return encodeBackup(snapshot,ready);}
  catch(error){
    // An unfinished class still has an exact, bounded draft size. Do not
    // let its incomplete status mask a new byte-limit violation.
    if(error.code==='incomplete')encodeDraft(snapshot,ready);
    throw error;
  }
}

// A saved PNG can have intact chunks and checksums but corrupt compressed
// pixels. Confirm that the portable copy can be opened before offering it.
// A successful check only applies to this object and its exact PNG string.
const decoded=new WeakMap();
async function checkEmbedded(image){
  const {png}=image;
  if(decoded.get(image)===png)return;
  await decodePng(cleanDraftPng(png));
  decoded.set(image,png);
}

async function classData(owner,state,images,signal,cached){
  signal?.throwIfAborted();
  const snapshot={...owner};
  let loaded=0;
  for(const page of state.pages){
    if(!page.objects.some(o=>o.krea?.id))continue;
    const omit=privateMarks(page.objects);
    for(const o of page.objects){
      const id=o.krea?.id;
      if(!id||images.has(id)||omit.has(o.id))continue;
      try{images.set(id,cached?.get(id)??await raster(id,signal));}
      catch(error){throw new IllustrationError(error.message);}
      signal?.throwIfAborted();
      loaded+=images.get(id).length;
      if(loaded>RECOVERY_FILE_LIMIT)throw Error('Images exceed the 16 MiB recovery file limit.');
    }
  }
  const result=materialize(snapshot,state,images);
  for(const page of state.pages){
    if(!page.objects.some(o=>o.krea?.png))continue;
    const omit=privateMarks(page.objects);
    for(const o of page.objects){
      if(!o.krea?.png||o.krea.id||omit.has(o.id))continue;
      await checkEmbedded(o.krea);
      signal?.throwIfAborted();
    }
  }
  return result;
}

// Test the exact download payload, including local images and repeated
// headings. Only compare the old state when the proposed export fails.
export async function checkClassEdit(owner,before,after,signal,{allowRecovery=false}={}){
  const images=new Map();
  let error;
  try{
    const {reason}=await classData(owner,after,images,signal);
    if(!reason||allowRecovery)return;
    error=Error(reason);
  }catch(problem){
    if(signal?.aborted)return;
    // A failed fetch or decode tells us nothing about the old file size.
    if(problem instanceof IllustrationError)
      throw Error('Could not check a local illustration. Restore the image or connection and try again.');
    error=problem;
    error.unavailable=true;
  }
  // Keep a standard file standard and a recoverable file recoverable. Allow
  // repairs to classes already beyond those limits, one change at a time.
  try{
    const {reason}=await classData(owner,before,images,signal);
    if(reason&&!error.unavailable)return;
  }catch(previous){
    if(previous instanceof IllustrationError)throw previous;
    if(previous.code==='incomplete'&&['fileSize','draftLimit'].includes(error.code))throw error;
    return;
  }
  throw error;
}

// Only background checks may reuse the last successful set of rasterized
// images (bounded by the recovery limit). Edits and downloads fetch anew.
let statusImages=new Map();
// The synchronous path is for large, already-loaded boards. Unresolved
// local images still go through the asynchronous check and download path.
export function recoverySizeError(owner,before,after,nextOwner=owner){
  try{materialize(nextOwner,after,statusImages);}
  catch(error){
    if(error.code!=='fileSize')return '';
    try{materialize(owner,before,statusImages);}
    catch(previous){
      // A valid single-part draft must stay within the same byte limit.
      if(previous.code!=='incomplete')return '';
    }
    return error.message;
  }
  return '';
}

export async function classStatus(owner,state,signal){
  const images=new Map();
  const {reason}=await classData(owner,state,images,signal,statusImages);
  signal?.throwIfAborted();
  statusImages=images;
  return reason;
}

export async function downloadClass(owner,state,download){
  const topic=owner.topic;
  const {data,reason}=await classData(owner,state,new Map());
  const extension=reason?'whitescroll-recovery.json':'whitescroll.json';
  download(new Blob([data],{type:'application/json'}),extension,topic);
  return reason;
}

export function pngBlob(png){
  const base64=png.slice(png.indexOf(',')+1);
  let bytes;
  if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(base64);
  else{
    const raw=atob(base64);
    bytes=new Uint8Array(raw.length);
    for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
  }
  return new Blob([bytes],{type:'image/png'});
}

export async function decodePng(png){
  // Image.decode() can succeed on a PNG with no usable pixel data.
  try{
    const bitmap=await createImageBitmap(pngBlob(png));
    bitmap.close();
  }catch{throw Error('Invalid PNG illustration.');}
}

export function classPicker(onImport){
  const library=$('resourceLibrary'),file=$('classFile'),review=$('importReview');
  const confirm=$('confirmImport'),status=$('importStatus');
  let candidate,canOpen,temporary,read=0;

  function reset(){
    ++read;
    candidate=null;
    canOpen=temporary=false;
    confirm.textContent='Import copy';
    confirm.disabled=true;
    $('importTopic').textContent='';
    $('importDetails').textContent='';
    status.textContent='';
  }
  function error(message){
    status.textContent=message;
    status.classList.add('importError');
  }
  function cancel(){
    reset();
    review.close();
  }
  const back=$('cancelImport');
  review.oncancel=e=>{e.preventDefault();cancel();};
  back.onclick=cancel;
  $('importClass').onclick=e=>{
    e.stopPropagation();
    file.value='';
    file.click();
  };
  file.onchange=async()=>{
    const selected=file.files[0];
    if(!selected||!library.open||review.open)return;
    reset();
    const ticket=read;
    status.classList.remove('importError');
    status.textContent='Checking class file…';
    review.showModal();
    try{
      if(selected.size>RECOVERY_FILE_LIMIT)throw Error('Choose a class file up to 2 MiB or a recovery or draft file up to 16 MiB.');
      const text=await selected.text();
      if(ticket!==read)return;
      const {owner,recovery,draft,reason,warning}=reviewClass(text,selected.size);
      for(const page of owner.state.pages)for(const o of page.objects){
        if(!o.krea)continue;
        await decodePng(o.krea.png);
        decoded.set(o.krea,o.krea.png);
        if(ticket!==read)return;
      }
      const count=owner.state.pages.length;
      $('importTopic').textContent=owner.topic;
      $('importDetails').textContent=(draft?'Editable draft · ':recovery?'Recovery file · ':'')+owner.level+' · '+count+(count===1?' section':' sections');
      status.textContent=[
        'This adds a separate, editable copy to your library. Your current class stays here.',
        reason&&reason+' Export will use a .whitescroll-recovery.json file.',
        warning
      ].filter(Boolean).join(' ');
      candidate=owner;
      canOpen=recovery||!!reason;
      confirm.disabled=false;
      confirm.focus();
    }catch(err){
      if(ticket===read)error(err.message);
    }
  };
  confirm.onclick=async()=>{
    if(!candidate||confirm.disabled)return;
    const ticket=read;
    confirm.disabled=true;
    try{
      await onImport(candidate,temporary,()=>review.open&&ticket===read);
      if(ticket!==read)return;
      cancel();
      library.close();
      library.querySelector('.resources').replaceChildren();
    }catch(err){
      if(ticket!==read)return;
      if(err.code==='quota'&&canOpen){
        temporary=true;
        confirm.textContent='Open in this tab';
        error('Browser storage is full. Keep the file. You can open this copy here and export edits while the browser retries saving.');
      }else error(err.message);
    }
    finally{if(ticket===read)confirm.disabled=!candidate;}
  };
}

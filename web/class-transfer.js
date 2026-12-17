import {CLASS_FILE_LIMIT, decodeClass, encodeClass} from './class-file.js';
import {imageURL} from './krea.js';
import {apiFetch} from './runtime.js';

const $=id=>document.getElementById(id);

async function raster(id){
  const url=imageURL(id);
  if(!url)throw Error('Invalid local illustration.');
  const response=await apiFetch(url);
  if(!response.ok)throw Error('An illustration is missing from the local library.');
  // Copy visible pixels only, dropping any metadata in the source PNG.
  const bitmap=await createImageBitmap(await response.blob());
  try{
    const canvas=document.createElement('canvas');
    canvas.width=bitmap.width;
    canvas.height=bitmap.height;
    canvas.getContext('2d').drawImage(bitmap,0,0);
    return canvas.toDataURL('image/png');
  }finally{bitmap.close();}
}

export async function downloadClass(owner,state,download){
  // The library ships one completed volcano example and an optional
  // ten-section generation plan. Only the actual example is portable.
  const snapshot={...owner};
  if(owner.volcanic&&owner.completed===1){
    delete snapshot.outline;
    delete snapshot.slideCount;
  }
  const pages=state.pages.map(p=>({...p,objects:p.objects.slice()}));
  let bytes=0;
  for(const page of pages)for(const [index,o] of page.objects.entries()){
    if(!o.krea?.id)continue;
    const png=await raster(o.krea.id);
    bytes+=png.length;
    if(bytes>CLASS_FILE_LIMIT)throw Error('Images exceed the 2 MiB class limit.');
    page.objects[index]={...o,krea:{png}};
  }
  const data=encodeClass(snapshot,{...state,pages});
  download(new Blob([data],{type:'application/json'}),'whitescroll.json',snapshot.topic);
}

export function classPicker(onImport){
  const library=$('resourceLibrary'),file=$('classFile'),review=$('importReview');
  const confirm=$('confirmImport'),status=$('importStatus');
  let candidate,read=0;

  function reset(){
    ++read;
    candidate=null;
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
  review.oncancel=e=>{e.preventDefault();cancel();};
  $('cancelImport').onclick=cancel;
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
      if(selected.size>CLASS_FILE_LIMIT)throw Error('Choose a class file up to '+CLASS_FILE_LIMIT/1048576+' MiB.');
      const text=await selected.text();
      if(ticket!==read)return;
      const owner=decodeClass(text);
      for(const page of owner.state.pages)for(const o of page.objects){
        if(!o.krea)continue;
        // Image.decode() can succeed on a PNG with no usable pixel data.
        try{
          const raw=atob(o.krea.png.split(',')[1]);
          const bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));
          const bitmap=await createImageBitmap(new Blob([bytes],{type:'image/png'}));
          bitmap.close();
        }catch{throw Error('Invalid PNG illustration.');}
        if(ticket!==read)return;
      }
      const count=owner.state.pages.length;
      $('importTopic').textContent=owner.topic;
      $('importDetails').textContent=owner.level+' · '+count+(count===1?' section':' sections');
      status.textContent='This adds a separate, editable copy to your library. Your current class stays here.';
      candidate=owner;
      confirm.disabled=false;
      confirm.focus();
    }catch(err){
      if(ticket===read)error(err.message);
    }
  };
  confirm.onclick=async()=>{
    if(!candidate)return;
    const ticket=read;
    confirm.disabled=true;
    try{
      await onImport(candidate,()=>review.open&&ticket===read);
      if(ticket!==read)return;
      cancel();
      library.close();
      library.querySelector('.resources').replaceChildren();
    }catch(err){
      if(ticket!==read)return;
      confirm.disabled=false;
      error('Class not imported. '+err.message);
    }
  };
}

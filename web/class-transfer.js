import {CLASS_FILE_LIMIT, decodeClass, encodeClass} from './class-file.js';

const $=id=>document.getElementById(id);

export function downloadClass(owner,state,download){
  const data=encodeClass(owner,state);
  download(new Blob([data],{type:'application/json'}),'whitescroll.json',owner.topic);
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
  confirm.onclick=()=>{
    if(!candidate)return;
    try{
      onImport(candidate);
      cancel();
      library.close();
      library.querySelector('.resources').replaceChildren();
    }catch(err){error(err.message);}
  };
}

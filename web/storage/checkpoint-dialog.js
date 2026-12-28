import {checkpointProblem,checkpointText,clearVersions,readVersion,versionsFor} from './checkpoints.js';
import {checkedVersion} from './shelf.js';
import {draftOutline} from './class-file.js';
import {scoped_partition} from './guard-rules.js';

// A generated prefix can be continued only when the visible lessons have
// exactly their original contiguous ordinals. Never inherit a later quiz,
// chat exchange, heading or study on the new branch.
export function throughSlide(owner,state){
  const slide=state.pages[state.index]?.lesson?.index;
  if(!Number.isInteger(slide)||slide<0||!Number.isInteger(owner.completed)||slide+1>=owner.completed)return;
  const pages=state.pages.slice(0,state.index+1);
  const ids=pages.map(p=>p.id);
  const all=state.pages.map(p=>p.id);
  if(!all.every(id=>typeof id==='string'&&id)||!scoped_partition(all,ids,all.slice(ids.length)))return;
  const next={...owner,completed:slide+1,outline:owner.outline?.slice(0,slide+1),offset:0,resumedDraft:true,
    history:owner.history.filter(h=>ids.includes(h.pageId)),state:{...state,pages}};
  const outline=draftOutline(next,next.state);
  if(!outline)return;
  next.outline=outline;
  return next;
}

export function checkpointDialog({book,state,transaction,teacher,busy,render,toast}){
  const get=id=>document.getElementById(id);
  const dialog=get('checkpointDialog'),list=get('checkpointList'),info=get('checkpointInfo');
  const launch=get('checkpoints'),cut=get('checkpointCut'),clear=get('checkpointClear');
  const label='Checkpoints';
  let owner,baseline,index,prefix,loading=false;
  const valid=()=>dialog.open&&book()===owner&&index===state().index&&
    !busy()&&!teacher.generating()&&baseline===checkpointText(owner,state());

  function status(text){
    info.textContent=text;
    info.hidden=!text;
  }
  function warning(){
    const error=checkpointProblem();
    launch.title=error||label;
    launch.classList.toggle('cacheWarning',!!error);
  }
  window.addEventListener('checkpointfailure',warning);
  warning();

  function show({hash,items}){
    list.replaceChildren();
    for(const entry of items){
      const active=entry.hash===hash;
      const row=document.createElement('li');
      const summary=document.createElement('div'),name=document.createElement('strong');
      name.textContent=entry.title;
      const detail=document.createElement('small');
      const progress=entry.slideCount?entry.completed+' of '+entry.slideCount+' slides · ':'';
      detail.textContent=progress+'Page '+(entry.index+1)+' · '+entry.objects+
        (entry.objects===1?' object':' objects')+(entry.change?' · '+entry.change:'');
      const stamp=document.createElement('small');
      stamp.textContent=new Date(entry.time).toLocaleString()+' · '+entry.hash.slice(0,10);
      stamp.title=entry.hash;
      const button=document.createElement('button');
      button.type='button';
      button.textContent=active?'Current':'Restore';
      button.disabled=active;
      if(active)row.setAttribute('aria-current','true');
      else button.onclick=()=>act(async()=>replace(await readVersion(owner.id,entry.hash)));
      summary.append(name,detail,stamp);
      row.append(summary,button);
      list.append(row);
    }
    clear.disabled=items.length<2&&!checkpointProblem();
    cut.hidden=!prefix;
    if(prefix)cut.textContent='Keep through slide '+prefix.completed;
    status(checkpointProblem());
  }

  async function act(work){
    if(loading)return;
    loading=true;
    dialog.setAttribute('aria-busy','true');
    get('checkpointActions').disabled=true;
    try{await work();}
    catch(error){status(checkpointProblem()||error.message);}
    finally{
      loading=false;
      dialog.removeAttribute('aria-busy');
      get('checkpointActions').disabled=false;
      warning();
    }
  }

  async function replace(snapshot){
    const next=checkedVersion(snapshot);
    if(next.id!==owner.id)throw Error('The checkpoint belongs to another class.');
    for(const page of next.state.pages)render(page);
    const ok=await transaction(()=>{
      if(!valid())return false;
      teacher.restoreVersion(next);
      return true;
    },{dialog,confirmed:valid});
    if(!ok)throw Error('The class changed or could not be saved. Reopen Checkpoints.');
    dialog.close();
    toast(next.completed<next.slideCount?'Restored. Edit the board, then choose Resume.':'Checkpoint restored.');
  }

  launch.onclick=()=>{
    if(loading||busy()||teacher.generating())return toast('Pause generation and finish the current edit first.');
    owner=book();
    baseline=checkpointText(owner,state());
    index=state().index;
    prefix=throughSlide(owner,state());
    cut.hidden=true;
    clear.disabled=false;
    list.replaceChildren();
    status('Loading checkpoints…');
    dialog.showModal();
    act(async()=>{
      const data=await transaction(()=>versionsFor(owner),{dialog,confirmed:valid});
      if(!data||!valid())throw Error('Save the current class before opening checkpoints.');
      show(data);
    });
  };
  get('checkpointClose').onclick=()=>dialog.close();
  cut.onclick=()=>act(async()=>{
    if(!valid()||!prefix)throw Error('Reopen Checkpoints for the current page.');
    if(confirm('Keep pages through the selected slide? Later pages stay available in Checkpoints.'))
      await replace(prefix);
  });
  clear.onclick=()=>act(async()=>{
    if(!valid()||!confirm('Permanently clear checkpoints for this class? The current class stays saved.'))return;
    const ok=await transaction(async()=>{
      await clearVersions(owner.id);
      return versionsFor(owner);
    },{dialog,confirmed:valid});
    if(ok)show(ok);
    else status('Check the current class and reopen Checkpoints.');
  });
}

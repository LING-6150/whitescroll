import {demo} from '../shared/runtime.js';
import {art, bounds, diagram, escape as esc, starter} from '../board/scene.js';
import {icon} from '../shared/icons.js';
import {gallery,imageURL} from '../models/krea.js';
import {inclineDemoTitle} from '../lessons/classroom.js';

export function library({shelf,layouts,markup,onPick,onRemove}){
  const dialog=document.getElementById('resourceLibrary');
  const list=dialog.querySelector('.resources');
  const search=dialog.querySelector('input'),filter=dialog.querySelector('select');
  const openResources=document.getElementById('resources'),back=document.getElementById('backToClasses');
  const heading=document.getElementById('libraryName'),actions=document.getElementById('resourceActions');
  const removal=document.getElementById('removeClassDialog'),confirmRemove=document.getElementById('confirmRemove');
  const groups=[...new Set(Object.values(art).map(a=>a.group))].sort();
  for(const name of [...(demo?[]:['Generated images']),'Templates','Illustrations',...groups])filter.add(new Option(name,name));

  function preview(objects){
    const {x,y,w,h}=bounds(objects);
    return '<svg aria-hidden="true" viewBox="'+[x-12,y-12,w+24,h+24].join(' ')+'">'+markup(objects)+'</svg>';
  }
  const tile=(id,label,content,keywords='')=>'<button data-choice="'+id+'" data-search="'+
    esc((label+' '+keywords).toLowerCase())+'">'+content+'<span>'+esc(label)+'</span></button>';
  function group(name,kind,items){
    return '<section data-group="'+esc(name)+'" class="'+kind+'"><h3>'+esc(name)+'</h3><div>'+
      items.join('')+'</div></section>';
  }
  let catalog;
  function resources(){
    if(catalog)return catalog;
    const templates=[tile('starter','Photosynthesis',preview(starter()),'plant light 光合作用')];
    for(const [id,entry] of Object.entries(layouts)){
      const plan={...entry.example,layout:id};
      templates.push(tile(id,entry.name,preview(diagram(plan)),[id,plan.title,entry.description].join(' ')));
    }
    catalog=group('Templates','templates',templates);
    for(const name of groups){
      const items=Object.entries(art).filter(([,a])=>a.group===name).map(([id,a])=>
        tile(id,a.name,'<svg aria-hidden="true" viewBox="0 0 '+a.w+' '+a.h+'">'+a.svg+'</svg>',a.tags.join(' ')));
      catalog+=group(name,'illustrations',items);
    }
    return catalog;
  }
  function showMatches(){
    const query=search.value.trim().toLowerCase(),kind=filter.value;
    let count=0;
    for(const section of list.querySelectorAll('section')){
      const name=section.dataset.group;
      const include=!kind||kind===name||(kind==='Illustrations'&&section.classList.contains('illustrations'));
      let hits=0;
      for(const entry of section.querySelectorAll('[data-search]')){
        entry.hidden=!include||!(name.toLowerCase()+' '+entry.dataset.search).includes(query);
        if(!entry.hidden)hits++;
      }
      section.hidden=!hits;
      count+=hits;
    }
    list.querySelector('p').hidden=Boolean(count);
    list.scrollTop=0;
  }
  search.oninput=filter.onchange=showMatches;

  function setView(view,query=''){
    const inResources=view==='resources';
    heading.textContent=inResources?'Resources':'Class library';
    openResources.hidden=inResources;
    document.getElementById('importClass').hidden=inResources;
    for(const control of [back,filter,actions])control.hidden=!inResources;
    if(demo)actions.hidden=true;
    search.placeholder=inResources?'Search resources':'Search classes';
    search.setAttribute('aria-label',search.placeholder);
    search.value=query;
    filter.value='';
    search.parentElement.hidden=!inResources&&shelf.books.length===1;
    list.scrollTop=0;
  }

  function showClasses(query=''){
    setView('classes',query);
    const classes=[];
    for(let i=shelf.books.length-1;i>=0;i--){
      if(i===shelf.active)continue;
      const {topic,level,state,recovered}=shelf.books[i];
      const section=state.pages[state.index].name;
      const detail=(recovered?'Recovered copy · ':'')+level+' · Section '+(state.index+1)+' of '+state.pages.length;
      classes.push('<div class="bookRow" data-search="'+esc((topic+' '+section).toLowerCase())+'">'+
        '<button data-choice="book'+i+'">'+icon('cap')+'<span><strong>'+esc(topic)+'</strong><small>'+esc(detail)+
        (section===topic?'':' · '+esc(section))+'</small></span>'+icon('right',16)+'</button>'+
        '<button data-remove="'+i+'" title="Remove class" aria-label="Remove class '+esc(topic)+'">'+
        icon('trash',18)+'</button></div>');
    }
    list.innerHTML=classes.length?
      '<section class="books" data-group=""><div>'+classes.join('')+'</div></section>'+
      '<p role="status" hidden>No matching classes.</p>':
      '<p role="status">No past classes yet. When you start another class, you can return to this one here.</p>';
    if(query)showMatches();
  }

  let removalTicket=0;
  function askToRemove(button){
    const ticket=++removalTicket;
    const confirmed=()=>removal.open&&ticket===removalTicket;
    confirmRemove.disabled=false;
    const owner=shelf.books[Number(button.dataset.remove)];
    const error=document.getElementById('removeError');
    error.hidden=true;
    document.getElementById('removeTopic').textContent=owner.topic;
    confirmRemove.onclick=async()=>{
      confirmRemove.disabled=true;
      let removed;
      try{removed=await onRemove(owner,confirmed);}
      finally{if(confirmed())confirmRemove.disabled=false;}
      if(!confirmed())return;
      if(!removed){
        error.hidden=false;
        return;

      }
      const rows=()=>Array.from(list.querySelectorAll('.bookRow:not([hidden])'));
      const index=rows().indexOf(button.closest('.bookRow'));
      const top=list.scrollTop;
      removal.close();
      showClasses(search.value);
      list.scrollTop=top;
      const remaining=rows();
      const next=remaining[index]||remaining.at(-1);
      (next?.querySelector('[data-choice]')||openResources).focus();
    };
    removal.showModal();
  }
  removal.onclose=()=>{if(!removal.open)confirmRemove.onclick=null;};

  let classQuery;
  dialog.onclick=e=>{
    const button=e.target.closest('button');
    if(!button)return;
    if(button.hasAttribute('data-remove'))return askToRemove(button);
    if(button===openResources){
      classQuery=search.value;
      showResources();
      return back.focus();
    }
    if(button===back){
      showClasses(classQuery);
      return openResources.focus();
    }
    dialog.close();
    list.replaceChildren();
    if(button.dataset.choice)onPick(button.dataset.choice);
  };
  dialog.oncancel=()=>list.replaceChildren();
  async function showResources(){
    setView('resources');
    const samples=[tile('inclineDemo',inclineDemoTitle,icon('play',18),
      'guided sample offline friction incline 斜面 摩擦力 物理 示例'),
      tile('completeSquare','Complete the square',icon('play',18),
      'algebra quadratic equation derivation graph parabola vertex handwriting offline 配方法 二次函数 公式 推导 抛物线 顶点 手写 圈选'),
      tile('inclineLesson','Friction on a ramp',icon('arrow',18),
      'Lean physics calculator incline wooden block gravity acceleration 斜面 摩擦力 物理 木块')];
    if(!demo&&!shelf.books.some(b=>b.volcanic))
      samples.push(tile('volcanicLesson','How volcanoes build islands',icon('spark',18),'Krea2 Qwen'));
    const sample=group('Sample classes','samples',samples);
    list.innerHTML=sample+resources()+
      '<p role="status" hidden>No matches. Try another subject or choose All resources.</p>';
    if(demo)return;
    const templates=list.querySelector('.templates');
    try{
      const ids=await gallery();
      if(!ids.length||!templates.isConnected)return;
      const pictures=ids.map(id=>tile('png-'+id,shelf.imageNames?.[id]||'Image · '+id.slice(0,6),
        '<img loading="lazy" alt="" width="126" height="126" src="'+imageURL(id)+'">'));
      templates.insertAdjacentHTML('beforebegin',group('Generated images','pictures',pictures));
      showMatches();
    }catch{/* Bundled resources still work without the renderer. */}
  }
  return ()=>{
    showClasses();
    dialog.showModal();
  };
}

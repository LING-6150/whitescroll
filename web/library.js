import {art, bounds, diagram, escape as esc, starter} from './scene.js';
import {icon} from './icons.js';
import {gallery,imageURL} from './krea.js';

export function library({shelf,layouts,markup,onPick}){
  const dialog=document.getElementById('resourceLibrary');
  const list=dialog.querySelector('.resources');
  const search=dialog.querySelector('input'),filter=dialog.querySelector('select');
  const groups=[...new Set(Object.values(art).map(a=>a.group))].sort();
  for(const name of ['Classes','Krea2','Templates','Illustrations',...groups])filter.add(new Option(name,name));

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
      for(const entry of section.querySelectorAll('button')){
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
  dialog.onclick=e=>{
    const button=e.target.closest('button');
    if(!button)return;
    dialog.close();
    list.replaceChildren();
    if(button.dataset.choice)onPick(button.dataset.choice);
  };
  dialog.oncancel=()=>list.replaceChildren();
  return async ()=>{
    const classes=shelf.books.map((b,i)=>tile('book'+i,b.topic,icon(i===shelf.active?'check':'cap',18)));
    if(!shelf.books.some(b=>b.volcanic)){
      classes.push(tile('volcanicLesson','How volcanoes build islands · Sample',icon('spark',18),'Krea2 Qwen'));
    }
    list.innerHTML=group('Classes','books',classes)+resources()+
      '<p role="status" hidden>No matches. Try another subject or choose All resources.</p>';
    search.value=filter.value='';
    dialog.showModal();
    list.scrollTop=0;
    const first=list.firstElementChild;
    try{
      const ids=await gallery();
      if(!ids.length||!first.isConnected)return;
      const pictures=ids.map(id=>tile('png-'+id,shelf.imageNames?.[id]||'Krea2 · '+id.slice(0,6),
        '<img loading="lazy" alt="" width="126" height="126" src="'+imageURL(id)+'">'));
      first.insertAdjacentHTML('afterend',group('Krea2','pictures',pictures));
      showMatches();
    }catch{/* Classes and bundled illustrations still work without the renderer. */}
  };
}

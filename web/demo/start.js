// The first screen of the static demo. One sentence and one figure share the
// same values, so changing either redraws both. Nothing here calls a model.
import {makeScenes,minus} from './start-figures.js';

const data=JSON.parse(document.getElementById('figures').textContent);
const $=selector=>document.querySelector(selector),$$=selector=>[...document.querySelectorAll(selector)];
const stage=$('.view'),sentence=$('.sentence'),figure=$('.figure'),facts=$('.facts'),say=$('.say'),
  message=$('.message'),call=$('.call'),callButton=$('#showCall'),links=$('.links'),own=$('.own'),tabs=$('.scenes');
const narrow=matchMedia('(max-width:820px)'),short=matchMedia('(max-height:500px) and (min-width:560px)'),
  still=matchMedia('(prefers-reduced-motion:reduce)');
const clamp=(n,low,high)=>Math.min(high,Math.max(low,n));
const scenes=makeScenes(data);
const view={narrow:false,width:0,hint:true,guess:null,edge:null,before:null,changed:null,why:false};
const touched=new Set(); // scenes the visitor has already changed
let name='eclipse',notice='',showCall=false,writing=false,wasDrawn=true;
const scene=()=>scenes[name];
const isDrawn=(id=name,state=scenes[id].state)=>scenes[id].drawn?.(state)??true;

/* Sentences. Each container names its scene in data-of. */
function writeSentence(host,id=host.dataset.of){
  host.dataset.of=id;
  const {words,vars,state}=scenes[id];
  host.innerHTML=words(state).map(word=>{
    if(typeof word==='string')return word;
    const spec=vars[word.v];
    if(spec.flip)return `<button class="word" data-value="${word.v}">${word.t}</button>`;
    return `<button class="word" role="slider" data-value="${word.v}" aria-label="${spec.label}" aria-valuemin="${spec.list[0]}" aria-valuemax="${spec.list.at(-1)}">${word.t}</button>`;
  }).join('');
  updateWords(host);
}
// Update words in place so a drag or keyboard focus survives each change.
function updateWords(host=sentence){
  const {words,vars,state}=scenes[host.dataset.of],parts=words(state),buttons=[...host.querySelectorAll('.word')];
  let next=0;
  parts.forEach((part,i)=>{
    if(typeof part==='string'){
      const node=buttons[next]?.previousSibling;
      if(node?.nodeType===3&&!part.includes('<')&&parts[i+1]?.v)node.textContent=part;
      return;
    }
    const button=buttons[next++],text=String(part.t);
    if(!button.querySelector('input')&&button.textContent!==text){
      button.textContent=text;
      flash(button);
    }
    if(button.getAttribute('role')==='slider'){
      button.setAttribute('aria-valuenow',state[part.v]);
      button.setAttribute('aria-valuetext',text);
    }else button.setAttribute('aria-label',`${vars[part.v].label}: ${text}. Press to reverse`);
  });
}
// A word darkens for a moment whenever its value moves, wherever the change came from.
function flash(button){
  button.classList.add('changed');
  clearTimeout(button.timer);
  button.timer=setTimeout(()=>button.classList.remove('changed'),350);
}

/* Drawing */
let linked=null; // the value whose handle is lit up in the figure
function lightHandles(){
  for(const [handle,values] of Object.entries(scene().links))
    figure.querySelector(`[data-handle="${handle}"]`)?.classList.toggle('linked',values.includes(linked));
}
function draw(){
  const {state,shape}=scene(),wide=shape==='wide',drawn=isDrawn();
  view.narrow=narrow.matches&&!short.matches;
  view.hint=!touched.has(name);
  view.edge=drawn?null:scene().edge?.(state,view.changed==='k'?['k','r']:['r','k'])??null;
  stage.className='view '+shape;
  facts.hidden=!scene().facts;
  if(!facts.hidden){
    facts.className='facts'+(name==='parabola'?' equations':'');
    facts.innerHTML=scene().facts(state);
  }
  // Keep the sentence, figure and tabs together on the first screen.
  const top=sentence.getBoundingClientRect().bottom+scrollY,below=facts.hidden?0:facts.offsetHeight;
  const small=innerHeight<700;
  const room=short.matches?Math.max(150,innerHeight-116):view.narrow?
    // Leave space for the facts, the explanation and the fixed tabs.
    Math.max(200,Math.min(innerHeight*(wide?.58:.44),innerHeight-top-below-(name==='eclipse'?small?174:198:wide?small?126:172:small?132:176))):
    Math.max(250,Math.min(innerHeight*(wide?.6:.525),innerHeight-top-(name==='eclipse'?198:wide?162:180)));
  view.width=figure.clientWidth||900;
  const [,,across,down]=scene().svg(state,view).box;
  view.width=Math.min(view.width,room*across/down);
  const {box,body,label}=scene().svg(state,view);
  figure.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${box.join(' ')}" role="img" aria-label="${label}" style="width:${view.width.toFixed(1)}px;margin:0 auto">${body}</svg>`;
  // Dim the light once, as the case stops working. Later redraws stay dim.
  figure.classList.toggle('lost',!drawn&&wasDrawn);
  wasDrawn=drawn;
  lightHandles();
  for(const word of sentence.querySelectorAll('.word'))
    word.classList.toggle('cause',!drawn&&word.dataset.value===(view.changed??view.edge?.v));
  say.classList.toggle('refused',!drawn);
  message.innerHTML=notice||scene().say(state,view);
  $('#saveFigure').disabled=!drawn;
  // The whiteboard has no eclipse lesson, so it opens as usual from there.
  const taught=name!=='eclipse',lesson=$('#lesson'),board=$('#openBoard');
  lesson.hidden=!taught;
  lesson.href=board.href='board.html'+(taught?'#'+name:'');
  board.textContent=taught?`Open the ${name} lesson`:'Open the whiteboard';
  for(const row of $$('[data-lesson]'))row.classList.toggle('here',row.dataset.lesson===name);
  const {tool}=scene().call(state);
  call.hidden=!showCall;
  callButton.setAttribute('aria-expanded',showCall);
  callButton.textContent=(showCall?'Hide ':'Show ')+(view.narrow?'':'the ')+(tool&&tool!=='ramp_inputs'?view.narrow?'call':'tool call':'input');
  if(showCall)writeCall();
}
function writeCall(){
  const {tool='',input,keys,note}=scene().call(scene().state);
  let json=JSON.stringify(input,null,1).replace(/\n\s*/g,' ');
  for(const key of keys)
    json=json.replace(new RegExp(`"${key}": ("[^"]*"|\\[[^\\]]*\\]|[^,} ]+)`),(_,value)=>`"${key}": <mark>${value}</mark>`);
  call.innerHTML=`${tool} ${json}\n<span>${note??'In the full app a model writes this call from your sentence. Here the marked words fill it in.'}</span>`;
}

/* State and links */
let saving;
const link=()=>'#'+[name,...Object.values(scene().state)].join('/');
function saveLink(now){
  clearTimeout(saving);
  const save=()=>history.replaceState(null,'',link());
  if(now)save();
  else saving=setTimeout(save,200);
}
function change(next,host=sentence){
  const id=host.dataset.of;
  Object.assign(scenes[id].state,next);
  notice='';
  updateWords(host);
  if(host!==sentence)return;
  draw();saveLink();
}
// Remember where a gesture started, to explain and undo what it changed.
function begin(value){
  if(isDrawn())view.before={...scene().state};
  if(value)view.changed=value;
}
function select(tab){
  for(const button of tabs.children)button.setAttribute('aria-selected',button.dataset.scene===tab);
}
function open(next,state){
  stopIntro();
  const same=name===next&&!writing;
  name=next;notice='';linked=null;writing=false;
  view.guess=view.before=view.changed=null;view.why=false;wasDrawn=true;
  Object.assign(scene().state,state);
  select(name);
  stage.hidden=links.hidden=sentence.hidden=false;own.hidden=true;
  writeSentence(sentence,name);
  if(!isDrawn())wasDrawn=false;
  draw();saveLink();
  if(same)return;
  for(const node of [sentence,figure,facts]){
    node.classList.remove('swap');
    void node.offsetWidth;
    node.classList.add('swap');
  }
}
// A link names a scene and may give its values. Ignore values the page lacks.
function openLink(){
  const [next,...values]=location.hash.slice(1).split('/');
  if(!Object.hasOwn(scenes,next))return false;
  const {state,vars}=scenes[next],keys=Object.keys(state),shared={};
  if(values.length&&values.length!==keys.length)return false;
  for(const [i,value] of values.entries()){
    const {flip,list}=vars[keys[i]];
    shared[keys[i]]=flip?value:Number(value);
    if(!(flip??list).includes(shared[keys[i]]))return false;
  }
  open(next,shared);
  return true;
}
// Section links scroll without replacing the figure's own address, so Back and Copy link keep it.
document.addEventListener('click',event=>{
  const anchor=event.target.closest('a[href^="#"]');
  if(!anchor||event.metaKey||event.ctrlKey||event.shiftKey)return;
  event.preventDefault();
  const target=anchor.hash?$(anchor.hash):document.body;
  target.scrollIntoView();
  if(anchor.hash)target.querySelector('h2').focus({preventScroll:true});
});

/* A word: drag it, use arrow keys, or click it and type. */
const hostOf=word=>word.closest('[data-of]');
function wordEvents(area){
  area.addEventListener('pointerdown',event=>{
    const word=event.target.closest('.word');
    if(!word||word.querySelector('input')||!event.isPrimary||event.button)return;
    stopIntro();
    view.guess=null;
    const host=hostOf(word),id=word.dataset.value,{vars,state}=scenes[host.dataset.of],{flip,list,px}=vars[id];
    if(host===sentence)begin(id);
    if(flip)return;
    const x=event.clientX,from=list.indexOf(state[id]);
    let moved=false;
    word.setPointerCapture(event.pointerId);
    word.classList.add('active');
    word.onpointermove=({clientX})=>{
      if(Math.abs(clientX-x)>4)moved=true;
      const value=list[clamp(from+Math.round((clientX-x)/px),0,list.length-1)];
      if(!moved||value===state[id])return;
      touched.add(host.dataset.of);
      change({[id]:value},host);
    };
    word.onpointerup=word.onpointercancel=({type})=>{
      word.onpointermove=word.onpointerup=word.onpointercancel=null;
      word.classList.remove('active');
      if(!moved&&type==='pointerup')typeValue(word);
    };
  });
  area.addEventListener('click',event=>{
    const word=event.target.closest('.word');
    if(!word)return;
    const host=hostOf(word),id=word.dataset.value,{vars,state}=scenes[host.dataset.of],{flip}=vars[id];
    if(flip){
      view.guess=null;
      touched.add(host.dataset.of);
      change({[id]:flip.find(value=>value!==state[id])},host);
    }else if(!event.detail&&!word.querySelector('input'))typeValue(word); // Enter or a screen reader
  });
  area.addEventListener('keydown',event=>{
    const word=event.target.closest('.word');
    if(!word||event.target.tagName==='INPUT')return;
    const host=hostOf(word),id=word.dataset.value,{vars,state}=scenes[host.dataset.of],{flip,list}=vars[id];
    const by={ArrowRight:1,ArrowUp:1,ArrowLeft:-1,ArrowDown:-1,PageUp:10,PageDown:-10,Home:-Infinity,End:Infinity}[event.key];
    if(flip||!by)return;
    event.preventDefault();
    stopIntro();
    view.guess=null;
    if(host===sentence&&view.changed!==id)begin(id);
    touched.add(host.dataset.of);
    change({[id]:list[clamp(list.indexOf(state[id])+by,0,list.length-1)]},host);
  });
}
wordEvents(sentence);wordEvents(own);
function typeValue(word){
  const host=hostOf(word),id=word.dataset.value,{vars,state}=scenes[host.dataset.of];
  const {label,list,digits,unit=''}=vars[id],before=state[id];
  word.innerHTML=`<input inputmode="${list[0]<0?'text':'decimal'}" enterkeyhint="done" aria-label="${label}" value="${digits?before.toFixed(digits):before}">`;
  const input=word.firstChild;
  input.focus();input.select();
  let done=false;
  const finish=keep=>{
    if(done)return;
    done=true;
    const raw=input.value.trim().replace('−','-').replace(',','.'),typed=Number(raw);
    word.textContent='';
    if(!keep||raw===''||!Number.isFinite(typed))return updateWords(host);
    const value=list.reduce((best,entry)=>Math.abs(entry-typed)<Math.abs(best-typed)?entry:best);
    touched.add(host.dataset.of);
    change({[id]:value},host);
    if(value===typed)return;
    const near=`<p>This page has saved figures for ${label.toLowerCase()} from <b>${minus(list[0])}</b> to <b>${minus(list.at(-1))}</b>${unit}. Using the closest, <b>${minus(value)}</b>. The full app accepts other values too.</p>`;
    if(host!==sentence)return message.innerHTML=near;
    notice=near+(isDrawn()?'':scene().say(scene().state,view));
    draw();
    notice='';
  };
  input.onblur=()=>finish(true);
  input.onkeydown=event=>{
    event.stopPropagation();
    if(event.key!=='Enter'&&event.key!=='Escape')return;
    event.preventDefault();
    finish(event.key==='Enter');
    word.focus();
  };
}
// Pointing at a word lights up the part of the figure it controls.
for(const type of ['pointerover','focusin'])sentence.addEventListener(type,event=>{
  linked=event.target.closest('.word')?.dataset.value??null;
  lightHandles();
});
for(const type of ['pointerleave','focusout'])sentence.addEventListener(type,()=>{linked=null;lightHandles();});

/* The figure: drag anything marked yellow. */
const handleAt=event=>event.target.closest?.('[data-handle]')?.dataset.handle;
const pointIn=event=>new DOMPoint(event.clientX,event.clientY).matrixTransform(figure.firstChild.getScreenCTM().inverse());
// Some mobile browsers ignore touch-action inside an SVG and would scroll the page.
figure.addEventListener('touchstart',event=>{if(handleAt(event)&&event.cancelable)event.preventDefault();},{passive:false});
function lightWords(handle){
  const values=scene().links[handle]??[];
  for(const word of sentence.querySelectorAll('.word'))word.classList.toggle('linked',values.includes(word.dataset.value));
}
figure.addEventListener('pointerover',event=>{if(!figure.onpointermove)lightWords(handleAt(event));});
figure.addEventListener('pointerleave',()=>lightWords());
figure.addEventListener('pointerdown',event=>{
  const handle=handleAt(event);
  if(!handle||!event.isPrimary||event.button)return;
  event.preventDefault();
  stopIntro();
  begin(scene().links[handle]?.[0]);
  view.guess=null;notice='';
  const {x,y}=pointIn(event),start={x,y,state:{...scene().state}},offset={x:0,y:0};
  // Keep hold of the Moon where it was grabbed instead of snapping its center.
  if(handle==='moon'){
    const axis=scene().handleAxis(view);
    offset[axis]=start[axis]-(770-start.state.k);
  }
  let moved=false;
  figure.setPointerCapture(event.pointerId);
  if(handle!=='flip')figure.classList.add('dragging');
  figure.dataset.held=handle;
  figure.onpointermove=move=>{
    const p=pointIn(move);
    if(!moved&&Math.hypot(p.x-x,p.y-y)<3)return;
    moved=true;touched.add(name);
    change(scene().drag(scene().state,handle,{x:p.x-offset.x,y:p.y-offset.y},start,view));
  };
  figure.onpointerup=figure.onpointercancel=({type})=>{
    figure.onpointermove=figure.onpointerup=figure.onpointercancel=null;
    figure.classList.remove('dragging');
    delete figure.dataset.held;
    lightWords();
    if(type==='pointercancel')view.guess=null;
    const result=type==='pointerup'?scene().drop?.(scene().state,handle,view):null;
    if(result?.state)touched.add(name);
    change(result?.state??{});
    figure.querySelector(`[data-handle="${handle}"]`)?.classList.add('released');
    if(!result?.notice)return;
    notice=result.notice;
    draw();
    notice='';
  };
});
document.addEventListener('click',({target})=>{
  const way=target.closest('[data-go]')?.dataset.go;
  if(way){
    change({...(way==='edge'?view.edge.state:view.before)});
    // The button is gone after the redraw. Return focus to the word it changed.
    sentence.querySelector(`[data-value="${view.changed??'r'}"]`)?.focus({preventScroll:true});
  }
  if(target.closest('[data-why]')){
    view.why=!view.why;
    draw();
    message.querySelector('[data-why]').focus({preventScroll:true});
    if(view.why)$('#why').scrollIntoView({block:'nearest'});
  }
  if(target.closest('[data-run]'))$('#run').scrollIntoView();
});

/* One short move on arrival shows that the figure and the number are linked. */
let intro=0;
function stopIntro(){
  cancelAnimationFrame(intro);clearTimeout(intro);
  intro=0;
  figure.classList.remove('intro');
}
function startIntro(){
  if(still.matches||document.hidden)return;
  const {k}=scene().state;
  figure.classList.add('intro');
  intro=setTimeout(()=>{
    figure.classList.remove('intro');
    const began=performance.now();
    const move=now=>{
      const part=clamp((now-began)/2200,0,1),distance=k-Math.round(48*Math.sin(Math.PI*part)**2);
      if(distance!==scene().state.k){
        scene().state.k=distance;
        updateWords();draw();
      }
      intro=part<1?requestAnimationFrame(move):0;
    };
    intro=requestAnimationFrame(move);
  },1150);
}

/* Fill in your own: the same four sentences and values, with the last scene first. */
function fillIn(){
  stopIntro();
  writing=true;
  const order=[name,...Object.keys(scenes).filter(id=>id!==name)];
  own.innerHTML=order.map(id=>`<li><div data-of="${id}"></div><button data-draw="${id}">Draw this</button></li>`).join('');
  for(const host of own.querySelectorAll('[data-of]'))writeSentence(host);
  stage.hidden=call.hidden=links.hidden=sentence.hidden=true;own.hidden=false;
  select('own');
  say.classList.remove('refused');
  message.innerHTML='<p>Change any yellow word, then draw it. This page has no AI, so it knows these four kinds of question. The full app takes questions in your own words. <button data-run>See how to run it</button></p>';
}
own.addEventListener('click',({target})=>{
  const id=target.closest('[data-draw]')?.dataset.draw;
  if(id)open(id);
});

/* Tabs and actions */
tabs.onclick=({target})=>{
  const button=target.closest('button');
  if(!button)return;
  if(button.dataset.scene==='own')fillIn();
  else open(button.dataset.scene);
};
function answer(button,reply){
  button.dataset.label??=button.textContent;
  button.textContent=reply;
  button.classList.add('done');
  $('#status').textContent=reply;
  clearTimeout(button.timer);
  button.timer=setTimeout(()=>{
    button.textContent=button.dataset.label;
    button.classList.remove('done');
    $('#status').textContent='';
  },1800);
}
callButton.onclick=()=>{
  showCall=!showCall;
  draw();
  if(showCall)call.scrollIntoView({block:'nearest'});
};
$('#copyLink').onclick=async({target})=>{
  saveLink(true);
  try{await navigator.clipboard.writeText(location.href);answer(target,'Link copied');}
  catch{answer(target,'Copy it from the address bar');}
};
$('#saveFigure').onclick=({target})=>{
  const copy=figure.firstChild.cloneNode(true),anchor=document.createElement('a');
  copy.removeAttribute('style');
  for(const part of copy.querySelectorAll('.cue,[fill=transparent],[stroke=transparent]'))part.remove();
  anchor.href=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)],{type:'image/svg+xml'}));
  anchor.download=`whitescroll-${name}.svg`;
  anchor.click();
  setTimeout(()=>URL.revokeObjectURL(anchor.href),5000);
  answer(target,'SVG saved');
};
for(const button of $$('.command button'))button.onclick=async()=>{
  const code=button.previousElementSibling;
  try{await navigator.clipboard.writeText(code.textContent);answer(button,'Copied');}
  catch{getSelection().selectAllChildren(code);answer(button,'Selected');}
};
// Leave through the whiteboard link with the current figure in this page's address.
for(const anchor of $$('a[href^="board.html"]'))anchor.addEventListener('click',()=>saveLink(true));

/* Two readings and one rule. The verdicts are saved results of the shared guard. */
const outputs={'Δx':['displacement','Δx = 10 m'],v:['final velocity','v = −3 m/s']};
const picked={asked:'Δx',given:'v'};
function compare(){
  const matches=data.check.pairs[picked.asked+'/'+picked.given],[asked]=outputs[picked.asked],[given,result]=outputs[picked.given];
  $('#check').classList.toggle('mismatch',!matches);
  $('.sign').textContent=matches?'=':'≠';
  for(const button of $$('.choice button'))button.setAttribute('aria-pressed',picked[button.dataset.side]===button.dataset.output);
  $('.verdict').innerHTML=matches?`<b>Shown.</b> The question asks for ${asked} and the answer gives ${given}.`:
    `<b>Blocked.</b> <q>${data.check.message}</q> ${result} is correct arithmetic. It just isn’t the ${asked} you asked for.`;
}
for(const button of $$('.choice button'))button.onclick=()=>{
  picked[button.dataset.side]=button.dataset.output;
  compare();
};
compare();

if(!openLink()){writeSentence(sentence,name);draw();startIntro();}
addEventListener('hashchange',openLink);
let lastWidth=innerWidth;
// Mobile browsers change the height while scrolling, so follow the width only.
addEventListener('resize',()=>{
  if(innerWidth===lastWidth)return;
  lastWidth=innerWidth;
  if(!writing)draw();
});
// Safari updates these queries after the resize event, so a rotated phone needs one more draw.
for(const query of [narrow,short])query.addEventListener('change',()=>{if(!writing)draw();});
document.fonts?.ready.then(()=>{if(!writing&&!intro)draw();});

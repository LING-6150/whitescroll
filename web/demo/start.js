// The first screen of the static demo. One sentence and one figure share the
// same values, so changing either redraws both. Nothing here calls a model.
import {makeScenes,minus} from './start-figures.js';
import {rampInputs} from './ramp-sentence.js';

const data=JSON.parse(document.getElementById('figures').textContent);
const $=selector=>document.querySelector(selector),$$=selector=>[...document.querySelectorAll(selector)];
const stage=$('.view'),sentence=$('.sentence'),figure=$('.figure'),facts=$('.facts'),say=$('.say'),
  message=$('.message'),call=$('.call'),callButton=$('#showCall'),links=$('.links'),tries=$('.tries'),tabs=$('.scenes');
const narrow=matchMedia('(max-width:820px)'),still=matchMedia('(prefers-reduced-motion:reduce)');
const clamp=(n,low,high)=>Math.min(high,Math.max(low,n));
const scenes=makeScenes(data);
const view={narrow:narrow.matches,width:0,hint:true,guess:null};
let name='eclipse',notice='',showCall=false,writing=false,lastDrawn={...scenes.eclipse.state};
const scene=()=>scenes[name];

/* Drawing */
function writeSentence(){
  sentence.innerHTML=scene().words(scene().state).map(word=>{
    if(typeof word==='string')return word;
    const spec=scene().vars[word.v];
    if(spec.flip)return `<button class="word" data-value="${word.v}">${word.t}</button>`;
    return `<button class="word" role="slider" data-value="${word.v}" aria-label="${spec.label}" aria-valuemin="${spec.list[0]}" aria-valuemax="${spec.list.at(-1)}">${word.t}</button>`;
  }).join('');
  updateWords();
}
// Update words in place so a drag or keyboard focus survives each change.
function updateWords(){
  const parts=scene().words(scene().state),buttons=[...sentence.querySelectorAll('.word')];
  let next=0;
  parts.forEach((part,i)=>{
    if(typeof part==='string'){
      const node=buttons[next]?.previousSibling;
      if(node?.nodeType===3&&!part.includes('<')&&parts[i+1]?.v)node.textContent=part;
      return;
    }
    const button=buttons[next++];
    if(!button.querySelector('input'))button.textContent=part.t;
    if(button.getAttribute('role')==='slider'){
      button.setAttribute('aria-valuenow',scene().state[part.v]);
      button.setAttribute('aria-valuetext',part.t);
    }else button.setAttribute('aria-label',`${scene().vars[part.v].label}: ${part.t}. Press to reverse`);
  });
}
function draw(){
  const {state,shape}=scene(),wide=shape==='wide';
  view.narrow=narrow.matches;
  stage.className='view '+shape;
  facts.hidden=!scene().facts;
  if(!facts.hidden){
    facts.className='facts'+(name==='parabola'?' equations':'');
    facts.innerHTML=scene().facts(state);
  }
  // Keep the sentence, figure and tabs together on the first screen.
  const top=sentence.getBoundingClientRect().bottom+scrollY;
  const room=view.narrow?
    // Leave space for the facts, two lines of explanation and the fixed tabs.
    Math.max(200,Math.min(innerHeight*(wide?.5:.42),innerHeight-top-(facts.hidden?0:facts.offsetHeight)-(wide?120:136))):
    Math.max(250,Math.min(innerHeight*(wide?.6:.525),innerHeight-top-(wide?152:180)));
  view.width=figure.clientWidth||900;
  const [,,across,down]=scene().svg(state,view).box;
  view.width=Math.min(view.width,room*across/down);
  const {box,body,label}=scene().svg(state,view);
  figure.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${box.join(' ')}" role="img" aria-label="${label}" style="width:${view.width.toFixed(1)}px;margin:0 auto">${body}</svg>`;
  const drawn=scene().drawn?.(state)??true;
  if(drawn&&name==='eclipse')lastDrawn={...state};
  say.classList.toggle('refused',!drawn);
  message.innerHTML=notice||scene().say(state,view);
  $('#saveFigure').disabled=!drawn;
  call.hidden=!showCall;
  callButton.setAttribute('aria-expanded',showCall);
  callButton.textContent=(showCall?'Hide':'Show')+(scene().call(state).tool==='ramp_inputs'||!scene().call(state).tool?' the input':' the tool call');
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
function saveLink(){
  clearTimeout(saving);
  saving=setTimeout(()=>history.replaceState(null,'',link()),200);
}
function change(next){
  Object.assign(scene().state,next);
  notice='';
  updateWords();draw();saveLink();
}
function select(tab){
  for(const button of tabs.children){
    const selected=button.dataset.scene===tab;
    button.setAttribute('aria-selected',selected);
    if(!selected)continue;
    // Phones scroll the tabs sideways. Bring the open one fully into view.
    const {left,right}=button.getBoundingClientRect(),edge=20;
    tabs.scrollLeft+=Math.min(0,left-edge)+Math.max(0,right+edge-innerWidth);
  }
}
function open(next,state){
  stopIntro();
  name=next;notice='';view.guess=null;writing=false;
  Object.assign(scene().state,state);
  select(name);
  stage.hidden=links.hidden=false;tries.hidden=true;
  writeSentence();draw();saveLink();
  for(const node of [sentence,figure]){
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
  view.hint=!values.length;
  open(next,shared);
  return true;
}

/* The sentence: drag a word, use arrow keys, or click it and type. */
sentence.addEventListener('pointerdown',event=>{
  const word=event.target.closest('.word');
  if(!word||word.querySelector('input')||!event.isPrimary)return;
  stopIntro();
  view.guess=null;
  const id=word.dataset.value,{flip,list,px}=scene().vars[id];
  if(flip)return;
  const x=event.clientX,from=list.indexOf(scene().state[id]);
  let moved=false;
  word.setPointerCapture(event.pointerId);
  word.classList.add('active');
  word.onpointermove=({clientX})=>{
    if(Math.abs(clientX-x)>4)moved=true;
    const value=list[clamp(from+Math.round((clientX-x)/px),0,list.length-1)];
    if(!moved||value===scene().state[id])return;
    view.hint=false;
    change({[id]:value});
  };
  word.onpointerup=word.onpointercancel=({type})=>{
    word.onpointermove=word.onpointerup=word.onpointercancel=null;
    word.classList.remove('active');
    if(!moved&&type==='pointerup')typeValue(word,id);
  };
});
sentence.addEventListener('click',event=>{
  const word=event.target.closest('.word');
  if(!word)return;
  const id=word.dataset.value,{flip}=scene().vars[id];
  if(flip){
    view.guess=null;
    change({[id]:flip.find(value=>value!==scene().state[id])});
  }else if(!event.detail&&!word.querySelector('input'))typeValue(word,id); // Enter or a screen reader
});
sentence.addEventListener('keydown',event=>{
  const word=event.target.closest('.word');
  if(!word||event.target.tagName==='INPUT')return;
  const id=word.dataset.value,{flip,list}=scene().vars[id];
  const by={ArrowRight:1,ArrowUp:1,ArrowLeft:-1,ArrowDown:-1,PageUp:10,PageDown:-10,Home:-Infinity,End:Infinity}[event.key];
  if(flip||!by)return;
  event.preventDefault();
  stopIntro();
  view.guess=null;view.hint=false;
  change({[id]:list[clamp(list.indexOf(scene().state[id])+by,0,list.length-1)]});
});
function typeValue(word,id){
  const {label,list,digits,unit=''}=scene().vars[id],before=scene().state[id];
  word.innerHTML=`<input inputmode="${list[0]<0?'text':'decimal'}" aria-label="${label}" value="${digits?before.toFixed(digits):before}">`;
  const input=word.firstChild;
  input.focus();input.select();
  let done=false;
  const finish=keep=>{
    if(done)return;
    done=true;
    const raw=input.value.trim().replace('−','-').replace(',','.'),typed=Number(raw);
    word.textContent='';
    if(!keep||raw===''||!Number.isFinite(typed))return updateWords();
    const value=list.reduce((best,entry)=>Math.abs(entry-typed)<Math.abs(best-typed)?entry:best);
    view.hint=false;
    change({[id]:value});
    if(value===typed)return;
    notice=`<p>This page has saved figures for ${label.toLowerCase()} from <b>${minus(list[0])}</b> to <b>${minus(list.at(-1))}</b>${unit}. Showing the closest, <b>${minus(value)}</b>. The full app accepts other values too.</p>`;
    if(!(scene().drawn?.(scene().state)??true))notice+=scene().say(scene().state,view);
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

/* The figure: drag anything marked yellow. */
const pointIn=event=>new DOMPoint(event.clientX,event.clientY).matrixTransform(figure.firstChild.getScreenCTM().inverse());
figure.addEventListener('pointerdown',event=>{
  const handle=event.target.closest('[data-handle]')?.dataset.handle;
  if(!handle||!event.isPrimary)return;
  event.preventDefault();
  stopIntro();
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
  figure.onpointermove=move=>{
    const p=pointIn(move);
    if(!moved&&Math.hypot(p.x-x,p.y-y)<3)return;
    moved=true;view.hint=false;
    change(scene().drag(scene().state,handle,{x:p.x-offset.x,y:p.y-offset.y},start,view));
  };
  figure.onpointerup=figure.onpointercancel=({type})=>{
    figure.onpointermove=figure.onpointerup=figure.onpointercancel=null;
    figure.classList.remove('dragging');
    if(type==='pointercancel')view.guess=null;
    const result=type==='pointerup'?scene().drop?.(scene().state,handle,view):null;
    change(result?.state??{});
    if(!result?.notice)return;
    notice=result.notice;
    draw();
    notice='';
  };
});
say.addEventListener('click',({target})=>{
  if(target.closest('[data-back]'))change({...lastDrawn});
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

/* Write your own. Only the rule for ramp problems works without a model. */
const samples=['A 3 kg block slides downhill on a 30° ramp with μₖ = 0.35','A 5 kg box slides up a 30° slope, μ = 0.10',
  'A 0.5 kg crate slides down a 30° incline, friction coefficient 0.6'];
tries.innerHTML=samples.map(sample=>`<button>${sample}</button>`).join('');
tries.onclick=({target})=>{
  const field=$('.own');
  if(!target.closest('button'))return;
  field.value=target.textContent;
  read(field.value);
};
function write(){
  stopIntro();
  writing=true;
  stage.hidden=call.hidden=links.hidden=true;tries.hidden=false;
  select('own');
  say.classList.remove('refused');
  sentence.innerHTML='<textarea class="own" rows="1" maxlength="300" aria-label="Your sentence" placeholder="Type a ramp problem"></textarea>';
  message.innerHTML='<p>Press Enter to draw it. With no model attached, this page can read ramp problems. Pick one or edit it.</p>';
  const field=sentence.firstChild;
  field.oninput=()=>{field.style.height='auto';field.style.height=field.scrollHeight+'px';};
  field.onkeydown=event=>{
    if(event.key!=='Enter'||event.shiftKey||event.isComposing)return;
    event.preventDefault();
    if(field.value.trim())read(field.value);
  };
  field.focus();
}
function read(topic){
  const inputs=rampInputs(topic),{masses,frictions}=data.ramp;
  const state=inputs&&{m:Number(inputs.mass),dir:inputs.motion,mu:Number(inputs.mu)};
  if(state&&Number(inputs.gravity)===9.8&&masses.includes(state.m)&&frictions.includes(state.mu))return open('friction',state);
  message.innerHTML=state?'<p><b>Read correctly, but not saved here.</b> This page holds masses up to 10 kg in half steps, μₖ up to 1 in steps of 0.05, and g = 9.8. The full app accepts other values too.</p>':
    '<p><b>This sentence needs a model, and this page doesn’t have one.</b> Run the full app with your own model to draw it.</p><button data-run>See how to run it</button>';
}

/* Tabs and actions */
tabs.onclick=({target})=>{
  const button=target.closest('button');
  if(!button)return;
  if(button.dataset.scene==='own')write();
  else open(button.dataset.scene);
};
function answer(button,reply){
  button.dataset.label??=button.textContent;
  button.textContent=reply;
  clearTimeout(button.timer);
  button.timer=setTimeout(()=>button.textContent=button.dataset.label,1600);
}
callButton.onclick=()=>{showCall=!showCall;draw();};
$('#copyLink').onclick=async({target})=>{
  clearTimeout(saving);
  history.replaceState(null,'',link());
  try{await navigator.clipboard.writeText(location.href);answer(target,'Copied');}
  catch{answer(target,'Copy it from the address bar');}
};
$('#saveFigure').onclick=()=>{
  const copy=figure.firstChild.cloneNode(true),anchor=document.createElement('a');
  copy.removeAttribute('style');
  anchor.href=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)],{type:'image/svg+xml'}));
  anchor.download=`whitescroll-${name}.svg`;
  anchor.click();
  setTimeout(()=>URL.revokeObjectURL(anchor.href),5000);
};
for(const button of $$('.command button'))button.onclick=async()=>{
  const code=button.previousElementSibling;
  try{await navigator.clipboard.writeText(code.textContent);answer(button,'Copied');}
  catch{getSelection().selectAllChildren(code);answer(button,'Selected');}
};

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

if(!openLink()){writeSentence();draw();startIntro();}
addEventListener('hashchange',openLink);
let lastWidth=innerWidth;
// Mobile browsers change the height while scrolling, so follow the width only.
addEventListener('resize',()=>{
  if(innerWidth===lastWidth)return;
  lastWidth=innerWidth;
  if(!writing)draw();
});
document.fonts?.ready.then(()=>{if(!writing&&!intro)draw();});

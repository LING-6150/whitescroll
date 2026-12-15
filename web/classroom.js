import {bounds, cardIcon, diagram, escape as esc, previewDrawing, starter, title, uid} from './scene.js';
import {icon} from './icons.js';
import {generate, imageURL, imageSelection, resetImageSelection} from './krea.js';
import {modelHeaders} from './model-settings.js';

const $ = id => document.getElementById(id);
const key = 'whitescroll.classes.v2';
const sample = await fetch('/api/example').then(response => response.json());
const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
const reducedMotion=matchMedia('(prefers-reduced-motion: reduce)');

// Space out bursts of steps and strokes. Slow model output is shown immediately.
export function stepPacer(signal){
  let last=-Infinity;
  return async ms=>{
    const wait=last+ms-performance.now();
    if(wait>0&&!document.hidden&&!reducedMotion.matches)await pause(wait);
    signal.throwIfAborted();
    last=performance.now();
  };
}

export function lessonPage(result, index, topic, picture) {
  const {plan, notes, narrative, question, answer, example, steps} = result;
  const objects=plan?diagram(plan,topic,result.imageId,result.icons,picture):starter();
  return {id:uid(), name:plan?.title || result.title, objects,
          lesson:{index, notes, narrative, question, answer, example, steps}};
}

function example() {
  const pages = sample.map((result,i)=>lessonPage(result,i,'Photosynthesis'));
  return {id:uid(), example:true, topic:'Photosynthesis', level:'Beginner', history:[],
          outline:pages.map(p=>p.name), completed:pages.length, state:{index:0,pages}};
}

function loadBooks() {
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (saved?.books?.length && saved.books[saved.active]) return saved;
  } catch {}
  const books = [example()];
  try {
    const legacy = JSON.parse(localStorage.getItem('whitescroll.v1'));
    if (legacy?.pages?.length) {
      const first = legacy.pages[0];
      const sameArt = list => JSON.stringify(list.map(({id,...content})=>content));
      if (legacy.pages.length === 1 && first.name === 'Photosynthesis' &&
          sameArt(first.objects) === sameArt(books[0].state.pages[0].objects)) {
        books[0].state.pages[0].objects = first.objects;
      } else {
        books.unshift({id:uid(),topic:'My whiteboard',level:'Beginner',history:[],state:legacy});
      }
    }
  } catch {}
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
        ||owner.topic.slice(0,60)+' · '+(roles[i]||String(i+1));
    }
    used.add(name.toLowerCase());
    if(old!==name&&page){
      if(page.name===old)page.name=name;
      for(const o of page.objects){
        if(o.text===old&&o.type==='title')o.text=page.name;
        if(o.text===old&&o.type==='hub')o.text=owner.topic.slice(0,68);
      }
      for(const turn of owner.history)if(turn.page===old)turn.page=page.name;
    }
    return name;
  });
}

export const shelf = loadBooks();
// Saved classes from before the tutor chose a length used ten slides,
// even when only the first few headings had been generated.
const legacyCount=10;
function validCount(n){
  return Number.isInteger(n)&&n>=3&&n<=12;
}
// Add the new text to previously opened starter classes without replacing user edits.
for(const owner of shelf.books){
  if(owner.outline&&!validCount(owner.slideCount))owner.slideCount=legacyCount;
  if(!owner.example&&!owner.volcanic)continue;
  for(const {lesson} of owner.state.pages){
    if(!lesson||lesson.narrative)continue;
    if(owner.example)lesson.narrative=sample[lesson.index]?.narrative;
    else if(lesson.index===0){
      try{
        const starter=await fetch('/api/volcanic-islands').then(r=>r.json());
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
export const book = () => shelf.books[shelf.active];
export function saveBooks(state, scrollOffset) {
  book().state = state;
  book().offset = scrollOffset;
  localStorage.setItem(key, JSON.stringify(shelf));
}

// Lesson indices survive inserted drawings, renames and a paused class.
function storyContext(owner,index){
  if(!index)return {};
  const lessonAt=i=>owner.state.pages.find(p=>p.lesson?.index===i)?.lesson;
  const first=lessonAt(0), prior=lessonAt(index-1);
  const opening=Array.from(first?.narrative||first?.notes||'').slice(0,240).join('');
  return {opening:opening.match(/^.*[.?!。？！](?=\s|$|[^\x00-\x7f])/u)?.[0]||opening,
          previous:Array.from(prior?.notes||'').slice(0,220).join('')};
}

export function illustrationStatus(task){
  if(!task)return '';
  if(task.id)return '<button class="renderState viewPicture" data-picture="'+esc(task.id)+'">View illustration '+icon('fit',14)+'</button>';
  return '<p class="renderState" role="status">'+(task.error?esc(task.error)+' Using the diagram.':'Preparing illustration…')+'</p>';
}

function lessonCards(page){
  return page.objects.filter(o=>o.type==='card').sort((a,b)=>a.index-b.index);
}

export function replayControls(p){
  const cards=lessonCards(p);
  return '<div class="replayBar" role="group" aria-label="Replay lesson">'+
    '<button class="replay" title="Replay slide from the beginning">'+icon('replay',15)+' Replay</button>'+
    (cards.length?'<span>Card</span>'+cards.map((o,i)=>{
      const label=esc('Replay card '+(i+1)+' · '+o.text);
      return '<button data-card="'+i+'" data-object="'+esc(o.id)+'" aria-label="'+label+'" title="'+label+'">'+(i+1)+'</button>';
    }).join(''):'')+
    '<button class="stopReplay" hidden>'+icon('stop',12)+' Stop</button></div>';
}

function sentenceParts(text,lang){
  if(Intl.Segmenter)
    return Array.from(new Intl.Segmenter(lang,{granularity:'sentence'}).segment(text),s=>s.segment);
  return text.match(/[^.!?。！？]+[.!?。！？]*\s*|[.!?。！？]+\s*/gu)||[text];
}

function readingTime(text,lang){
  const count=Intl.Segmenter?
    Array.from(new Intl.Segmenter(lang,{granularity:'word'}).segment(text)).filter(s=>s.isWordLike).length:
    text.trim().split(/\s+/).length;
  return Math.max(1700,count*320);
}

const listenTitle='Read aloud with Kokoro on this computer';

async function narrate(story,lang,listen,signal){
  // Open audio during the click, before waiting for local inference.
  const context=new AudioContext();
  signal.addEventListener('abort',()=>context.close(),{once:true});
  async function load(i){
    try{
      const text=story.frames[i].textContent.trim();
      const response=await fetch('/api/speech',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({text,lang}),signal});
      if(response.status===404)return {error:'Restart Whitescroll to enable Kokoro narration.'};
      if(!response.ok)return {error:(await response.json()).error};
      return {buffer:await context.decodeAudioData(await response.arrayBuffer())};
    }catch{
      return {error:'Could not play Kokoro audio. Check that Whitescroll is running.'};
    }
  }
  await context.resume();
  signal.throwIfAborted();
  let pending=load(story.start);
  for(let i=story.start;i<story.end;i++){
    listen.setAttribute('aria-busy','true');
    const {buffer,error}=await pending;
    signal.throwIfAborted();
    if(error)throw Error(error);
    listen.removeAttribute('aria-busy');
    const source=context.createBufferSource();
    source.buffer=buffer;
    source.connect(context.destination);
    const ended=new Promise(resolve=>source.onended=resolve);
    story.show(i);
    source.start();
    // Prepare just the next cue. A failed prefetch should let this one finish.
    if(i+1<story.end)pending=load(i+1);
    await ended;
    signal.throwIfAborted();
  }
}

// Work only on the displayed section. A replay must never change saved art,
// the undo stack, or the result of exporting the board.
function prepareStory(lesson,page,passage,lang,selected){
  const section=lesson.closest('.section');
  const narrative=passage.classList.contains('narrative')||!page.lesson.narrative;
  const steps=narrative&&page.lesson.steps;
  const parts=steps?.length?steps.map((s,i)=>(i?' ':'')+s.text):sentenceParts(passage.textContent,lang);
  const cards=lessonCards(page);
  // Saved paragraphs can mention cards in a different order from the diagram.
  // Prefer the first mention of a label, then distribute unmatched cards in order.
  const at=(i,n)=>Math.round(i*(parts.length-1)/Math.max(1,n-1));
  const cardAt=cards.map((o,i)=>{
    if(steps?.length)return Math.min(o.storyIndex??o.index,parts.length-1);
    const label=o.text.toLocaleLowerCase(lang);
    const mention=parts.findIndex(s=>s.toLocaleLowerCase(lang).includes(label));
    return mention<0?at(i,cards.length):mention;
  });
  const start=cardAt[selected]??0;
  const frames=[],paragraphs=[],staged=[],animations=[];
  function stage(node,when,card=false,delay=0){
    if(node)staged.push({node,when,card,delay});
  }
  function paragraph(node,pieces){
    paragraphs.push([node,node.textContent]);
    node.replaceChildren();
    for(const text of pieces){
      const span=document.createElement('span');
      span.textContent=text;
      node.append(span);
      stage(span,frames.length);
      frames.push(span);
    }
  }
  paragraph(passage,parts);
  if(narrative){
    section.classList.add('playingStory');
    const byId=new Map(Array.from(section.querySelectorAll('.layer > g'),node=>
      [node.dataset.id||node.dataset.link,node]));
    const reveal=new Map();
    cards.forEach((o,i)=>{
      const when=selected!==undefined&&cardAt[i]===start&&i!==selected?Infinity:cardAt[i];
      reveal.set(o.id,when);
      stage(byId.get(o.id),when,true);
      stage(lesson.querySelector('[data-card="'+i+'"]'),when,true);
    });
    for(const o of page.objects){
      const node=byId.get(o.id);
      if(!node)continue;
      if(o.type==='link'&&(reveal.has(o.a)||reveal.has(o.b)))
        stage(node,Math.max(reveal.get(o.a)??0,reveal.get(o.b)??0));
      if(o.type==='art'&&o.krea)stage(node,parts.length-1);
      if(o.vectorSource)stage(node,Math.min(o.vectorStep,parts.length-1));
      if(o.type==='followup'||o.sketch)stage(node,Infinity);
      if(o.type==='vector'){
        const groups=node.querySelectorAll('.slideIllustration > g');
        let prior=-1,delay=0;
        groups.forEach((part,i)=>{
          const exact=steps?.length?steps.findIndex(s=>i<s.strokes):-1;
          const when=exact>=0?exact:cardAt[o.parts[i].step]??at(i,groups.length);
          delay=when===prior?delay+130:0;
          stage(part,when,false,delay);
          prior=when;
        });
      }
    }
    // The original hand-drawn plant has five groups of symbols and arrows.
    if(!cards.length&&page.objects[1]?.name==='plant'&&page.objects[17]?.type==='equation'){
      page.objects.slice(2,17).forEach((o,i)=>stage(byId.get(o.id),at(Math.floor(i/3),5)));
      stage(byId.get(page.objects[17].id),parts.length-1);
    }
    stage(lesson.querySelector('.renderState'),parts.length-1);
    for(const selector of ['.worked','.check']){
      const box=lesson.querySelector(selector);
      if(!box)continue;
      stage(box,frames.length);
      const p=box.querySelector('p');
      paragraph(p,sentenceParts(p.textContent,lang));
    }
  }
  function show(i){
    for(const {node,when,card,delay} of staged){
      if(node.hasAttribute('data-card')){
        if(when===i)node.setAttribute('aria-current','step');
        else node.removeAttribute('aria-current');
      }else node.classList.toggle('upcoming',when>i);
      if(card)node.classList.toggle('currentCard',when===i);
      if(when===i&&node instanceof SVGElement&&!reducedMotion.matches)
        animations.push(node.animate([{opacity:0},{opacity:1}],{duration:240,delay,fill:'backwards'}));
    }
    if(i)frames[i-1].classList.remove('spoken');
    frames[i].classList.add('spoken');
    // Keep a long worked example and the quick check above the phone toolbar.
    const scroll=$('scroll'),viewport=scroll.getBoundingClientRect();
    const rect=frames[i].getBoundingClientRect();
    if(rect.bottom>viewport.bottom&&rect.top<viewport.bottom+80)
      scroll.scrollTop+=rect.bottom-viewport.bottom+16;
  }
  function restore(){
    section.classList.remove('playingStory');
    for(const animation of animations)animation.cancel();
    for(const [node,text] of paragraphs)node.textContent=text;
    for(const {node} of staged){
      node.classList.remove('upcoming','currentCard');
      if(node.hasAttribute('data-card'))node.removeAttribute('aria-current');
    }
  }
  return {frames,start,end:selected===undefined?frames.length:start+1,show,restore};
}

export function notesHTML(p, topic) {
  const lesson = p.lesson;
  if (!lesson) return '';
  const n = String(lesson.index+1).padStart(2,'0');
  const illustration=p.objects.find(o=>o.type==='art'&&o.krea)?.krea;
  return '<aside class="lesson"><div class="eyebrow"><b>'+n+'</b><span>'+esc(topic)+'</span></div>'+
    '<h2>'+esc(p.name)+'</h2>'+
    '<div class="storyBar">'+
    (lesson.narrative?'':'<button class="composeStory">'+icon('spark',15)+' Add narrative</button>')+
    '<div class="storyViews" role="group" aria-label="Slide text"'+(lesson.narrative?'':' hidden')+'>'+
      '<button data-view="narrative" aria-pressed="true">Narrative</button>'+
      '<button data-view="summary" aria-pressed="false">Summary</button></div>'+
    '<button class="listen" title="'+listenTitle+'">'+icon('speaker',16)+' Listen</button>'+
    replayControls(p)+'</div>'+
    '<p class="narrative"'+(lesson.narrative?'':' hidden')+'>'+esc(lesson.narrative||'')+'</p>'+
    '<p class="summaryText"'+(lesson.narrative?' hidden':'')+'>'+esc(lesson.notes)+'</p>'+
    illustrationStatus(illustration)+
    (lesson.imageError?'<p class="renderState" role="status">'+esc(lesson.imageError)+' Using the diagram.</p>':'')+
    (lesson.example?'<div class="worked"><h3>Worked example</h3><p>'+esc(lesson.example)+'</p></div>':'')+
    '<div class="check"><h3>'+icon('check',16)+' Quick check</h3><p>'+esc(lesson.question)+'</p>'+
    '<details><summary><span>Show answer</span><span>Hide answer</span>'+icon('down',14)+'</summary>'+
    '<p>'+esc(lesson.answer)+'</p></details></div>'+
    '<button class="discuss">'+icon('chat',17)+' Ask about this</button></aside>';
}

export async function stream(kind, data, signal, onEvent=()=>{}) {
  const response = await fetch('/api/'+kind, {method:'POST',headers:{'Content-Type':'application/json',
                                            Accept:'application/x-ndjson','X-Whitescroll-Provider':'local',...modelHeaders()},
                                            body:JSON.stringify(data),signal});
  if (!response.ok) throw Error((await response.json()).error);
  if(kind==='graphic'&&response.headers.get('Content-Type')?.startsWith('application/json'))
    return {result:await response.json()};
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let pending = '';
  for (;;) {
    const part = await reader.read();
    if (part.done) break;
    pending += part.value;
    const lines = pending.split('\n');
    pending = lines.pop();
    for (const line of lines) {
      const message = JSON.parse(line);
      if (message.error) throw Error(message.error);
      if (message.event === 'done') return message;
      await onEvent(message);
    }
  }
  throw Error('The response was interrupted. Please retry.');
}

// Match the whole subject, so a focused question or a short, specific name
// such as "photosynthesis" can go straight to the first slide.
const topicIdeas = [
  [/^(?:maths?|mathematics)$/, ['Adding fractions with different denominators','Solving linear equations','Finding the area of a triangle']],
  [/^science$/, ['Why the Moon changes shape','How plants turn light into sugar','What makes magnets attract or repel']],
  [/^(?:world )?history$/, ['How the Silk Road connected cities','Why the Roman Republic fell','How steam power changed work']],
  [/^physics$/, ['Why a bicycle stays upright','How sound travels through air','How lenses focus light']],
  [/^chemistry$/, ['How atoms form bonds','What makes a solution acidic','Why iron rusts']],
  [/^biology$/, ['How cells divide','How the heart pumps blood','How plants respond to light']],
  [/^(?:ai|artificial intelligence|machine learning|ml)$/, ['How a model learns from examples','How chatbots predict the next word','Why training data can introduce bias']],
  [/^(?:programming|coding|computer science)$/, ['Writing a loop in Python','How a computer stores text','Building a web page with HTML']],
  [/^python$/, ['Writing a Python function','Reading a CSV file with Python','How pythons hunt and digest food']],
  [/^java$/, ['Classes and objects in Java','How the Java virtual machine works','The volcanic geography of Java']],
  [/^mercury$/, ['Why Mercury has extreme temperatures','Why mercury is liquid at room temperature','Mercury in Roman mythology']],
  [/^(?:space|astronomy)$/, ['How stars form','Why planets stay in orbit','How telescopes collect light']],
  [/^(?:english|english language)$/, ['When to use the past tense','Asking for directions in English','Writing a clear paragraph']],
  [/^(?:finance|economics|money)$/, ['How compound interest works','Why prices rise','How exchange rates change']],
  [/^数学$/, ['如何给分母不同的分数做加法','如何解一元一次方程','如何计算三角形的面积']],
  [/^科学$/, ['月亮为什么有时圆有时弯','植物如何进行光合作用','磁铁为什么会相互吸引或排斥']],
  [/^(?:世界)?历史$/, ['丝绸之路如何连接不同城市','罗马共和国为何衰落','蒸汽机如何改变生产方式']],
  [/^(?:人工智能|机器学习)$/, ['模型如何从例子中学习','聊天机器人如何预测下一个词','训练数据如何带来偏差']],
  [/^编程$/, ['如何用 Python 写循环','计算机如何存储文字','如何用 HTML 制作网页']]
];
const broadSubjects=new Set([
  'algebra','geometry','calculus','statistics','probability','data science','technology','engineering',
  'computer','computers','software','data','computer programming','deep learning','web development',
  'business','marketing','investing','accounting','law','politics','government','geography','social studies',
  'society','culture','religion','world war','current events','art','design','music','literature','writing',
  'reading','languages','grammar','education','philosophy','psychology','health','medicine','nutrition',
  'fitness','sports','nature','animals','plants','earth','weather','climate','energy','electricity','universe',
  '物理','化学','生物','英语','语文','地理','经济','金融','科技','计算机','艺术','音乐','哲学','心理学'
]);
const vagueWords=new Set((
  'a an any all random topic subject class lesson something anything everything stuff things this that '+
  'it what why how does do work me i help with more some new interesting useful fun cool please surprise'
).split(' '));

function clarificationIdeas(topic){
  // Remove common request phrasing only for matching. Keep the original for the learner.
  const subject=topic.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}+#]+/gu,' ').trim()
    .replace(/^(?:(?:please|can you|could you|i want to|i would like to|i d like to)(?: |$))+/,'')
    .replace(/^(?:(?:help me|teach me|tell me|show me|give me|explain|learn|understand|study|know|what is)(?: |$))+/,'')
    .replace(/^(?:(?:a class|a lesson|more|something|everything|all) )?(?:on|about|with)(?: |$)/,'')
    .replace(/^(?:(?:an? )?(?:introduction to|overview of)|(?:the )?basics of|the) /,'')
    .replace(/ (?:please|basics|101|for beginners|stuff|in general)$/,'')
    .replace(/^(?:请)?(?:教我|讲讲|介绍一下|我想学习|我想学|我想了解|关于)/,'')
    .replace(/(?:入门|基础知识)$/,'').trim();
  if(!subject||/^(?:test|hello|hi)$/.test(subject)||subject.split(' ').every(word=>vagueWords.has(word)))
    return ['How the water cycle works','Why we have seasons','Using fractions in a recipe'];
  if(/^(?:随便|随便讲讲|什么都行|学点东西|一些有趣的东西)$/.test(subject))
    return ['水循环是如何运作的','为什么会有四季','如何在食谱中使用分数'];
  const match=topicIdeas.find(([pattern])=>pattern.test(subject));
  if(match)return match[1];
  if(broadSubjects.has(subject))return [];
  return null;
}

export function classroom(ui) {
  const dialog = $('classDialog'), buildBar = $('building');
  const svgOnly=$('svgOnly'),svgKey='whitescroll.svgOnly';
  svgOnly.onchange=()=>{
    $('classImageEngine').onchange?.();
    if(!svgOnly.checked)ui.checkImageLogin();
  };
  let job = null, buildingOwner = null, background = null, lastChat = null, paused = false;
  let reading=null, composing=null;
  function stopReading(){
    if(!reading)return;
    const {lesson,voice,timer,story}=reading;
    reading=null;
    clearTimeout(timer);
    story.restore();
    if(lesson)lesson.querySelector('.stopReplay').hidden=true;
    if(voice){
      voice.abort();
      const button=lesson.querySelector('.listen');
      button.removeAttribute('aria-busy');
      button.classList.remove('playing');
      button.title=listenTitle;
      button.innerHTML=icon('speaker',16)+' Listen';
    }
  }
  window.addEventListener('pagehide',stopReading);

  // A saved board answer already contains its handwriting and the editable
  // objects of its sketch. Replay those objects in place, including any edits.
  function replayAnswer(layer,note,objects){
    stopReading();
    liveSlide.open=false;
    const nodes=new Map(Array.from(layer.children,node=>[node.dataset.id,node]));
    const lines=nodes.get(note.id).querySelectorAll('.answerLines > text');
    const strokes=objects.filter(o=>o.sketch===note.id);
    // Plot curves are stored behind the axes. Reveal them after their axes.
    const isCurve=o=>o.type==='pen'&&o.points?.length>=10;
    strokes.sort((a,b)=>Number(isCurve(a))-Number(isCurve(b)));
    const frames=[...lines,...strokes.map(o=>nodes.get(o.id))];
    let trace;
    const story={restore(){
      trace?.cancel();
      frames.forEach(node=>node.classList.remove('upcoming','adding'));
    }};
    const session=reading={section:layer.closest('.section'),story};
    frames.forEach(node=>node.classList.add('upcoming'));
    function show(i){
      if(reading!==session)return;
      if(i===frames.length)return stopReading();
      const node=frames[i];
      node.classList.remove('upcoming');
      node.classList.add('adding');
      const stroke=strokes[i-lines.length];
      let delay=stroke?(stroke.type==='pen'?75:200):readingTime(node.textContent,navigator.language);
      if(stroke&&isCurve(stroke)&&!reducedMotion.matches){
        const path=node.querySelector('path'),length=path.getTotalLength();
        delay=900;
        trace=path.animate({strokeDasharray:[length+'px',length+'px'],strokeDashoffset:[length+'px','0px']},delay);
      }
      session.timer=setTimeout(()=>show(i+1),delay);
    }
    session.timer=setTimeout(()=>show(0),300);
  }
  // Older user classes have notes but no story. Reuse the local tutor with
  // no chat history and commit only the finished passage to that lesson.
  async function composeStory(button,owner,page,signal){
    const panel=button.closest('.lesson');
    const passage=panel.querySelector('.narrative'), summary=panel.querySelector('.summaryText');
    const listen=panel.querySelector('.listen');
    const original=button.innerHTML;
    const {opening,previous}=storyContext(owner,page.lesson.index);
    const labels=page.objects.filter(o=>o.type==='card').map(o=>[o.text,o.detail].join(' '));
    const context=[page.lesson.notes,opening&&'Opening: '+opening,previous&&'Previous: '+previous,
                   ...labels,page.lesson.example].filter(Boolean).join('\n').slice(0,1800);
    const data={topic:owner.topic,level:owner.level,page:page.name.slice(0,110),context,
      outline:owner.outline?.join(' | ').slice(0,1100)||'',history:[],
      question:"Write only a spoken narrative in the language of this lesson, about 45 words. "+
        "Start in a concrete situation, continuing the opening scene if given. Follow one object or action "+
        "through the diagram and explain what changes and why. Omit headings, directions and quiz answers."};
    try{
      button.textContent='Queued · Stop';
      listen.disabled=true;
      panel.querySelector('.replayBar').hidden=true;
      if(background)await background.catch(()=>{});
      signal.throwIfAborted();
      button.textContent='Writing · Stop';
      const {result}=await stream('chat',data,signal,event=>{
        if(event.event!=='delta'||signal.aborted)return;
        summary.hidden=true;
        passage.hidden=false;
        passage.textContent+=event.text;
      });
      signal.throwIfAborted();
      const text=result.answer.trim();
      if(!text)throw Error('No narrative returned. Try again.');
      page.lesson.narrative=text;
      passage.textContent=text;
      passage.hidden=false;
      summary.hidden=true;
      button.remove();
      panel.querySelector('.storyViews').hidden=false;
      ui.save();
    }catch(error){
      passage.hidden=true;
      passage.textContent='';
      summary.hidden=false;
      button.innerHTML=original;
      if(!signal.aborted)ui.toast(error.message);
    }finally{
      listen.disabled=false;
      panel.querySelector('.replayBar').hidden=false;
    }
  }
  function storyControl(button){
    const lesson=button.closest('.lesson');
    const listen=lesson.querySelector('.listen');
    const speaking=reading?.voice&&reading.lesson===lesson;
    const stop=button.classList.contains('stopReplay')||button===listen&&speaking;
    const aloud=button===listen||speaking&&button.closest('.replayBar');
    stopReading();
    if(stop)return;
    if(button.classList.contains('composeStory')){
      if(composing?.button===button)return composing.controller.abort();
      if(composing||ui.busy())return ui.toast('Finish or stop the current request first.');
      const controller=new AbortController();
      const done=composeStory(button,book(),ui.page(),controller.signal);
      composing={button,controller,done};
      done.finally(()=>composing=null);
      return;
    }
    if(listen.disabled)return;
    if(button!==listen){
      const summary=button.dataset.view==='summary'||!ui.page().lesson.narrative;
      for(const option of lesson.querySelectorAll('[data-view]'))
        option.setAttribute('aria-pressed',String(option.dataset.view===(summary?'summary':'narrative')));
      lesson.querySelector('.narrative').hidden=summary;
      lesson.querySelector('.summaryText').hidden=!summary;
      if(button.dataset.view)return;
    }
    const passage=lesson.querySelector(':is(.narrative,.summaryText):not([hidden])');
    const text=passage.textContent;
    const lang=/[\u3040-\u30ff]/u.test(text)?'ja':/[가-힣]/u.test(text)?'ko':
      /\p{Script=Han}/u.test(text)?'zh':/\p{Script=Latin}/u.test(text)?'en':navigator.language.split('-')[0];
    if(aloud&&!['en','zh'].includes(lang))return ui.toast('Kokoro narration supports English and Mandarin.');
    const voice=aloud?new AbortController():null;
    liveSlide.open=false;
    const selected=button.hasAttribute('data-card')?Number(button.dataset.card):undefined;
    const story=prepareStory(lesson,ui.page(),passage,lang,selected);
    const session=reading={lesson,section:lesson.closest('.section'),story,voice};
    if(aloud){
      listen.classList.add('playing');
      listen.title='Stop reading';
      listen.innerHTML=icon('stop',14)+' Stop';
      narrate(story,lang,listen,voice.signal).catch(error=>{
        if(session===reading)ui.toast(error.message);
      }).finally(()=>{
        if(session===reading)stopReading();
      });
      return;
    }
    lesson.querySelector('.stopReplay').hidden=false;
    function play(i){
      if(session!==reading)return;
      if(i===story.end)return stopReading();
      story.show(i);
      const sentence=story.frames[i].textContent;
      session.timer=setTimeout(()=>play(i+1),readingTime(sentence,lang));
    }
    play(story.start);
  }
  $('scroll').addEventListener('click',event=>{
    const key=event.target.closest('.viewPicture')?.dataset.picture;
    if(!key||!imageURL(key))return;
    $('pictureView').src=imageURL(key);
    $('pictureDialog').showModal();
  });
  $('closePicture').onclick=()=>$('pictureDialog').close();

  function focusLabel() {
    const page = ui.page();
    if(reading && !reading.section.querySelector('#board'))stopReading();
    if(composing&&!composing.button.isConnected)composing.controller.abort();
    const name = document.createElement('strong');
    name.textContent = book().topic;
    const section = document.createElement('div');
    section.textContent = 'Section '+(ui.state().index+1)+'  ·  '+page.name;
    $('chatFocus').replaceChildren(name, section);
  }

  function showChat() {
    stopReading();
    liveSlide.open=false;
    ui.chatMode();
    $('chat').hidden = false;
    focusLabel();
    if (lastChat !== book().id) {
      lastChat = book().id;
      $('messages').replaceChildren();
      for (const turn of book().history) {
        message('student',turn.question,turn.page);
        message('tutor',turn.answer);
      }
      if (!book().history.length)
        message('tutor','What would you like to understand better? I can explain this section or walk through an example.');
    }
    $('messages').scrollTop = $('messages').scrollHeight;
    $('prompt').focus();
  }

  function message(who,text,page='') {
    const item = document.createElement('div');
    item.className = who;
    const label = document.createElement('small');
    label.textContent = who === 'tutor' ? 'Tutor' : 'You · '+page;
    const content = document.createElement('p');
    content.textContent = text;
    item.append(label,content);
    $('messages').append(item);
    $('messages').scrollTop = $('messages').scrollHeight;
    return content;
  }
  $('closeChat').onclick = () => $('chat').hidden = true;
  $('suggestions').onclick = e => {
    if (!ui.busy() && e.target.closest('button')) {
      $('prompt').value = e.target.textContent;
      $('ask').requestSubmit();
    }
  };

  async function chat(question, signal) {
    const owner = book(), page = ui.page();
    const pageName = page.name.slice(0,110);
    const titles = ui.state().pages.map(p=>p.name);
    if (owner.outline) titles.push(...owner.outline.slice(owner.completed));
    const outline = titles.map((title,i)=>(i+1)+'. '+title).join(' | ').slice(0,1100);
    // Exchanges are already in history. Reserve the context budget for the lesson.
    const text = page.objects.filter(o=>o.type!=='followup').flatMap(o=>[o.text, o.detail]).filter(Boolean);
    const context = [page.lesson?.narrative,page.lesson?.notes,page.lesson?.example,...text,page.lesson?.question,page.lesson?.answer]
      .filter(Boolean).join(' ').slice(0,1800);
    const data = {topic:owner.topic,level:owner.level,outline,page:pageName,context,question,board:true,
                  history:owner.history.slice(-4).map(turn=>({...turn,answer:turn.answer.slice(0,2500)}))};
    showChat();
    message('student', question, pageName);
    const target = message('tutor',background||composing ? 'Finishing the current section…' : 'Thinking…');
    const writing=ui.beginFollowUp(page.id,question);
    try {
      await waitForLesson(signal);
      target.textContent = 'Thinking…';
      let text = '';
      const drawing=[];
      const pace=stepPacer(signal);
      let curve;
      async function addStroke(stroke){
        const {type,points}=stroke;
        if(curve&&stroke!==curve&&type==='line'){
          // Show the short tick marks with the axes.
          drawing.push(stroke);
          return;
        }
        await pace(curve?85:110);
        if(type==='line'&&points.length>=10){
          const stride=2*Math.ceil(points.length/64);
          for(let end=4;end<points.length&&!document.hidden&&!reducedMotion.matches;end+=stride){
            writing.write(text,{expand:true,drawing:[...drawing,{...stroke,points:points.slice(0,end)}]});
            await pace(24);
          }
        }
        drawing.push(stroke);
        writing.write(text,{drawing,expand:true});
      }
      const {result} = await stream('chat',data,signal,event=>{
        if(signal.aborted)return;
        if(event.event==='stroke'){
          if(!event.curve)return addStroke(event.stroke);
          curve=event.stroke;
          return;
        }
        if(event.event!=='delta')return;
        const log = $('messages');
        const follow = log.scrollHeight-log.scrollTop-log.clientHeight<64;
        text += event.text;
        target.textContent = text;
        writing.write(text,{drawing,expand:event.expand});
        if (follow) log.scrollTop = log.scrollHeight;
      });
      signal.throwIfAborted();
      if(!result.answer?.trim())throw Error('No answer returned. Try again.');
      target.textContent = result.answer;
      if(curve){
        await addStroke(curve);
        signal.throwIfAborted();
      }
      writing.write(result.answer,{done:true,expand:result.expand,drawing:result.drawing??drawing});
      if(result.drawing?.length===0)ui.toast('The sketch could not be drawn. The explanation is on the board.');
      owner.history.push({page:pageName,question,answer:result.answer});
      ui.save();
    } catch (error) {
      writing.cancel();
      target.textContent = signal.aborted ? 'Reply stopped.' : error.message;
      throw error;
    }
  }

  // One shared model slot. Hand it to the learner between sections.
  async function waitForLesson(signal) {
    if (background) await background.catch(()=>{});
    if (composing) await composing.done;
    signal.throwIfAborted();
  }
  const preview=$('slidePreview'), liveSlide=$('liveSlide');
  let autoPreview=true;
  // A reader can collapse the preview for the rest of this build.
  $('buildLabel').onclick=()=>{
    if(liveSlide.contains(preview)&&!preview.hidden)autoPreview=!liveSlide.open;
  };
  function showProgress(error='') {
    const owner=buildingOwner||book(), active=owner===book();
    const total=owner.slideCount;
    buildBar.hidden=dialog.open||!owner.outline||owner.completed>=total;
    if(buildBar.hidden)return;
    const running=job&&!job.signal.aborted&&!paused;
    $('buildLabel').textContent=error||(!total?'Choosing class length…':
      running?'Slide '+(owner.completed+1)+' of '+total:owner.completed+' of '+total+' ready');
    buildBar.querySelector('button').textContent=!active?(owner.completed?'Open':'Show'):(running?'Pause':'Resume');
  }

  function resetPreview(owner,index){
    delete preview.dataset.started;
    preview.classList.remove('guided');
    $('previewHeading').textContent=owner.outline[index]||'Slide '+(index+1);
    for(const id of ['previewDiagram','previewNotes','previewNarrative','previewRender','previewQuestion','previewExample',
                     'previewPoints','previewDrawing'])$(id).replaceChildren();
    $('previewArt').hidden=true;
    $('previewArt').removeAttribute('src');
    if(index===0)$('classStatus').after(preview);
    else liveSlide.append(preview);
    preview.hidden=false;
    preview.scrollTop=0;
  }

  async function makeSlide(owner, signal){
    const index=owner.completed;
    const images=!owner.svgOnly&&owner.autoArt?(owner.artScope||'spotlight'):'none';
    const request={topic:owner.topic,level:owner.level,outline:owner.outline,index,sequential:true,guided:true,
                   slide_count:owner.slideCount??'auto',images,...storyContext(owner,index)};
    if(owner.svgOnly)request.svg=true;
    resetPreview(owner,index);
    const step=name=>{
      const status=owner.slideCount?'Slide '+(index+1)+' of '+owner.slideCount+' · '+name:'Choosing class length…';
      if(!index&&$('classStatus').textContent!==status)$('classStatus').textContent=status;
      if(!paused&&$('buildLabel').textContent!==status)$('buildLabel').textContent=status;
    };
    step('Heading');
    let art=null, imageError='';
    const points=$('previewPoints'), review=index===owner.slideCount-1;
    const plan={items:[]}, pace=stepPacer(signal);
    let drawn=0, readyForImage=false;
    function showImage(){
      if(readyForImage&&$('previewArt').hasAttribute('src'))$('previewArt').hidden=false;
    }
    function addPoint(label,detail,id,draft=false){
      const point=points.querySelector('.draft')||document.createElement('li');
      if(draft&&point.isConnected){
        if(!review)point.lastChild.textContent=detail?' · '+detail:'';
        return;
      }
      point.classList.toggle('draft',draft);
      point.replaceChildren();
      // The preview uses the same local SVG as the committed card.
      if(id&&!review)point.innerHTML=cardIcon(id,0,0,32);
      const heading=document.createElement('strong');
      heading.textContent=label;
      point.append(heading);
      if(!review)point.append(detail?' · '+detail:'');
      if(!point.isConnected)points.append(point);
    }
    function launch(scene){
      if(art||images==='none'||!scene)return;
      $('previewRender').textContent='Preparing image…';
      art=generate(scene,{progress:text=>$('previewRender').textContent=text,signal,
                          engine:owner.imageEngine,imageModel:owner.imageModel})
        .then(id=>{
          if(signal.aborted)return;
          $('previewArt').src=imageURL(id);
          showImage();
          $('previewRender').textContent='Illustration ready';
          return id;
        }).catch(err=>{
          if(signal.aborted)return;
          imageError=err.message;
          $('previewRender').textContent=imageError;
        });
    }
    // MiniMax can send a complete scene before returning an unusable slide.
    // Wait for its validated result before starting a potentially paid image.
    const backgroundArt=modelHeaders()['X-Whitescroll-Provider']==='minimax';
    // Release the text slot before waiting on art, so chat can still run.
    async function updatePreview(event){
      if(signal.aborted)return;
      if(index&&!preview.dataset.started&&autoPreview&&!reading&&owner===book()&&!ui.busy()&&$('chat').hidden)
        liveSlide.open=true;
      preview.dataset.started='true';
      // Follow the text within the preview only, until the reader scrolls back.
      const follow=preview.scrollHeight-preview.scrollTop-preview.clientHeight<32;
      switch(event.event){
        case 'slide_count':
          if(!index&&validCount(event.count)){owner.slideCount=event.count;step('Heading');}
          break;
        case 'title':
          plan.title=event.text;
          plan.layout=event.layout;
          $('previewHeading').textContent=event.text;step('Diagram');break;
        case 'scene': if(!backgroundArt)launch(event.text);break;
        case 'step': {
          preview.classList.add('guided');
          const passage=$('previewNarrative');
          if(event.index>=passage.childElementCount){
            if(preview.clientHeight)await pace(720);
            passage.append(document.createElement('span'));
          }
          passage.lastElementChild.textContent=(event.index?' ':'')+event.text;
          step('Step '+(event.index+1));
          break;
        }
        case 'notes':
          if(!readyForImage&&preview.clientHeight&&preview.classList.contains('guided'))await pace(550);
          readyForImage=true;
          showImage();
          $('previewNotes').textContent=event.text;step('Summary');break;
        case 'narrative': $('previewNarrative').textContent=event.text;step('Narrative');break;
        case 'card_preview':
        case 'card':
          if(event.event==='card'&&plan.layout&&!review){
            if(preview.clientHeight)await pace(220);
            plan.items.push({label:event.label,detail:event.detail});
            $('previewDiagram').innerHTML=ui.diagramPreview(plan,plan.layout==='compare'?2:3);
          }
          addPoint(event.label,event.detail,event.icon,event.event==='card_preview');
          step((event.index===undefined?'Point ':'Step ')+points.childElementCount);
          break;
        case 'question':
        case 'example': {
          const quiz=event.event==='question';
          const field=$(quiz?'previewQuestion':'previewExample');
          if(!field.textContent&&preview.clientHeight&&preview.classList.contains('guided'))await pace(550);
          field.textContent=event.text;
          step(quiz?'Quick check':'Worked example');
          break;
        }
        case 'drawing':
          step('Illustration');
          while(drawn<event.drawing.length){
            if(preview.clientHeight)await pace(140);
            $('previewDrawing').innerHTML=previewDrawing(event.drawing.slice(0,++drawn));
            if(follow)preview.scrollTop=preview.scrollHeight;
          }
          break;
      }
      if(follow)preview.scrollTop=preview.scrollHeight;
    }
    background=stream('lesson',request,signal,updatePreview);
    const {result}=await background;
    background=null;
    signal.throwIfAborted();
    if(!index){
      // A cache hit has no preview events. Older servers omitted the count entirely.
      owner.slideCount=result.slide_count??owner.slideCount??legacyCount;
      if(!validCount(owner.slideCount))throw Error('Invalid class length. Please try again.');
    }
    // A cached lesson has no token stream. Use its saved sentence and stroke
    // boundaries to show the same sequence without asking the model again.
    if(!preview.dataset.started&&result.steps?.length){
      const {title,layout,items}=result.plan;
      await updatePreview({event:'title',text:title,layout});
      if(!backgroundArt)launch(result.scene);
      for(const [index,part] of result.steps.entries()){
        await updatePreview({event:'step',index,text:part.text});
        await updatePreview({event:'card',index,...items[index],icon:result.icons?.[index]});
        if(part.strokes)await updatePreview({event:'drawing',index,drawing:result.drawing.slice(0,part.strokes)});
      }
      for(const event of ['notes','example','question'])
        if(result[event])await updatePreview({event,text:result[event]});
    }
    // Let a quick check paint even if the provider sent the whole reply at once.
    if(preview.clientHeight&&preview.classList.contains('guided'))await pace(600);
    readyForImage=true;
    showImage();
    if(owner.svgOnly){
      return lessonPage(result,index,owner.topic,{svg:true,drawing:result.drawing});
    }
    if(!art&&images!=='none'&&(result.scene||images==='all'||result.plan.layout==='spotlight')){
      const scene=result.scene||[owner.topic,result.plan.title,result.notes].join('. ').slice(0,600);
      // The validated text can be read and used as context while the image renders.
      if(backgroundArt)return lessonPage(result,index,owner.topic,{pendingImage:{scene}});
      if(!preview.dataset.started){
        $('previewHeading').textContent=result.plan.title;
        $('previewNotes').textContent=result.notes;
        $('previewNarrative').textContent=result.narrative||'';
        $('previewQuestion').textContent=result.question||'';
        $('previewExample').textContent=result.example||'';
        result.plan.items.forEach((item,i)=>addPoint(item.label,item.detail,result.icons?.[i]));
      }
      launch(scene);
    }
    if(art)step('Finishing image');
    const imageId=await art;
    signal.throwIfAborted();
    const page=lessonPage({...result,imageId},index,owner.topic);
    if(imageId){
      shelf.imageNames??={};
      shelf.imageNames[imageId]=page.name;
    }
    if(imageError)page.lesson.imageError=imageError;
    return page;
  }

  async function build(owner,controller){
    const signal=controller.signal;
    let error='',retryOpening=false;
    try{
      // A resumed class may still have images in flight.
      for(const page of owner.state?.pages||[]){
        if(page.objects.some(o=>o.krea?.scene))ui.prepare(page,owner);
      }
      while(!owner.completed||owner.completed<owner.slideCount){
        signal.throwIfAborted();
        while((ui.busy()||composing)&&!paused){await pause(120);signal.throwIfAborted();}
        if(paused)break;
        const page=await makeSlide(owner,signal);
        signal.throwIfAborted();
        liveSlide.open=false;
        preview.hidden=true;
        $('previewDiagram').replaceChildren();
        $('previewDrawing').replaceChildren();
        if(owner.outline.length===owner.completed)owner.outline.push(page.name);
        owner.completed++;
        if(owner.completed===1){
          owner.state={index:0,pages:[page]};
          shelf.books.push(owner);
          if(dialog.open){
            dialog.close();
            switchBook(shelf.books.length-1,true);
          }
        }else if(owner===book())ui.append(page);
        else owner.state.pages.push(page);
        showProgress();
        ui.save();
        // Open pages already start their own images when mounted.
        if(owner!==book())ui.prepare(page,owner);
        await pause(100);
      }
    }catch(err){
      if(!signal.aborted){
        controller.abort();
        if(dialog.open){
          retryOpening=!owner.completed&&!!preview.dataset.started;
          $('classStatus').textContent=err.message;
          if(retryOpening&&!$('previewArt').src)$('previewRender').textContent='';
        }else{error='Paused after slide '+owner.completed;ui.toast(err.message);}
      }
    }finally{
      if(job===controller){
        if(!signal.aborted&&owner!==book()&&owner.completed===owner.slideCount){
          const pending=owner.state.pages.some(p=>p.objects.some(o=>o.krea?.scene));
          ui.toast(pending?'Slides ready in Library. Illustrations are still rendering.':'Your new class is ready in Library.');
        }
        job=null;buildingOwner=null;background=null;paused=false;
        $('createClass').disabled=false;
        $('hideClass').hidden=true;
        $('classSetup').hidden=retryOpening;
        $('editClass').hidden=!retryOpening;
        $('createClass').textContent=retryOpening?'Retry slide':'Create class';
        liveSlide.open=false;
        preview.hidden=!retryOpening;
        showProgress(error);
      }
    }
  }
  function start(owner) {
    if (job) return;
    paused = false;
    job = new AbortController();
    buildingOwner=owner;
    if(dialog.open){
      $('hideClass').hidden=false;
      $('editClass').hidden=true;
      $('classSetup').hidden=true;
    }
    autoPreview=true;
    liveSlide.open=false;
    $('createClass').disabled = true;
    showProgress();
    build(owner,job);
  }
  function switchBook(index, creating=false) {
    if (!creating && ui.busy()) return ui.toast('Finish or stop your current request first.');
    if (!creating&&buildingOwner===book()&&index!==shelf.active) job?.abort();
    ui.save();
    shelf.active = index;
    $('chat').hidden = true;
    lastChat = null;
    ui.open(book().state);
    ui.save();
    showProgress();
    if(buildingOwner===book()&&autoPreview&&liveSlide.contains(preview)&&!preview.hidden)
      liveSlide.open=true;
  }
  function removeBook(owner){
    const {books,active}=shelf;
    if(owner===book()||!books.includes(owner))return false;
    shelf.books=books.filter(b=>b!==owner);
    shelf.active=shelf.books.indexOf(books[active]);
    if(!ui.save()){
      Object.assign(shelf,{books,active});
      return false;
    }
    if(buildingOwner===owner){
      job.abort();
      buildBar.hidden=true;
    }
    return true;
  }
  async function openExample(){
    if(ui.busy())return ui.toast('Finish or stop your current request first.');
    const existing=shelf.books.findIndex(b=>b.volcanic);
    if(existing!==-1)return switchBook(existing);
    try{
      const {topic,level,outline,lesson,image}=await fetch('/api/volcanic-islands').then(r=>r.json());
      const page=lessonPage({...lesson,imageId:image},0,topic);
      if(image){
        shelf.imageNames??={};
        shelf.imageNames[image]='Underwater eruption';
      }
      shelf.books.push({id:uid(),volcanic:true,topic,level,outline,slideCount:outline.length,history:[],completed:1,
                        autoArt:true,artScope:'visual',state:{index:0,pages:[page]}});
      switchBook(shelf.books.length-1);
    }catch{ui.toast('The volcanic islands example could not be opened.');}
  }
  function showSetup(){
    $('classStatus').textContent='Your current work will stay in Library.';
    $('classSetup').hidden=false;
    $('editClass').hidden=true;
    $('createClass').textContent='Create class';
    preview.hidden=true;
  }
  $('editClass').onclick=()=>{showSetup();$('topic').focus();};
  function newClass() {
    if (ui.busy()) return ui.toast('Finish or stop your current request first.');
    if (job) return ui.toast(paused ? 'Finishing the current section…' : 'Pause the current class before starting another.');
    showSetup();
    $('topic').value = '';
    try{svgOnly.checked=localStorage.getItem(svgKey)==='true';}catch{}
    resetImageSelection($('classImageEngine'));
    if(!svgOnly.checked)ui.checkImageLogin();
    dialog.showModal();$('topic').focus();
  }
  buildBar.querySelector('button').onclick = () => {
    if (!job) return start(book());
    if(buildingOwner!==book()){
      if(buildingOwner.completed)return switchBook(shelf.books.indexOf(buildingOwner));
      dialog.showModal();
      return showProgress();
    }
    paused=!paused;
    showProgress();
  };
  liveSlide.ontoggle=()=>{
    if(liveSlide.open&&(!job||preview.hidden||!liveSlide.contains(preview)))liveSlide.open=false;
  };
  $('newClass').onclick = newClass;
  $('hideClass').onclick=()=>{dialog.close();showProgress();};
  const clarify=$('clarifyDialog'),refined=$('refinedTopic'),ideas=$('topicIdeas');
  function createClass(topic){
    $('topic').value=topic;
    if(clarify.open)clarify.close();
    const svg=svgOnly.checked;
    try{localStorage.setItem(svgKey,String(svg));}catch{}
    const {engine,imageModel}=svg?{}:imageSelection($('classImageEngine'));
    start({id:uid(),topic,level:$('level').value,svgOnly:svg,autoArt:!svg&&$('autoArt').checked&&!$('autoArt').disabled,
      artScope:$('artScope').value,imageEngine:engine,imageModel,outline:[],history:[],completed:0});
  }
  function checkRefinement(){
    const value=refined.value.trim();
    $('createRefined').disabled=!value||value===$('topic').value.trim();
    for(const button of ideas.children)
      button.setAttribute('aria-pressed',String(value===button.textContent));
  }
  $('classForm').onsubmit = e => {
    e.preventDefault();
    if(job)return;
    const topic=$('topic').value.trim();
    if(!topic)return $('topic').focus();
    if(!$('editClass').hidden)return createClass(topic);
    const suggestions=clarificationIdeas(topic);
    if(!suggestions)return createClass(topic);
    $('clarifyHint').textContent='“'+topic+'” could cover several topics. '+
      (suggestions.length?'Pick an idea or edit your topic below.':'Name a specific question, skill or example to explore.');
    ideas.replaceChildren(...suggestions.map(text=>{
      const button=document.createElement('button');
      button.type='button';
      button.textContent=text;
      button.onclick=()=>{
        refined.value=text;
        checkRefinement();
      };
      return button;
    }));
    refined.value=topic;
    checkRefinement();
    clarify.showModal();
  };
  refined.oninput=checkRefinement;
  $('backToSetup').onclick=()=>clarify.close();
  clarify.onclose=()=>{if(!job&&dialog.open)$('topic').focus();};
  $('keepTopic').onclick=()=>createClass($('topic').value.trim());
  $('clarifyForm').onsubmit=e=>{
    e.preventDefault();
    if(!$('createRefined').disabled)createClass(refined.value.trim());
  };
  $('cancelClass').onclick = () => {job?.abort();dialog.close();};
  dialog.oncancel = () => job?.abort();
  showProgress();
  return {chat,showChat,focusLabel,storyControl,stopReading,replayAnswer,waitForLesson,switchBook,removeBook,openExample,
    generating:()=>Boolean(job||composing)};
}

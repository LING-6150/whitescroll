import {bounds, cardIcon, diagram, escape as esc, starter, title, uid} from './scene.js';
import {icon} from './icons.js';
import {generate, imageURL} from './krea.js';

const $ = id => document.getElementById(id);
const key = 'whitescroll.classes.v2';
const sample = await fetch('/api/example').then(response => response.json());
const pause = ms => new Promise(resolve => setTimeout(resolve, ms));

export function lessonPage(result, index, topic) {
  const {plan, notes, narrative, question, answer, example} = result;
  const objects=plan?diagram(plan,topic,result.imageId,result.icons):starter();
  return {id:uid(), name:plan?.title || result.title, objects,
          lesson:{index, notes, narrative, question, answer, example}};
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
    '<button class="listen" title="Read aloud with a local voice">'+icon('speaker',16)+' Listen</button></div>'+
    '<p class="narrative"'+(lesson.narrative?'':' hidden')+'>'+esc(lesson.narrative||'')+'</p>'+
    '<p class="summaryText"'+(lesson.narrative?' hidden':'')+'>'+esc(lesson.notes)+'</p>'+
    (illustration?.id?'<button class="renderState viewPicture" data-picture="'+esc(illustration.id)+'">View illustration '+icon('fit',14)+'</button>':
      illustration?'<p class="renderState" role="status">Preparing illustration…</p>':'')+
    (lesson.imageError?'<p class="renderState" role="status">'+esc(lesson.imageError)+' Using the diagram.</p>':'')+
    (lesson.example?'<div class="worked"><h3>Worked example</h3><p>'+esc(lesson.example)+'</p></div>':'')+
    '<div class="check"><h3>'+icon('check',16)+' Quick check</h3><p>'+esc(lesson.question)+'</p>'+
    '<details><summary><span>Show answer</span><span>Hide answer</span>'+icon('down',14)+'</summary>'+
    '<p>'+esc(lesson.answer)+'</p></details></div>'+
    '<button class="discuss">'+icon('chat',17)+' Ask about this</button></aside>';
}

// Pin requests to the displayed model, even if the server is restarted with a new default.
const selectionKey='whitescroll.model';
let selection;
try{selection=JSON.parse(sessionStorage.getItem(selectionKey));}catch{}
export function chooseModel(provider,model,remember=true){
  selection={provider,model};
  if(remember)sessionStorage.setItem(selectionKey,JSON.stringify(selection));
}
export function modelHeaders(){
  if(!selection)return {};
  const headers={'X-Whitescroll-Provider':selection.provider};
  if(selection.provider!=='local')headers['X-Whitescroll-Model']=selection.model;
  return headers;
}
export async function stream(kind, data, signal, onEvent=()=>{}) {
  const response = await fetch('/api/'+kind, {method:'POST',headers:{'Content-Type':'application/json',
                                            'X-Whitescroll-Provider':'local',...modelHeaders()},
                                            body:JSON.stringify(data),signal});
  if (!response.ok) throw Error((await response.json()).error);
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
      onEvent(message);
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
  let job = null, buildingOwner = null, background = null, lastChat = null, paused = false;
  // Keep playback on the device. One sentence at a time keeps highlighting
  // aligned even with voices that don't provide word-boundary events.
  const speech=window.speechSynthesis;
  speech?.getVoices(); // Some browsers populate the list asynchronously.
  let reading=null, composing=null;
  function stopReading(){
    if(!reading)return;
    const {button,passage,text}=reading;
    reading=null;
    speech.cancel();
    passage.textContent=text;
    button.classList.remove('playing');
    button.title='Read aloud with a local voice';
    button.innerHTML=icon('speaker',16)+' Listen';
  }
  window.addEventListener('pagehide',stopReading);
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
    }
  }
  function storyControl(button){
    const lesson=button.closest('.lesson');
    const stop=reading?.button===button;
    stopReading();
    if(button.classList.contains('composeStory')){
      if(composing?.button===button)return composing.controller.abort();
      if(composing||ui.busy())return ui.toast('Finish or stop the current request first.');
      const controller=new AbortController();
      const done=composeStory(button,book(),ui.page(),controller.signal);
      composing={button,controller,done};
      done.finally(()=>composing=null);
      return;
    }
    if(button.dataset.view){
      const summary=button.dataset.view==='summary';
      for(const option of lesson.querySelectorAll('[data-view]'))
        option.setAttribute('aria-pressed',String(option===button));
      lesson.querySelector('.narrative').hidden=summary;
      lesson.querySelector('.summaryText').hidden=!summary;
      return;
    }
    if(stop)return;
    const passage=lesson.querySelector(':is(.narrative,.summaryText):not([hidden])');
    const text=passage.textContent;
    const lang=/[\u3040-\u30ff]/u.test(text)?'ja':/\p{Script=Han}/u.test(text)?'zh':
      /[가-힣]/u.test(text)?'ko':navigator.language.split('-')[0];
    const voices=speech?.getVoices().filter(v=>v.localService&&v.lang.toLowerCase().split(/[-_]/)[0]===lang);
    const voice=voices?.find(v=>v.default)||voices?.[0];
    if(!voice||!window.SpeechSynthesisUtterance)return ui.toast('No matching local voice is available on this device.');
    const parts=Intl.Segmenter?Array.from(new Intl.Segmenter(lang,{granularity:'sentence'}).segment(text),s=>s.segment):[text];
    const session=reading={lesson,button,passage,text};
    button.classList.add('playing');
    button.title='Stop reading';
    button.innerHTML=icon('stop',14)+' Stop';
    const spans=parts.map(part=>{
      const span=document.createElement('span');
      span.textContent=part;
      return span;
    });
    passage.replaceChildren(...spans);
    function play(i){
      if(session!==reading)return;
      if(i===parts.length)return stopReading();
      if(i)spans[i-1].classList.remove('spoken');
      spans[i].classList.add('spoken');
      const utterance=new SpeechSynthesisUtterance(parts[i]);
      utterance.voice=voice;
      utterance.lang=voice.lang;
      utterance.onend=()=>play(i+1);
      utterance.onerror=()=>{
        if(session!==reading)return;
        stopReading();
        ui.toast('The local voice could not read this passage.');
      };
      speech.speak(utterance);
    }
    play(0);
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
    if(reading && !reading.lesson.closest('.section')?.querySelector('#board'))stopReading();
    if(composing&&!composing.button.isConnected)composing.controller.abort();
    const name = document.createElement('strong');
    name.textContent = book().topic;
    const section = document.createElement('div');
    section.textContent = 'Section '+(ui.state().index+1)+'  ·  '+page.name;
    $('chatFocus').replaceChildren(name, section);
  }

  function showChat() {
    stopReading();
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
      const {result} = await stream('chat',data,signal,event=>{
        if(signal.aborted)return;
        if(event.event==='stroke'){
          drawing.push(event.stroke);
          writing.write(text,{drawing,expand:true});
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
  const preview=$('slidePreview');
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
    $('previewHeading').textContent=owner.outline[index]||'Slide '+(index+1);
    for(const id of ['previewNotes','previewNarrative','previewRender','previewExample','previewPoints'])$(id).replaceChildren();
    $('previewArt').hidden=true;
    $('previewArt').removeAttribute('src');
    if(index===0)$('classStatus').after(preview);
    else $('liveSlide').append(preview);
    preview.hidden=false;
    preview.scrollTop=0;
  }

  async function makeSlide(owner, signal){
    const index=owner.completed;
    const images=owner.autoArt?(owner.artScope||'spotlight'):'none';
    const request={topic:owner.topic,level:owner.level,outline:owner.outline,index,sequential:true,
                   slide_count:owner.slideCount??'auto',images,...storyContext(owner,index)};
    resetPreview(owner,index);
    const step=name=>{
      const status=owner.slideCount?'Slide '+(index+1)+' of '+owner.slideCount+' · '+name:'Choosing class length…';
      if(!index)$('classStatus').textContent=status;
      if(!paused)$('buildLabel').textContent=status;
    };
    step('Heading');
    let art=null, imageError='';
    function addPoint(label,detail,id){
      const point=document.createElement('li');
      // The preview uses the same local SVG as the committed card.
      if(id&&index!==owner.slideCount-1)point.innerHTML=cardIcon(id,0,0,32);
      const heading=document.createElement('strong');
      heading.textContent=label;
      point.append(heading,' · '+detail);
      $('previewPoints').append(point);
    }
    function launch(scene){
      if(art||images==='none'||!scene)return;
      $('previewRender').textContent='Preparing image…';
      art=generate(scene,text=>$('previewRender').textContent=text,signal,owner.imageEngine)
        .then(id=>{
          if(signal.aborted)return;
          $('previewArt').src=imageURL(id);
          $('previewArt').hidden=false;
          $('previewRender').textContent='Illustration ready';
          return id;
        }).catch(err=>{
          if(signal.aborted)return;
          imageError=err.message;
          $('previewRender').textContent=imageError;
        });
    }
    // The model streams the scene first. Only its own slide can start an image.
    // Release the text slot before waiting on art, so chat can still run.
    background=stream('lesson',request,signal,event=>{
      if(signal.aborted)return;
      switch(event.event){
        case 'slide_count':
          if(!index&&validCount(event.count)){owner.slideCount=event.count;step('Heading');}
          break;
        case 'title': $('previewHeading').textContent=event.text;step('Diagram');break;
        case 'scene': launch(event.text);break;
        case 'notes': $('previewNotes').textContent=event.text;step('Summary');break;
        case 'narrative': $('previewNarrative').textContent=event.text;step('Narrative');break;
        case 'card': addPoint(event.label,event.detail,event.icon);step('Diagram');break;
        case 'question': step('Quick check');break;
        case 'answer': step('Explanation');break;
        case 'example': $('previewExample').textContent=event.text;step('Worked example');break;
      }
    });
    const {result}=await background;
    background=null;
    signal.throwIfAborted();
    if(!index){
      // A cache hit has no preview events. Older servers omitted the count entirely.
      owner.slideCount=result.slide_count??owner.slideCount??legacyCount;
      if(!validCount(owner.slideCount))throw Error('Invalid class length. Please try again.');
    }
    // A cache hit contains the final result without any preview events.
    if(!art&&images!=='none'&&(result.scene||images==='all'||result.plan.layout==='spotlight')){
      $('previewHeading').textContent=result.plan.title;
      $('previewNotes').textContent=result.notes;
      $('previewNarrative').textContent=result.narrative||'';
      $('previewExample').textContent=result.example||'';
      $('previewPoints').replaceChildren();
      result.plan.items.forEach((item,i)=>addPoint(item.label,item.detail,result.icons?.[i]));
      launch(result.scene||[owner.topic,result.plan.title,result.notes].join('. ').slice(0,600));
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
    let error='';
    try{
      // An older book may have been saved during a background render.
      for(const page of owner.state?.pages||[]){
        if(page.objects.some(o=>o.krea?.scene))await ui.prepare(page);
        signal.throwIfAborted();
      }
      while(!owner.completed||owner.completed<owner.slideCount){
        signal.throwIfAborted();
        while((ui.busy()||composing)&&!paused){await pause(120);signal.throwIfAborted();}
        if(paused)break;
        const page=await makeSlide(owner,signal);
        signal.throwIfAborted();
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
        await pause(100);
      }
    }catch(err){
      if(!signal.aborted){
        controller.abort();
        if(dialog.open)$('classStatus').textContent=err.message;
        else{error='Paused after slide '+owner.completed;ui.toast(err.message);}
      }
    }finally{
      if(job===controller){
        if(!signal.aborted&&owner!==book()&&owner.completed===owner.slideCount)ui.toast('Your new class is ready in Library.');
        job=null;buildingOwner=null;background=null;paused=false;
        $('createClass').disabled=false;
        $('hideClass').hidden=true;
        $('classSetup').hidden=false;
        $('liveSlide').open=false;
        preview.hidden=true;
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
      $('classSetup').hidden=true;
    }
    $('liveSlide').open=false;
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
  function newClass() {
    if (ui.busy()) return ui.toast('Finish or stop your current request first.');
    if (job) return ui.toast(paused ? 'Finishing the current section…' : 'Pause the current class before starting another.');
    $('classStatus').textContent = 'Your current work will stay in Library.';
    preview.hidden=true;
    $('topic').value = '';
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
  $('liveSlide').ontoggle=()=>{
    if($('liveSlide').open&&(!job||preview.hidden||!$('liveSlide').contains(preview)))$('liveSlide').open=false;
  };
  $('newClass').onclick = newClass;
  $('hideClass').onclick=()=>{dialog.close();showProgress();};
  const clarify=$('clarifyDialog'),refined=$('refinedTopic'),ideas=$('topicIdeas');
  function createClass(topic){
    $('topic').value=topic;
    if(clarify.open)clarify.close();
    start({id:uid(),topic,level:$('level').value,autoArt:$('autoArt').checked&&!$('autoArt').disabled,
      artScope:$('artScope').value,imageEngine:$('classImageEngine').value,outline:[],history:[],completed:0});
  }
  function checkRefinement(){
    const value=refined.value.trim();
    $('createRefined').disabled=!value||value===$('topic').value.trim();
    for(const button of ideas.children)
      button.setAttribute('aria-pressed',String(value===button.textContent));
  }
  $('classForm').onsubmit = e => {
    e.preventDefault();
    const topic=$('topic').value.trim();
    if(!topic)return $('topic').focus();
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
  return {chat,showChat,focusLabel,storyControl,waitForLesson,switchBook,removeBook,openExample,
    generating:()=>Boolean(job||composing)};
}

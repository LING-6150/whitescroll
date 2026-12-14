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
        ||owner.topic.slice(0,60)+' · '+roles[i];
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
// Add the new text to previously opened starter classes without replacing user edits.
for(const owner of shelf.books){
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
    (illustration?.id?'<button class="renderState viewPicture" data-picture="'+esc(illustration.id)+'">View Krea2 illustration '+icon('fit',14)+'</button>':
      illustration?'<p class="renderState" role="status">Preparing Krea2 illustration…</p>':'')+
    (lesson.imageError?'<p class="renderState" role="status">'+esc(lesson.imageError)+' Using the diagram.</p>':'')+
    (lesson.example?'<div class="worked"><h3>Worked example</h3><p>'+esc(lesson.example)+'</p></div>':'')+
    '<div class="check"><h3>'+icon('check',16)+' Quick check</h3><p>'+esc(lesson.question)+'</p>'+
    '<details><summary><span>Show answer</span><span>Hide answer</span>'+icon('down',14)+'</summary>'+
    '<p>'+esc(lesson.answer)+'</p></details></div>'+
    '<button class="discuss">'+icon('chat',17)+' Ask about this</button></aside>';
}

// Only the provider and model ID live in this tab. Credentials stay on the server.
const selectionKey='whitescroll.model';
let selection=JSON.parse(sessionStorage.getItem(selectionKey)||'null');
export function chooseModel(provider,model){
  selection={provider,model};
  sessionStorage.setItem(selectionKey,JSON.stringify(selection));
}
export function modelHeaders(){
  if(!selection)return {};
  const headers={'X-Whitescroll-Provider':selection.provider};
  if(selection.provider!=='local')headers['X-Whitescroll-Model']=selection.model;
  return headers;
}
export async function stream(kind, data, signal, onEvent=()=>{}) {
  const response = await fetch('/api/'+kind, {method:'POST',headers:{'Content-Type':'application/json',...modelHeaders()},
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
    if(reading && !reading.lesson.closest('.section:not(.expanded)')?.querySelector('#board'))stopReading();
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
    const data = {topic:owner.topic,level:owner.level,outline,page:pageName,context,question,
                  history:owner.history.slice(-4).map(turn=>({...turn,answer:turn.answer.slice(0,2500)}))};
    showChat();
    message('student', question, pageName);
    const target = message('tutor',background||composing ? 'Finishing the current section…' : 'Thinking…');
    const writing=ui.beginFollowUp(page.id,question);
    try {
      await waitForLesson(signal);
      target.textContent = 'Thinking…';
      let text = '';
      const {result} = await stream('chat',data,signal,event=>{
        if(event.event!=='delta'||signal.aborted)return;
        const log = $('messages');
        const follow = log.scrollHeight-log.scrollTop-log.clientHeight<64;
        text += event.text;
        target.textContent = text;
        writing.write(text);
        if (follow) log.scrollTop = log.scrollHeight;
      });
      signal.throwIfAborted();
      if(!result.answer?.trim())throw Error('No answer returned. Try again.');
      target.textContent = result.answer;
      writing.write(result.answer,true);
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
  const labels=['Motivation','Key terms','How it works','Comparison','Worked example','Application',
    'Misconception','Practice','Prediction','Review'];
  const total=10;
  function showProgress(error='') {
    const owner=buildingOwner||book(), active=owner===book();
    buildBar.hidden=dialog.open||!owner.outline||owner.completed>=total;
    if(buildBar.hidden)return;
    const running=job&&!job.signal.aborted&&!paused;
    $('buildLabel').textContent=error||(running?'Slide '+(owner.completed+1)+' of '+total:
      owner.completed+' of '+total+' ready');
    buildBar.querySelector('button').textContent=!active?(owner.completed?'Open':'Show'):(running?'Pause':'Resume');
  }

  function resetPreview(owner,index){
    $('previewHeading').textContent=owner.outline[index]||labels[index];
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
                   images,...storyContext(owner,index)};
    resetPreview(owner,index);
    const step=name=>{
      const status='Slide '+(index+1)+' of '+total+' · '+name;
      if(!index)$('classStatus').textContent=status;
      if(!paused)$('buildLabel').textContent=status;
    };
    step('Heading');
    let art=null, imageError='';
    function addPoint(label,detail,id){
      const point=document.createElement('li');
      // The preview uses the same local SVG as the committed card.
      if(id&&index!==total-1)point.innerHTML=cardIcon(id,0,0,32);
      const heading=document.createElement('strong');
      heading.textContent=label;
      point.append(heading,' · '+detail);
      $('previewPoints').append(point);
    }
    function launch(scene){
      if(art||images==='none'||!scene)return;
      $('previewRender').textContent='Preparing image…';
      art=generate(scene,text=>$('previewRender').textContent=text,signal)
        .then(id=>{
          if(signal.aborted)return;
          $('previewArt').src=imageURL(id);
          $('previewArt').hidden=false;
          $('previewRender').textContent='Krea2 image ready';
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
      while(owner.completed<total){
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
        if(owner!==book()&&owner.completed===total)ui.toast('Your new class is ready in Library.');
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
      shelf.books.push({id:uid(),volcanic:true,topic,level,outline,history:[],completed:1,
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
  $('classForm').onsubmit = e => {
    e.preventDefault();
    const topic = $('topic').value.trim();
    if (!topic) return $('topic').focus();
    start({id:uid(),topic,level:$('level').value,autoArt:$('autoArt').checked&&!$('autoArt').disabled,
      artScope:$('artScope').value,outline:[],history:[],completed:0});
  };
  $('cancelClass').onclick = () => {job?.abort();dialog.close();};
  dialog.oncancel = () => job?.abort();
  showProgress();
  return {chat,showChat,focusLabel,storyControl,waitForLesson,switchBook,openExample,
    generating:()=>Boolean(job||composing)};
}

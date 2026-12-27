import {createForcePlayback} from './force-playback.js';
import {createVectorPlayback} from './vector-playback.js';
import {icon} from '../shared/icons.js';
import {sentenceParts} from './narration.js';
import {escape as esc} from '../board/scene.js';
import {cueVisible} from '../board/lesson-view.js';

const reducedMotion=matchMedia('(prefers-reduced-motion: reduce)');

export function lessonCards(page){
  return page.objects.filter(o=>o.type==='card'||o.layout==='completeSquare').sort((a,b)=>a.index-b.index);
}

function ordered(lesson){
  return lesson.steps?.length&&lesson.steps.every((s,i)=>s.stepId===(lesson.index+1)+'.'+(i+1));
}

function seekMenu(lesson){
  if(!ordered(lesson)||!lesson.narrative)return '';
  const jump=(id,label)=>'<option value="'+id+'">'+label+'</option>';
  const page=lesson.index+1;
  return '<select class="seekCue" aria-label="Play from a lesson step">'+jump('','Jump to…')+
    lesson.steps.map((s,i)=>jump(s.stepId,'Step '+(i+1))).join('')+
    (lesson.example?jump(page+'.example.1','Example'):'')+jump(page+'.check.1','Quick check')+'</select>';
}

export function replayControls(p){
  const cards=lessonCards(p);
  const unit=cards[0]?.layout==='completeSquare'?'Line':'Card';
  return '<div class="replayBar" role="group" aria-label="Replay lesson">'+
    '<button class="replay" title="Replay slide from the beginning">'+icon('replay',15)+' Replay</button>'+
    (cards.length?'<span>'+unit+'</span>'+cards.map((o,i)=>{
      const label=esc('Replay '+unit.toLowerCase()+' '+(i+1)+(ordered(p.lesson)?'':' · '+o.text));
      return '<button data-card="'+i+'" data-object="'+esc(o.id)+'" aria-label="'+label+'" title="'+label+'">'+(i+1)+'</button>';
    }).join(''):'')+
    seekMenu(p.lesson)+'<button class="stopReplay" hidden>'+icon('stop',12)+' Stop</button></div>';
}

// Both silent replay and narration pass the cue's actual clock to the pen.
// Kokoro has no word timestamps, so place the beats at the corresponding
// phrases in the three preset explanations, as fractions of the clip.
const equationBeats=[
  {terms:[['linear',.10]],at:.54,note:'−4 ÷ 2 = −2'},
  {terms:[['add',.26],['subtract',.60]],at:.70,note:'+4 − 4 = 0',intro:'(−2)² = 4'},
  {terms:[['square',.16],['constant',.60]],at:.62,note:'−4 + 3 = −1'}
];
function createEquationPlayback(section){
  let overlay,frame,observer;
  function finish(){
    cancelAnimationFrame(frame);
    observer?.disconnect();
    overlay?.remove();
  }
  function show(i,duration,elapsed){
    finish();
    const beat=equationBeats[i];
    const row=section.querySelector('.layer > .currentCard');
    const heading=row?.querySelector('[data-formula-part="line"][data-formula-step="step-'+(i+1)+'"]');
    if(!beat||!heading)return; // Edited derivations no longer have term targets.
    // A sibling shares the camera but stays outside the equation's text
    // metrics, accessible name and pointer targets.
    const svg=name=>document.createElementNS(row.namespaceURI,name);
    overlay=svg('g');
    overlay.setAttribute('class','equationCue');
    overlay.setAttribute('aria-hidden','true');
    // Drag and erase previews change the row before committing the edit.
    // Keep the sibling in sync, including after the pen has finished moving.
    function followRow(){
      overlay.setAttribute('transform',row.getAttribute('transform'));
      overlay.style.display=row.style.visibility==='hidden'?'none':'';
    }
    followRow();
    observer=new MutationObserver(followRow);
    observer.observe(row,{attributeFilter:['transform','style']});
    row.after(overlay);
    const note=svg('text');
    const right=heading.querySelector('rect').getBBox().width-28;
    const title=heading.querySelector('text:last-child').getBBox();
    const room=right-title.x-title.width-20;
    note.setAttribute('x',right);
    note.setAttribute('y',55);
    overlay.append(note);
    const strokes=[];
    for(const [part,start] of beat.terms){
      const term=row.querySelector('[data-formula-part="'+part+'"]');
      if(!term)continue;
      const {x,y,width,height}=term.querySelector('rect').getBBox();
      const path=svg('path');
      path.setAttribute('d','M'+(x+13)+' '+(y+height-8)+' q'+(width/2-13)+' -4 '+(width-26)+' 0');
      path.setAttribute('stroke',term.querySelector('text').getAttribute('fill'));
      path.setAttribute('pathLength',1);
      path.style.visibility='hidden';
      overlay.append(path);
      strokes.push({path,start});
    }
    function tick(){
      const t=reducedMotion.matches||!duration?1:Math.max(0,elapsed()/duration);
      for(const stroke of strokes){
        const {path,start}=stroke;
        if(stroke.done||t<=start)continue;
        const amount=Math.min(1,(t-start)*10);
        path.setAttribute('stroke-dasharray',amount+' 1');
        path.style.visibility='visible';
        stroke.done=amount===1;
      }
      const calculation=t<.06?'':t>=beat.at?beat.note:beat.intro??'';
      if(note.textContent!==calculation){
        note.textContent=calculation;
        note.style.visibility=note.getComputedTextLength()<=room?'visible':'hidden';
      }
      if(t<beat.at||strokes.some(s=>!s.done))frame=requestAnimationFrame(tick);
    }
    tick();
  }
  return {show,finish,dispose:finish,owns:()=>false};
}

// Work only on the displayed section. A replay must never change saved art,
// the undo stack, or the result of exporting the board.
export function prepareStory(lesson,page,passage,lang,selected,resume,seek){
  const section=lesson.closest('.section');
  const narrative=passage.classList.contains('narrative')||!page.lesson.narrative;
  const steps=narrative&&page.lesson.steps;
  const guided=!!(narrative&&ordered(page.lesson));
  const parts=steps?.length?steps.map((s,i)=>(i?' ':'')+s.text):sentenceParts(passage.textContent,lang);
  const cards=lessonCards(page);
  // Explicit cue bindings are authoritative. Old paragraphs use display order.
  const at=(i,n)=>Math.round(i*(parts.length-1)/Math.max(1,n-1));
  const cardAt=cards.map((o,i)=>{
    if(!steps?.length)return narrative&&page.lesson.cardCues?.[i]<parts.length?page.lesson.cardCues[i]:at(i,cards.length);
    const card=o.storyIndex??o.index??i;
    const cue=steps.findIndex(s=>s.card===card);
    return cue>=0?cue:Math.min(card,parts.length-1);
  });
  const image=page.lesson.imageCue;
  const imageAt=image?.containsAnswer?Infinity:steps?.[image?.first]?image.first:Infinity;
  const target=cardAt[selected]??0;
  const frames=[],paragraphs=[],staged=[],animations=[];
  let equation,visibleCue=0;
  let pen=steps?.length?
    (page.lesson.completeSquare?createEquationPlayback(section):createForcePlayback(section)):undefined;
  function stage(node,when,card=false,delay=0,part,change=false){
    if(node&&!pen?.owns(node))staged.push({node,when,card,delay,part,change:change||card||!!part});
  }
  function paragraph(node,pieces,kind){
    paragraphs.push([node,node.textContent]);
    node.replaceChildren();
    for(const [j,text] of pieces.entries()){
      const span=document.createElement('span');
      span.textContent=text;
      span.dataset.stepId=kind?(page.lesson.index+1)+'.'+kind+'.'+(j+1):
        steps?.[frames.length]?.stepId??(page.lesson.index+1)+'.'+(frames.length+1);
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
      const when=selected!==undefined&&cardAt[i]===target&&i!==selected?Infinity:cardAt[i];
      reveal.set(o.id,when);
      // Keep the problem visible while the first audio clip loads.
      if(o.layout==='completeSquare'){
        if(when===0)equation=byId.get(o.id);
        else byId.get(o.id)?.classList.add('upcoming');
      }
      stage(byId.get(o.id),when,true);
      stage(lesson.querySelector('[data-card="'+i+'"]'),when,true);
    });
    for(const o of page.objects){
      const node=byId.get(o.id);
      if(!node)continue;
      if(o.type==='followup'||o.sketch||o.privateSketch){
        node.classList.add('upcoming');
        stage(node,Infinity);
        continue;
      }
      if(o.type==='link'&&(reveal.has(o.a)||reveal.has(o.b)))
        stage(node,Math.max(reveal.get(o.a)??0,reveal.get(o.b)??0),false,0,null,true);
      // An explicit safe illustration is evidence for the prediction. Only
      // its card and newly calculated marks wait for the end of the cue.
      if(o.type==='art'&&o.krea)stage(node,imageAt);
      if(o.vectorSource)stage(node,Math.min(o.vectorStep,parts.length-1),false,0,null,true);
      if(o.type==='vector'){
        const groups=node.querySelectorAll('.slideIllustration > g');
        let prior=-1,delay=0;
        groups.forEach((part,i)=>{
          const exact=steps?.length?steps.findIndex(s=>i<s.strokes):-1;
          const when=exact>=0?exact:cardAt[o.parts[i].step]??at(i,groups.length);
          delay=when===prior?delay+130:0;
          stage(part,when,false,delay,o.parts[i]);
          prior=when;
        });
      }
    }
    // The original hand-drawn plant has five groups of symbols and arrows.
    if(!cards.length&&page.objects[1]?.name==='plant'&&page.objects[17]?.type==='equation'){
      page.objects.slice(2,17).forEach((o,i)=>stage(byId.get(o.id),at(Math.floor(i/3),5)));
      stage(byId.get(page.objects[17].id),parts.length-1);
    }
    // The placeholder survives replacement of the status by a late View button.
    // Unclassified legacy art is accessible manually, never auto-revealed.
    stage(lesson.querySelector('.imageStatus'),image?imageAt:0);
    for(const selector of ['.worked','.check']){
      const box=lesson.querySelector(selector);
      if(!box)continue;
      stage(box,frames.length);
      const p=box.querySelector('p');
      paragraph(p,sentenceParts(p.textContent,lang),selector==='.worked'?'example':'check');
    }
  }
  // Compare the saved teaching cues with the current lesson, ignoring new ink,
  // tutor replies, camera changes and card positions.
  const cues=frames.map((frame,i)=>JSON.stringify([frame.dataset.stepId,frame.textContent,steps?.[i]?.strokes,steps?.[i]?.hold,steps?.[i]?.view,steps?.[i]?.fold,imageAt,
    cards.filter((_,j)=>narrative&&cardAt[j]===i).map(o=>[o.id,o.text,o.detail])]));
  let start=seek?Math.max(0,frames.findIndex(f=>f.dataset.stepId===seek)):target;
  if(resume){
    start=Math.min(resume.index,selected===undefined?frames.length-1:target);
    const changed=cues.findIndex((cue,i)=>cue!==resume.cues[i]);
    if(changed>=0)start=Math.min(start,changed);
  }
  // Only an intact ordered illustration can use cumulative stroke counts.
  // Keep legacy, ungrouped and specialised lessons on their existing paths.
  if(!pen&&steps?.length){
    const vectors=page.objects.filter(o=>o.type==='vector');
    if(vectors.length===1&&steps.at(-1).strokes===vectors[0].parts.length&&
       steps.every((s,i)=>Number.isInteger(s.strokes)&&s.strokes>=(steps[i-1]?.strokes??0))){
      pen=createVectorPlayback(steps,staged,i=>{
        if(steps[i]?.view)section.dispatchEvent(new CustomEvent('lessonframe',{detail:steps[i].stepId}));
      },!!page.lesson.study||steps.some(s=>s.fold));
    }
  }
  if(narrative&&!page.lesson.completeSquare){
    // Stage before fetching audio, including image-only and legacy pages.
    for(const {node,when} of staged){
      if(!node.hasAttribute('data-card'))node.classList.toggle('upcoming',when>=start);
    }
  }
  // Resizing refits the board and scrolls back to the section's start.
  // Keep the current line in view without restarting its animation or audio.
  function focusEquation(){
    if(equation)keepVisible(visibleCue,equation);
  }
  if(page.lesson.completeSquare)window.addEventListener('resize',focusEquation);
  let active=-1,finished=-1,disposed=false,ellipsis;
  if(guided&&start>0)project(start-1,false);
  function show(i){
    if(disposed||!frames[i]||i<=active)return;
    active=i;
    for(const {node,when,card,delay,change} of staged){
      const timed=when===i&&!!pen?.owns(node);
      const visible=cueVisible(when,i,change&&steps?.[i]?.hold,false);
      if(node.hasAttribute('data-card')){
        if(when===i)node.setAttribute('aria-current','step');
        else node.removeAttribute('aria-current');
      }else node.classList.toggle('upcoming',!visible||timed);
      if(card)node.classList.toggle('currentCard',when===i);
      if(visible&&when===i&&!timed&&node instanceof SVGElement&&!node.querySelector("image")&&!reducedMotion.matches)
        animations.push(node.animate([{opacity:0},{opacity:1}],{duration:240,delay,fill:'backwards'}));
    }
    frames[visibleCue].classList.remove('spoken');
    frames[i].classList.add('spoken');
    if(guided&&!steps[i]?.hold)project(i);
    visibleCue=i;
    if(page.lesson.completeSquare)equation=section.querySelector('.layer > .currentCard');
    keepVisible(i,equation);
  }
  function project(i,announce=true){
    ellipsis?.remove();
    const range=steps[i]?.fold;
    let mark=0;
    for(const {node,part} of staged){
      if(!part)continue;
      const folded=range&&mark>=range[0]&&mark<=range[1];
      node.classList.toggle('folded',!!folded);
      if(folded&&mark===range[0]){
        const original=node.querySelector('text');
        if(original){
          ellipsis=original.cloneNode(false);
          ellipsis.textContent='…';
          ellipsis.classList.add('foldMarker');
          original.after(ellipsis);
        }
      }
      mark++;
    }
    section.dataset.lessonStep=frames[i].dataset.stepId;
    if(announce)performance.mark("whitescroll.lesson.cue",{detail:section.dataset.lessonStep});
  }
  function finish(i){
    if(disposed||i!==active||finished===i)return;
    finished=i;
    pen?.finish();
    if(steps?.[i]?.hold){
      for(const {node,when,change} of staged){
        if(change&&when===i)node.classList.toggle('upcoming',!cueVisible(when,i,true,true));
      }
      if(guided)project(i);
    }
  }
  function keepVisible(i,row){
    // Keep a long worked example and the quick check above the phone toolbar.
    const scroll=document.getElementById('scroll'),viewport=scroll.getBoundingClientRect();
    const rect=frames[i].getBoundingClientRect();
    if(section.classList.contains('figureReplay')&&i<parts.length&&innerWidth<=980){
      scroll.scrollTop=section.offsetTop;
      return;
    }
    // The equation can be above or below the cue on a short screen.
    // Scroll only as far as needed to show both, prioritizing the equation.
    if(row){
      const line=row.getBoundingClientRect();
      const top=Math.min(rect.top,line.top),bottom=Math.max(rect.bottom,line.bottom);
      const both=bottom-top+16<=viewport.height;
      const from=(both?top:line.top)-viewport.top-8;
      const to=(both?bottom:line.bottom)-viewport.bottom+8;
      scroll.scrollTop+=Math.max(to,Math.min(0,from));
    }else if(((resume&&i===start)||(page.lesson.completeSquare&&frames[i].closest('.check,.worked')))&&
             (rect.top<viewport.top||rect.bottom>viewport.bottom))
      scroll.scrollTop=Math.min(section.offsetTop+section.offsetHeight-scroll.clientHeight,
        scroll.scrollTop+rect.top-viewport.top-32);
    else if(rect.bottom>viewport.bottom&&rect.top<viewport.bottom+80)
      scroll.scrollTop+=rect.bottom-viewport.bottom+16;
  }
  function restore(){
    disposed=true;
    ellipsis?.remove();
    delete section.dataset.lessonStep;
    window.removeEventListener('resize',focusEquation);
    pen?.dispose();
    section.classList.remove('playingStory');
    for(const animation of animations)animation.cancel();
    for(const [node,text] of paragraphs)node.textContent=text;
    for(const {node} of staged){
      node.classList.remove('upcoming','currentCard','folded');
      if(node.hasAttribute('data-card'))node.removeAttribute('aria-current');
    }
  }
  return {frames,force:pen,start,index:start,cues,clip:resume?.clip,end:selected===undefined?frames.length:target+1,
    guided,show,finish,focusEquation,restore};
}

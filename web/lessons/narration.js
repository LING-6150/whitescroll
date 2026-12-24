import {apiFetch} from '../shared/runtime.js';

export function sentenceParts(text,lang){
  if(Intl.Segmenter)
    return Array.from(new Intl.Segmenter(lang,{granularity:'sentence'}).segment(text),s=>s.segment);
  return text.match(/[^.!?。！？]+[.!?。！？]*\s*|[.!?。！？]+\s*/gu)||[text];
}

export function readingTime(text,lang){
  const count=Intl.Segmenter?
    Array.from(new Intl.Segmenter(lang,{granularity:'word'}).segment(text)).filter(s=>s.isWordLike).length:
    text.trim().split(/\s+/).length;
  return Math.max(1700,count*320);
}

export const listenTitle='Read aloud with Kokoro on this computer';

export async function narrate(story,lang,listen,signal,automatic=false){
  // Open audio during the click, before waiting for local inference.
  const context=new AudioContext();
  let source,paused,release;
  if(story.guided){
    story.pause=()=>{
      paused=new Promise(resolve=>release=resolve);
      context.suspend();
    };
    story.resume=()=>{
      context.resume();
      paused=null;
      release();
    };
  }
  signal.addEventListener('abort',()=>{
    release?.();
    source?.stop();
    context.close();
  },{once:true});
  async function load(i){
    try{
      const text=story.frames[i].textContent.trim();
      // Keep only the interrupted cue in memory. A changed cue needs new audio.
      if(story.clip?.text===text&&story.clip.lang===lang)return story.clip;
      const response=await apiFetch('/api/speech',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({text,lang}),signal});
      if(response.status===404)return {error:'Restart Whitescroll to enable Kokoro narration.'};
      if(!response.ok)return {error:(await response.json()).error};
      return {text,lang,buffer:await context.decodeAudioData(await response.arrayBuffer())};
    }catch{
      return {error:'Could not play Kokoro audio. Check that Whitescroll is running.'};
    }
  }
  await context.resume();
  signal.throwIfAborted();
  let pending=load(story.start);
  for(let i=story.start;i<story.end;i++){
    story.index=i;
    listen.setAttribute('aria-busy','true');
    const clip=await pending;
    while(paused&&!signal.aborted)await paused;
    const {buffer,error}=clip;
    signal.throwIfAborted();
    // Generating the first clip can outlast a foreground tab.
    if(automatic&&i===story.start&&document.hidden)return;
    if(error)throw Error(error);
    listen.removeAttribute('aria-busy');
    if(i===story.start)performance.mark("whitescroll.lesson.audioReady");
    story.clip=clip;
    source=context.createBufferSource();
    source.buffer=buffer;
    source.connect(context.destination);
    const ended=new Promise(resolve=>source.onended=resolve);
    story.show(i);
    // Start the pen on the audio clock after layout and decoding are done.
    const start=context.currentTime;
    source.start(start);
    if(i===story.start)performance.mark("whitescroll.lesson.audioStart");
    story.force?.show(i,buffer.duration*1000,()=>(context.currentTime-start)*1000,buffer);
    // Prepare just the next cue. A failed prefetch should let this one finish.
    if(i+1<story.end)pending=load(i+1);
    await ended;
    source=null;
    while(paused&&!signal.aborted)await paused;
    signal.throwIfAborted();
    story.finish?.(i);
  }
}

// Timings are phrase estimates, not word timestamps. Use the same clock for
// recorded narration and silent replay. Keep all times here in seconds.
const reducedMotion=matchMedia('(prefers-reduced-motion: reduce)');
const question=text=>/[?？]\s*$/u.test(text);
const tokens=text=>text.normalize('NFKC').match(/[A-Za-z]+|\d+|\p{L}/gu)??[];

// A short pause near a clause boundary makes a better drawing cue than
// evenly dividing the whole clip. Silent replay has no waveform to inspect.
function speech(buffer,duration){
  const gaps=[];
  if(!buffer?.getChannelData)return {start:0,end:duration,gaps};
  const samples=buffer.getChannelData(0),size=Math.max(1,Math.round(buffer.sampleRate/100));
  let start,end;
  for(let i=0;i+size<=samples.length;i+=size){
    let sum=0;
    for(let j=i;j<i+size;j++)sum+=samples[j]*samples[j];
    if(sum/size<=.005**2)continue;
    const at=i/buffer.sampleRate;
    start??=at;
    if(end!==undefined&&at-end>.12)gaps.push(at);
    end=at;
  }
  return {start:start??0,end:end??duration,gaps};
}

// Prefer the complete label, then a short distinctive fragment. Don't
// anchor an equation to an isolated digit it happens to share with the cue.
function mention(words,label){
  const parts=tokens(label);
  for(let n=Math.min(parts.length,8);n>0;n--){
    for(let j=parts.length-n;j>=0;j--){
      const key=parts.slice(j,j+n);
      if(n===1&&parts.length>2&&/^\d+$/.test(key[0]))continue;
      if(n===1&&parts.length>1&&!/\d|[A-Z]|^.{2,}$/u.test(key[0]))continue;
      const i=words.findIndex((_,k)=>key.every((word,h)=>word===words[k+h]));
      if(i>=0)return (i+.15)/words.length;
    }
  }
}

// scene.sketchParts stores the resolved stroke colour, not its source name.
const colours=new Map([
  ['#246cba',/蓝|\bblue\b/i],['#d57a0b',/橙|\borange\b/i],
  ['#087563',/绿|\bgreen\b/i],['#c64a3d',/红|\bred\b/i],['#8051b3',/紫|\bpurple\b/i]
]);

// Preserve operators and match complete numbers and words. For example,
// neither "4" in "24" nor "2+2=4" in "2+2" is a spoken label.
function labelTokens(text){
  return text.normalize('NFKC').match(/[A-Za-z]+|\d+(?:[.,]\d+)*|[^\s]/gu)??[];
}

function beats(text,parts,buffer,duration){
  const {start,end,gaps}=speech(buffer,duration);
  const words=tokens(text),length=end-start;
  const clauses=text.split(/[,，;；。!?！？]+/).map(s=>s.trim()).filter(Boolean);
  const anchors=parts.map(part=>part.text?mention(words,part.text):undefined);
  const times=anchors.map((anchor,i)=>{
    if(anchor!==undefined)return start+length*anchor-.15;
    const at=start+length*(.03+.74*i/parts.length);
    return gaps.find(gap=>Math.abs(gap-at)<Math.min(.46,length*.09))??at;
  });
  // Leave room for each shape before its label, even on short clips.
  const spacing=Math.min(.32,length/(parts.length+1));
  for(let i=1;i<times.length;i++){
    // A following, unspoken symbol must not pull a named label forward.
    if(anchors[i-1]!==undefined&&times[i]<=times[i-1])times[i]=times[i-1]+spacing;
  }
  for(let i=times.length-2;i>=0;i--){
    times[i]=Math.min(times[i],times[i+1]-spacing);
  }
  let next=start;
  for(const [i,part] of parts.entries()){
    let at=Math.max(times[i],next);
    let separation=spacing;
    // A curve can precede the *other* curve's number in the drawing.
    // Keep that order but let the label appear while the pen is moving.
    const colour=colours.get(part.color);
    if(colour&&part.type==='pen'){
      const j=clauses.findIndex(c=>colour.test(c));
      if(j>0){
        const boundary=clauses.length===gaps.length+1?gaps[j-1]:start+length*j/clauses.length;
        at=Math.max(at,boundary-Math.min(.33,length*.06));
        separation=Math.min(spacing,.025);
      }
    }
    times[i]=Math.min(duration,at);
    next=times[i]+separation;
  }
  // With no explicit answer cue, hold the identifying arrow, unknown
  // name or assignment and everything following it until audio ends.
  if(question(text)){
    const identifies=/\b(which|who|whose)\b|哪[个一只种]|谁/i.test(text);
    const spoken=labelTokens(text);
    const first=parts.findIndex(p=>{
      if(p.type==='arrow')return identifies;
      if(p.type!=='text')return false;
      if(identifies&&/[:：=]/.test(p.text))return true;
      const label=labelTokens(p.text);
      return !spoken.some((_,i)=>label.every((token,k)=>token===spoken[i+k]));
    });
    if(first>=0)times.fill(duration,first);
  }
  return times;
}

function trace(node,part){
  if(!['pen','arrow','circle','box'].includes(part.type))return;
  const line=node.querySelector('path,rect,circle');
  if(!line)return;
  // As in force-playback, keep the second arrowhead stroke from
  // starting at the same time as the tail.
  const original=part.type==='arrow'&&line.getAttribute('d');
  if(original)line.setAttribute('d','M'+original.slice(1).replace('M','L'));
  const size=line.getTotalLength(),dash=line.getAttribute('stroke-dasharray');
  return {
    duration:Math.min(.95,Math.max(.18,size/375)),
    paint(fraction){
      line.setAttribute('stroke-dasharray',size*(1-(1-fraction)**1.45)+' '+(size+2));
    },
    restore(){
      if(original)line.setAttribute('d',original);
      if(dash===null)line.removeAttribute('stroke-dasharray');
      else line.setAttribute('stroke-dasharray',dash);
    }
  };
}

export function createVectorPlayback(steps,staged,onReveal,measured=false){
  const timed=staged.filter(s=>s.part||s.node instanceof SVGElement&&(s.card||s.node.hasAttribute('data-link')));
  const owned=new Set(timed.map(s=>s.node));
  let frame,queue=[],held,restart;
  function clear(reveal){
    cancelAnimationFrame(frame);
    restart=undefined;
    for(const entry of queue){
      entry.pen?.restore();
      if(reveal)entry.node.classList.remove('upcoming');
    }
    queue=[];
    if(reveal&&held!==undefined)onReveal?.(held);
    held=undefined;
  }
  function show(i,durationMs,elapsedMs,buffer){
    clear(true);
    if(!steps[i])return;
    const duration=durationMs/1000,text=steps[i].text;
    const current=timed.filter(s=>s.when===i);
    const parts=current.filter(s=>s.part).map(s=>s.part);
    // Versioned lessons specify reveal boundaries and holds. No wording or
    // colour inference is needed to place the marks on the audio timeline.
    const guided=steps[i].stepId!==undefined;
    const hold=guided?steps[i].hold:question(text);
    if(hold)held=i;
    else onReveal?.(i);
    // Computed lines, points and captions form a single checked reading.
    // Never leave a partially drawn measurement on pause or on a direct seek.
    const atomic=guided&&measured;
    const times=guided?parts.map((_,j)=>hold?duration:atomic?0:duration*.72*j/parts.length):
      beats(text,parts,buffer,duration);
    const cardAt=hold?duration:atomic?0:Math.max(0,times.at(-1)??0,duration-.42);
    let k=0;
    queue=current.map(({node,part})=>({node,part,at:part?times[k++]:cardAt}));
    function tick(){
      const now=elapsedMs()/1000;
      let pending=false;
      for(const entry of queue){
        if(entry.done||entry.at>=duration)continue; // finish() reveals answers.
        if(now<entry.at){pending=true;continue;}
        if(!entry.started){
          entry.started=true;
          entry.node.classList.remove('upcoming');
          if(entry.part&&!atomic&&!reducedMotion.matches)entry.pen=trace(entry.node,entry.part);
        }
        const {pen}=entry;
        if(pen&&!reducedMotion.matches&&now-entry.at<pen.duration){
          pen.paint((now-entry.at)/pen.duration);
          pending=true;
        }else{
          pen?.restore();
          entry.pen=null;
          entry.done=true;
        }
      }
      restart=pending?tick:undefined;
      if(pending)frame=requestAnimationFrame(tick);
    }
    tick();
  }
  return {show,finish:()=>clear(true),dispose:()=>clear(false),owns:node=>owned.has(node),
    pause:()=>cancelAnimationFrame(frame),resume:()=>restart?.()};
}

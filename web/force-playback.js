// Fractions of the recorded cue. In both scripts, the first sentence
// describes weight and the second describes the ramp's normal force.
const timing={
  Weight:   [1,0,.34],
  Normal:   [1,.40,.40],
  Friction: [2,0,.55]
};
const reduced=matchMedia('(prefers-reduced-motion: reduce)');

function circleLabel(label,color){
  const {x,y,width,height}=label.getBBox();
  const ring=document.createElementNS('http://www.w3.org/2000/svg','ellipse');
  const attrs={class:'forceCircle',fill:'none',stroke:color,'stroke-width':2.5,
    'stroke-linecap':'round','pointer-events':'none','aria-hidden':true,pathLength:1,
    transform:'translate('+(x+width/2)+' '+(y+height/2)+') rotate(-5)',
    rx:width/2+7,ry:height/2+5};
  for(const [name,value] of Object.entries(attrs))ring.setAttribute(name,value);
  label.append(ring);
  return ring;
}

// strokePath lifts the pen between the arrowhead's two legs. Retrace the
// first leg while drawing so the dash doesn't restart at the tip.
function pen(arrow,label){
  const path=arrow.querySelector('path:not(.forceHit)');
  const hit=arrow.querySelector('.forceHit');
  const original=path.getAttribute('d');
  const continuous='M'+original.slice(1).replace('M','L');
  const [cue,start,end]=timing[arrow.dataset.force];
  let previous,ring;
  return (i,t)=>{
    const active=i===cue;
    const amount=i<cue||active&&t<start?0:
      !active||t>=end?1:(t-start)/(end-start);
    if(previous!==amount){
      arrow.classList.toggle('upcoming',amount===0);
      label.classList.toggle('upcoming',amount<1);
      // An invisible .forceHit still catches pointer-events:stroke.
      if(!amount)arrow.setAttribute('display','none');
      else arrow.removeAttribute('display');
      // During a trace only the painted stroke should accept a question.
      if(amount>0&&amount<1){
        hit.setAttribute('display','none');
        path.setAttribute('d',continuous);
        path.setAttribute('pathLength',1);
        path.setAttribute('stroke-dasharray',amount+' 1');
      }else{
        hit.removeAttribute('display');
        path.setAttribute('d',original);
        path.removeAttribute('pathLength');
        path.removeAttribute('stroke-dasharray');
      }
      previous=amount;
    }
    if(active&&arrow.dataset.force==='Normal'&&amount===1&&t<1){
      ring??=circleLabel(label,path.getAttribute('stroke'));
      ring.setAttribute('stroke-dasharray',Math.min(1,(t-end)/(.70-end))+' 1');
    }else if(ring){
      ring.remove();
      ring=null;
    }
  };
}

export function createForcePlayback(section){
  // bindForces marks only intact pairs on the teaching diagram, grouped
  // or ungrouped. Leave unpaired labels (e.g. zero friction) to the story.
  const pens=[],owned=new Set();
  for(const arrow of section.querySelectorAll('.layer [data-force-part="arrow"]')){
    const label=section.querySelector('.layer [data-force="'+arrow.dataset.force+'"][data-force-part="label"]');
    pens.push(pen(arrow,label));
    owned.add(arrow);
    owned.add(label);
  }
  if(!pens.length)return;
  let frame,index=-1;
  function paint(t){
    for(const draw of pens)draw(index,t);
  }
  paint(0);
  function show(i,durationMs,elapsedMs){
    cancelAnimationFrame(frame);
    index=i;
    if(reduced.matches)return paint(.70);
    function tick(){
      const t=durationMs>0?Math.max(0,elapsedMs()/durationMs):1;
      paint(t);
      if(i===1&&t<.70||i===2&&t<.55)frame=requestAnimationFrame(tick);
    }
    tick();
  }
  function finish(){
    cancelAnimationFrame(frame);
    paint(1);
  }
  function dispose(){
    index=Infinity;
    finish();
    for(const node of owned)if(!node.classList.length)node.removeAttribute('class');
  }
  return {show,finish,dispose,owns:node=>owned.has(node)};
}

import {icon} from '../shared/icons.js';

const distance=([x,y],[u,v])=>Math.hypot(x-u,y-v);
function bounds(strokes){
  let left=Infinity,top=Infinity,right=-Infinity,bottom=-Infinity;
  for(const stroke of strokes)for(const [x,y] of stroke){
    left=Math.min(left,x);right=Math.max(right,x);
    top=Math.min(top,y);bottom=Math.max(bottom,y);
  }
  return {left,top,right,bottom,w:right-left,h:bottom-top};
}

// Sample at equal distances along the ink. Pen speed, pauses and lifting the
// pen between segments should not change how much each part of a digit counts.
function sample(strokes,count){
  const segments=[];
  let length=0;
  for(const stroke of strokes)for(let i=1;i<stroke.length;i++){
    const a=stroke[i-1],b=stroke[i],d=distance(a,b);
    if(d)segments.push({a,b,d,end:length+=d});
  }
  const points=[];
  for(let i=0,j=0;length&&i<count;i++){
    const offset=length*i/(count-1);
    while(j<segments.length-1&&offset>segments[j].end)j++;
    const {a,b,d,end}=segments[j],t=(end-offset)/d;
    points.push([b[0]+(a[0]-b[0])*t,b[1]+(a[1]-b[1])*t]);
  }
  return {points,length};
}

function shape(strokes){
  const {left,top,w,h}=bounds(strokes);
  // Keep some aspect information so a narrow 1 cannot inflate into a loop.
  const width=Math.max(.48*h,(w+.65*h)/2);
  const scaled=strokes.map(s=>s.map(([x,y])=>[(x-left-w/2)/width*.65,(y-top)/h]));
  return sample(scaled,56);
}

// Hand-drawn centerlines. Include 6–9 as competing shapes so that a close
// match to an out-of-range number can veto a weaker match to a legal one.
const examples=[
  ['3,0 1,1 0,4 0,7 1,9 3,10 5,9 6,6 6,3 5,1 3,0'],
  ['0,0 0,10','0,2 2,0 1,10','0,2 3,0 3,10','0,3 3,0 3,10 / 0,10 6,10','0,10 6,10 / 3,10 3,0'],
  ['0,2 1,1 3,0 5,0 6,2 6,3 5,5 0,10 7,10',
   '0,3 1,1 3,0 5,1 6,3 5,5 0,10 7,10',
   '0,2 2,0 4,0 6,2 6,4 4,7 0,10 1,8 4,9 7,10'],
  ['0,0 6,0 6,5 0,5 6,5 6,10 0,10','0,1 2,0 4,0 6,1 6,3 5,4 2,5 5,5 6,6 6,8 5,9 3,10 1,10 0,9',
   '0,0 6,0 2,5 4,5 6,6 6,9 4,10 0,10',
   '0,1 3,0 5,1 6,3 3,5 6,7 5,9 3,10 0,9'],
  ['5,0 0,7 7,7 / 5,0 5,10','2,0 0,6 7,6 / 5,1 5,10',
   '0,0 0,6 6,6 / 5,0 5,10','0,0 0,6 6,6 / 6,0 6,10'],
  ['6,0 1,0 0,5 2,4 4,4 6,5 6,8 5,9 3,10 1,10 0,9',
   '6,0 0,0 0,5 4,5 6,6 6,9 4,10 0,10'],
  ['6,0 2,0 0,2 0,8 2,10 4,10 6,8 6,6 4,4 2,4 0,6',
   '5,0 2,2 0,5 0,8 2,10 4,10 6,8 6,6 4,5 2,5 0,7'],
  ['0,0 6,0 1,10','0,0 6,0 3,6 3,10 / 1,5 6,5'],
  ['3,5 0,3 1,1 3,0 5,1 6,3 3,5 0,7 1,9 3,10 5,9 6,7 3,5'],
  ['6,2 4,0 2,0 0,2 0,4 2,5 4,5 6,3 6,0 6,6 4,10']
].map(variants=>variants.map(drawing=>shape(drawing.split(' / ').map(
  stroke=>stroke.split(' ').map(pair=>pair.split(',').map(Number))))));

// Bidirectional nearest-point distance is independent of stroke order and
// direction. Check both directions to penalize missing and extra lines.
function error(points,target){
  let sum=0,worst=0;
  for(const [x,y] of points){
    let nearest=Infinity;
    for(const [u,v] of target)nearest=Math.min(nearest,(x-u)**2+(y-v)**2);
    sum+=nearest;
    worst=Math.max(worst,nearest);
  }
  return Math.sqrt(sum/points.length)+.25*Math.sqrt(worst);
}

function area(points){
  return Math.abs(points.reduce((sum,[x,y],i)=>{
    const [u,v]=points[(i+1)%points.length];
    return sum+x*v-y*u;
  },0))/2;
}

function digit(strokes){
  const {w,h}=bounds(strokes);
  if(h<18||w>1.25*h||strokes.length>4)return null;
  const ink=shape(strokes);
  const scores=examples.map((variants,value)=>{
    const score=Math.min(...variants.map(t=>
      (error(ink.points,t.points)+error(t.points,ink.points))/2+.06*Math.abs(ink.length-t.length)));
    return {value,score};
  });
  const [best,next]=scores.sort((a,b)=>a.score-b.score);
  if(best.value>5||best.score>.108||next.score-best.score<.02)return null;
  // A rectangle or open U is a poor zero. A short 7 can resemble a 1
  // but has a horizontal cap where a handwritten 1 has a rising hook.
  if(best.value===0&&strokes.length===1){
    const s=strokes[0];
    if(distance(s[0],s.at(-1))>.3*h||area(s)>.87*w*h)return null;
  }
  if(best.value===1){
    const cap=bounds([ink.points.filter(([,y])=>y<.065)]);
    if(cap.w>.19||ink.length<1.06&&w>.15*h)return null;
  }
  return best.value;
}

function recognize(strokes){
  if(!strokes.length||strokes.length>6)return null;
  const sorted=strokes.map(s=>({stroke:s,...bounds([s])})).sort((a,b)=>a.left-b.left);
  const first=sorted[0];
  if(sorted.some(s=>Math.max(s.w,s.h)<4))return null;
  // A sign must be separate from the digit and centered near its midline.
  if(sorted.length>1&&first.h<.3*first.w){
    const second=sorted[1],plus=second.left<first.right;
    const rest=sorted.slice(plus?2:1).map(s=>s.stroke);
    if(rest.length&&bounds(rest).left>first.right){
      const {left,h,top}=bounds(rest),mid=(first.top+first.bottom)/2;
      if(first.w<.14*h||first.w>1.1*h||left-first.right>h||
        Math.abs(mid-top-h/2)>.29*h||sample([first.stroke],2).length>first.w*1.25)return null;
      if(plus&&(second.w>.3*second.h||second.h>.85*h||second.h<first.w*.45||
        second.top>mid-.1*second.h||second.bottom<mid+.1*second.h||
        Math.abs(second.left+second.w/2-first.left-first.w/2)>.3*first.w))return null;
      const n=digit(rest);
      return plus||n===null||n===0?n:-n;
    }
  }
  return digit(strokes);
}

function inside([x,y],polygon){
  let hit=false;
  for(let i=0,j=polygon.length-1;i<polygon.length;j=i++){
    const [u,v]=polygon[i],[a,b]=polygon[j];
    if((v>y)!==(b>y)&&x<u+(a-u)*(y-v)/(b-v))hit=!hit;
  }
  return hit;
}

const display=n=>String(n).replace('-','−');

export function mountInk(host,{parameter,value,onConfirm,onCancel}){
  host.innerHTML=`
    <div class="squareInk">
      <div class="inkTitle">
        <h2 id="inkHeading">Write a value for <em></em></h2>
        <span></span>
      </div>
      <p id="inkHelp">Write an integer from −5 to 5. Choose <strong>Lasso</strong> and circle the number, including its sign.</p>
      <div class="inkTools" role="group" aria-label="Drawing tools">
        <button type="button" id="inkWrite">${icon('pen',17)} Write</button>
        <button type="button" id="inkLasso"><svg width="17" height="17" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><ellipse cx="12" cy="10" rx="10" ry="7"/><circle cx="7" cy="16" r="2" fill="white"/><path d="M8 18q2 5 10 2"/></svg> Lasso</button>
        <button type="button" id="inkUndo" title="Undo stroke" aria-label="Undo stroke">${icon('undo',18)}</button>
        <button type="button" id="inkClear" title="Clear pad" aria-label="Clear pad">${icon('trash',18)}</button>
      </div>
      <svg id="inkPad" role="img" aria-label="Handwriting pad" aria-describedby="inkHelp" preserveAspectRatio="none">
        <g></g><polyline id="inkLoop" />
      </svg>
      <div id="inkStatus" role="status"></div>
      <div class="inkActions">
        <label for="inkValue"></label>
        <select id="inkValue" aria-describedby="inkStatus">
          <option value="">Choose</option>
          ${Array.from({length:11},(_,i)=>`<option value="${i-5}">${display(i-5)}</option>`).join('')}
        </select>
        <button type="button" id="inkCancel">Cancel</button>
        <button type="button" class="primary" id="inkConfirm">Confirm</button>
      </div>
    </div>`;
  const get=id=>host.querySelector('#ink'+id);
  const pad=get('Pad'),lines=pad.querySelector('g'),loop=get('Loop'),status=get('Status');
  const write=get('Write'),lasso=get('Lasso'),undo=get('Undo'),clear=get('Clear');
  const select=get('Value'),confirm=get('Confirm');
  host.querySelector('em').textContent=parameter;
  host.querySelector('.inkTitle span').textContent=parameter+' = '+display(value);
  host.querySelector('label').textContent=parameter+' =';
  select.setAttribute('aria-label','Value for '+parameter);

  const strokes=[];
  let drawing,selecting;
  function review(message,n=null,uncertain=false){
    select.value=n===null?'':String(n);
    confirm.disabled=select.value==='';
    status.textContent=message;
    status.classList.toggle('uncertain',uncertain);
  }
  function reset(useLasso){
    selecting=useLasso;
    write.setAttribute('aria-pressed',!selecting);
    lasso.setAttribute('aria-pressed',selecting);
    lasso.disabled=undo.disabled=clear.disabled=!strokes.length;
    loop.removeAttribute('points');
    for(const line of lines.children)line.removeAttribute('class');
    review(selecting?'Circle one number. You can try again without erasing.':
      strokes.length?'Choose Lasso when you’re done writing.':'You can also choose a value below.');
  }
  function read(polygon){
    const {w,h}=bounds([polygon]);
    if(area(polygon)<Math.max(100,w*h*.18)||distance(polygon[0],polygon.at(-1))>.42*Math.hypot(w,h))
      return review('Draw a closed loop around the whole number.',null,true);
    loop.setAttribute('points',[...polygon,polygon[0]].join(' '));
    const chosen=[];
    for(const [i,stroke] of strokes.entries()){
      const points=sample([stroke],48).points;
      if(!points.length)points.push(stroke[0]);
      const hits=points.filter(p=>inside(p,polygon)).length;
      if(hits&&hits<points.length)return review('A stroke crosses the loop. Circle the whole number.',null,true);
      if(hits)chosen.push(stroke);
      lines.children[i].setAttribute('class',hits?'chosen':'outside');
    }
    if(!chosen.length)return review('No strokes inside. Circle your number again.',null,true);
    const n=recognize(chosen);
    if(n===null)return review('Not sure. Circle one integer from −5 to 5 or choose below.',null,true);
    review('Suggested '+display(n)+'. Check the value and sign before confirming.',n);
  }

  function point(e){
    const {x,y}=new DOMPoint(e.clientX,e.clientY).matrixTransform(pad.getScreenCTM().inverse());
    return [Math.max(0,Math.min(x,pad.viewBox.baseVal.width)),Math.max(0,Math.min(y,pad.viewBox.baseVal.height))];
  }
  function extend(e){
    if(e.pointerId!==drawing?.id)return;
    const p=point(e);
    if(distance(p,drawing.points.at(-1))<1)return;
    drawing.points.push(p);
    drawing.line.setAttribute('points',drawing.points.join(' '));
  }
  pad.onpointerdown=e=>{
    if(drawing||!e.isPrimary||e.button!==0)return;
    pad.setPointerCapture(e.pointerId);
    reset(selecting);
    if(!strokes.length)pad.setAttribute('viewBox',`0 0 ${pad.clientWidth} ${pad.clientHeight}`);
    const line=selecting?loop:lines.appendChild(document.createElementNS(pad.namespaceURI,'polyline'));
    drawing={id:e.pointerId,line,points:[point(e)]};
  };
  pad.onpointermove=extend;
  pad.onpointerup=e=>{
    if(e.pointerId!==drawing?.id)return;
    extend(e);
    const {points,line}=drawing;
    drawing=null;
    if(selecting)return read(points);
    // Keep taps too. Dropping a decimal point could change the value.
    if(points.length===1)line.setAttribute('points',[points[0],points[0]].join(' '));
    strokes.push(points);
    reset(false);
  };
  pad.onlostpointercapture=pad.onpointercancel=e=>{
    if(e.pointerId!==drawing?.id)return;
    if(!selecting)drawing.line.remove();
    drawing=null;
    reset(selecting);
  };
  write.onclick=()=>{if(!drawing)reset(false);};
  lasso.onclick=()=>{if(!drawing)reset(true);};
  undo.onclick=()=>{
    if(drawing)return;
    strokes.pop();
    lines.lastElementChild.remove();
    reset(false);
  };
  clear.onclick=()=>{
    if(drawing)return;
    strokes.length=0;
    lines.replaceChildren();
    reset(false);
  };
  select.onchange=()=>review(select.value?'Check your value before confirming.':'Choose an integer from −5 to 5.',select.value);
  confirm.onclick=()=>{
    const n=Number(select.value);
    if(!drawing&&select.value!==''&&Number.isInteger(n)&&Math.abs(n)<=5)onConfirm(n);
  };
  get('Cancel').onclick=()=>onCancel();
  reset(false);
}

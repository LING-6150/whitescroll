import {icon} from './icons.js';

const original={h:2,k:-1};
const number=n=>String(Number(n)).replace('-','−');
const term=n=>n?(n<0?' − ':' + ')+Math.abs(n):'';
const coordinate=(h,k)=>'('+number(h)+', '+number(k)+')';

export function vertexForm(h,k){
  return 'y = '+(h?'(x'+term(-h)+')²':'x²')+term(k);
}

function expanded(h,k){
  return 'y = x²'+(h?term(-2*h)+'x':'')+term(h*h+k);
}

// Both plots use 32 SVG units per step. A quadratic Bézier with its
// control point at the intersection of the two tangents is exact.
function curve(h,k){
  const x=h*32,y=-k*32,half=32*Math.sqrt(8-k);
  return 'M'+(x-half)+' -256 Q'+x+' '+(2*y+256)+' '+(x+half)+' -256';
}

function plot(h,k,preview=false){
  const width=preview?352:256;
  let grid='',ticks='';
  for(let n=-7;n<=7;n++){
    if(!n)continue;
    const v=n*32;
    grid+='M'+v+' -256V224 M-'+width+' '+v+'H'+width;
    ticks+='M'+v+' -4v8 M-4 '+v+'h8';
  }
  const axes='<path d="M-'+width+' 0H'+width+' M0 224V-256" stroke="#79918d" stroke-width="'+(preview?4:1.5)+'"/>';
  return `<svg viewBox="${-width} -256 ${width*2} 480" xmlns="http://www.w3.org/2000/svg"
    ${preview?'width="224" height="154" style="max-width:100%;height:auto" role="img" aria-label="'+vertexForm(h,k)+', vertex '+coordinate(h,k)+'"':'class="squarePlot" aria-hidden="true"'}>
    ${preview?axes:`<path d="${grid}" stroke="#dfebe8"/>${axes}
      <path d="${ticks}" stroke="#79918d" stroke-width="1.5"/>
      <g fill="#506761" text-anchor="middle">
        <g class="squareTicks"></g>
        <text x="241" y="-12" font-style="italic">x</text><text x="15" y="-232" font-style="italic">y</text>
      </g>`}
    <g fill="none">
      <path class="squareOriginal" d="${curve(original.h,original.k)}" stroke="#96aaa6"
        stroke-width="${preview?6:2.5}" stroke-dasharray="${preview?'14 11':'7 6'}"/>
      <path class="squareCurve" d="${curve(h,k)}" stroke="#087966" stroke-width="${preview?9:4}"/>
    </g>
    ${preview?`<circle cx="${32*h}" cy="${-32*k}" r="19" fill="#087966" stroke="white" stroke-width="5"/>
      <text x="${32*h}" y="${48-32*k}" font-size="34" text-anchor="middle" fill="#075947" stroke="white"
        stroke-width="9" paint-order="stroke">${coordinate(h,k)}</text>`:''}
  </svg>`;
}

export function graphPreview(h,k){
  return plot(h,k,true);
}

// Put each tick label on the side of the axis away from the curve.
function tickLabels(h,k){
  let labels='';
  for(const n of [-6,-4,-2,2,4,6]){
    const y=(n-h)**2+k<=0?-10:21;
    const x=(n-h*h-k)*h>0?20:-20;
    labels+='<text x="'+n*32+'" y="'+y+'">'+number(n)+'</text>'+
      '<text x="'+x+'" y="'+(5-n*32)+'">'+number(n)+'</text>';
  }
  return labels;
}

function parameter(name,label,write){
  return `<div class="squareParam">
    <div class="squareRow">
      <strong></strong><span>${label}</span>
      ${write?`<button type="button" data-write="${name}" aria-label="Write ${name}">${icon('pen',16)}Write</button>`:''}
    </div>
    <input type="range" name="${name}" aria-label="${name}, ${label} shift" min="-5" max="5" step="1">
    <div class="squareEnds" aria-hidden="true"><span>−5</span><span>0</span><span>5</span></div>
  </div>`;
}

export function mountGraph(host,{h,k,onChange,onWrite}){
  host.innerHTML=`<div class="squareGraph"><div class="squarePanel">
    <div>
      <div class="squareCanvas">
        ${plot(h,k)}
        <div class="squareVertex" role="group" tabindex="0" aria-keyshortcuts="ArrowLeft ArrowRight ArrowUp ArrowDown"></div>
        <span class="squareCoordinates" aria-hidden="true"></span>
      </div>
      <div class="squareHint">Drag the vertex or use the arrow keys.</div>
    </div>
    <div class="squareControls">
      <div class="squareForms" aria-live="polite" aria-atomic="true">
        <div>Vertex form<span class="squareVertexForm"></span></div>
        <div>Expanded form<span class="squareExpanded"></span></div>
      </div>
      ${parameter('h','Horizontal',onWrite)}
      ${parameter('k','Vertical',onWrite)}
      <div class="squareRow squareLegend">
        <div>Original<span>${vertexForm(original.h,original.k)}</span></div>
        <button type="button" class="squareReset">${icon('replay',16)}Reset</button>
      </div>
    </div>
  </div></div>`;
  const find=selector=>host.querySelector(selector);
  const canvas=find('.squareCanvas'),vertex=find('.squareVertex'),reset=find('.squareReset');
  const sliders=host.querySelectorAll('.squareParam input');

  function set(next){
    ({h,k}=next);
    find('.squareVertexForm').textContent=vertexForm(h,k);
    find('.squareExpanded').textContent=expanded(h,k);
    find('.squareCurve').setAttribute('d',curve(h,k));
    find('.squareTicks').innerHTML=tickLabels(h,k);
    find('.squareCoordinates').textContent=coordinate(h,k);
    canvas.classList.toggle('bottomVertex',k===-5);
    canvas.style.setProperty('--label-offset',h<0?'18px':'calc(-100% - 18px)');
    canvas.style.setProperty('--vx',(8+h)*100/16+'%');
    canvas.style.setProperty('--vy',(8-k)*100/15+'%');
    vertex.setAttribute('aria-label','Vertex '+coordinate(h,k)+'. Use arrow keys to move.');
    reset.disabled=h===original.h&&k===original.k;
    for(const input of sliders){
      input.value=next[input.name];
      input.parentElement.querySelector('strong').textContent=input.name+' = '+number(input.value);
    }
  }

  function change(x,y){
    const clamp=n=>Math.max(-5,Math.min(5,Math.round(n)));
    const next={h:clamp(x),k:clamp(y)};
    if(h===next.h&&k===next.k)return;
    set(next);
    onChange(next);
  }
  for(const input of sliders)input.oninput=()=>change(sliders[0].valueAsNumber,sliders[1].valueAsNumber);
  for(const button of host.querySelectorAll('[data-write]'))button.onclick=()=>onWrite(button.dataset.write);
  reset.onclick=()=>change(original.h,original.k);

  vertex.onkeydown=e=>{
    if(e.key==='ArrowLeft')change(h-1,k);
    else if(e.key==='ArrowRight')change(h+1,k);
    else if(e.key==='ArrowDown')change(h,k-1);
    else if(e.key==='ArrowUp')change(h,k+1);
    else return;
    e.preventDefault();
    e.stopPropagation();
  };
  // Preserve the grab offset so a touch anywhere in the hit area won't
  // move the point until the finger moves at least half a grid square.
  let drag;
  vertex.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0||drag)return;
    vertex.setPointerCapture(e.pointerId);
    drag={id:e.pointerId,x:e.clientX,y:e.clientY,h,k,step:canvas.getBoundingClientRect().width/16};
  };
  vertex.onpointermove=vertex.onpointerup=e=>{
    if(drag?.id===e.pointerId)change(drag.h+(e.clientX-drag.x)/drag.step,drag.k-(e.clientY-drag.y)/drag.step);
  };
  vertex.onlostpointercapture=()=>{drag=null;};
  set({h,k});
  return {set};
}

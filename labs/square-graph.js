import {icon} from '../shared/icons.js';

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
      <path d="${ticks}" stroke="#79918d" stroke-width="1.5"/>`}
    <g fill="none">
      <path class="squareOriginal" d="${curve(original.h,original.k)}" stroke="#96aaa6"
        stroke-width="${preview?6:2.5}" stroke-dasharray="${preview?'14 11':'7 6'}"/>
      <path class="squareCurve" d="${curve(h,k)}" stroke="#087966" stroke-width="${preview?9:4}"/>
    </g>${preview?'':'<g class="squareTicks" fill="#506761" text-anchor="middle" dominant-baseline="central"></g>'}
    ${preview?`<circle cx="${32*h}" cy="${-32*k}" r="19" fill="#087966" stroke="white" stroke-width="5"/>
      <text x="${32*h}" y="${48-32*k}" font-size="34" text-anchor="middle" fill="#075947" stroke="white"
        stroke-width="9" paint-order="stroke">${coordinate(h,k)}</text>`:''}
  </svg>`;
}

export function graphPreview(h,k){
  return plot(h,k,true);
}

// In SVG units, reserve space for the vertex and its badge even at phone
// widths. Try either side of an axis, keeping the tick if its number won't fit.
function tickLabels(h,k){
  let labels='';
  function label(value,positions){
    // Half extents at the largest tick font, allowing for a minus sign.
    const halfWidth=value<0?16:8,halfHeight=13;
    const badgeHalfWidth=60,badgeBottom=72,vertexRadius=28;
    function fits([x,y]){
      const dx=Math.abs(x-32*h),dy=y+32*k;
      const gapX=Math.max(0,dx-halfWidth),gapY=Math.max(0,Math.abs(dy)-halfHeight);
      if(Math.hypot(gapX,gapY)<vertexRadius)return false;
      return gapX>badgeHalfWidth||dy<0||dy>badgeBottom+halfHeight;
    }
    // A label crosses a parabola if its y range overlaps the range of
    // quadratic values between the label's left and right edges.
    function clear([x,y],a,b){
      const d=Math.abs(x-32*a),radius=halfWidth+2;
      const min=Math.max(0,d-radius)**2/32+32*b,max=(d+radius)**2/32+32*b;
      return min>halfHeight-y||max<-halfHeight-y;
    }
    const free=positions.filter(p=>fits(p)&&clear(p,h,k));
    const point=free.find(p=>clear(p,original.h,original.k))||free[0];
    if(point){
      const axis=typeof value==='string';
      labels+=`<text x="${point[0]}" y="${point[1]}"${axis?' font-style="italic"':''}>${axis?value:number(value)}</text>`;
    }
  }
  for(const n of [-6,-4,-2,2,4,6]){
    label(n,[[32*n,19],[32*n,-19]]);
    label(n,[[-22,-32*n],[22,-32*n]]);
  }
  label('x',[[242,-19],[242,19]]);
  label('y',[[17,-234],[-17,-234]]);
  return labels;
}

function comparison(h,k){
  const dx=h-original.h,dy=k-original.k;
  const horizontal=dx?'<b>'+Math.abs(dx)+(dx<0?' left':' right')+'</b>':'';
  const vertical=dy?'<b class="squareVertical">'+Math.abs(dy)+(dy<0?' down':' up')+'</b>':'';
  const start=coordinate(original.h,original.k);
  if(!dx&&!dy)return '<span class="squarePrompt">Drag the </span>original vertex '+start;
  return 'From '+start+' · '+[horizontal,vertical].filter(Boolean).join(' · ');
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
      <div class="squareComparison"></div>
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
    find('.squareComparison').innerHTML=comparison(h,k);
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

// SVG scene primitives. Only the bundled illustration catalog contains trusted markup.
import {imageURL} from './krea.js';
export const ink = '#233239';
export const uid = () => crypto.randomUUID();
export const escape = value => String(value).replace(/[&<>"']/g, c =>
  ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const art = await fetch('/art.json').then(r=>r.json());
const hand = "'Segoe Print','Comic Sans MS',cursive";
const sans = "'Segoe UI',Arial,sans-serif";
const measure = document.createElement('canvas').getContext('2d');
const make = (type,x,y,w,h,fields={}) => ({id:uid(),type,x,y,w,h,...fields});
const palette = [
  ['#e1f6ed','#28856b'], ['#e6f1ff','#437db5'], ['#fff1c7','#b3791d'],
  ['#f3e8ff','#8b61ae'], ['#ffeae2','#c86947'], ['#dff6f8','#318896']
];

function line(value, x, y, size, color, width, font=hand, weight=600, anchor='middle') {
  measure.font = weight+' '+size+'px '+font;
  const fit = measure.measureText(value).width > width ? ' textLength="'+width+'" lengthAdjust="spacingAndGlyphs"' : '';
  return '<text x="'+x+'" y="'+y+'" fill="'+color+'" font-family="'+font+'" font-size="'+size+
    '" font-weight="'+weight+'" text-anchor="'+anchor+'"'+fit+'>'+escape(value)+'</text>';
}

// Reflow long words and text without spaces, including CJK.
function wrap(value,w,size,font,weight) {
  measure.font=weight+' '+size+'px '+font;
  const lines=[];
  for(const part of value.split('\n')){
    let s='';
    for(const word of part.split(/(\s+|[\u3000-\u9fff])/u).filter(Boolean)){
      if(measure.measureText(s+word).width<=w){
        if(s||word.trim())s+=word;
        continue;
      }
      if(s){lines.push(s.trim());s='';}
      for(const c of word){
        if(measure.measureText(s+c).width>w){lines.push(s.trim());s='';}
        if(s||c.trim())s+=c;
      }
    }
    if(s.trim())lines.push(s.trim());
  }
  return lines;
}

function block(value, x, y, w, h, size, color, font=sans, weight=500) {
  let lines;
  for (; size >= 8; size--) {
    lines=wrap(value,w,size,font,weight);
    if(lines.length*size*1.32<=h) break;
  }
  const step=Math.min(size*1.32,h/lines.length);
  return lines.map((s,i)=>line(s,x,y+(i-(lines.length-1)/2)*step+size*.33,size,color,w,font,weight)).join('');
}

// Keep these coordinates in board units so marks made over an answer stay
// aligned on zoom, reload and export. Add lines instead of shrinking the type.
const writingFont="'Segoe Print','Chalkboard SE','Comic Sans MS','KaiTi','Kaiti SC',cursive";
const writtenLayout=new WeakMap();
function writtenLines(o){
  if(writtenLayout.has(o))return writtenLayout.get(o);
  const width=o.w/o.scale-76;
  const question=wrap(o.text,width,30,writingFont,700);
  const answer=wrap(o.detail,width,25,writingFont,400);
  const start=question.length*46+14;
  const layout={width,question,answer,start,height:(start+Math.max(1,answer.length)*39+4)*o.scale};
  writtenLayout.set(o,layout);
  return layout;
}

export function followUp(objects,text,detail,scale){
  const area=bounds(objects);
  const w=Math.min(960,Math.max(760,area.w));
  const x=area.x+(area.w-w)/2,y=objects.length?area.y+area.h+56:0;
  return resizeFollowUp(make('followup',x,y,w,0,{text,detail,scale,color:'#244566'}));
}

export function resizeFollowUp(o){
  const next={...o};
  next.h=writtenLines(next).height;
  return next;
}

function handwriting(o){
  const {width,question,answer,start}=writtenLines(o);
  const teal='#087563';
  const rows=(lines,y,size,step,color,weight)=>lines.map((s,i)=>
    line(s,66,y+i*step,size,color,width,writingFont,weight,'start')).join('');
  return '<g transform="scale('+o.scale+')">'+
    '<path fill="#ffdf76" d="M5 25 Q6 3 27 4 Q50 3 49 26 Q48 48 25 47 Q4 48 5 25Z"/>'+
    path('M40 6 Q12 -2 5 20 Q0 44 24 47 Q48 49 49 25 Q51 12 38 7',ink,2.4)+
    path('M19 19 Q21 11 29 13 C41 15 33 24 29 25 Q26 26 26 30 M26 36 l.3 -.3',ink,3.6)+
    rows(question,35,30,46,teal,700)+
    '<g transform="translate(0 '+start+')">'+
      path('M25 -5 Q23 25 51 21 M42 14 L52 21 43 30',teal,3)+'</g>'+
    rows(answer.length?answer:['…'],start+28,25,39,o.color,400)+'</g>';
}

export function illustration(name,x,y,w=art[name].w){
  return make('art',x,y,w,w*art[name].h/art[name].w,{name});
}

export function title(text,x,y,w=480){
  return make('title',x,y,w,w>700?104:82,{text,color:ink});
}

function curve(x,y,w,h,d,color){
  return make('curve',x,y,w,h,{d,color});
}

export function starter(){
  const label=(text,detail,x,y,w,color)=>make('label',x,y,w,78,{text,detail,color});
  return [
    title('Photosynthesis',285,0),
    illustration('plant',360,96,330),
    illustration('sun',42,76,110),
    label('Sunlight','Provides energy',166,90,174,'#bf7106'),
    curve(319,128,111,68,'M0 2 Q64 1 109 64 M88 57 L109 64 106 42','#df961b'),
    illustration('cloud',4,241,108),
    label('Carbon dioxide','Enters the leaves',124,241,220,'#405c7e'),
    curve(299,311,88,38,'M0 33 Q50 49 85 4 M66 6L85 4 82 23','#465f80'),
    illustration('water',66,390,80),
    label('Water','Absorbed by roots',162,396,187,'#1979bf'),
    curve(315,463,100,25,'M0 2 Q45 31 98 6 M78 1 L98 6 86 21','#2386ce'),
    curve(689,158,94,72,'M0 70 Q52 70 89 3 M68 10 L89 3 89 24','#168e83'),
    illustration('oxygen',788,102,95),
    label('Oxygen','Released into air',886,116,171,'#0a8174'),
    curve(697,306,100,64,'M1 3 Q69 2 96 61 M77 52 L96 61 96 39','#b47632'),
    illustration('sugar',775,375,100),
    label('Glucose','Food for the plant',889,382,171,'#aa5925'),
    make('equation',228,529,596,72,{text:'6CO₂   +   6H₂O   +   light   →   C₆H₁₂O₆   +   6O₂',color:'#285844'})
  ];
}

// Local matching also works for Draw, library templates and older lessons.
const terms=Object.entries(art).flatMap(([id,a])=>(a.tags||[]).map(tag=>({id,tag})))
  .sort((a,b)=>b.tag.length-a.tag.length);
function matchArt(sources, skip){
  for(const value of sources){
    const text=' '+value.toLowerCase().replace(/[^\p{L}\p{N}₂]+/gu,' ')+' ';
    const match=terms.find(({id,tag})=>!skip?.has(id)&&text.includes(/\p{Script=Han}/u.test(tag)?tag:' '+tag+' '));
    if(match)return match.id;
  }
}

function fittedArt(id,cx,cy,size){
  const picture=illustration(id,0,0,size*Math.min(1,art[id].w/art[id].h));
  picture.x=cx-picture.w/2;picture.y=cy-picture.h/2;
  return picture;
}

const sketchColors={ink,blue:'#246cba',green:'#087563',orange:'#d57a0b',red:'#c64a3d',purple:'#8051b3'};

// Check the arrow's actual line inside its bounds, leaving space for the tip.
function crossesLabel(a,x,y,w,h){
  if(x>a.x+a.w+8||x+w<a.x-8||y>a.y+a.h+8||y+h<a.y-8)return false;
  const dx=a.bx-a.ax,dy=a.by-a.ay;
  const cx=x+w/2-a.x-a.ax,cy=y+h/2-a.y-a.ay;
  return Math.abs(dx*cy-dy*cx)<=Math.abs(dx)*(h/2+8)+Math.abs(dy)*(w/2+8);
}

// Labels arrive last. Match each to its subject when the tutor gives one
// label per icon, otherwise use the position it requested.
function placeSketchLabels(items,width,height){
  const icons=items.filter(o=>o.type==='art'),arrows=items.filter(o=>o.type==='arrow');
  const labels=items.filter(o=>o.type==='text');
  const occupied=[...icons];
  for(const [i,o] of labels.entries()){
    const overlaps=(b,x,y)=>x<b.x+b.w+4&&b.x<x+o.w+4&&y<b.y+b.h&&b.y<y+o.h;
    const options=[[o.x,o.y]];
    const icon=labels.length===icons.length?icons[i]:icons.find(b=>overlaps(b,o.x,o.y));
    if(icon){
      const cx=icon.x+(icon.w-o.w)/2,cy=icon.y+(icon.h-o.h)/2;
      options.push([cx,icon.y+icon.h+6],[cx,icon.y-o.h-6]);
      // A vertical stack may leave only the space beside the icon, just
      // above or below the connecting arrow.
      for(const dy of [0,-34,34,-54,54]){
        options.push([icon.x+icon.w+10,cy+dy],[icon.x-o.w-10,cy+dy]);
      }
    }
    for(const dy of [-52,52,-104,104])options.push([o.x,o.y+dy]);
    for(const [x,y] of options){
      if(x<0||x+o.w>width||y<0||y+o.h>height)continue;
      if(occupied.some(b=>overlaps(b,x,y))||arrows.some(a=>crossesLabel(a,x,y,o.w,o.h)))continue;
      o.x=x;o.y=y;break;
    }
    occupied.push(o);
  }
}

// The tutor works on a 900 × 400 patch below the answer. Convert each
// primitive into an ordinary editable board object, in world coordinates.
export function tutorSketch(note,strokes){
  const scale=Math.min(1,note.w/900);
  const left=note.x+(note.w-900*scale)/2,top=note.y+note.h+22;
  const objects=[];
  for(const stroke of strokes){
    const {type,color,name,text,points}=stroke;
    const p=points.map(n=>n*scale);
    const [x,y,a,b]=p;
    const tint=Object.hasOwn(sketchColors,color)?sketchColors[color]:ink;
    let o;
    if(type==='icon'&&Object.hasOwn(art,name)){
      const r=a/2;
      o=fittedArt(name,Math.max(r,Math.min(900*scale-r,x)),Math.max(r,Math.min(400*scale-r,y)),a);
    }else if(type==='text'){
      measure.font='600 27px '+writingFont;
      const w=Math.min(280,measure.measureText(text).width+16);
      const h=w===280?68:44;
      o=make('text',Math.max(0,Math.min(900*scale-w,x-w/2)),Math.max(0,Math.min(400*scale-h,y-h/2)),w,h,{text,color:tint});
    }else if(type==='circle'){
      o=make('circle',x-a,y-a,2*a,2*a,{color:tint});
    }else if(type==='box'){
      o=make('box',x,y,a,b,{color:tint});
    }else if(type==='line'||type==='arrow'){
      const xs=p.filter((_,i)=>i%2===0),ys=p.filter((_,i)=>i%2===1);
      const u=Math.min(...xs),v=Math.min(...ys);
      const shape=type==='arrow'?{ax:x-u,ay:y-v,bx:a-u,by:b-v}:
        {points:p.map((n,i)=>n-(i%2?v:u))};
      o=make(type==='arrow'?'arrow':'pen',u,v,Math.max(...xs)-u,Math.max(...ys)-v,{...shape,color:tint});
    }else continue;
    objects.push(o);
  }
  placeSketchLabels(objects,900*scale,400*scale);
  return objects.map(o=>({...o,x:left+o.x,y:top+o.y,sketch:note.id}));
}

// Illustrations are square. Keep the text and connector geometry independent
// of the dimensions of any matching library drawing.
function illustratedLayout(layout,n){
  if(layout==='compare'||layout==='map'){
    return {image:[340,162,370],card:i=>{
      const count=Math.floor((n+1-i%2)/2),gap=22;
      const h=Math.min(354,(446-gap*(count-1))/count);
      return [i%2?746:20,347+(Math.floor(i/2)-(count-1)/2)*(h+gap)-h/2,284,h];
    }};
  }
  const timeline=layout==='timeline';
  const gap=layout==='flow'?36:layout==='table'?6:14;
  const h=(440-(n-1)*gap)/n;
  return {image:timeline?[588,127,440]:[22,127,440],
    card:i=>[timeline?84:496,127+i*(h+gap),timeline?470:532,h]};
}

export function diagram(plan,topic='',imageId='',icons){
  const {layout,title:heading,items}=plan;
  const nodes=[],edges=[],n=items.length;
  const subjectId=matchArt([heading,...items.map(i=>i.label),...items.map(i=>i.detail),topic]);
  const illustrated=imageURL(imageId)&&illustratedLayout(layout,n);
  const radial=layout==='map'||layout==='cycle';
  const badge=!illustrated&&subjectId&&!radial&&!['spotlight','recall'].includes(layout)
    &&!icons?.includes(subjectId);
  nodes.push(title(heading,badge?135:80,0,890));
  if(badge)nodes.push(fittedArt(subjectId,73,52,96));
  const connect=(a,b,arrow=true)=>edges.push({id:uid(),type:'link',a:a.id,b:b.id,arrow,color:'#526d68'});
  let center;
  if(illustrated){
    const [x,y,w]=illustrated.image;
    center=make('art',x,y,w,w,{krea:{id:imageId},description:heading});
    nodes.push(center);
  }else if(radial){
    center=fittedArt(subjectId||(layout==='cycle'?'repeat':'network'),525,380,152);
    nodes.push(center);
  }else if(layout==='spotlight')nodes.push(fittedArt(subjectId||'lens',224,355,385));
  const used=new Set(icons?[]:nodes.map(o=>o.name));
  const cards=items.map((item,i)=>{
    let x,y,w=264,h=122;
    if(illustrated){
      [x,y,w,h]=illustrated.card(i);
    }else if(layout==='compare'){
      w=416;h=238;x=66+i*504;y=155;
    }else if(layout==='flow'){
      const cols=n>3?Math.ceil(n/2):n, row=Math.floor(i/cols);
      const col=row?cols-1-i%cols:i;
      w=270;h=145;x=525+(col-(cols-1)/2)*353-w/2;y=142+row*222;
    }else if(layout==='table'||layout==='spotlight'){
      const table=layout==='table', gap=table?5:12;
      w=table?962:556;
      h=Math.min(table?115:147,(468-(n-1)*gap)/n);
      x=table?44:466;
      y=355-(n*h+(n-1)*gap)/2+i*(h+gap);
    }else if(layout==='timeline'){
      const distance=Math.min(328,750/(n-1));
      w=Math.min(302,distance*2-22);h=156;
      x=525+(i-(n-1)/2)*distance-w/2;
      y=i%2?394:146;
    }else if(layout==='recall'){
      const cols=n>3?Math.ceil(n/2):n,row=Math.floor(i/cols);
      w=940/cols;h=n<=3?297:230;
      x=525+(i%cols-(Math.min(cols,n-row*cols)-1)/2)*(w+28)-w/2;
      y=142+row*(h+24);
    }else{
      const angle=2*Math.PI*i/n-Math.PI/2+(n===6?Math.PI/6:0);
      x=525+383*Math.cos(angle)-w/2;
      y=380+196*Math.sin(angle)-h/2;
    }
    const icon=icons?icons[i]:matchArt([item.label,item.detail],used);
    const card=make('card',x,y,w,h,{detail:item.detail,text:item.label,index:i,layout});
    if(icon&&Object.hasOwn(art,icon)&&!used.has(icon)){
      card.icon=icon;
      used.add(icon);
    }
    if(illustrated&&layout==='timeline')card.vertical=true;
    return card;
  });
  cards.forEach((card,i)=>{
    if(layout==='map') connect(center,card,false);
    if(layout==='cycle'||(['flow','timeline'].includes(layout)&&i<n-1))connect(card,cards[(i+1)%n]);
  });
  return [...edges,...nodes,...cards];
}

// A routed graph edge moves with its endpoints. After an individual node
// moves, use the ordinary live connector instead of stale routing points.
function waypoints(edge,a,b){
  if(!edge.via?.length||Math.abs(b.x-a.x-edge.dx)>.01||Math.abs(b.y-a.y-edge.dy)>.01)return [];
  return edge.via.map((v,i)=>v+(i%2?a.y:a.x));
}

export function linkPath(edge,byId){
  const a=byId.get(edge.a), b=byId.get(edge.b);
  if(!a||!b)return '';
  const via=waypoints(edge,a,b);
  if(via.length){
    const start=(o,px,py)=>{
      const x=o.x+o.w/2,y=o.y+o.h/2,dx=px-x,dy=py-y;
      const t=1/Math.max(Math.abs(dx)/(o.w/2+6),Math.abs(dy)/(o.h/2+6));
      return [x+t*dx,y+t*dy];
    };
    const first=start(a,via[0],via[1]),[x,y]=start(b,via.at(-2),via.at(-1));
    const angle=Math.atan2(y-via.at(-1),x-via.at(-2));
    const wing=offset=>[x-14*Math.cos(angle+offset),y-14*Math.sin(angle+offset)];
    return path('M'+[...first,...via,x,y,...wing(.5)].join(' ')+'M'+[x,y,...wing(-.5)].join(' '),edge.color,3);
  }
  const anchorX=o=>o.vertical?o.x-38:o.x+o.w/2;
  const anchorY=o=>o.layout==='timeline'&&!o.vertical?o.y+(o.index%2?-46:o.h+46):o.y+o.h/2;
  let x=anchorX(a), y=anchorY(a), dx=anchorX(b)-x, dy=anchorY(b)-y;
  const dist=Math.hypot(dx,dy);
  if(dist<1)return '';
  dx/=dist;dy/=dist;
  const border=o=>o.layout==='timeline'?21:Math.min(Math.abs(o.w/2/dx),Math.abs(o.h/2/dy))+7;
  const length=dist-border(a)-border(b);
  if(length<=0)return '';
  x+=dx*border(a);y+=dy*border(a);
  return '<g transform="translate('+x+' '+y+') rotate('+Math.atan2(dy,dx)*180/Math.PI+')">'+
    path('M0 0 H'+length+(edge.arrow?' m-10 -6 10 6 -10 6':''),edge.color,3)+'</g>';
}

function path(d,color,width){
  return '<path d="'+d+'" stroke="'+color+'" stroke-width="'+width+'" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
}

export function strokePath(o){
  if(o.type==='box')return '<rect width="'+o.w+'" height="'+o.h+'" stroke="'+o.color+'" stroke-width="3" fill="none" rx="8"/>';
  if(o.type==='arrow'){
    const {ax,ay,bx,by}=o,angle=Math.atan2(by-ay,bx-ax);
    const leg = offset=>'L'+(bx-16*Math.cos(angle+offset))+' '+(by-16*Math.sin(angle+offset));
    const tip='M'+bx+' '+by;
    return path('M'+ax+' '+ay+'L'+bx+' '+by+leg(.5)+tip+leg(-.5),o.color,3);
  }
  return path('M'+o.points.join(' ')+' l.01 .01',o.color,o.type==='marker'?19:o.weight||3.6);
}

export function cardIcon(id,x,y,size){
  if(!id||!Object.hasOwn(art,id))return '';
  const a=art[id];
  return '<svg class="cardIcon" role="img" aria-label="'+escape(a.name)+'" x="'+x+'" y="'+y+
    '" width="'+size+'" height="'+size+'" viewBox="0 0 '+a.w+' '+a.h+'">'+a.svg+'</svg>';
}

// Older tutor sketches can contain just labeled frames and connectors.
// Draw missing examples inside those frames at display/export time. Leave
// the original objects, hand-drawn rectangles and completed diagrams alone.
function frameContents(box,byId){
  if(!box.sketch||!byId)return '';
  const note=byId.get(box.sketch);
  if(note?.type!=='followup'||box.w<72||box.h<52)return '';
  const objects=[...byId.values()];
  const parts=objects.filter(o=>o.sketch===note.id);
  const inside=o=>o.x+o.w>box.x+5&&o.x<box.x+box.w-5&&o.y+o.h>box.y+5&&o.y<box.y+box.h-5;
  if(objects.some(o=>o!==box&&o.type!=='text'&&inside(o)))return '';
  const labels=parts.filter(o=>o.type==='text');
  const frames=parts.filter(o=>o.type==='box');
  const distance=(a,b)=>Math.hypot(a.x+a.w/2-b.x-b.w/2,a.y+a.h/2-b.y-b.h/2);
  const local=labels.filter(l=>!frames.some(f=>distance(l,f)<distance(l,box)));
  const title=local.map(l=>l.text).join(' ');
  const subject=[note.text,note.detail,...labels.map(l=>l.text)].join(' ');
  const rotation=(!title||/\b(?:rope|rotat\w*|query|queries|keys?|q|k)\b|旋转|查询|键/i.test(title))&&
    /\b(?:rope|rotary|rotat\w*)\b|旋转/i.test(subject)&&
    /\b(?:query|queries|q)\b|查询/i.test(subject)&&/\b(?:keys?|k)\b|键/i.test(subject);
  const wave=/\b(?:sine|sinusoidal|cosine)\b|正弦|余弦/i.test(title||subject);
  if(!rotation&&!wave)return '';
  // Reserve room for labels already placed in the frame.
  let top=7,bottom=box.h-7;
  for(const label of labels.filter(inside)){
    const y=label.y-box.y;
    if(y+label.h/2<box.h/2)top=Math.max(top,y+label.h+3);
    else bottom=Math.min(bottom,y-3);
  }
  if(bottom-top<38)return '';
  const width=box.w-18,height=bottom-top;
  const panel=(name,body)=>'<svg role="img" aria-label="'+name+'" x="9" y="'+top+
    '" width="'+width+'" height="'+height+'" viewBox="0 0 200 100">'+body+'</svg>';
  if(wave){
    const cycles=/\bhigh\b|高频/i.test(title||subject)?4:1;
    const fn=/cosine|余弦/i.test(title||subject)?Math.cos:Math.sin;
    const points=Array.from({length:97},(_,i)=>[4+2*i,50-38*fn(2*Math.PI*cycles*i/96)]);
    return panel(fn===Math.sin?'Sine wave':'Cosine wave',
      path('M4 50H196','#96abae',1.8)+path('M'+points.flat().join(' '),sketchColors.blue,3.5));
  }
  const query=/\b(?:query|q)\b|查询/i.test(title),key=/\b(?:key|k)\b|键/i.test(title);
  const vector=(x,degrees,tint)=>{
    const a=degrees*Math.PI/180;
    const arrow=(angle,color)=>strokePath({type:'arrow',ax:x,ay:87,
      bx:x+76*Math.cos(angle),by:87-76*Math.sin(angle),color});
    return arrow(0,ink)+arrow(a,tint)+path('M'+(x+37)+' 87A37 37 0 0 0 '+
      (x+37*Math.cos(a))+' '+(87-37*Math.sin(a)),sketchColors.orange,3);
  };
  if(query!==key)return panel(query?'Query rotation':'Key rotation',
    query?vector(62,90,sketchColors.blue):vector(62,30,sketchColors.green));
  return panel('Query and key rotations',vector(9,90,sketchColors.blue)+vector(114,30,sketchColors.green));
}

export function draw(o,byId){
  const {w,h,text,color}=o;
  if(o.krea?.id&&imageURL(o.krea.id)){
    return '<image role="img" aria-label="'+escape(o.description||'Illustration')+'" width="'+w+
      '" height="'+h+'" preserveAspectRatio="xMidYMid meet" href="'+imageURL(o.krea.id)+'"/>';
  }
  switch(o.type){
    case 'node':return '<rect width="'+w+'" height="'+h+'" rx="16" stroke="'+color+'" stroke-width="3" fill="white"/>'+
      block(text,w/2,h/2,w-24,h-12,23,color,sans,600);
    case 'bar':return '<rect width="'+w+'" height="'+h+'" fill="'+color+'"/>';
    case 'dot':return '<circle cx="'+w/2+'" cy="'+h/2+'" r="'+w/2+'" fill="'+color+'" stroke="white" stroke-width="2"/>';
    case 'followup':return handwriting(o);
    case 'box':return strokePath(o)+frameContents(o,byId);
    case 'circle':return '<circle cx="'+w/2+'" cy="'+h/2+'" r="'+w/2+'" stroke="'+color+'" stroke-width="3.6" fill="none"/>';
    case 'art':return '<svg role="img" aria-label="'+escape(art[o.name].name)+'" width="'+w+'" height="'+h+'" viewBox="0 0 '+art[o.name].w+' '+art[o.name].h+'">'+art[o.name].svg+'</svg>';
    case 'curve':return path(o.d,color,3.6);
    case 'title': {
      measure.font='600 45px '+hand;
      const width=measure.measureText(text).width;
      const span=Math.min(w-25,Math.max(100,width+12));
      const label=width<=w-8 ? line(text,w/2,h/2+12,45,color,w-8)
        : block(text,w/2,(h-14)/2,w-10,h-14,40,color,hand,600);
      return '<path transform="translate('+((w-span)/2)+' '+(h-82)+') scale('+(span/380)+' 1)" fill="#ffda58" d="M0 69Q163 60 381 68L373 76Q164 70 8 81L14 76Z"/>'+label;
    }
    case 'equation':
      return '<path d="M14 5 Q310 -1 578 4 Q593 4 592 18L593 55Q593 69 578 68Q289 72 16 68Q2 69 4 52L3 20Q2 6 14 5Z" stroke="#89baa1" fill="#edf8ed" stroke-width="2.2"/>'+
        line(text,w/2,46,25,color,w-42);
    case 'label':
      return line(text,0,31,26,color,w,hand,700,'start')+
        line(o.detail,1,62,18,'#48545a',w,hand,500,'start');
    case 'card': {
      const [fill,tint]=palette[o.index%palette.length];
      const size=o.icon?Math.min(86,h*.62,w*.18):0;
      const inset=size?size+14:0;
      if(o.layout==='table'){
        const split=w*.40;
        return '<rect width="'+w+'" height="'+h+'" rx="10" fill="white" stroke="#c4d7d6" stroke-width="2"/>'+
          '<rect width="'+split+'" height="'+h+'" rx="10" fill="'+fill+'"/>'+
          cardIcon(o.icon,12,(h-size)/2,size)+
          block(text,(split+inset)/2,h/2,split-inset-26,h-14,24,tint,hand,700)+
          block(o.detail,(w+split)/2,h/2,w-split-36,h-14,22,ink);
      }
      const rect='<rect width="'+w+'" height="'+h+'" rx="19" stroke="'+tint+'" fill="'+fill+'" stroke-width="2.2"/>';
      if(o.layout==='recall'){
        const compact=h<190;
        const answerSize=Math.min(size,h*.32);
        return rect+line(String(o.index+1).padStart(2,'0'),compact?27:w/2,compact?h*.29+6:32,17,tint,w,sans)+
          block(text,compact?w/2+18:w/2,h*(compact ? .285 : .35),w-(compact?76:32),h*(compact ? .49 : .37),24,ink,hand,700)+
          path('M24 '+h*.57+'H'+(w-24),tint,1.6)+
          '<g class="answer">'+cardIcon(o.icon,14,h*.78-answerSize/2,answerSize)+
          block(o.detail,(w+answerSize)/2,h*.78,w-34-answerSize,h*.36,21,ink)+'</g>'+
          '<g class="reveal" display="none">'+line('Show answer',w/2,h*.78+7,19,tint,w-30,sans)+'</g>';
      }
      let marker='';
      if(o.layout==='timeline'){
        const x=o.vertical?-38:w/2, y=o.vertical?h/2:o.index%2?-46:h+46;
        marker=path(o.vertical?'M0 '+y+'H'+x:'M'+x+' '+(o.index%2?0:h)+'V'+y,tint,3)+
          '<circle cx="'+x+'" cy="'+y+'" r="17" fill="'+fill+'" stroke="'+tint+'" stroke-width="3"/>'+
          line(String(o.index+1),x,y+7,20,tint,28,sans,700);
      }
      const big=o.layout==='compare'||o.layout==='spotlight';
      if(o.icon&&h>=200){
        const top=Math.min(h*.35,115);
        return marker+rect+cardIcon(o.icon,(w-top)/2,12,top)+
          block(text,w/2,h*.53,w-28,h*.23,big?27:23,tint,hand,700)+
          block(o.detail,w/2,h*.80,w-32,h*.31,big?22:19,ink);
      }
      return marker+rect+cardIcon(o.icon,14,(h-size)/2,size)+
        block(text,(w+inset)/2,h*.28,w-30-inset,h*.42,big?29:23,tint,hand,700)+
        block(o.detail,(w+inset)/2,h*.68,w-32-inset,h*.49,w>360?21:18,ink);
    }
    case 'hub':return '<rect width="'+w+'" height="'+h+'" rx="55" fill="#fff" stroke="'+color+'" stroke-width="3"/>'+
      block(text,w/2,h/2,w-36,h-15,26,color,hand,700);
    case 'note':return '<path fill="#ffed9d" d="M0 0H200V151L171 180H0Z"/><path fill="#e8c75b" d="M171 180V151H200Z"/>'+
      block(text,w/2,h/2-5,w-22,h-44,22,color,hand);
    case 'text':return block(text,w/2,h/2,w,h,o.size||27,color,o.size?sans:o.sketch?writingFont:hand,600);
    default:return strokePath(o);
  }
}

export function bounds(objs){
  let x=Infinity,y=Infinity,r=-Infinity,b=-Infinity;
  let byId;
  for(const o of objs)if(o.type!=='link'){
    x=Math.min(x,o.x-(o.vertical?58:0));y=Math.min(y,o.y);r=Math.max(r,o.x+o.w);b=Math.max(b,o.y+o.h);
  }else if(o.via?.length){
    byId??=new Map(objs.map(item=>[item.id,item]));
    const start=byId.get(o.a),end=byId.get(o.b);
    if(!start||!end)continue;
    const points=waypoints(o,start,end);
    for(let i=0;i<points.length;i+=2){
      x=Math.min(x,points[i]);y=Math.min(y,points[i+1]);r=Math.max(r,points[i]);b=Math.max(b,points[i+1]);
    }
  }
  return isFinite(x)?{x,y,w:r-x,h:b-y}:{x:0,y:0,w:1050,h:600};
}

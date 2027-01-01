import {apiFetch} from '../shared/runtime.js';
import {bindSegment, complete, segment} from './constraints.js';
// SVG scene primitives. Only the bundled illustration catalog contains trusted markup.
import {imageURL} from '../models/krea.js';
export const ink = '#233239';
export const uid = () => crypto.randomUUID();
export const escape = value => String(value).replace(/[&<>"']/g, c =>
  ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const art = await apiFetch('/art.json').then(r=>r.json());
const hand = "'Segoe Print','Comic Sans MS',cursive";
const sans = "'Segoe UI',Arial,sans-serif";
const measure = document.createElement('canvas').getContext('2d');
const make = (type,x,y,w,h,fields={}) => ({id:uid(),type,x,y,w,h,...fields});
const palette = [
  ['#e1f6ed','#28856b'], ['#e6f1ff','#437db5'], ['#fff1c7','#b3791d'],
  ['#f3e8ff','#8b61ae'], ['#ffeae2','#c86947'], ['#dff6f8','#318896']
];

function line(value, x, y, size, color, width, font=hand, weight=600, anchor='middle', preserve=false) {
  measure.font = weight+' '+size+'px '+font;
  const fit = measure.measureText(value).width > width ? ' textLength="'+width+'" lengthAdjust="spacingAndGlyphs"' : '';
  return '<text x="'+x+'" y="'+y+'" fill="'+color+'" font-family="'+font+'" font-size="'+size+
    '" font-weight="'+weight+'" text-anchor="'+anchor+'"'+fit+(preserve?' xml:space="preserve"':'')+'>'+escape(value)+'</text>';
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
  for (size=Math.max(8,size); size >= 8; size--) {
    lines=wrap(value,w,size,font,weight);
    if(size===8||lines.length*size*1.32<=h) break;
  }
  const step=Math.min(size*1.32,h/lines.length);
  // Render the same internal spaces that wrap() measured for each line.
  return lines.map((s,i)=>line(s,x,y+(i-(lines.length-1)/2)*step+size*.33,size,color,w,font,weight,'middle',true)).join('');
}

// Keep these coordinates in board units so marks made over an answer stay
// aligned on zoom, reload and export. Add lines instead of shrinking the type.
const writingFont="'Segoe Print','Chalkboard SE','Comic Sans MS','KaiTi','Kaiti SC',cursive";
const writtenLayout=new WeakMap();
export function tutorLabel(source){
  return source==='local'?'Tutor · Local rule':source==='model'?'Tutor · Model':'Tutor';
}
function writtenLines(o){
  if(writtenLayout.has(o))return writtenLayout.get(o);
  const width=o.w/o.scale-76;
  const question=wrap(o.text,width,30,writingFont,700);
  const answer=wrap(o.detail,width,25,writingFont,400);
  const start=question.length*46+14;
  const source=o.source?tutorLabel(o.source):'';
  const bottom=start+Math.max(1,answer.length)*39+4;
  const layout={width,question,answer,start,source,bottom,height:(bottom+(source?30:0))*o.scale};
  writtenLayout.set(o,layout);
  return layout;
}

export function followUp(objects,text,detail,scale,source){
  const area=bounds(objects);
  const w=Math.min(960,Math.max(760,area.w));
  const x=area.x+(area.w-w)/2,y=objects.length?area.y+area.h+56:0;
  return resizeFollowUp(make('followup',x,y,w,0,{text,detail,scale,source,color:'#244566'}));
}

export function resizeFollowUp(o){
  const next={...o};
  next.h=writtenLines(next).height;
  return next;
}

function handwriting(o){
  const {width,question,answer,start,source,bottom}=writtenLines(o);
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
    '<g class="answerLines">'+rows(answer.length?answer:['…'],start+28,25,39,o.color,400)+'</g>'+
    (source?line(source,66,bottom+20,19,teal,width,sans,600,'start'):'')+'</g>';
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

function fittedArt(id,cx,cy,size){
  const picture=illustration(id,0,0,size*Math.min(1,art[id].w/art[id].h));
  picture.x=cx-picture.w/2;picture.y=cy-picture.h/2;
  return picture;
}

const sketchColors={ink,blue:'#246cba',green:'#087563',orange:'#d57a0b',red:'#c64a3d',purple:'#8051b3'};

// The built-in ramp gives each force a distinct tint. Verify both the cue
// and tint before pairing an arrow with a possibly edited text label.
export function inclineForce({color,vectorStep}){
  if(vectorStep===2&&color===sketchColors.red)return 'Friction';
  if(vectorStep===1&&color===sketchColors.blue)return 'Weight';
  if(vectorStep===1&&color===sketchColors.green)return 'Normal';
}

// Keep labels clear of connector lines, including the arrowhead.
function crossesLabel(a,x,y,w,h){
  const pad=a.type==='arrow'?10:8;
  if(x>a.x+a.w+pad||x+w<a.x-pad||y>a.y+a.h+pad||y+h<a.y-pad)return false;
  const dx=a.bx-a.ax,dy=a.by-a.ay;
  const cx=x+w/2-a.x-a.ax,cy=y+h/2-a.y-a.ay;
  return Math.abs(dx*cy-dy*cx)<=Math.abs(dx)*(h/2+pad)+Math.abs(dy)*(w/2+pad);
}

// For a hollow frame, classify the label by its nearest and farthest
// points from the frame center. A crossing is the only blocked position.
function frameSide(b,x,y,u=0,v=0){
  const dx=Math.abs(x-b.x-b.w/2),dy=Math.abs(y-b.y-b.h/2);
  const inside=(a,c)=>b.type==='circle'?a*a+c*c<=b.w*b.w/4:a<=b.w/2&&c<=b.h/2;
  if(inside(dx+u,dy+v))return 'inside';
  return inside(Math.max(0,dx-u),Math.max(0,dy-v))?'crossing':'outside';
}

// Try exact edge alignments as well as a bounded grid for diagonal and
// curved gaps. Test nearby offsets first so most need few collision checks.
function labelOffsets(start,size,limit,occupied,axis,extent){
  const stops=new Set([start,0,limit-size]);
  for(const b of occupied){
    stops.add(b[axis]-size-6);
    stops.add(b[axis]+b[extent]+6);
    stops.add(b[axis]+(b[extent]-size)/2);
  }
  for(let p=12;p<limit-size;p+=12)stops.add(p);
  return [...stops].filter(p=>p>=0&&p<=limit-size).sort((a,b)=>Math.abs(a-start)-Math.abs(b-start));
}

function regionSide(b,x,y){
  if(b.type!=='pen')return frameSide(b,x,y);
  const p=b.points;
  x-=b.x;y-=b.y;
  let inside=false;
  for(let i=2;i<p.length;i+=2){
    const ax=p[i-2],ay=p[i-1],bx=p[i],by=p[i+1];
    if((ay>y)!==(by>y)&&x<ax+(y-ay)*(bx-ax)/(by-ay))inside=!inside;
  }
  return inside?'inside':'outside';
}

function squareFrame({type,w,h,points:p}){
  if(!w||w!==h)return false;
  if(type==='box')return true;
  // A pen can continue into dividers after tracing the four sides.
  if(type!=='pen'||!p||p.length<10||p[8]!==p[0]||p[9]!==p[1])return false;
  const corners=new Set();
  for(let i=0;i<8;i+=2){
    if(![0,w].includes(p[i])||![0,h].includes(p[i+1]))return false;
    if(p[i]!==p[i+2]&&p[i+1]!==p[i+3])return false;
    corners.add(p[i]+','+p[i+1]);
  }
  return corners.size===4;
}

const numericCell=/^[+−-]?\d+(?:\.\d+)?$/;
// Grouped numeric rows derive their layout from geometry.
function numericGridRows(parts){
  const rows=new Map(),labels=[];
  for(const o of parts){
    if(o.type!=='text'||o.labelFor||typeof o.text!=='string')continue;
    const cells=o.text.trim().split(/\s+/);
    if(cells.length>1&&cells.every(s=>numericCell.test(s)))
      labels.push({o,cells,x:o.x+o.w/2,y:o.y+o.h/2});
  }
  if(labels.length<2)return rows;
  const icons=parts.filter(o=>o.type==='art');
  for(const frame of parts.filter(squareFrame)){
    const inside=labels.filter(({x,y})=>Math.abs(x-frame.x-frame.w/2)<=1&&y>frame.y&&y<frame.y+frame.h);
    const n=inside.length;
    if(n<2)continue;
    const step=frame.w/n;
    inside.sort((a,b)=>a.y-b.y);
    if(!inside.every(({cells,y},i)=>cells.length===n&&Math.abs(y-frame.y-(i+.5)*step)<=1))continue;
    // An illustration between rows must not collapse the columns.
    if(icons.some(icon=>icon.x<frame.x+frame.w&&frame.x<icon.x+icon.w&&
        inside.some(({o})=>icon.y<o.y+o.h&&o.y<icon.y+icon.h)))continue;
    for(const {o,cells} of inside)rows.set(o,{cells,step,left:frame.x-o.x});
  }
  return rows;
}

function gridRow(o,{cells,step,left}){
  const size=Math.min(o.size||19,step*.65);
  return cells.map((s,i)=>line(s,left+(i+.5)*step,o.h/2+size*.33,size,o.color,step*.85,sans)).join('');
}

// A ticked scale fixes the coordinate along the shaft regardless of what
// the caption says. Use only real strokes, before expanding links into lines.
function tickedAxes(arrows,lines){
  const axes=[];
  for(const shaft of [...arrows,...lines]){
    if(shaft.type==='pen'&&shaft.points.length!==4)continue;
    const horizontal=shaft.h===0;
    if(!horizontal&&shaft.w!==0)continue;
    const [along,across,length,extent]=horizontal?['x','y','w','h']:['y','x','h','w'];
    const start=shaft[along],end=start+shaft[length],level=shaft[across];
    const ticks=lines.filter(t=>t.points.length===4&&t[length]===0&&t[extent]>0&&
      t[extent]<shaft[length]/4&&t[along]>=start&&t[along]<=end&&
      t[across]<=level&&level<=t[across]+t[extent]);
    if(new Set(ticks.map(t=>t[along])).size>=2)axes.push({along,start,end,level});
  }
  return o=>{
    const x=o.x+o.w/2,y=o.y+o.h/2;
    const band=Math.max(o.h+6,32);
    const fixed={};
    for(const {along,start,end,level} of axes){
      const [u,v]=along==='x'?[x,y]:[y,x];
      if(u>=start&&u<=end&&Math.abs(v-level)<=band&&
         (!(along in fixed)||Math.abs(v-level)<Math.abs(v-fixed[along])))fixed[along]=level;
    }
    return fixed;
  };
}

// Padding for dragging can overlap even when the visible text fits. Try
// fitting an aligned row in place before moving words across a frame.
// The explicit font size uses the same sans face as draw() and a full
// block line height. Keep the usual collision search below 16 board units.
function fitFramedRows(labels,frames,overlaps,free){
  const rows=new Map();
  for(const o of labels){
    if(o.labelFor||o.size)continue;
    const y=o.y+o.h/2;
    if(!rows.has(y))rows.set(y,[]);
    rows.get(y).push(o);
  }
  const fits=row=>row.every((o,i)=>free(o)&&
    !row.some((p,j)=>j<i&&overlaps(o,p,o.x,o.y)));
  for(const [y,row] of rows){
    if(row.length<2||fits(row)||!frames.some(b=>row.some(o=>
      frameSide(b,o.x+o.w/2,y)==='inside')))continue;
    for(let size=27;size>=16;size--){
      measure.font='600 '+size+'px '+sans;
      const h=Math.ceil(size*1.32);
      const boxes=row.map(o=>{
        const w=Math.max(1,Math.ceil(measure.measureText(o.text).width));
        return {x:o.x+(o.w-w)/2,y:y-h/2,w,h,size};
      });
      if(boxes.some((b,i)=>b.w>row[i].w)||!fits(boxes))continue;
      row.forEach((o,i)=>Object.assign(o,boxes[i]));
      break;
    }
  }
}

// Only explicit owners persist. Older sketches use these hints for initial placement.
function placeSketchLabels(items,width,height){
  const labels=items.filter(o=>o.type==='text');
  if(!labels.length)return;
  const icons=items.filter(o=>o.type==='art'),arrows=items.filter(o=>o.type==='arrow');
  // The curve can arrive after the ticks in a streamed plot. Find the
  // axes before adding synthetic segments for connectors and polylines.
  const lines=items.filter(o=>o.type==='pen');
  const horizontal=arrows.find(a=>a.w&&!a.h),vertical=arrows.find(a=>a.h&&!a.w);
  const tickAxes=tickedAxes(arrows,lines);
  function scaleAxis(o){
    const fixed=tickAxes(o);
    if('x' in fixed||'y' in fixed||!lines.length||!horizontal||!vertical||o.labelFor||
       !/^[+−-]?\d+(?:\.\d+)?(?: (?:s|秒))?$/.test(o.text))return fixed;
    const x=o.x+o.w/2,y=o.y+o.h/2;
    // Calculated plots put x labels below the vertical shaft and y labels
    // beside it. Within the axes, prefer the nearest scale.
    if(y>vertical.y+vertical.h||y<vertical.y)return {x:horizontal.y};
    if(x<horizontal.x||x>horizontal.x+horizontal.w)return {y:vertical.x};
    return Math.abs(y-horizontal.y)<=Math.abs(x-vertical.x)?{x:horizontal.y}:{y:vertical.x};
  }
  const byId=new Map(items.filter(o=>o.type!=='link').map(o=>[o.id,o]));
  for(const edge of items.filter(o=>o.type==='link')){
    const a=byId.get(edge.a),b=byId.get(edge.b);
    const x=a.x+a.w/2,y=a.y+a.h/2,u=b.x+b.w/2,v=b.y+b.h/2;
    const left=Math.min(x,u),top=Math.min(y,v);
    arrows.push({x:left,y:top,w:Math.abs(u-x),h:Math.abs(v-y),ax:x-left,ay:y-top,bx:u-left,by:v-top});
  }
  for(const line of lines){
    const p=line.points;
    for(let i=2;i<p.length;i+=2){
      const [ax,ay,bx,by]=p.slice(i-2,i+2);
      if(ax===bx&&ay===by)continue;
      const left=Math.min(ax,bx),top=Math.min(ay,by);
      arrows.push({x:line.x+left,y:line.y+top,w:Math.abs(bx-ax),h:Math.abs(by-ay),
        ax:ax-left,ay:ay-top,bx:bx-left,by:by-top});
    }
  }
  const frames=items.filter(o=>o.type==='box'||o.type==='circle');
  const points=frames.filter(p=>p.type==='circle'&&p.w<=32);
  const slide=width===400&&height===400;
  // Segment crossings alone miss moves through a vertex or along an edge.
  // Closed slide paths also have an inside, even when drawn as a polyline.
  const regions=slide?frames.concat(lines.filter(({points:p})=>
    p.length>=8&&p[0]===p.at(-2)&&p[1]===p.at(-1))):frames;
  const grid=slide?numericGridRows(items):new Map();
  // Reserve the visible row, including the first and last cells, as one part.
  for(const [o,{left,step,cells}] of grid){
    o.x+=left;
    o.w=step*cells.length;
  }
  const occupied=[...icons,...grid.keys()],pending=[];
  const overlaps=(o,b,x,y)=>x<b.x+b.w+4&&b.x<x+o.w+4&&y<b.y+b.h&&b.y<y+o.h;
  const blocked=(o,x,y,lines)=>occupied.some(b=>overlaps(o,b,x,y))||
    frames.some(b=>frameSide(b,x+o.w/2,y+o.h/2,o.w/2+3,o.h/2+3)==='crossing')||
    lines.some(a=>crossesLabel(a,x,y,o.w,o.h));
  const free=o=>o.x>=0&&o.y>=0&&o.x+o.w<=width&&o.y+o.h<=height&&!blocked(o,o.x,o.y,arrows);
  if(!slide&&frames.length)fitFramedRows(labels,frames,overlaps,free);
  // Rows, columns, trees and sequences rely on reading order. Two labels stay
  // apart along the axis that separated them most. On the other axis, a moved
  // label keeps its center on the same side if the labels were apart there too.
  const origin=new Map(labels.map(o=>[o,[o.x,o.y]]));
  const orderBounds=o=>{
    const [u,v]=origin.get(o);
    let left=0,right=width-o.w,top=0,bottom=height-o.h;
    for(const p of labels){
      if(p===o)continue;
      const [s,t]=origin.get(p);
      const gx=Math.max(s-u-o.w,u-s-p.w),gy=Math.max(t-v-o.h,v-t-p.h);
      if(gx>=0){
        const mid=p.x+(p.w-o.w)/2;
        if(u<s)right=Math.min(right,gx>=gy?p.x-o.w:mid);
        else left=Math.max(left,gx>=gy?p.x+p.w:mid);
      }
      if(gy>=0){
        const mid=p.y+(p.h-o.h)/2;
        if(v<t)bottom=Math.min(bottom,gy>gx?p.y-o.h:mid);
        else top=Math.max(top,gy>gx?p.y+p.h:mid);
      }
    }
    return (x,y)=>x<left||x>right||y<top||y>bottom;
  };
  // Axes, connectors and boundaries divide the sketch. Do not carry a label across one.
  const turn=(a,b,c,d,e,f)=>Math.sign((c-a)*(f-b)-(d-b)*(e-a));
  const jumps=(o,x,y)=>{
    const u=o.x+o.w/2,v=o.y+o.h/2,s=x+o.w/2,t=y+o.h/2;
    return arrows.some(a=>{
      const p=a.x+a.ax,q=a.y+a.ay,r=a.x+a.bx,z=a.y+a.by;
      return turn(p,q,r,z,u,v)*turn(p,q,r,z,s,t)<0&&turn(u,v,s,t,p,q)*turn(u,v,s,t,r,z)<0;
    });
  };

  // A wrapped caption can obscure the next line in a narrow vertical stack.
  // Use spare width inside its box without moving its center or covering a
  // neighbor in an adjacent column.
  if(slide)for(const o of labels){
    if(o.h!==48||grid.has(o)||o.labelFor)continue;
    const x=o.x+o.w/2,y=o.y+o.h/2;
    if(!labels.some(p=>p!==o&&p.x+p.w/2===x&&overlaps(o,p,o.x,o.y)))continue;
    measure.font='600 '+o.size+'px '+sans;
    const w=measure.measureText(o.text).width+16,h=30;
    if(!frames.some(b=>b.type==='box'&&frameSide(b,x,y,w/2+3,h/2+3)==='inside'))continue;
    const wider={x:x-w/2,y:y-h/2,w,h};
    if(blocked(wider,wider.x,wider.y,arrows)||labels.some(p=>p!==o&&p.x+p.w/2!==x&&
      overlaps(wider,p,wider.x,wider.y)))continue;
    Object.assign(o,wider);
    origin.set(o,[o.x,o.y]);
  }

  // Reserve good positions before a displaced label can take one.
  for(const [i,o] of labels.entries()){
    if(grid.has(o))continue;
    if(free(o)){
      occupied.push(o);
      continue;
    }
    const icon=byId.get(o.labelFor)??(labels.length===icons.length?icons[i]:icons.find(b=>overlaps(o,b,o.x,o.y)));
    pending.push({o,icon});
  }
  // Fit the least flexible labels first. If nothing fits, retain the original
  // measured box and text. Never resize or drop a label to make room.
  pending.sort((a,b)=>b.o.w*b.o.h-a.o.w*a.o.h);
  for(const {o,icon} of pending){
    // A scale value can clear a tick by moving perpendicular to its axis.
    // Do not move it along the scale or send it to a distant free space.
    const axis=scaleAxis(o);
    const pinX='x' in axis,pinY='y' in axis;
    const xs=pinX?[o.x]:labelOffsets(o.x,o.w,width,occupied,'x','w');
    const ys=pinY?[o.y]:labelOffsets(o.y,o.h,height,occupied,'y','h');
    // Moving a connector label inside a frame can change what it describes.
    const side=(b,x,y)=>regionSide(b,x+o.w/2,y+o.h/2);
    const original=regions.map(b=>side(b,o.x,o.y));
    // Leaving a frame, passing a label or crossing a line changes the reading.
    // A slide caption may identify a branch or enclosed region. Prefer its
    // original position to a clear but unrelated space elsewhere on the slide.
    // A point name must stay on its side of the bisector between two
    // points. For legacy labels protect the initial nearest point without
    // creating a persistent ownership relation.
    const distance=(p,x,y)=>Math.hypot(x+o.w/2-p.x-p.w/2,y+o.h/2-p.y-p.h/2);
    const owner=byId.get(o.labelFor);
    const nearest=owner??(!icon&&points.reduce((a,p)=>
      !a||distance(p,o.x,o.y)<distance(a,o.x,o.y)?p:a,null));
    const point=points.includes(nearest)&&(!!owner||distance(nearest,o.x,o.y)<=Math.max(o.w/2,o.h)+12);
    const local=point||(!o.labelFor&&!pinX&&!pinY&&(slide||horizontal&&vertical));
    // A caption covered by an icon must be able to clear the icon's edge.
    // Keep the region and reading-order checks even for that longer move.
    const onIcon=icons.some(b=>overlaps(o,b,o.x,o.y));
    // Allow a full row plus the same clearance used by labelOffsets, even
    // for two wrapped captions that start at essentially the same center.
    const reach=local&&!onIcon?Math.max((o.size||27)*2,o.h+6):Infinity;
    const reorders=orderBounds(o);
    const crowded=labels.some(p=>p!==o&&overlaps(o,p,o.x,o.y))||onIcon;
    // A wide y value can straddle the axis at the left canvas edge.
    // Allow room to put it on the other side, at exactly the same height.
    const straddles=pinY&&o.x<axis.y&&o.x+o.w>axis.y;
    let best=Infinity,left=o.x,top=o.y;
    if(pinX)best=o.h/2+30;
    if(pinY)best=(straddles?o.w:o.w/2)+30;
    for(const y of ys){
      if(Math.abs(y-o.y)>=best)break;
      // Cull whole rows of long polylines before testing individual positions.
      const nearby=arrows.filter(a=>y<=a.y+a.h+10&&y+o.h>=a.y-10);
      for(const x of xs){
        let cost=Math.abs(x-o.x)+Math.abs(y-o.y);
        if(cost>=best||cost>reach)break;
        if(icon){
          const dx=Math.abs(x+o.w/2-icon.x-icon.w/2),dy=Math.abs(y+o.h/2-icon.y-icon.h/2);
          // An explicit owner outweighs the suggested position, a hint does not.
          cost+=(dx+dy)*(o.labelFor?2:.5);
        }
        if(cost>=best||blocked(o,x,y,nearby))continue;
        if(point&&points.some(p=>p!==nearest&&distance(p,x,y)<distance(nearest,x,y)))continue;
        const changedFrame=regions.some((b,i)=>side(b,x,y)!==original[i]);
        const changes=Number(changedFrame)+Number(reorders(x,y))+Number(jumps(o,x,y));
        if(changes&&(local||!crowded))continue;
        cost+=changes*(width+height);
        if(cost<best){best=cost;left=x;top=y;}
      }
    }
    o.x=left;o.y=top;
    occupied.push(o);
  }
}

// The tutor works on a 900 × 400 patch below the answer. Convert each
// primitive into an ordinary editable board object, in world coordinates.
export function tutorSketch(note,strokes){
  const scale=Math.min(1,note.w/900);
  const left=note.x+(note.w-900*scale)/2,top=note.y+note.h+22;
  return sketchParts(strokes,900,scale).map(o=>o.type==='link'?{...o,sketch:note.id}:
    {...o,x:left+o.x,y:top+o.y,sketch:note.id});
}

export function previewDrawing(strokes,measured=false){
  return draw({type:'vector',description:'Slide illustration in progress',w:230,h:230,
               parts:sketchParts(strokes,400,1,measured?new Map():undefined)});
}

export function publicSketch(plan){
  return [title(plan.title,0,-115,900),...sketchParts(plan.drawing,900,1)];
}

// Unequal branches can skip entire rows in a measured flow or circuit.
// Route those wires between rows and through a clear vertical corridor.
function routeStudyLinks(objects,width){
  const boxes=objects.filter(o=>o.type==='box'&&o.entityId);
  const nodes=new Map(boxes.map(o=>[o.id,o])),lanes=[];
  for(const link of objects){
    if(link.type!=='link'||link.wire)continue;
    const a=nodes.get(link.a),b=nodes.get(link.b);
    if(!a||!b||a.y+a.h>=b.y)continue;
    const across=boxes.filter(o=>o.y>=a.y+a.h&&o.y+o.h<=b.y);
    if(!across.length)continue;
    const ax=a.x+a.w/2,ay=a.y+a.h/2,bx=b.x+b.w/2,by=b.y+b.h/2;
    const at=y=>ax+(bx-ax)*(y-ay)/(by-ay);
    if(!across.some(o=>{
      const x=at(o.y),end=at(o.y+o.h);
      return Math.min(x,end)<o.x+o.w+6&&Math.max(x,end)>o.x-6;
    }))continue;
    const top=a.y+a.h,bottom=b.y;
    const leave=top+Math.min(18,Math.min(...across.map(o=>o.y))-top-6);
    const enter=bottom-Math.min(18,bottom-Math.max(...across.map(o=>o.y+o.h))-6);
    if(leave<=top+6||enter>=bottom-6)continue;
    const free=x=>x>=2&&x<=width-2&&across.every(o=>x<=o.x-6||x>=o.x+o.w+6);
    const cost=x=>Math.abs(ax-x)+Math.abs(bx-x)+
      (lanes.some(r=>r.start<enter&&r.end>leave&&Math.abs(r.x-x)<7)?width*3:0);
    const options=[ax,bx,...across.flatMap(o=>[o.x-10,o.x+o.w+10,o.x-6,o.x+o.w+6]),2,width-2];
    const x=options.filter(free).sort((p,q)=>cost(p)-cost(q))[0];
    if(x===undefined)continue;
    lanes.push({x,start:leave,end:enter});
    const port=(box,c)=>Math.max(c-box.w/4,Math.min(x,c+box.w/4));
    const via=[port(a,ax),leave,x,leave,x,enter,port(b,bx),enter];
    Object.assign(link,{via:via.map((v,i)=>v-(i%2?a.y:a.x)),dx:b.x-a.x,dy:b.y-a.y});
  }
}

function sketchParts(strokes,width,scale,entities){
  const objects=[],subjects=new Map();
  for(const stroke of strokes){
    const {type,color,name,text,points}=stroke;
    const tint=Object.hasOwn(sketchColors,color)?sketchColors[color]:ink;
    if(stroke.constraint!==undefined){
      const edge=bindSegment(stroke,subjects,objects,scale);
      objects.push({...edge,id:uid(),color:tint,editable:true});
      continue;
    }
    if(type==='link'){
      const a=subjects.get(stroke.from),b=subjects.get(stroke.to);
      if(!a||!b||a===b)throw Error('Invalid sketch connection.');
      const link={id:uid(),type,a,b,arrow:stroke.arrow!==false,color:tint,editable:true};
      if(stroke.wire!==undefined){
        if(!['out','in','lead'].includes(stroke.wire))throw Error('Invalid study wire.');
        link.wire=stroke.wire;
      }
      objects.push(link);
      continue;
    }
    const p=points.map(n=>n*scale);
    const [x,y,a,b]=p;
    if(type==='dots'){
      const r=stroke.radius*scale;
      if(!Number.isFinite(stroke.radius)||r<=0||!p.length||p.length%2||!points.every(Number.isFinite))
        throw Error('Invalid dot row.');
      for(let i=0;i<p.length;i+=2){
        if(p[i]<r||p[i]+r>width*scale||p[i+1]!==y||y<r||y+r>400*scale||i&&p[i]-p[i-2]<2*r)
          throw Error('Invalid dot position.');
        objects.push(make('dot',p[i]-r,y-r,2*r,2*r,{color:tint}));
      }
      continue;
    }
    let o;
    if(type==='icon'&&Object.hasOwn(art,name)){
      const r=a/2;
      o=fittedArt(name,Math.max(r,Math.min(width*scale-r,x)),Math.max(r,Math.min(400*scale-r,y)),a);
    }else if(type==='text'){
      const square=width===400,limit=entities?390:square?172:380;
      measure.font=square?'600 19px '+sans:'600 27px '+writingFont;
      const w=Math.min(limit,measure.measureText(text).width+16);
      const h=square?(w===limit?48:30):(w===limit?68:44);
      o=make('text',Math.max(0,Math.min(width*scale-w,x-w/2)),Math.max(0,Math.min(400*scale-h,y-h/2)),w,h,{text,color:tint});
      if(square)o.size=19;
      if(stroke.cell){
        const cell=stroke.cell*scale;
        measure.font='600 27px '+sans;
        const size=Math.min(square?19:27,27*(cell-3)/Math.max(1,measure.measureText(text).width));
        Object.assign(o,{x:x-cell/2,y:y-18,w:cell,h:36,size:Math.max(6,size)});
      }
      if(stroke.owner){
        o.labelFor=subjects.get(stroke.owner);
        if(!o.labelFor)throw Error('Invalid sketch label.');
      }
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
    if(stroke.mount!==undefined){
      const other=subjects.get(stroke.mount);
      if(!other||!stroke.id||!['circle','line'].includes(type))throw Error('Invalid mounting reference.');
      o.relations=[{kind:'attached_to',other}];
    }
    if(stroke.id){
      if(subjects.has(stroke.id))throw Error('Duplicate sketch subject.');
      subjects.set(stroke.id,o.id);
      o.entityId=entities?.get(stroke.id)??uid();
      entities?.set(stroke.id,o.entityId);
    }
    objects.push(o);
  }
  if(entities&&width===400)routeStudyLinks(objects,width*scale);
  if(!entities&&!strokes.some(s=>s.cell))placeSketchLabels(objects,width*scale,400*scale);
  return objects;
}

// A slide still gets a vector illustration when a model omits its drawing.
// Use the teacher's ordered concepts, symbols and labels without another request.
function conceptArt(items,icons,layout){
  const steps=['flow','timeline'].includes(layout);
  const column=steps||items.length>3;
  const pitch=Math.min(120,360/items.length),row=i=>200+(i-(items.length-1)/2)*pitch;
  const size=column?Math.min(76,pitch-(steps?32:8)):102;
  const parts=[];
  const positions=items.length===2?[[104,165],[296,165]]:[[200,78],[104,246],[296,246]];
  if(steps){
    const length=pitch-size-10;
    for(let i=1;i<items.length;i++)parts.push(make('arrow',82,row(i-1)+size/2+5,0,length,
      {ax:0,ay:0,bx:0,by:length,color:sketchColors.green,step:i}));
  }else if(items.length===3){
    parts.push(make('pen',104,78,192,168,{points:[0,168,96,0,192,168],color:'#9ac9bb',step:2}));
  }
  items.forEach(({label,detail},i)=>{
    const first=parts.length;
    const [x,y]=column?[82,row(i)]:positions[i];
    const name=icons?.[i];
    if(name&&Object.hasOwn(art,name)){
      parts.push(fittedArt(name,x,y,size));
    }else{
      const r=Math.min(30,size/2);
      parts.push(make('circle',x-r,y-r,2*r,2*r,{color:palette[i][1]}),
                 make('text',x-r,y-r,2*r,2*r,{text:String(i+1),color:palette[i][1],size:Math.min(27,r)}));
    }
    const height=column?Math.min(74,pitch-6):62;
    parts.push(make('text',column?142:x-86,column?y-height/2:y+54,column?232:172,height,
                    {text:label,color:ink,size:19}));
    for(let j=first;j<parts.length;j++)parts[j].step=i;
  });
  return parts;
}

// Lean supplies the slots and connector endpoints. Objects stay editable after
// placement. The same operation can be requested again after manual changes.
function frameFor(layout,n,picture,badge){
  const key=layout+'/'+n+'/';
  return frames[key+(picture?'image':badge&&frames[key+'badge']?'badge':'plain')];
}
const defaultArt={cycle:'repeat',map:'network',spotlight:'lens'};

function place(frame,layout,heading,artwork,cards){
  const at=(o,[x,y,w,h])=>({...o,x,y,w,h,diagramId:heading.id});
  const nodes=[at(heading,frame.title)];
  if(artwork&&frame.art){
    const [x,y,w,h]=frame.art;
    const scale=Math.min(w/artwork.w,h/artwork.h);
    const width=artwork.w*scale,height=artwork.h*scale;
    nodes.push(at(artwork,[x+(w-width)/2,y+(h-height)/2,width,height]));
  }
  cards.forEach((o,i)=>{
    const card=at({...o,index:i,layout},frame.cards[i]);
    if(o.index!==undefined&&o.index!==i)card.storyIndex=o.storyIndex??o.index;
    delete card.vertical;
    delete card.port;
    if(frame.markers[i]){
      card.port=frame.markers[i];
      if(card.port[0]<0)card.vertical=true;
    }
    nodes.push(card);
  });
  const edges=[];
  for(const {src:a,dst:b,arrow} of frame.links){
    const hub=a===frame.cards.length;
    const start=hub?artwork:cards[a],end=cards[b];
    if(start&&end)edges.push({id:uid(),type:'link',a:start.id,b:end.id,arrow,
      diagramId:heading.id,color:'#526d68'});
  }
  return [...edges,...nodes];
}

export function diagram(plan,topic='',imageId='',icons,{pendingImage,svg,drawing,entities,preview=false}={}){
  const {layout,title:heading,items}=plan;
  // Labels and saved notes are content. Only explicit library IDs select artwork.
  const subjectId=Object.hasOwn(art,plan.art)?plan.art:undefined;
  icons??=plan.icons;
  const vector=svg&&layout!=='recall';
  const picture=vector||pendingImage||imageURL(imageId);
  const badge=!preview&&subjectId&&!icons?.includes(subjectId);
  // A streaming prefix can contain fewer cards than the final validated plan.
  const n=preview?Math.max(items.length,layout==='cycle'?3:2):items.length;
  const frame=frameFor(layout,n,picture,badge);
  if(!frame){
    if(preview)return [];
    throw Error('Unsupported diagram layout or card count.');
  }
  let artwork;
  if(vector){
    const parts=drawing?.length?sketchParts(drawing,400,1,entities):conceptArt(items,icons,layout);
    artwork=make('vector',0,0,1,1,{parts,description:heading});
  }else if(picture){
    artwork=make('art',0,0,1,1,{krea:pendingImage||{id:imageId},description:heading});
    if(pendingImage)artwork.name=subjectId||'lens';
  }else if(frame.art){
    artwork=illustration(subjectId||defaultArt[layout],0,0);
  }
  const used=new Set(icons?[]:[artwork?.name]);
  const cards=items.map((item,i)=>{
    const icon=icons?.[i];
    const card={type:'card',id:uid(),detail:item.detail,text:item.label};
    if(preview)card.preview=true;
    if(icon&&Object.hasOwn(art,icon)&&!used.has(icon)){
      card.icon=icon;
      used.add(icon);
    }
    return card;
  });
  return place(frame,layout,title(heading,0,0),artwork,cards);
}

// Older diagrams used the order links, title, optional art, ordered cards.
// Recognize only that sequence and only when the user requests a layout.
function diagramGroup(objects,heading){
  if(heading.diagramId)return objects.filter(o=>o.diagramId===heading.id);
  let i=objects.indexOf(heading)+1;
  const group=[heading];
  if(['art','vector'].includes(objects[i]?.type))group.push(objects[i++]);
  const layout=objects[i]?.layout;
  for(let index=0;objects[i]?.type==='card'&&objects[i].index===index&&objects[i].layout===layout;index++){
    group.push(objects[i++]);
  }
  const ids=new Set(group.map(o=>o.id));
  return group.concat(objects.filter(o=>o.type==='link'&&complete(o,ids)));
}

// Loose drawings, copied cards and annotations retain their coordinates.
export function arrangements(objects,layouts){
  const heading=objects.find(o=>o.type==='title');
  if(!heading||objects.some(o=>o.vectorSource===heading.id))return [];
  const group=diagramGroup(objects,heading);
  // Free notes can be locked independently of a diagram reset.
  const ids=new Set(group.map(o=>o.id));
  if(group.some(o=>o.locked||o.relations?.length)||
     objects.some(o=>o.relations?.some(r=>ids.has(r.other))))return [];
  const cards=group.filter(o=>o.type==='card').sort((a,b)=>a.index-b.index);
  if(!cards.length||!Object.hasOwn(layouts,cards[0].layout))return [];
  const artwork=group.find(o=>o.type==='art'||o.type==='vector');
  const picture=artwork?.krea||artwork?.type==='vector';
  const result=[];
  for(const layout of Object.keys(layouts)){
    const frame=frameFor(layout,cards.length,picture,artwork);
    if(!frame||(!frame.art&&artwork))continue;
    result.push({layout,current:layout===cards[0].layout,apply(){
      const art=artwork||(frame.art&&illustration(defaultArt[layout],0,0));
      const next=place(frame,layout,heading,art,cards);
      return [...next,...objects.filter(o=>!group.includes(o))];
    }});
  }
  return result;
}

// Expand the illustration's -10 -10 420 420 viewBox into editable board
// coordinates. Retain the reveal step even if a later edit removes a stroke.
export function ungroupVector(vector,steps,keepIds=false){
  const scale=vector.w/420,grid=numericGridRows(vector.parts);
  const ids=new Map(vector.parts.map(p=>[p.id,keepIds?p.id:uid()]));
  return vector.parts.map((part,i)=>{
    const exact=steps?.findIndex(s=>i<s.strokes)??-1;
    const step=exact>=0?exact:part.step??Math.round(i*((steps?.length||1)-1)/Math.max(1,vector.parts.length-1));
    const common={...part,id:ids.get(part.id),vectorSource:vector.diagramId||vector.id,vectorStep:step};
    if(part.relations)common.relations=part.relations.map(r=>({...r,other:ids.get(r.other)}));
    if(part.type==='link'){
      if(part.screen!==undefined)common.screen=ids.get(part.screen);
      if(part.via)Object.assign(common,{via:part.via.map(n=>n*scale),dx:part.dx*scale,dy:part.dy*scale});
      return {...common,a:ids.get(part.a),b:ids.get(part.b)};
    }
    if(part.labelFor)common.labelFor=ids.get(part.labelFor);
    const o={...common,
      x:vector.x+(part.x+10)*scale,y:vector.y+(part.y+10)*scale,w:part.w*scale,h:part.h*scale};
    // Retain the row spacing once the containing frame is no longer available.
    const row=grid.get(part);
    if(row){
      o.x+=row.left*scale;
      o.w=row.step*row.cells.length*scale;
      o.gridColumns=row.cells.length;
    }
    if(part.points)o.points=part.points.map(p=>p*scale);
    for(const key of ['ax','ay','bx','by','size','weight'])if(key in part)o[key]=part[key]*scale;
    return o;
  });
}

// A routed graph edge moves with its endpoints. After an individual node
// moves, use the ordinary live connector instead of stale routing points.
function waypoints(edge,a,b){
  if(!edge.via?.length)return [];
  if(Math.abs(b.x-a.x-edge.dx)>.01||Math.abs(b.y-a.y-edge.dy)>.01){
    // Keep opposite directions in their own lanes when a node moves.
    if(edge.via.length!==2&&edge.via.length!==4)return [];
    const x=a.x+a.w/2,y=a.y+a.h/2,dx=b.x+b.w/2-x,dy=b.y+b.h/2-y;
    const dist=Math.hypot(dx,dy);
    if(dist<1)return [];
    // A collinear waypoint anchors a label on a straight edge. Preserve
    // its fraction on drag only while it stays between the node borders.
    const u=edge.via[0]-a.w/2,v=edge.via[1]-a.h/2;
    const old=Math.hypot(edge.dx,edge.dy);
    // A pair of bends defines a lane. Project both onto the moved
    // segment, retaining the signed distance from the original line.
    if(edge.via.length===4){
      if(!old)return [];
      const moved=[];
      for(let i=0;i<4;i+=2){
        const px=edge.via[i]-a.w/2,py=edge.via[i+1]-a.h/2;
        const t=(px*edge.dx+py*edge.dy)/(old*old);
        const side=(py*edge.dx-px*edge.dy)/(old*dist);
        moved.push(x+t*dx-side*dy,y+t*dy+side*dx);
      }
      return moved;
    }
    if(old && Math.abs(u*edge.dy-v*edge.dx)<.01*old){
      const t=(u*edge.dx+v*edge.dy)/(old*old);
      const outside=(node,f)=>Math.abs(dx)*f>node.w/2+10||Math.abs(dy)*f>node.h/2+10;
      return outside(a,t)&&outside(b,1-t)?[x+t*dx,y+t*dy]:[];
    }
    const offset=edge.label?100:64;
    return [x+dx/2-offset*dy/dist,y+dy/2+offset*dx/dist];
  }
  return edge.via.map((v,i)=>v+(i%2?a.y:a.x));
}

function linkLabel(edge,points){
  if(!edge.label)return '';
  let [x,y]=points.slice(2,4);
  if(points.length!==6){
    let longest=-1;
    for(let i=0;i<points.length-2;i+=2){
      const [a,b,c,d]=points.slice(i,i+4),length=Math.hypot(c-a,d-b);
      if(length>longest){longest=length;x=(a+c)/2;y=(b+d)/2;}
    }
  }
  return '<g paint-order="stroke" stroke="white" stroke-width="8">'+
    line(edge.label,x,y+6,18,ink,166,sans)+'</g>';
}

export function port(o){
  if(o.port)return o.port;
  // Saved timelines from before Lean provided the marker positions.
  if(o.layout==='timeline')return o.vertical?[-38,o.h/2]:[o.w/2,o.index%2?-46:o.h+46];
  return [o.w/2,o.h/2];
}

// Include the numbered circle, its stroke and stem. Keep the marker separate
// so the alternating cards of a horizontal timeline can still interleave.
const markerRadius=17,markerStroke=3;
export function footprint(o){
  if(o.layout!=='timeline')return [o];
  const [u,v]=port(o),r=markerRadius+markerStroke/2;
  const x=Math.min(u-r,o.w),y=Math.min(v-r,o.h);
  return [o,{x:o.x+x,y:o.y+y,w:Math.max(u+r,0)-x,h:Math.max(v+r,0)-y}];
}

// Fixed local symbol outlines match the standalone SVG in src/drawing/graphics.py.
// Files contain role names only. Route the wires again after each move.
const circuitParts={
  "lamp": "M-32 0 H-20 A20 20 0 1 1 20 0 A20 20 0 1 1 -20 0 M20 0 H32 M-14 -14 L14 14 M-14 14 L14 -14",
  "resistor": "M-32 0 H-24 V-11 H24 V11 H-24 V0 M24 0 H32",
  "open": "M-32 0 H-19 L16 -20 M19 0 H32",
  "closed": "M-32 0 H32"
};

function component(o){
  const {symbol:s,w,h,color}=o;
  let body=Object.hasOwn(circuitParts,s)?path(circuitParts[s],color,3):'';
  if(s==='open'||s==='closed')body+='<circle cx="-19" r="4"/><circle cx="19" r="4"/>';
  else if(!body&&s!=='wire')body='<circle r="6"/>';
  return '<g transform="translate('+w/2+' '+(h/2+24)+')" fill="'+color+'">'+body+'</g>'+
    block(o.text,w/2,h/2-27,w-4,52,o.size||21,color,sans,600);
}

function circuitWire(edge,a,b){
  let x=a.x+a.w/2,y=a.y+a.h/2,u=b.x+b.w/2,v=b.y+b.h/2;
  const direction=u<x?-1:1;
  if(a.symbol&&b.symbol){
    y+=24;
    v+=24;
  }else if(edge.wire==='out')u-=direction*b.w/2;
  else if(edge.wire==='in')x+=direction*a.w/2;
  if(edge.wire==='cell'){
    const m=(x+u)/2,t=Math.min(y,v)-136;
    const positive=m-7*direction,negative=m+7*direction;
    return path('M'+x+' '+y+' h'+(-100*direction)+' V'+t+' H'+positive+' M'+positive+' '+(t-24)+' v48 '+
      'M'+negative+' '+(t-13)+' v26 M'+negative+' '+t+' H'+(u+100*direction)+' V'+v+' H'+u+
      ' M'+(m-29*direction-7)+' '+(t-16)+' h14 m-7 -7 v14 M'+(m+29*direction-7)+' '+(t-16)+' h14',edge.color,3);
  }
  if(Object.hasOwn(circuitParts,a.symbol))x+=32*direction;
  if(Object.hasOwn(circuitParts,b.symbol))u-=32*direction;
  const level=edge.wire==='out'?v:y;
  let d='M'+x+' '+y+' V'+level+' H'+u+' V'+v;
  if(edge.arrow){
    d+=' M'+((x+u)/2-6*direction)+' '+(level-7)+' l'+12*direction+' 7 '+(-12*direction)+' 7';
  }
  return path(d,edge.color,3);
}

export function linkPath(edge,byId){
  const a=byId.get(edge.a), b=byId.get(edge.b);
  if(!a||!b)return '';
  if(edge.constraint!==undefined){
    const p=segment(edge,byId);
    return p?path('M'+p.join(' '),edge.color,3):'';
  }
  if(edge.wire&&(a.symbol&&b.symbol||a.type==='box'&&b.type==='box'&&edge.wire!=='cell'))
    return circuitWire(edge,a,b);
  const stroke=d=>edge.arrow===false&&!edge.undirected&&edge.via?
    '<g stroke-dasharray="8 7">'+path(d,edge.color,3)+'</g>':path(d,edge.color,3);
  const studyBoxes=a.entityId&&b.entityId&&a.type==='box'&&b.type==='box';
  const via=waypoints(edge,a,b);
  if(via.length){
    const start=(o,px,py)=>{
      const x=o.x+o.w/2,y=o.y+o.h/2,dx=px-x,dy=py-y;
      const t=1/Math.max(Math.abs(dx)/(o.w/2+6),Math.abs(dy)/(o.h/2+6));
      return [x+t*dx,y+t*dy];
    };
    const first=start(a,via[0],via[1]),[x,y]=start(b,via.at(-2),via.at(-1));
    const angle=Math.atan2(y-via.at(-1),x-via.at(-2));
    // The last horizontal lane is at least six units from the previous
    // row. Let the wings extend at most two units behind that lane.
    const head=studyBoxes?Math.min(14,Math.abs(y-via.at(-1))+2):14;
    const wing=offset=>[x-head*Math.cos(angle+offset),y-head*Math.sin(angle+offset)];
    const arrow=edge.arrow===false?'':'L'+wing(.5).join(' ')+'M'+[x,y,...wing(-.5)].join(' ');
    if(a===b){
      const curve='M'+first.join(' ')+' C'+[...via,x,y].join(' ');
      return stroke(curve+arrow)+linkLabel(edge,[...first,(via[0]+via[2])/2,via[1],x,y]);
    }
    const points=[...first,...via,x,y];
    return stroke('M'+points.join(' ')+arrow)+linkLabel(edge,points);
  }
  const [ax,ay]=port(a),[bx,by]=port(b);
  let x=a.x+ax,y=a.y+ay,dx=b.x+bx-x,dy=b.y+by-y;
  const dist=Math.hypot(dx,dy);
  if(!Number.isFinite(dist)||dist<1)return '';
  dx/=dist;dy/=dist;
  const border=o=>o.layout==='timeline'?21:Math.min(Math.abs(o.w/2/dx),Math.abs(o.h/2/dy))+7;
  const start=border(a),room=dist-start-border(b);
  let offset=0;
  if(studyBoxes){
    // Project the 10 by 6 arrowhead onto the normal of the receiving
    // face. A shallow diagonal can put one wing closer than the tip.
    const u=Math.abs(dx),v=Math.abs(dy);
    const [normal,side]=b.w*v>=b.h*u?[v,u]:[u,v];
    const reach=edge.arrow?Math.max(0,6*side-10*normal):0;
    const extra=Math.max(0,(4+reach)/normal-7);
    // Retain ten units of shaft and at least four at each end.
    offset=Math.max(-3,Math.min(extra,(room-10)/2));
  }
  const length=room-2*offset;
  if(!Number.isFinite(length)||length<=0)return '';
  x+=dx*(start+offset);y+=dy*(start+offset);
  return '<g transform="translate('+x+' '+y+') rotate('+Math.atan2(dy,dx)*180/Math.PI+')">'+
    stroke('M0 0 H'+length+(edge.arrow?' m-10 -6 10 6 -10 6':''))+'</g>'+
    linkLabel(edge,[x,y,x+dx*length,y+dy*length]);
}

function path(d,color,width){
  return '<path d="'+d+'" stroke="'+color+'" stroke-width="'+width+'" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
}

// Use the same centreline and round stroke width for painting and selection.
export const strokeWidth=o=>o.type==='arrow'?3:o.type==='marker'?19:o.weight||3.6;
// Give a single sample a round cap, just like the end of a longer path.
export const inkTail=.01;
export function arrowWings({ax,ay,bx,by}){
  const angle=Math.atan2(by-ay,bx-ax),head=Math.min(16,Math.hypot(bx-ax,by-ay)*.45);
  const leg=offset=>[bx-head*Math.cos(angle+offset),by-head*Math.sin(angle+offset)];
  return [leg(.5),leg(-.5)];
}

export function strokePath(o){
  if(o.type==='box')return '<rect width="'+o.w+'" height="'+o.h+'" stroke="'+o.color+'" stroke-width="3" fill="none" rx="8"/>';
  if(o.type==='arrow'){
    const {ax,ay,bx,by}=o,[first,second]=arrowWings(o);
    const tip='M'+bx+' '+by;
    return path('M'+ax+' '+ay+'L'+bx+' '+by+'L'+first.join(' ')+tip+'L'+second.join(' '),o.color,strokeWidth(o));
  }
  return path('M'+o.points.join(' ')+' l'+inkTail+' '+inkTail,o.color,strokeWidth(o));
}

export function cardIcon(id,x,y,size){
  if(!id||!Object.hasOwn(art,id))return '';
  const a=art[id];
  return '<svg class="cardIcon" role="img" aria-label="'+escape(a.name)+'" x="'+x+'" y="'+y+
    '" width="'+size+'" height="'+size+'" viewBox="0 0 '+a.w+' '+a.h+'">'+a.svg+'</svg>';
}

// Keep the printed expression and the tutor's term boundaries together.
// Columns are in board units so the signs stay with their numbers at any zoom.
const squareRows=[
  ['Find the linear term', [['y = x²',162],['− 4x',132,'linear'],['+ 3',102]]],
  ['Add and subtract four', [['y = x²',162],['− 4x',132],['+ 4',108,'add'],['− 4',108,'subtract'],['+ 3',102]]],
  ['Factor and simplify', [['y =',96],['(x − 2)²',214,'square'],['− 1',108,'constant']]]
];
const expression=pieces=>pieces.map(([text])=>text).join(' ');
export function squareEquations(){
  return squareRows.map(([,pieces],index)=>make('equation',145,32+index*188,760,166,
    {layout:'completeSquare',index,text:expression(pieces),color:ink}));
}

// Preset answers refer to earlier lines. Keep edits, copies and reordering
// on the board, but only attach targets to one intact derivation.
export function intactSquare(objects){
  const rows=objects.filter(o=>o.layout==='completeSquare');
  return rows.length===squareRows.length&&rows.every((o,i)=>o.type==='equation'&&
    o.index===i&&o.text===expression(squareRows[i][1])&&(!i||rows[i-1].y+rows[i-1].h<=o.y));
}

function squareEquation({w,h,text,index},live,original){
  const [heading,pieces]=squareRows[index]||[];
  const ask=(part,label)=>live&&original?' data-formula-step="step-'+(index+1)+'" data-formula-part="'+part+
    '" role="button" tabindex="0" aria-label="Ask about step '+(index+1)+' · '+escape(label)+'"':'';
  const typeface="'Times New Roman',Georgia,serif";
  const result='<g'+ask('line',text)+'><rect width="'+w+'" height="'+h+'" rx="21" fill="#fff" stroke="#c9dfd7" stroke-width="2"/>'+
    '<circle cx="46" cy="43" r="25" fill="#e1f5ed"/>'+line(index+1,46,53,30,'#087563',48,sans,700)+
    line(original?heading:'Equation',92,54,32,'#315951',w-106,sans,600,'start')+'</g>';
  if(!original)return result+block(text,w/2,117,w-50,82,48,ink,typeface);
  let x=84;
  return result+pieces.map(([label,width,part])=>{
    const tint=part==='subtract'||part==='constant'?'#884eb3':'#007464';
    const segment=line(label,x+width/2,139,56,part?tint:ink,width-10,typeface,500);
    const html=part?'<g'+ask(part,label)+'><rect x="'+(x+1)+'" y="86" width="'+(width-2)+
      '" height="74" rx="13" fill="'+tint+'" fill-opacity=".09"/>'+segment+'</g>':
      '<g pointer-events="none">'+segment+'</g>';
    x+=width;
    return html;
  }).join(' ');
}

export function draw(o,byId,live=false){
  const {w,h,text,color}=o;
  if(o.krea?.png||o.krea?.id&&imageURL(o.krea.id)){
    return '<image role="img" aria-label="'+escape(o.description||'Illustration')+'" width="'+w+
      '" height="'+h+'" preserveAspectRatio="xMidYMid meet" href="'+escape(o.krea.png||imageURL(o.krea.id))+'"/>';
  }
  switch(o.type){
    case 'vector':{
      const grid=numericGridRows(o.parts);
      const ids=new Map(o.parts.map(p=>[p.id,p]));
      const render=part=>part.type==='link'?linkPath(part,ids):grid.has(part)?gridRow(part,grid.get(part)):draw(part);
      return '<svg class="slideIllustration" role="img" aria-label="'+escape(o.description)+
        '" width="'+w+'" height="'+h+'" viewBox="-10 -10 420 420">'+
        '<rect x="-9" y="-9" width="418" height="418" rx="25" fill="#f3f9f6" stroke="#cee4dc" stroke-width="2"/>'+
        o.parts.map(part=>'<g'+(live?' data-part-id="'+escape(part.id??'')+'"':'')+' transform="translate('+(part.x??0)+' '+(part.y??0)+')">'+render(part)+'</g>').join('')+'</svg>';
    }
    case 'node':return o.symbol?component(o):'<rect width="'+w+'" height="'+h+'" rx="16" stroke="'+color+'" stroke-width="3" fill="white"/>'+
      (o.ring?'<ellipse cx="'+w/2+'" cy="'+h/2+'" rx="'+w*.455+'" ry="'+h*.415+'" fill="none" stroke="'+color+'" stroke-width="3"/>':'')+
      block(text,w/2,h/2,(o.ring?w*.8:w)-24,h-(o.ring?32:12),23,color,sans,600);
    case 'bar':return '<rect width="'+w+'" height="'+h+'" fill="'+color+'"/>';
    case 'dot':return '<circle cx="'+w/2+'" cy="'+h/2+'" r="'+w/2+'" fill="'+color+'" stroke="white" stroke-width="2"/>';
    case 'followup':return handwriting(o);
    case 'box':return strokePath(o);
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
      if(o.layout==='completeSquare')return squareEquation(o,live,byId&&intactSquare([...byId.values()]));
      return '<path d="M14 5 Q310 -1 578 4 Q593 4 592 18L593 55Q593 69 578 68Q289 72 16 68Q2 69 4 52L3 20Q2 6 14 5Z" stroke="#89baa1" fill="#edf8ed" stroke-width="2.2"/>'+
        line(text,w/2,46,25,color,w-42);
    case 'label':
      return line(text,0,31,26,color,w,hand,700,'start')+
        line(o.detail,1,62,18,'#48545a',w,hand,500,'start');
    case 'card': {
      const [fill,tint]=palette[o.index%palette.length];
      const size=o.icon?Math.min(86,h*.62,w*.18):0;
      const inset=size?size+14:0;
      if(o.layout==='table'&&!o.preview){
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
        const question=rect+line(String(o.index+1).padStart(2,'0'),compact?27:w/2,compact?h*.29+6:32,17,tint,w,sans)+
          block(text,compact?w/2+18:w/2,h*(compact ? .285 : .35),w-(compact?76:32),h*(compact ? .49 : .37),24,ink,hand,700)+
          path('M24 '+h*.57+'H'+(w-24),tint,1.6);
        if(o.questionsOnly)return question;
        return question+'<g class="answer">'+cardIcon(o.icon,14,h*.78-answerSize/2,answerSize)+
          block(o.detail,(w+answerSize)/2,h*.78,w-34-answerSize,h*.36,21,ink)+'</g>'+
          '<g class="reveal" display="none">'+line('Show answer',w/2,h*.78+7,19,tint,w-30,sans)+'</g>';
      }
      let marker='';
      if(o.layout==='timeline'){
        const [x,y]=port(o);
        marker=path(o.vertical?'M0 '+y+'H'+x:'M'+x+' '+(o.index%2?0:h)+'V'+y,tint,3)+
          '<circle cx="'+x+'" cy="'+y+'" r="'+markerRadius+'" fill="'+fill+'" stroke="'+tint+'" stroke-width="'+markerStroke+'"/>'+
          line(String(o.index+1),x,y+7,20,tint,28,sans,700);
      }
      if(o.preview)return marker+rect+block(text,w/2,h/2,w-26,h-20,36,tint,sans,600);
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
    case 'note':return '<g transform="scale('+w/200+' '+h/180+')"><path fill="#ffed9d" d="M0 0H200V151L171 180H0Z"/><path fill="#e8c75b" d="M171 180V151H200Z"/></g>'+
      block(text,w/2,h/2-5,w-22,h-44,22,color,hand);
    case 'text':{
      // Source fragments are already measured. Wrapping would trim the
      // spaces that belong to this part of an annotated sentence.
      if(o.entityId&&o.size&&!text.includes('\n')&&o.size*1.32<=h)
        return line(text,w/2,h/2+o.size*.33,o.size,color,w,sans,600,'middle',true);
      if(o.gridColumns){
        const cells=text.trim().split(/\s+/);
        if(cells.length===o.gridColumns&&cells.every(n=>numericCell.test(n)))
          return gridRow(o,{cells,step:w/cells.length,left:0});
      }
      return block(text,w/2,h/2,w,h,o.size||27,color,o.size?sans:o.sketch?writingFont:hand,600);
    }
    default:return strokePath(o);
  }
}

export function bounds(objs){
  let x=Infinity,y=Infinity,r=-Infinity,b=-Infinity;
  let byId;
  for(const o of objs)if(o.type!=='link'){
    for(const part of footprint(o)){
      x=Math.min(x,part.x);y=Math.min(y,part.y);r=Math.max(r,part.x+part.w);b=Math.max(b,part.y+part.h);
    }
  }else if(o.via?.length||o.wire==="cell"){
    byId??=new Map(objs.map(item=>[item.id,item]));
    const start=byId.get(o.a),end=byId.get(o.b);
    if(!start||!end)continue;
    if(o.wire==='cell'){
      x=Math.min(x,start.x+start.w/2-104);
      r=Math.max(r,end.x+end.w/2+104);
      y=Math.min(y,Math.min(start.y+start.h/2,end.y+end.h/2)-140);
      continue;
    }
    const points=waypoints(o,start,end);
    if(start===end&&points.length===4){
      y=Math.min(y,points[1]-16);b=Math.max(b,points[1]+16);
    }
    for(let i=0;i<points.length;i+=2){
      x=Math.min(x,points[i]);y=Math.min(y,points[i+1]);r=Math.max(r,points[i]);b=Math.max(b,points[i+1]);
    }
  }
  return isFinite(x)?{x,y,w:r-x,h:b-y}:{x:0,y:0,w:1050,h:600};
}

// Generated by src/lean/BoardLayout.lean
const frames = {
  "flow/2/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true}],"cards":[[213.5,142,270,145],[566.5,142,270,145]],"art":null},
  "flow/2/badge": {"title":[135,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true}],"cards":[[213.5,142,270,145],[566.5,142,270,145]],"art":[25,4,96,96]},
  "flow/2/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true}],"cards":[[496,127,532,202],[496,365,532,202]],"art":[22,127,440,440]},
  "flow/3/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true}],"cards":[[37,142,270,145],[390,142,270,145],[743,142,270,145]],"art":null},
  "flow/3/badge": {"title":[135,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true}],"cards":[[37,142,270,145],[390,142,270,145],[743,142,270,145]],"art":[25,4,96,96]},
  "flow/3/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true}],"cards":[[496,127,532,122.5],[496,285.5,532,122.5],[496,444,532,123]],"art":[22,127,440,440]},
  "flow/4/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true}],"cards":[[213.5,142,270,145],[566.5,142,270,145],[566.5,364,270,145],[213.5,364,270,145]],"art":null},
  "flow/4/badge": {"title":[135,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true}],"cards":[[213.5,142,270,145],[566.5,142,270,145],[566.5,364,270,145],[213.5,364,270,145]],"art":[25,4,96,96]},
  "flow/4/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true}],"cards":[[496,127,532,83],[496,246,532,83],[496,365,532,83],[496,484,532,83]],"art":[22,127,440,440]},
  "flow/5/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true}],"cards":[[37,142,270,145],[390,142,270,145],[743,142,270,145],[743,364,270,145],[390,364,270,145]],"art":null},
  "flow/5/badge": {"title":[135,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true}],"cards":[[37,142,270,145],[390,142,270,145],[743,142,270,145],[743,364,270,145],[390,364,270,145]],"art":[25,4,96,96]},
  "flow/5/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true}],"cards":[[496,127,532,59],[496,222,532,59],[496,317,532,59.5],[496,412.5,532,59],[496,507.5,532,59.5]],"art":[22,127,440,440]},
  "flow/6/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":5,"arrow":true}],"cards":[[37,142,270,145],[390,142,270,145],[743,142,270,145],[743,364,270,145],[390,364,270,145],[37,364,270,145]],"art":null},
  "flow/6/badge": {"title":[135,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":5,"arrow":true}],"cards":[[37,142,270,145],[390,142,270,145],[743,142,270,145],[743,364,270,145],[390,364,270,145],[37,364,270,145]],"art":[25,4,96,96]},
  "flow/6/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":5,"arrow":true}],"cards":[[496,127,532,43],[496,206,532,43.5],[496,285.5,532,43.5],[496,365,532,43],[496,444,532,43.5],[496,523.5,532,43.5]],"art":[22,127,440,440]},
  "map/2/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":2,"dst":0,"arrow":false},{"src":2,"dst":1,"arrow":false}],"cards":[[393,123,264,122],[393,515,264,122]],"art":[449,304,152,152]},
  "map/2/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":2,"dst":0,"arrow":false},{"src":2,"dst":1,"arrow":false}],"cards":[[20,170,284,354],[746,170,284,354]],"art":[340,162,370,370]},
  "map/3/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":3,"dst":0,"arrow":false},{"src":3,"dst":1,"arrow":false},{"src":3,"dst":2,"arrow":false}],"cards":[[393,123,264,122],[725,417,264,122],[61,417,264,122]],"art":[449,304,152,152]},
  "map/3/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":3,"dst":0,"arrow":false},{"src":3,"dst":1,"arrow":false},{"src":3,"dst":2,"arrow":false}],"cards":[[20,124,284,212],[746,170,284,354],[20,358,284,212]],"art":[340,162,370,370]},
  "map/4/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":4,"dst":0,"arrow":false},{"src":4,"dst":1,"arrow":false},{"src":4,"dst":2,"arrow":false},{"src":4,"dst":3,"arrow":false}],"cards":[[393,123,264,122],[776,319,264,122],[393,515,264,122],[10,319,264,122]],"art":[449,304,152,152]},
  "map/4/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":4,"dst":0,"arrow":false},{"src":4,"dst":1,"arrow":false},{"src":4,"dst":2,"arrow":false},{"src":4,"dst":3,"arrow":false}],"cards":[[20,124,284,212],[746,124,284,212],[20,358,284,212],[746,358,284,212]],"art":[340,162,370,370]},
  "map/5/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":5,"dst":0,"arrow":false},{"src":5,"dst":1,"arrow":false},{"src":5,"dst":2,"arrow":false},{"src":5,"dst":3,"arrow":false},{"src":5,"dst":4,"arrow":false}],"cards":[[393,123,264,122],[757,258,264,122],[618,478,264,122],[168,478,264,122],[29,258,264,122]],"art":[449,304,152,152]},
  "map/5/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":5,"dst":0,"arrow":false},{"src":5,"dst":1,"arrow":false},{"src":5,"dst":2,"arrow":false},{"src":5,"dst":3,"arrow":false},{"src":5,"dst":4,"arrow":false}],"cards":[[20,124,284,134],[746,124,284,212],[20,280,284,134],[746,358,284,212],[20,436,284,134]],"art":[340,162,370,370]},
  "map/6/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":6,"dst":0,"arrow":false},{"src":6,"dst":1,"arrow":false},{"src":6,"dst":2,"arrow":false},{"src":6,"dst":3,"arrow":false},{"src":6,"dst":4,"arrow":false},{"src":6,"dst":5,"arrow":false}],"cards":[[585,149,264,122],[776,319,264,122],[585,489,264,122],[201,489,264,122],[10,319,264,122],[201,149,264,122]],"art":[449,304,152,152]},
  "map/6/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":6,"dst":0,"arrow":false},{"src":6,"dst":1,"arrow":false},{"src":6,"dst":2,"arrow":false},{"src":6,"dst":3,"arrow":false},{"src":6,"dst":4,"arrow":false},{"src":6,"dst":5,"arrow":false}],"cards":[[20,124,284,134],[746,124,284,134],[20,280,284,134],[746,280,284,134],[20,436,284,134],[746,436,284,134]],"art":[340,162,370,370]},
  "cycle/3/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":0,"arrow":true}],"cards":[[393,123,264,122],[725,417,264,122],[61,417,264,122]],"art":[449,304,152,152]},
  "cycle/3/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":0,"arrow":true}],"cards":[[393,123,264,122],[725,417,264,122],[61,417,264,122]],"art":[449,304,152,152]},
  "cycle/4/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":0,"arrow":true}],"cards":[[393,123,264,122],[776,319,264,122],[393,515,264,122],[10,319,264,122]],"art":[449,304,152,152]},
  "cycle/4/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":0,"arrow":true}],"cards":[[393,123,264,122],[776,319,264,122],[393,515,264,122],[10,319,264,122]],"art":[449,304,152,152]},
  "cycle/5/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":0,"arrow":true}],"cards":[[393,123,264,122],[757,258,264,122],[618,478,264,122],[168,478,264,122],[29,258,264,122]],"art":[449,304,152,152]},
  "cycle/5/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":0,"arrow":true}],"cards":[[393,123,264,122],[757,258,264,122],[618,478,264,122],[168,478,264,122],[29,258,264,122]],"art":[449,304,152,152]},
  "cycle/6/plain": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":5,"arrow":true},{"src":5,"dst":0,"arrow":true}],"cards":[[585,149,264,122],[776,319,264,122],[585,489,264,122],[201,489,264,122],[10,319,264,122],[201,149,264,122]],"art":[449,304,152,152]},
  "cycle/6/image": {"title":[80,0,890,104],"markers":[],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":5,"arrow":true},{"src":5,"dst":0,"arrow":true}],"cards":[[585,149,264,122],[776,319,264,122],[585,489,264,122],[201,489,264,122],[10,319,264,122],[201,149,264,122]],"art":[449,304,152,152]},
  "compare/2/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[66,155,416,238],[570,155,416,238]],"art":null},
  "compare/2/badge": {"title":[135,0,890,104],"markers":[],"links":[],"cards":[[66,155,416,238],[570,155,416,238]],"art":[25,4,96,96]},
  "compare/2/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[20,170,284,354],[746,170,284,354]],"art":[340,162,370,370]},
  "spotlight/2/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[466,202,556,147],[466,361,556,147]],"art":[31.5,162.5,385,385]},
  "spotlight/2/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,213],[496,354,532,213]],"art":[22,127,440,440]},
  "spotlight/3/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[466,122.5,556,147],[466,281.5,556,147],[466,440.5,556,147]],"art":[31.5,162.5,385,385]},
  "spotlight/3/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,137],[496,278,532,137.5],[496,429.5,532,137.5]],"art":[22,127,440,440]},
  "spotlight/4/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[466,121,556,108],[466,241,556,108],[466,361,556,108],[466,481,556,108]],"art":[31.5,162.5,385,385]},
  "spotlight/4/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,99.5],[496,240.5,532,99.5],[496,354,532,99.5],[496,467.5,532,99.5]],"art":[22,127,440,440]},
  "spotlight/5/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[466,121,556,84],[466,217,556,84],[466,313,556,84],[466,409,556,84],[466,505,556,84]],"art":[31.5,162.5,385,385]},
  "spotlight/5/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,76.5],[496,217.5,532,77],[496,308.5,532,76.5],[496,399,532,77],[496,490,532,77]],"art":[22,127,440,440]},
  "spotlight/6/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[466,121,556,68],[466,201,556,68],[466,281,556,68],[466,361,556,68],[466,441,556,68],[466,521,556,68]],"art":[31.5,162.5,385,385]},
  "spotlight/6/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,61.5],[496,202.5,532,61.5],[496,278,532,62],[496,354,532,61.5],[496,429.5,532,61.5],[496,505,532,62]],"art":[22,127,440,440]},
  "table/2/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[44,237.5,962,115],[44,357.5,962,115]],"art":null},
  "table/2/badge": {"title":[135,0,890,104],"markers":[],"links":[],"cards":[[44,237.5,962,115],[44,357.5,962,115]],"art":[25,4,96,96]},
  "table/2/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,217],[496,350,532,217]],"art":[22,127,440,440]},
  "table/3/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[44,177.5,962,115],[44,297.5,962,115],[44,417.5,962,115]],"art":null},
  "table/3/badge": {"title":[135,0,890,104],"markers":[],"links":[],"cards":[[44,177.5,962,115],[44,297.5,962,115],[44,417.5,962,115]],"art":[25,4,96,96]},
  "table/3/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,142.5],[496,275.5,532,142.5],[496,424,532,143]],"art":[22,127,440,440]},
  "table/4/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[44,121,962,113],[44,239,962,113.5],[44,357.5,962,113],[44,475.5,962,113.5]],"art":null},
  "table/4/badge": {"title":[135,0,890,104],"markers":[],"links":[],"cards":[[44,121,962,113],[44,239,962,113.5],[44,357.5,962,113],[44,475.5,962,113.5]],"art":[25,4,96,96]},
  "table/4/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,105.5],[496,238.5,532,105.5],[496,350,532,105.5],[496,461.5,532,105.5]],"art":[22,127,440,440]},
  "table/5/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[44,121,962,89.5],[44,215.5,962,89.5],[44,310,962,89.5],[44,404.5,962,89.5],[44,499,962,90]],"art":null},
  "table/5/badge": {"title":[135,0,890,104],"markers":[],"links":[],"cards":[[44,121,962,89.5],[44,215.5,962,89.5],[44,310,962,89.5],[44,404.5,962,89.5],[44,499,962,90]],"art":[25,4,96,96]},
  "table/5/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,83],[496,216,532,83],[496,305,532,83.5],[496,394.5,532,83],[496,483.5,532,83.5]],"art":[22,127,440,440]},
  "table/6/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[44,121,962,73.5],[44,199.5,962,74],[44,278.5,962,74],[44,357.5,962,73.5],[44,436,962,74],[44,515,962,74]],"art":null},
  "table/6/badge": {"title":[135,0,890,104],"markers":[],"links":[],"cards":[[44,121,962,73.5],[44,199.5,962,74],[44,278.5,962,74],[44,357.5,962,73.5],[44,436,962,74],[44,515,962,74]],"art":[25,4,96,96]},
  "table/6/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,68],[496,201,532,68.5],[496,275.5,532,68.5],[496,350,532,68],[496,424,532,68.5],[496,498.5,532,68.5]],"art":[22,127,440,440]},
  "timeline/2/plain": {"title":[80,0,890,104],"markers":[[151,202],[151,-46]],"links":[{"src":0,"dst":1,"arrow":true}],"cards":[[210,146,302,156],[538,394,302,156]],"art":null},
  "timeline/2/badge": {"title":[135,0,890,104],"markers":[[151,202],[151,-46]],"links":[{"src":0,"dst":1,"arrow":true}],"cards":[[210,146,302,156],[538,394,302,156]],"art":[25,4,96,96]},
  "timeline/2/image": {"title":[80,0,890,104],"markers":[[-38,106.5],[-38,106.5]],"links":[{"src":0,"dst":1,"arrow":true}],"cards":[[84,127,470,213],[84,354,470,213]],"art":[588,127,440,440]},
  "timeline/3/plain": {"title":[80,0,890,104],"markers":[[151,202],[151,-46],[151,202]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true}],"cards":[[46,146,302,156],[374,394,302,156],[702,146,302,156]],"art":null},
  "timeline/3/badge": {"title":[135,0,890,104],"markers":[[151,202],[151,-46],[151,202]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true}],"cards":[[46,146,302,156],[374,394,302,156],[702,146,302,156]],"art":[25,4,96,96]},
  "timeline/3/image": {"title":[80,0,890,104],"markers":[[-38,68.5],[-38,68.75],[-38,68.75]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true}],"cards":[[84,127,470,137],[84,278,470,137.5],[84,429.5,470,137.5]],"art":[588,127,440,440]},
  "timeline/4/plain": {"title":[80,0,890,104],"markers":[[151,202],[151,-46],[151,202],[151,-46]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true}],"cards":[[9.5,146,302,156],[252.5,394,302,156],[495.5,146,302,156],[738.5,394,302,156]],"art":null},
  "timeline/4/badge": {"title":[135,0,890,104],"markers":[[151,202],[151,-46],[151,202],[151,-46]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true}],"cards":[[9.5,146,302,156],[252.5,394,302,156],[495.5,146,302,156],[738.5,394,302,156]],"art":[25,4,96,96]},
  "timeline/4/image": {"title":[80,0,890,104],"markers":[[-38,49.75],[-38,49.75],[-38,49.75],[-38,49.75]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true}],"cards":[[84,127,470,99.5],[84,240.5,470,99.5],[84,354,470,99.5],[84,467.5,470,99.5]],"art":[588,127,440,440]},
  "timeline/5/plain": {"title":[80,0,890,104],"markers":[[151,202],[151,-46],[151,202],[151,-46],[151,202]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true}],"cards":[[9,146,302,156],[191.5,394,302,156],[374,146,302,156],[556.5,394,302,156],[739,146,302,156]],"art":null},
  "timeline/5/badge": {"title":[135,0,890,104],"markers":[[151,202],[151,-46],[151,202],[151,-46],[151,202]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true}],"cards":[[9,146,302,156],[191.5,394,302,156],[374,146,302,156],[556.5,394,302,156],[739,146,302,156]],"art":[25,4,96,96]},
  "timeline/5/image": {"title":[80,0,890,104],"markers":[[-38,38.25],[-38,38.5],[-38,38.25],[-38,38.5],[-38,38.5]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true}],"cards":[[84,127,470,76.5],[84,217.5,470,77],[84,308.5,470,76.5],[84,399,470,77],[84,490,470,77]],"art":[588,127,440,440]},
  "timeline/6/plain": {"title":[80,0,890,104],"markers":[[135,202],[135,-46],[135,202],[135,-46],[135,202],[135,-46]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":5,"arrow":true}],"cards":[[25,146,270,156],[171,394,270,156],[317,146,270,156],[463,394,270,156],[609,146,270,156],[755,394,270,156]],"art":null},
  "timeline/6/badge": {"title":[135,0,890,104],"markers":[[135,202],[135,-46],[135,202],[135,-46],[135,202],[135,-46]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":5,"arrow":true}],"cards":[[25,146,270,156],[171,394,270,156],[317,146,270,156],[463,394,270,156],[609,146,270,156],[755,394,270,156]],"art":[25,4,96,96]},
  "timeline/6/image": {"title":[80,0,890,104],"markers":[[-38,30.75],[-38,30.75],[-38,31],[-38,30.75],[-38,30.75],[-38,31]],"links":[{"src":0,"dst":1,"arrow":true},{"src":1,"dst":2,"arrow":true},{"src":2,"dst":3,"arrow":true},{"src":3,"dst":4,"arrow":true},{"src":4,"dst":5,"arrow":true}],"cards":[[84,127,470,61.5],[84,202.5,470,61.5],[84,278,470,62],[84,354,470,61.5],[84,429.5,470,61.5],[84,505,470,62]],"art":[588,127,440,440]},
  "recall/2/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[41,142,470,297],[539,142,470,297]],"art":null},
  "recall/2/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,213],[496,354,532,213]],"art":[22,127,440,440]},
  "recall/3/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[27.5,142,313,297],[368.5,142,313,297],[709.5,142,313,297]],"art":null},
  "recall/3/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,137],[496,278,532,137.5],[496,429.5,532,137.5]],"art":[22,127,440,440]},
  "recall/4/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[41,142,470,230],[539,142,470,230],[41,396,470,230],[539,396,470,230]],"art":null},
  "recall/4/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,99.5],[496,240.5,532,99.5],[496,354,532,99.5],[496,467.5,532,99.5]],"art":[22,127,440,440]},
  "recall/5/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[27.5,142,313,230],[368.5,142,313,230],[709.5,142,313,230],[198,396,313,230],[539,396,313,230]],"art":null},
  "recall/5/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,76.5],[496,217.5,532,77],[496,308.5,532,76.5],[496,399,532,77],[496,490,532,77]],"art":[22,127,440,440]},
  "recall/6/plain": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[27.5,142,313,230],[368.5,142,313,230],[709.5,142,313,230],[27.5,396,313,230],[368.5,396,313,230],[709.5,396,313,230]],"art":null},
  "recall/6/image": {"title":[80,0,890,104],"markers":[],"links":[],"cards":[[496,127,532,61.5],[496,202.5,532,61.5],[496,278,532,62],[496,354,532,61.5],[496,429.5,532,61.5],[496,505,532,62]],"art":[22,127,440,440]}
};
// End generated layouts

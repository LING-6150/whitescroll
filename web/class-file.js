// A class file contains lesson content and editable board data only. Both
// directions rebuild the same allowlist. Never merge a file into a live book.
import {art, starter, uid} from './scene.js';
import {dependents} from './board.js';
import {inclineLesson} from './classroom.js';

export const CLASS_FILE_LIMIT=2*1024*1024;
const format='whitescroll-class',version=1;
const layouts=['flow','map','cycle','compare','spotlight','table','timeline','recall'];
const circuitRoles=['positive','negative','lamp','resistor','junction','wire'];
const primitives=['art','text','box','circle','arrow','pen','link'];
const types=[...primitives,'marker','note','bar','dot','node','curve','title','label','equation','hub','vector','card','picture'];
// The only authored path strings are the fixed arrows on the plant diagram.
const curves=new Set(starter().filter(o=>o.type==='curve').map(o=>o.d));

function check(valid,message='This class contains invalid or missing data.'){
  if(!valid)throw Error(message);
}
function record(value){
  check(value!==null&&typeof value==='object'&&!Array.isArray(value));
  return value;
}
function list(value,max,min=0){
  check(Array.isArray(value)&&value.length>=min&&value.length<=max);
  return value;
}
function choice(value,options){
  check(options.includes(value));
  return value;
}
function number(value,min=-1e6,max=1e6){
  check(Number.isFinite(value)&&value>=min&&value<=max,'Invalid number or board position in this class.');
  return value;
}
function integer(value,max,min=0){
  check(Number.isInteger(value));
  return number(value,min,max);
}
function flag(value){
  check(typeof value==='boolean');
  return value;
}
function text(value,max,allowEmpty=false){
  // The teacher and graph APIs count Unicode code points.
  check(typeof value==='string'&&value.length<=2*max&&Array.from(value).length<=max&&
    (allowEmpty||value.trim()),'Missing or oversized class text.');
  check(!/[\x00-\x08\x0b\x0c\x0e-\x1f\uD800-\uDFFF]/u.test(value));
  // Ordinary URLs and inequalities are escaped text, never resource URLs.
  check(!/<\/?(?:svg|script|iframe|img|object|embed|style|image|foreignObject)\b|javascript:|data:(?:image|text)\//i.test(value),
    'Use plain text without embedded markup in class files.');
  return value;
}
function key(value){
  check(typeof value==='string'&&/^[a-z0-9][a-z0-9_-]{0,79}$/i.test(value),'Invalid board ID.');
  return value;
}
function icon(value){
  check(typeof value==='string'&&Object.hasOwn(art,value),'Unknown illustration in this class.');
  return value;
}
function pairs(value,max,min){
  list(value,max,min);
  check(value.length%2===0);
  return value.map(n=>number(n));
}

// Browsers can successfully decode a truncated PNG. Check chunk framing and
// CRCs before decoding. Keep only still-image data and color information.
const crcTable=Uint32Array.from({length:256},(_,n)=>{
  for(let i=0;i<8;i++)n=(n>>>1)^((n&1)?0xedb88320:0);
  return n;
});
const imageChunks=new Set(['IHDR','PLTE','IDAT','tRNS','sRGB','gAMA','cHRM']);
function checkedPng(png,budget){
  const prefix='data:image/png;base64,',invalid='Incomplete or damaged PNG illustration.';
  let raw;
  try{raw=atob(png.slice(prefix.length));}catch{throw Error(invalid);}
  check(raw.length>=45,invalid);
  const uint=i=>((raw.charCodeAt(i)<<24)|(raw.charCodeAt(i+1)<<16)|
                 (raw.charCodeAt(i+2)<<8)|raw.charCodeAt(i+3))>>>0;
  const width=integer(uint(16),4096,1),height=integer(uint(20),4096,1);
  budget.pixels-=width*height;
  check(budget.pixels>=0,'Too many image pixels in this class.');
  let offset=8,hasData=false,keep=0;
  const pieces=[];
  while(offset+12<=raw.length){
    const size=uint(offset),type=raw.slice(offset+4,offset+8),end=offset+8+size;
    check(end+4<=raw.length&&(offset===8?type==='IHDR'&&size===13:type!=='IHDR'),invalid);
    let crc=0xffffffff;
    for(let i=offset+4;i<end;i++)crc=(crc>>>8)^crcTable[(crc^raw.charCodeAt(i))&255];
    check((~crc>>>0)===uint(end),invalid);
    if(type==='IDAT'&&size)hasData=true;
    if(type==='IEND'){
      check(hasData&&size===0&&end+4===raw.length,invalid);
      if(!pieces.length)return png;
      pieces.push(raw.slice(keep));
      return prefix+btoa(pieces.join(''));
    }
    if(!imageChunks.has(type)){
      check(/^[a-z][a-zA-Z]{3}$/.test(type)&&!['acTL','fcTL','fdAT'].includes(type),invalid);
      pieces.push(raw.slice(keep,offset));
      keep=end+4;
    }
    offset=end+4;
  }
  throw Error(invalid);
}

// Only self-contained raster data may cross machines. Never accept a local
// library ID, generation request or URL from a class file.
function illustration(source,budget){
  const {png}=record(source);
  check(Object.keys(source).length===1&&typeof png==='string'&&
    /^data:image\/png;base64,iVBORw0KGgoAAAANSUhEUg[A-Za-z0-9+/]+={0,2}$/.test(png),
    'Finish or remove pending illustrations before sharing. Only embedded PNGs are supported.');
  return {png:checkedPng(png,budget)};
}

function shape(o,context,nested){
  check(o.svg===undefined&&o.html===undefined&&o.src===undefined&&o.href===undefined&&o.url===undefined,
    'Class files cannot contain image URLs or markup.');
  const type=o.type;
  check((nested?primitives:types).includes(type),'Unsupported board object in this class.');
  const item={id:context.id(o.id),type};
  if(o.entityId!==undefined){
    const entity=key(o.entityId),ids=context.budget.entities;
    check(!context.entities.has(entity),'Duplicate entity in one view.');
    context.entities.add(entity);
    if(!ids.has(entity))ids.set(entity,uid());
    item.entityId=ids.get(entity);
  }
  if(o.krea!==undefined||type==='picture'){
    check(!nested&&(type==='art'||type==='picture'));
    item.krea=illustration(o.krea,context.budget);
  }
  if(o.locked!==undefined)item.locked=flag(o.locked);
  if(o.diagramId!==undefined)item.diagramId=context.id(o.diagramId);
  if(o.vectorSource!==undefined){
    item.vectorSource=context.id(o.vectorSource);
    item.vectorStep=integer(o.vectorStep,23);
  }
  if(o.step!==undefined)item.step=integer(o.step,23);
  if(o.labelFor!==undefined)item.labelFor=context.endpoint(o.labelFor,o.id);
  if(o.relations!==undefined){
    item.relations=o.relations.filter(r=>!context.omit.has(r.other)).map(r=>({
      kind:r.kind,other:context.endpoint(r.other,o.id)
    }));
  }
  if(!['art','vector','card','picture'].includes(type)){
    check(typeof o.color==='string'&&/^#[0-9a-f]{6}$/i.test(o.color),'Invalid drawing color.');
    item.color=o.color;
  }
  if(type==='link'){
    item.arrow=flag(o.arrow);
    if(o.wire!==undefined){
      item.wire=choice(o.wire,['cell','out','in','lead']);
      check(o.a!==o.b&&(item.wire!=='cell'||!item.arrow));
    }
    if(o.label!==undefined)item.label=text(o.label,24);
    if(o.editable!==undefined)item.editable=flag(o.editable);
    if(o.via!==undefined){
      item.via=pairs(o.via,8,0);
      item.dx=number(o.dx);
      item.dy=number(o.dy);
    }
    if(o.a===o.b){
      item.a=item.b=context.loop(o.a,item);
    }else{
      item.a=context.endpoint(o.a,o.b);
      item.b=context.endpoint(o.b,o.a);
    }
    return item;
  }

  item.x=number(o.x);
  item.y=number(o.y);
  const min=['marker','pen','arrow','bar','box'].includes(type)?0:1e-6;
  item.w=number(o.w,min,100000);
  item.h=number(o.h,min,100000);
  if(['text','title','note','equation','label','node','hub','card'].includes(type))item.text=text(o.text,512);
  if(type==='card'||type==='label')item.detail=text(o.detail,512,true);
  // Every board label is measured and wrapped when the class opens.
  context.budget.letters-=(item.text?.length||0)+(item.detail?.length||0);
  check(context.budget.letters>=0,'Too much board text to open this class safely.');
  switch(type){
    case 'card':
      item.index=integer(o.index,5);
      item.layout=choice(o.layout,layouts);
      if(o.storyIndex!==undefined)item.storyIndex=integer(o.storyIndex,5);
      if(o.icon!==undefined)item.icon=icon(o.icon);
      if(o.port!==undefined)item.port=pairs(o.port,2,2);
      if(o.vertical!==undefined)item.vertical=flag(o.vertical);
      break;
    case 'equation':
      if(o.layout!==undefined){
        item.layout=choice(o.layout,['completeSquare']);
        item.index=integer(o.index,2);
      }
      break;
    case 'art':if(!item.krea)item.name=icon(o.name);break;
    case 'curve':
      check(curves.has(o.d),'Unknown drawing path.');
      item.d=o.d;
      break;
    case 'text':
    case 'title':
    case 'node':
      if(type==='node'&&o.symbol!==undefined)item.symbol=choice(o.symbol,[...circuitRoles,'open','closed']);
      if(o.size!==undefined)item.size=number(o.size,0.01,128);
      if(type==='text'&&!nested&&o.gridColumns!==undefined)item.gridColumns=integer(o.gridColumns,64,2);
      break;
    case 'marker':
    case 'pen':
      item.points=pairs(o.points,32768,2);
      if(o.weight!==undefined)item.weight=number(o.weight,0.01,128);
      break;
    case 'arrow':
      for(const field of ['ax','ay','bx','by'])item[field]=number(o[field]);
      break;
    case 'vector':
      check(o.w===o.h);
      item.parts=board(list(o.parts,64,1),context.budget,true).objects;
      check(item.parts.length,'The illustration has no shareable strokes.');
      break;
  }
  return item;
}

const relations=['moves_with','attached_to','inside','below','aligned_with','points_to'];
function board(objects,budget,nested=false){
  check(Array.isArray(objects)&&objects.length<=512,'Expected a section with at most 512 drawing objects.');
  budget.left-=objects.length;
  check(budget.left>=0,'A class file can contain up to 2,000 drawing objects.');
  const byId=new Map(),ids=new Map(),privateIds=[];
  for(const o of objects){
    const original=key(record(o).id);
    check(!byId.has(original),'Duplicate board ID.');
    byId.set(original,o);
    if(o.type==='followup'||o.sketch!==undefined||o.privateSketch===true)privateIds.push(original);
    if(o.relations!==undefined)for(const r of list(o.relations,64)){
      choice(record(r).kind,relations);
      key(r.other);
    }
  }
  // Remove the entire tutor drawing, even when descendants precede the
  // answer or the original note was already removed. Prune attached links.
  const omit=dependents(objects,privateIds);
  for(const o of objects)if(o.type==='link'&&(omit.has(o.a)||omit.has(o.b)))omit.add(o.id);

  // Group IDs can outlive a deleted heading or an ungrouped vector.
  // Remap them consistently even after the original object disappears.
  function id(old){
    if(!ids.has(key(old)))ids.set(old,uid());
    return ids.get(old);
  }
  function endpoint(old,self){
    check(old!==self&&byId.has(old)&&!omit.has(old)&&byId.get(old).type!=='link','Invalid board connection.');
    return id(old);
  }
  // Only a labeled graph arrow may connect a node to itself. Its two
  // cubic controls straddle the node, both above or both below it.
  const loops=new Set();
  function loop(old,edge){
    const node=byId.get(old),v=edge.via;
    check(node?.type==='node'&&!loops.has(old)&&edge.arrow&&edge.label&&
      edge.dx===0&&edge.dy===0&&v?.length===4&&v[0]<0&&v[2]>node.w&&
      v[1]===v[3]&&(v[1]<0||v[1]>node.h),'Invalid self-loop.');
    loops.add(old);
    return endpoint(old);
  }
  // Ownership is a forest even though the directed connections may contain cycles.
  const resolved=new Set();
  for(const o of objects){
    if(omit.has(o.id))continue;
    const path=new Set();
    let node=o;
    while(node?.labelFor!==undefined&&!resolved.has(node.id)){
      check(!path.has(node.id),'Cyclic label ownership.');
      path.add(node.id);
      node=byId.get(node.labelFor);
    }
    for(const key of path)resolved.add(key);
  }
  const context={budget,id,endpoint,loop,omit,entities:new Set()};
  const kept=objects.filter(o=>!omit.has(o.id)).map(o=>shape(o,context,nested));
  return {objects:kept,ids};
}

// Keep graph source editable without carrying the generated SVG. Node IDs
// are scoped to the source graph and never become board object IDs.
function graphData(source,title){
  record(source);
  const graph={title,color:choice(source.color,['blue','green','orange','red','purple'])};
  if(source.points!==undefined){
    const amount=n=>number(n,-1e12,1e12);
    graph.type=choice(source.type,['bar','line','scatter']);
    graph.showValues=flag(source.showValues);
    for(const k of ['xLabel','yLabel'])if(source[k]!==undefined)graph[k]=text(source[k],48);
    const points=list(source.points,96,graph.type==='line'?2:1);
    const category=typeof points[0]?.[0]==='string';
    check(!category||graph.type!=='scatter');
    graph.points=points.map(pair=>{
      const [x,y]=list(pair,2,2);
      return [category?text(x,32):amount(x),amount(y)];
    });
    if(category||graph.type==='bar')
      check(points.length<=12&&new Set(points.map(([x])=>x)).size===points.length);
  }else{
    graph.layout=choice(source.layout,['horizontal','vertical','circular']);
    const nodes=new Map();
    graph.nodes=list(source.nodes,12,1).map(n=>{
      const old=text(record(n).id,32);
      check(!nodes.has(old));
      const id=uid().replaceAll('-','');
      nodes.set(old,id);
      return {id,label:text(n.label,48)};
    });
    graph.edges=[];
    for(const edge of list(source.edges,24)){
      const source=nodes.get(record(edge).source),target=nodes.get(edge.target);
      check(source&&target&&!graph.edges.some(e=>e.source===source&&e.target===target));
      const link={source,target};
      if(edge.label!==undefined)link.label=text(edge.label,24);
      if(source===target)check(link.label,'A self-loop needs a condition label.');
      graph.edges.push(link);
    }
    if(source.legend!==undefined)graph.legend=flag(source.legend);
    if(source.checks!==undefined){
      const rules=['split','merge','parallel','return','choice','retry','blockage','ordered'];
      graph.checks=list(source.checks,rules.length,1).map(k=>choice(k,rules));
      check(new Set(graph.checks).size===graph.checks.length);
    }
    if(source.blocked!==undefined){
      check(graph.edges.every(e=>e.source!==e.target),'Blocked flow cannot include a self-loop.');
      graph.blocked=list(source.blocked,12,1).map(id=>nodes.get(id));
      check(graph.blocked.every(Boolean)&&new Set(graph.blocked).size===graph.blocked.length);
    }
    if(graph.checks?.includes('blockage'))check(graph.blocked);
    if(source.paths!==undefined){
      graph.paths=list(source.paths,24,1).map(path=>{
        const ids=list(path,25,2).map(id=>nodes.get(id));
        check(ids.every((id,i)=>id&&(!i||graph.edges.some(e=>e.source===ids[i-1]&&e.target===id))));
        return ids;
      });
    }
    if(source.circuit!==undefined){
      const spec=record(source.circuit);
      const remap=(mapping,validate)=>Object.fromEntries(Object.entries(record(mapping)).map(([old,value])=>{
        check(nodes.has(old));
        return [nodes.get(old),validate(value)];
      }));
      const rating=value=>number(value,Number.MIN_VALUE,1e6);
      const components=remap(spec.components,v=>choice(v,[...circuitRoles,'switch']));
      check(graph.paths&&Object.keys(components).length===nodes.size);
      check(graph.paths.every(p=>components[p[0]]==='positive'&&components[p.at(-1)]==='negative'));
      check(!graph.blocked||graph.blocked.every(k=>components[k]==='switch'));
      graph.circuit={components};
      if(spec.volts!==undefined)graph.circuit.volts=rating(spec.volts);
      if(spec.ohms!==undefined){
        graph.circuit.ohms=remap(spec.ohms,rating);
        check(Object.keys(graph.circuit.ohms).every(k=>['resistor','lamp'].includes(components[k])));
      }
    }
  }
  return graph;
}

function lessonData(source){
  record(source);
  const lesson={index:integer(source.index,11),notes:text(source.notes,8192),
    question:text(source.question,8192),answer:text(source.answer,8192)};
  if(source.narrative!==undefined)lesson.narrative=text(source.narrative,16384,true);
  if(source.example!==undefined)lesson.example=text(source.example,8192,true);
  if(source.completeSquare!==undefined)lesson.completeSquare=flag(source.completeSquare);
  if(source.steps!==undefined){
    let strokes=0;
    let nextCard=0;
    lesson.steps=list(source.steps,24,1).map((s,i)=>{
      const step={text:text(record(s).text,4096)};
      if(s.stepId!==undefined){
        check(s.stepId===(lesson.index+1)+'.'+(i+1),'Out of order lesson step.');
        step.stepId=s.stepId;
      }
      if(s.card!==undefined){
        check(s.card===null||s.card===nextCard++,'Invalid step card.');
        step.card=s.card;
      }
      if(s.hold!==undefined)step.hold=flag(s.hold);
      if(s.drawingOmitted!==undefined)step.drawingOmitted=flag(s.drawingOmitted);
      if(s.strokes!==undefined)step.strokes=strokes=integer(s.strokes,64,strokes);
      return step;
    });
  }
  if(source.cardCues!==undefined)lesson.cardCues=list(source.cardCues,6).map(i=>integer(i,23));
  if(source.imageCue!==undefined){
    const cue=record(source.imageCue);
    check(lesson.steps?.length);
    lesson.imageCue={first:integer(cue.first,lesson.steps.length-1),containsAnswer:flag(cue.containsAnswer)};
  }
  return lesson;
}

function section(page,budget){
  const scene=board(page.objects,budget);
  const result={id:uid(),name:text(page.name,110),objects:scene.objects};
  // A slide vector's accessible name is derived from its section heading.
  for(const o of result.objects)if(o.type==='vector'||o.krea)o.description=result.name;
  if(page.lesson!==undefined)result.lesson=lessonData(page.lesson);
  if(page.squareGraph!==undefined){
    check(result.lesson?.completeSquare);
    const {h,k}=record(page.squareGraph);
    result.squareGraph={h:integer(h,5,-5),k:integer(k,5,-5)};
  }
  if(page.graphic!==undefined){
    const {graph,ids}=record(page.graphic);
    // The editor keeps old IDs after individual marks are erased.
    const marks=new Set(scene.objects.map(o=>o.id));
    const mapped=list(ids,512).map(id=>scene.ids.get(key(id))).filter(id=>marks.has(id));
    check(new Set(mapped).size===mapped.length,'Duplicate chart mark.');
    // The graph editor uses the section name after a rename. Do not
    // publish a previous title retained in its original source data.
    result.graphic={graph:graphData(graph,result.name),ids:mapped};
  }
  return result;
}

function portable(owner,state){
  record(owner);
  const pages=record(state).pages;
  check(Array.isArray(pages)&&pages.length&&pages.length<=64,'A class file needs 1 to 64 sections.');
  check(new Set(pages.map(p=>key(record(p).id))).size===pages.length,'Duplicate section ID.');
  const budget={entities:new Map(),left:2000,letters:65536,pixels:16*1024*1024};
  const book={topic:text(owner.topic,200),level:choice(owner.level,['Beginner','Intermediate','Advanced']),
    state:{index:integer(state.index,pages.length-1),pages:pages.map(p=>section(p,budget))}};
  const lessons=book.state.pages.filter(p=>p.lesson);
  const count=lessons.length;
  const incomplete='Finish the class and restore any deleted lesson sections before sharing.';
  check((owner.completed===undefined&&!count)||owner.completed===count,incomplete);
  check(new Set(lessons.map(p=>p.lesson.index)).size===count&&lessons.every(p=>p.lesson.index<count),incomplete);
  book.completed=count;
  if(count>1||owner.outline!==undefined||owner.slideCount!==undefined){
    check(count>=3&&count<=12&&owner.slideCount===count&&owner.outline?.length===count,incomplete);
    book.slideCount=count;
    list(owner.outline,12).forEach(name=>text(name,110));
    book.outline=lessons.slice().sort((a,b)=>a.lesson.index-b.lesson.index).map(page=>page.name);
  }
  if(lessons.some(p=>p.lesson.completeSquare))check(count===1&&lessons[0].lesson.steps?.length===3,incomplete);
  if(owner.incline!==undefined){
    check(count===3&&book.outline&&lessons.every(p=>p.lesson.steps?.length===3),incomplete);
    const {mass,gravity,mu,motion}=record(owner.incline);
    book.incline={mass,gravity,mu,motion:choice(motion,['up','down'])};
    // Reuse the calculator's exact decimal and precision checks. Reject a
    // file that could open but would fail on the next direction change.
    inclineLesson(book.incline);
    inclineLesson({...book.incline,motion:motion==='down'?'up':'down'});
    for(const {objects} of lessons)for(const o of objects)
      if(o.type==='card'&&o.diagramId)check((o.storyIndex??o.index)<3,'Invalid ramp card.');
  }
  if(owner.inclineDemo!==undefined){
    check(book.incline);
    book.inclineDemo=flag(owner.inclineDemo);
  }
  return book;
}

function bounded(value){
  check(typeof value==='string'&&value.length<=CLASS_FILE_LIMIT&&new TextEncoder().encode(value).length<=CLASS_FILE_LIMIT,
    'Choose a Whitescroll class file up to 2 MiB.');
  return value;
}

export function encodeClass(owner,state){
  return bounded(JSON.stringify({format,version,book:portable(owner,state)}));
}

export function decodeClass(text){
  bounded(text);
  let file;
  try{file=JSON.parse(text);}catch{throw Error('This is not a valid JSON class file.');}
  check(file?.format===format,'Choose a Whitescroll class file.');
  check(file.version===version,'This version of the class file is not supported.');
  return {id:uid(),history:[],...portable(file.book,file.book?.state)};
}

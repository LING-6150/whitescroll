// A class file contains lesson content and editable board data only. Both
// directions rebuild the same allowlist. Never merge a file into a live book.
import {art, starter, uid} from '../board/scene.js';
import {dependents} from '../board/board.js';
import {inclineLesson} from '../lessons/classroom.js';
import * as guards from './guard-rules.js';
import {libraryInputs} from './library-rules.js';
import {worksheetInputs,worksheetOutputs,worksheetReports,worksheetLengthUnits,worksheetMaxPlaces,chartWork,axisTick} from './worksheet-outputs.js';

export const CLASS_FILE_LIMIT=2*1024*1024;
export const RECOVERY_FILE_LIMIT=16*1024*1024;
export const SECTION_NAME_LIMIT=110;
const format='whitescroll-class',recoveryFormat='whitescroll-recovery',draftFormat='whitescroll-draft';
const standardLimits={pages:64,perPage:512,objects:2000,letters:65536};
export const recoveryLimits=Object.freeze({pages:128,perPage:4096,objects:8192,letters:262144});
const standardErrors={
  pages:'A class file needs 1 to 64 sections.',
  perPage:'Expected a section with at most 512 drawing objects.',
  objects:'A class file can contain up to 2,000 drawing objects.',
  letters:'Too much board text to open this class safely.'
};
const reasons={
  pages:'This class exceeds the standard limit of 64 sections.',
  perPage:'A section exceeds the standard limit of 512 drawing objects.',
  objects:'This class exceeds the standard limit of 2,000 drawing objects.',
  letters:'Board text exceeds the standard limit of 65,536 UTF-16 units.',
  bytes:'This class exceeds the 2 MiB standard file limit.'
};
const recoveryErrors={
  pages:'Recovery files support up to 128 sections.',
  perPage:'Recovery files support up to 4,096 drawing objects per section.',
  objects:'Recovery files support up to 8,192 drawing objects.',
  letters:'Recovery files support up to 262,144 UTF-16 units of board text.',
  bytes:'This class exceeds the 16 MiB recovery file limit.'
};
const layouts=['flow','map','cycle','compare','spotlight','table','timeline','recall'];
const circuitSymbols=[...guards.NON_SWITCH_ROLES,'open','closed'];
// The only authored path strings are the fixed arrows on the plant diagram.
const curves=new Set(starter().filter(o=>o.type==='curve').map(o=>o.d));

function check(valid,message='This class contains invalid or missing data.',code){
  if(!valid){
    const error=Error(message);
    if(code)error.code=code;
    throw error;
  }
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
function text(value,max,allowEmpty=false,label){
  // The teacher and graph APIs count Unicode code points.
  const field=label&&`${label} (up to ${max} characters)`;
  check(typeof value==='string'&&value.length<=2*max&&Array.from(value).length<=max,
    label?`${label} can contain up to ${max} characters.`:'Missing or oversized class text.');
  check(allowEmpty||value.trim(),label?`${field} is required.`:'Missing or oversized class text.');
  check(!/[\x00-\x08\x0b\x0c\x0e-\x1f\uD800-\uDFFF]/u.test(value),
    label?`${field} contains an invalid character.`:undefined);
  // Ordinary URLs and inequalities are escaped text, never resource URLs.
  check(!/<\/?(?:svg|script|iframe|img|object|embed|style|image|foreignObject)\b|javascript:|data:(?:image|text)\//i.test(value),
    label?`Use plain text without embedded markup in ${field}.`:'Use plain text without embedded markup in class files.');
  return value;
}

// Validate the same strings before applying an edit and when reading or
// writing a class. A narrative joined from steps has its own limit.
export function sectionName(value){
  return text(value,SECTION_NAME_LIMIT,false,'Section title');
}
export function boardText(value,detail=false){
  return text(value,512,detail,detail?'Board detail':'Board text');
}
export function lessonText(field,value,index){
  switch(field){
    case 'step':return text(value,4096,false,'Step '+(index+1));
    case 'narrative':return text(value,16384,true,'Narrative');
    case 'notes':return text(value,8192,false,'Summary');
    case 'example':return text(value,8192,true,'Worked example');
    case 'question':return text(value,8192,false,'Quick check');
    case 'answer':return text(value,8192,false,'Answer');
    default:throw Error('Unknown lesson field.');
  }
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
  check(budget.pixels>=0,'Too many image pixels in this class.','draftLimit');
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

// Local preprocessing can save a 4096 × 4096 RGBA raster as a separate
// PNG. The class and draft envelopes retain their own byte and pixel limits.
export function cleanDraftPng(png){
  check(typeof png==='string'&&png.length<=96*1024*1024,'Invalid or oversized PNG illustration.');
  return illustration({png},{pixels:16*1024*1024}).png;
}

// An oversized local board can reference the same large arrays or raster
// many times. Stop before building a JSON string too large for the browser.
// The final UTF-8 measurement still checks all fields and the envelope.
function countPayload(budget,length){
  budget.payload+=length;
  if(budget.payload>RECOVERY_FILE_LIMIT)throw sizeError(recoveryErrors.bytes);
}

function shape(o,context,nested){
  check(o.svg===undefined&&o.html===undefined&&o.src===undefined&&o.href===undefined&&o.url===undefined,
    'Class files cannot contain image URLs or markup.');
  const type=o.type;
  check(guards.object_kind([nested?'nested':'saved'],[type]),'Unsupported board object in this class.');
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
    countPayload(context.budget,item.krea.png.length);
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
    if(o.undirected!==undefined){
      item.undirected=flag(o.undirected);
      if(item.undirected)check(!item.arrow&&o.wire===undefined&&o.a!==o.b);
    }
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
  if(['text','title','note','equation','label','node','hub','card'].includes(type))item.text=boardText(o.text);
  if(type==='card'||type==='label')item.detail=boardText(o.detail,true);
  // Every board label is measured and wrapped when the class opens.
  context.budget.letters+=(item.text?.length||0)+(item.detail?.length||0);
  checkCount(context.budget,'letters',context.budget.letters);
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
      if(type==='node'&&o.symbol!==undefined)item.symbol=choice(o.symbol,circuitSymbols);
      if(type==='node'&&o.ring!==undefined){
        check(!item.symbol&&flag(o.ring));
        item.ring=true;
      }
      if(o.size!==undefined)item.size=number(o.size,0.01,128);
      if(type==='text'&&!nested&&o.gridColumns!==undefined)item.gridColumns=integer(o.gridColumns,64,2);
      break;
    case 'marker':
    case 'pen':
      item.points=pairs(o.points,32768,2);
      if(item.points.length>512)countPayload(context.budget,JSON.stringify(item.points).length);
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
// A tutor answer and its dependent marks are private. They must not use
// export capacity, but an imported file must fit *before* any omissions.
export function privateMarks(objects){
  const roots=objects.filter(o=>o.type==='followup'||o.sketch!==undefined||o.privateSketch===true);
  if(!roots.length)return new Set();
  const omit=dependents(objects,roots.map(o=>o.id));
  for(const o of objects)if(o.type==='link'&&(omit.has(o.a)||omit.has(o.b)))omit.add(o.id);
  return omit;
}

// Check the original identifiers before filtering or splitting a board.
export function boardIndex(objects){
  check(Array.isArray(objects));
  const byId=new Map();
  for(const o of objects){
    const original=key(record(o).id);
    check(!byId.has(original),'Duplicate board ID.');
    byId.set(original,o);
    if(o.relations!==undefined)for(const r of list(o.relations,64)){
      choice(record(r).kind,relations);
      key(r.other);
    }
  }
  return byId;
}

function board(objects,budget,nested=false){
  check(Array.isArray(objects));
  const omit=budget.reading?null:privateMarks(objects);
  const length=objects.length-(omit?.size||0);
  checkCount(budget,'perPage',length);
  budget.objects+=length;
  checkCount(budget,'objects',budget.objects);
  const byId=boardIndex(objects),ids=new Map();
  const excluded=omit??privateMarks(objects);

  // Group IDs can outlive a deleted heading or an ungrouped vector.
  // Remap them consistently even after the original object disappears.
  function id(old){
    if(!ids.has(key(old)))ids.set(old,uid());
    return ids.get(old);
  }
  function endpoint(old,self){
    check(old!==self&&byId.has(old)&&!excluded.has(old)&&byId.get(old).type!=='link','Invalid board connection.');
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
    if(excluded.has(o.id))continue;
    const path=new Set();
    let node=o;
    while(node?.labelFor!==undefined&&!resolved.has(node.id)){
      check(!path.has(node.id),'Cyclic label ownership.');
      path.add(node.id);
      node=byId.get(node.labelFor);
    }
    for(const key of path)resolved.add(key);
  }
  const context={budget,id,endpoint,loop,omit:excluded,entities:new Set()};
  const kept=objects.filter(o=>!excluded.has(o.id)).map(o=>shape(o,context,nested));
  return {objects:kept,ids};
}

// Both class representations supply remapped, bounded IDs. A study can
// omit terminal roles, while a saved rendered graph must specify every role.
function checkCircuit(paths,blocked,spec){
  const starts=paths.map(p=>p[0]),ends=paths.map(p=>p.at(-1));
  check(guards.terminals(starts,ends)&&guards.disjoint([starts[0],ends[0]],blocked));
  const parts=paths.flatMap(path=>path.slice(1,-1));
  // Project the shared lead on each side once, retaining every interior
  // occurrence so that a repeated device cannot disappear in a set.
  function shared(reverse){
    let n=1;
    if(paths.length>1){
      const limit=Math.min(...paths.map(p=>p.length));
      while(n<limit){
        const at=reverse?-1-n:n;
        if(!paths.every(p=>p.at(at)===paths[0].at(at)))break;
        n++;
      }
    }
    return n;
  }
  const left=shared(false),right=shared(true);
  const rows=paths.map(p=>p.slice(left,-right));
  check(guards.circuit_partition(paths.flat(),paths[0].slice(0,left),rows.flat(),paths[0].slice(-right)));
  const rated=Object.keys(spec.ohms??{});
  const {components}=spec;
  if(!components){
    const loads=spec.loads??rated;
    check(guards.selection(parts,loads)&&guards.selection(loads,rated));
    check(rows.every(row=>guards.loaded_branch(row,loads)));
    return;
  }
  const roles={[starts[0]]:'positive',[ends[0]]:'negative',...components};
  const matching=allowed=>Object.keys(roles).filter(id=>allowed.includes(roles[id]));
  check(guards.same_ids(paths.flat(),Object.keys(roles)));
  check(guards.polarity(starts,ends,matching(['positive']),matching(['negative'])));
  check(guards.selection(matching(['switch']),blocked));
  const devices=matching(guards.DEVICES);
  check(guards.loads(devices,spec.loads??devices,rated));
  check(rows.every(row=>guards.loaded_branch(row,devices)));
}

const circuitRating=value=>number(value,Number.MIN_VALUE,1e6);
const circuitRole=value=>choice(value,guards.COMPONENTS);
const graphColors=['blue','green','orange','red','purple'];

function readServices(source,graph,nodes){
  check(!['paths','checks','blocked','legend','circuit'].some(k=>source[k]!==undefined)
    &&graph.edges.every(e=>!e.label),'Unexpected fields on a route map.');
  const stops=[],legs=[],trips=[];
  const services=list(source.services,graphColors.length,1).map(item=>{
    const name=text(record(item).name,24,true),color=choice(item.color,graphColors);
    check(!name||name.trim());
    const path=list(item.stops,25,2).map(k=>nodes.get(k));
    check(path.every(Boolean));
    stops.push(...path);
    for(let i=1;i<path.length;i++){
      const a=path[i-1],b=path[i];
      legs.push(JSON.stringify([a,b]));
      trips.push(JSON.stringify([color,a,b]));
    }
    return {name,color,stops:path};
  });
  const edges=graph.edges.map(e=>JSON.stringify([e.source,e.target]));
  check(legs.length<=24&&guards.route_cover([...nodes.values()],stops,edges,legs,trips,
    services.map(s=>s.color)),'Invalid route map.');
  return services;
}

// Keep graph source editable without carrying the generated SVG. Node IDs
// are scoped to the source graph and never become board object IDs.
function chartCalculations(graph,source){
  const {queries,language,xUnit,yUnit}=record(source);
  const fields=['queries','language','xUnit','yUnit'];
  const options={};
  if(source.resultsOnly!==undefined){
    fields.push('resultsOnly');
    options.resultsOnly=flag(source.resultsOnly);
  }
  check(guards.permutation(fields,Object.keys(source)));
  const points=graph.points;
  const numeric=graph.type==='line'&&typeof points[0][0]==='number';
  const allowed=numeric?[...chartWork.sample,...chartWork.interval]:chartWork.sample;
  const tasks=list(queries,chartWork.maxQueries,1).map(q=>choice(q,allowed));
  check(points.length<=chartWork.limit&&guards.selection(allowed,tasks));
  check(!guards.selection(tasks,['ascending','descending']));
  check(numeric||xUnit==='');
  if(tasks.includes('distance'))check(chartWork.distanceAxes.some(pair=>guards.ordered_rows(pair,[xUnit,yUnit])));
  let rows=0;
  for(const q of tasks){
    if(chartWork.sample.includes(q)){rows++;continue;}
    check(points.every(([x],i)=>i===0||x>points[i-1][0]));
    if(chartWork.span.includes(q)){rows++;continue;}
    rows+=points.length-1;
    if(points.length>2&&['area','distance'].includes(q))rows++;
  }
  check(rows<=chartWork.maxRows);
  for(const u of [xUnit,yUnit])check(text(u,12,true).trim()===u);
  return {queries:tasks,language:choice(language,['en','zh']),xUnit,yUnit,...options};
}
// Compare the original decimal values on a common integer scale. The affine
// expression and available tick counts are emitted by Geometry.lean.
function chartScales(graph,source){
  const ticks=list(source,2);
  const numeric=graph.type!=='bar'&&typeof graph.points[0][0]==='number';
  const result=ticks.map(row=>{
    const {axis,lower,upper,step}=record(row);
    check(guards.permutation(['axis','lower','upper','step'],Object.keys(row)));
    choice(axis,numeric?['x','y']:['y']);
    const decimal=n=>{
      const [s,e]=String(number(n,-1e12,1e12)).split('e');
      const places=s.split('.')[1]?.length??0;
      return [BigInt(s.replace('.','')),Number(e??0)-places];
    };
    const parts=[lower,upper,step].map(decimal);
    const shift=Math.min(...parts.map(([,e])=>e));
    const [lo,hi,delta]=parts.map(([v,e])=>v*10n**BigInt(e-shift));
    check(delta>0n&&chartWork.axisCounts.some(n=>axisTick(lo,delta,BigInt(n))===hi));
    const values=graph.points.map(p=>p[axis==='x'?0:1]);
    if(axis==='y'&&(graph.type==='bar'||graph.work?.queries.some(q=>q==='area'||q==='distance')))values.push(0);
    check(values.every(v=>v>=lower&&v<=upper));
    return {axis,lower,upper,step};
  });
  check(guards.selection(['x','y'],result.map(r=>r.axis)));
  return result;
}
function graphData(source,title){
  record(source);
  const graph={title,color:choice(source.color,graphColors)};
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
    if(source.work!==undefined)graph.work=chartCalculations(graph,source.work);
    if(source.scales!==undefined)graph.scales=chartScales(graph,source.scales);
    if(source.change!==undefined){
      const query=record(source.change);
      check(graph.type!=='scatter'&&points.length>=2&&points.length<=12&&Object.keys(query).length===2);
      check(query.kind!=='percent'||query.unit==='');
      graph.change={kind:choice(query.kind,['rise','fall','percent']),unit:query.unit===''?'':text(query.unit,12)};
    }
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
    if(typeof source.nodeMark==='object'){
      const mark=record(source.nodeMark),kind=choice(mark.kind,['incoming','outgoing','neighbors','shortest','via']);
      const keys=kind==='via'?['stops']:kind==='shortest'?['source','target']:['node'];
      const selected=kind==='via'?list(mark.stops,12,3):keys.map(key=>mark[key]);
      check(Object.keys(mark).length===keys.length+1&&guards.selection([...nodes.keys()],selected));
      check(!['shortest','via'].includes(kind)||!source.legend);
      graph.nodeMark={kind};
      if(kind==='via')graph.nodeMark.stops=selected.map(id=>nodes.get(id));
      else for(const key of keys)graph.nodeMark[key]=nodes.get(mark[key]);
    }else if(source.nodeMark!==undefined)graph.nodeMark=choice(source.nodeMark,['none','sources','sinks']);
    if(graph.nodeMark&&graph.nodeMark!=='none')check(['blocked','paths','services','circuit'].every(k=>source[k]===undefined));
    if(source.directed!==undefined)graph.directed=flag(source.directed);
    if(graph.nodeMark)check(guards.mark_direction([graph.nodeMark.kind??graph.nodeMark],
      [graph.directed===false?'undirected':'directed']));
    if(graph.directed===false){
      const constraints=['checks','blocked','paths','services','circuit'].filter(k=>source[k]!==undefined);
      const forward=graph.edges.map(e=>JSON.stringify([e.source,e.target]));
      const reverse=graph.edges.map(e=>JSON.stringify([e.target,e.source]));
      check(guards.simple_edges(forward,reverse,constraints),'Invalid undirected connections.');
    }
    if(source.services!==undefined)graph.services=readServices(source,graph,nodes);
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
      const components=remap(spec.components,circuitRole);
      check(graph.paths&&graph.paths.every(guards.distinct_ids)&&Object.keys(components).length===nodes.size);
      graph.circuit={components};
      if(spec.volts!==undefined)graph.circuit.volts=circuitRating(spec.volts);
      if(spec.ohms!==undefined)graph.circuit.ohms=remap(spec.ohms,circuitRating);
      checkCircuit(graph.paths,graph.blocked??[],graph.circuit);
    }
  }
  return graph;
}

function worksheetReport(op,source){
  const spec=worksheetReports.get(op);
  const {lengthUnit,rounding}=record(source);
  check(spec&&guards.permutation(['lengthUnit','rounding'],Object.keys(source)));
  check(worksheetLengthUnits.includes(lengthUnit)&&(spec.length||lengthUnit===''));
  const rows=list(rounding,spec.symbols.length).map(row=>{
    const {symbol,places}=record(row);
    check(guards.permutation(['symbol','places'],Object.keys(row))&&typeof symbol==='string');
    check(Number.isInteger(places)&&places>=0&&places<=worksheetMaxPlaces);
    return {symbol,places};
  });
  check(guards.selection(spec.symbols,rows.map(row=>row.symbol)));
  return {lengthUnit,rounding:rows};
}

// Only typed public operands belong in a file. Never copy a study, selection,
// prediction, conversation, or temporary comparison wholesale.
function measuredInputs(op,source){
  const a=record(source),nums=(v,max,min=max)=>list(v,max,min).map(x=>number(x));
  if(op==='trajectories'){
    check(guards.permutation(['duration','units','tracks'],Object.keys(a)));
    const duration=number(a.duration),units=list(a.units,2,2).map(u=>text(u,4));
    const tracks=list(a.tracks,2,2).map(row=>{
      check(guards.permutation(['name','initial','speed','direction'],Object.keys(record(row))));
      return {name:text(row.name,8),initial:number(row.initial),speed:number(row.speed,0),
              direction:choice(row.direction,['+','-'])};
    });
    check(duration>0&&guards.distinct_ids(tracks.map(row=>row.name)));
    return {args:{duration,units,tracks},type:'text',names:['v0','v1']};
  }
  if(op==='secant'){
    const args={coefficients:nums(a.coefficients,3),anchor:number(a.anchor),samples:nums(a.samples,4,1),
      tangent:flag(a.tangent)};
    check(new Set(args.samples).size===args.samples.length);
    if(a.domain!==undefined){
      const [lo,hi]=args.domain=nums(a.domain,2);
      check(lo<hi&&[args.anchor,...args.samples].every(x=>lo<=x&&x<=hi));
    }
    if(a.names!==undefined){
      args.names=list(a.names,2,2).map(n=>text(n,4));
      check(args.names[0]!==args.names[1]);
    }
    const points=args.samples.filter(x=>x!==args.anchor);
    check(points.length||args.tangent);
    return {args,type:'circle',names:['anchor',...points.map((_,i)=>'p'+i)]};
  }
  const {report,...quantities}=a;
  const display=report===undefined?{}:{report:worksheetReport(op,report)};
  const inputs=libraryInputs(op,quantities);
  check(inputs!==null,'Invalid quantities for this worksheet.');
  if(inputs){
    const args=Object.fromEntries(inputs.map(k=>[k,number(a[k])]));
    return {args:{...args,...display},type:'text',names:inputs.map((_,i)=>'q'+i)};
  }
  if(worksheetInputs.has(op)){
    const keys=worksheetInputs.get(op);
    check(guards.permutation(keys,Object.keys(quantities)),'Invalid quantities for this worksheet.');
    const args=Object.fromEntries(keys.map(k=>[k,number(a[k])]));
    for(const k of ['massKg','volumeL','molarMassGPerMol','initialML','finalML'])if(k in args)check(args[k]>0);
    for(const k of ['massG','moles','initialMolPerL','seconds'])if(k in args)check(args[k]>=0);
    if(op==='linear_equation')check(args.a!==0);
    return {args:{...args,...display},type:'text',names:keys.map((_,i)=>'q'+i)};
  }
  check(op==='circuit'||op==='flow'||op==='workflow','Unsupported study in this class.');
  const names=Object.keys(record(a.labels));
  check(names.length>=2&&names.length<=12&&names.every(k=>/^[a-z][a-z0-9]{0,7}$/.test(k)));
  const ref=id=>choice(id,names);
  const refs=(values,min=0)=>{
    const result=list(values,12,min).map(ref);
    check(guards.distinct_ids(result));
    return result;
  };
  const mapping=(obj,read)=>Object.fromEntries(Object.entries(record(obj)).map(([id,v])=>[ref(id),read(v)]));
  if(op==='workflow'){
    const order=list(a.order,6,2);
    check(guards.permutation(names,order)&&Object.keys(a).length===2);
    return {args:{labels:mapping(a.labels,v=>text(v,guards.STAGE_LABEL_LIMIT)),order},type:'box',names};
  }
  const args={labels:mapping(a.labels,v=>text(v,guards.PATH_LABEL_LIMIT)),routes:list(a.routes,24,1).map(path=>refs(path,2)),
              blocked:refs(a.blocked)};
  check(guards.same_ids(names,args.routes.flat()));
  if(a.parallel!==undefined)args.parallel=flag(a.parallel);
  for(const k of ['split','merge'])if(a[k]!==undefined){
    const node=args[k]=ref(a[k]),step=k==='split'?1:-1;
    const neighbors=args.routes.flatMap(path=>path.map((id,i)=>id===node?path[i+step]:undefined).filter(Boolean));
    check(guards.branching(neighbors));
  }
  if(op==='circuit'){
    if(a.volts!==undefined)args.volts=circuitRating(a.volts);
    if(a.ohms!==undefined)args.ohms=mapping(a.ohms,circuitRating);
    if(a.loads!==undefined)args.loads=list(a.loads,10,1).map(ref);
    if(a.components!==undefined)args.components=mapping(a.components,circuitRole);
    checkCircuit(args.routes,args.blocked,args);
  }
  return {args,type:'box',names};
}

function studyData(page,source,budget){
  const {lesson,objects}=page;
  if(!budget.studies||source.study===undefined)return;
  const {op,version,args:inputs}=record(source.study);
  // A text annotation has no editable numerical operands. Its public marks
  // already travel with the vector. Do not publish additional source text.
  if(!budget.reading&&(op==='annotate'||source.entities===undefined))return;
  const heading=objects.find(o=>o.type==='title'&&o.diagramId===o.id);
  const vectors=objects.filter(o=>o.type==='vector'&&o.diagramId&&o.diagramId===heading?.id);
  const attached=vectors.length===1&&vectors[0].parts.length===lesson.steps?.at(-1)?.strokes;
  // Detached legacy pages export as plain drawings. An imported binding,
  // however, must always refer to a complete diagram in this section.
  if(!budget.reading&&!attached)return;
  check(attached,'The study needs one complete lesson diagram.');
  check(version===lesson.index+1,'Stale study version.');
  const {args,type,names}=measuredInputs(op,inputs);
  if((op!=='workflow'&&op!=='flow')&&lesson.steps.some(s=>s.card!==undefined)){
    const positions=lesson.steps.map((_,i)=>String(i+1));
    const cards=positions.filter((_,i)=>lesson.steps[i].card!==null);
    const cardLayouts=new Set(objects.filter(o=>o.type==='card'&&o.diagramId===heading.id).map(o=>o.layout));
    check(lesson.steps.every(s=>s.card!==undefined)&&cardLayouts.size<=1&&
      guards.card_schedule([cardLayouts.values().next().value??''],positions,cards),'Invalid measured card schedule.');
  }
  const parts=vectors[0].parts,subjects=parts.filter(o=>o.entityId);
  check(subjects.length===names.length&&subjects.every(o=>o.type===type),'Study objects do not match the diagram.');
  const byId=new Map(subjects.map(o=>[o.entityId,o.id])),bound=new Map(),used=new Set();
  for(const pair of list(source.entities,64,1)){
    const [name,old]=list(pair,2,2);
    // A later page may retain earlier target names in the local identity map.
    if(!budget.reading&&!names.includes(name))continue;
    const id=budget.entities.get(key(old));
    check(names.includes(name)&&!bound.has(name)&&byId.has(id)&&!used.has(id),
      'Unknown or duplicate study target.');
    bound.set(name,id);
    used.add(id);
  }
  check(bound.size===names.length,'Missing study target.');
  if(type==='box'){
    const owners=parts.filter(o=>o.type==='text'&&o.labelFor).map(o=>o.labelFor);
    check(owners.length===names.length&&subjects.every(o=>owners.includes(o.id)),
      'Each study node needs one attached label.');
    const links=parts.filter(o=>o.type==='link');
    const expected=new Set();
    const routes=op==='workflow'?[args.order]:args.routes;
    for(const path of routes)for(let i=1;i<path.length;i++){
      const a=byId.get(bound.get(path[i-1])),b=byId.get(bound.get(path[i]));
      check(links.some(o=>o.a===a&&o.b===b&&(op!=='workflow'||o.arrow)),'A study path does not match its links.');
      expected.add(a+' '+b);
    }
    check(links.length===expected.size);
  }else check(names.every((k,i)=>bound.get(k)===subjects[i].entityId),'Study targets are out of order.');
  lesson.study={op,version,args};
  if(source.study.outputs!==undefined){
    const formulas=worksheetOutputs.get(op);
    check(formulas&&type==='text','This study has no selectable outputs.');
    const names=Object.keys(formulas);
    const selected=list(source.study.outputs,names.length,1).map(s=>text(s,48));
    check(guards.selection(names,selected)&&parts.length===subjects.length+2*selected.length&&
      guards.ordered_rows(selected.map((_,i)=>parts[subjects.length+2*i].text),selected.map(s=>formulas[s])),
      'Worksheet results do not match the selected outputs.');
    lesson.study.outputs=selected;
  }
  lesson.entities=names.map(k=>[k,bound.get(k)]);
}

function lessonData(source){
  record(source);
  const lesson={index:integer(source.index,11)};
  if(source.figureReason!==undefined)lesson.figureReason=text(source.figureReason,110);
  for(const field of ['notes','question','answer'])lesson[field]=lessonText(field,source[field]);
  for(const field of ['narrative','example'])if(source[field]!==undefined)lesson[field]=lessonText(field,source[field]);
  if(source.completeSquare!==undefined)lesson.completeSquare=flag(source.completeSquare);
  if(source.steps!==undefined){
    let strokes=0;
    let nextCard=0;
    lesson.steps=list(source.steps,24,1).map((s,i)=>{
      const step={text:lessonText('step',record(s).text,i)};
      if(s.stepId!==undefined){
        check(s.stepId===(lesson.index+1)+'.'+(i+1),'Out of order lesson step.');
        step.stepId=s.stepId;
      }
      if(s.card!==undefined){
        check(s.card===null||s.card===nextCard++,'Invalid step card.');
        step.card=s.card;
      }
      if(s.hold!==undefined)step.hold=flag(s.hold);
      if(s.view!==undefined){
        check(step.stepId&&typeof s.view==='string','Invalid lesson view.');
        step.view=s.view;
      }
      if(s.drawingOmitted!==undefined)step.drawingOmitted=flag(s.drawingOmitted);
      if(s.edited!==undefined)step.edited=flag(s.edited);
      if(s.strokes!==undefined)step.strokes=strokes=integer(s.strokes,64,strokes);
      if(s.fold!==undefined){
        check(step.stepId&&step.strokes>0,'Folding requires a guided diagram.');
        const [a,b]=list(s.fold,2,2);
        step.fold=[integer(a,strokes-1),integer(b,strokes-1,a)];
      }
      return step;
    });
    if(lesson.steps.some(s=>s.view)){
      check(strokes>0&&lesson.steps.every(s=>s.strokes!==undefined)&&guards.framing(lesson.steps.map(s=>s.view)),
        'Incomplete lesson framing sequence.');
    }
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
  const name=sectionName(page.name);
  const scene=board(page.objects,budget);
  const result={id:uid(),name,objects:scene.objects};
  // A slide vector's accessible name is derived from its section heading.
  for(const o of result.objects)if(o.type==='vector'||o.krea)o.description=result.name;
  if(page.lesson!==undefined){
    result.lesson=lessonData(page.lesson);
    if(result.lesson.steps?.some(s=>s.view||s.fold)){
      const heading=result.objects.find(o=>o.type==='title'&&o.diagramId===o.id);
      const vectors=result.objects.filter(o=>o.type==='vector'&&o.diagramId&&o.diagramId===heading?.id);
      check(vectors.length===1&&vectors[0].parts.length===result.lesson.steps.at(-1).strokes,
        'The lesson view needs one complete diagram.');
      for(const {fold} of result.lesson.steps){
        if(fold)check(vectors[0].parts.slice(fold[0],fold[1]+1).every(p=>p.type==='text'&&p.entityId),
          'Folded spans must refer to text fragments.');
      }
    }
    studyData(result,page.lesson,budget);
  }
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

// Recovery only changes aggregate limits. Keep walking the entire allowlist
// after a standard limit is crossed, including nested objects and image checks.
function checkCount(budget,field,value){
  if(value<=standardLimits[field])return;
  check(budget.recovery,standardErrors[field]);
  check(value<=recoveryLimits[field],recoveryErrors[field],'draftLimit');
  budget.reason ||= reasons[field];
}

// Only committed, contiguous generated lessons can resume. Rebuild the
// request from current headings, never from stale or future outline text.
// Mirror lesson_validation.titles for edits accepted by the board but
// unsuitable as a sequential lesson request.
export function draftOutline(owner,state){
  const {slideCount,completed,outline}=owner;
  if(owner.draft||owner.incline!==undefined||owner.inclineDemo!==undefined||
     !Number.isInteger(slideCount)||slideCount<3||slideCount>12||
     !Number.isInteger(completed)||completed<1||completed>=slideCount||
     !Array.isArray(outline)||(outline.length!==completed&&outline.length!==slideCount)||
     !outline.every(name=>typeof name==='string'&&name.trim()))return null;
  const lessons=state.pages.filter(p=>p.lesson);
  if(lessons.length!==completed)return null;
  const names=[],seen=new Set();
  for(const {lesson,name} of lessons){
    if(lesson.completeSquare||lesson.index!==names.length||typeof name!=='string'||Array.from(name).length>90)return null;
    const heading=name.replace(/\s+/gu,' ').replace(/^[ :：]+|[ :：]+$/gu,'')
      .replace(/^(?:title|heading|section|page|标题|章节)\s*\d*\s*[:：]\s*/iu,'').toUpperCase();
    if(!heading||seen.has(heading)||
      /^(?:(?:page|section|lesson|chapter|slide|topic|part)?[\s_-]*(?:title|heading)?|第?\d*[页章节课]?标题|第?\d+[页章节课])[\s_#.:：-]*\d*[\s.]*$/iu.test(heading))return null;
    seen.add(heading);
    names.push(name);
  }
  return names;
}

function draftMetadata(owner,book,reading){
  const outline=draftOutline(owner,book.state);
  if(reading){
    // No partial calculator sessions, imported generation settings or
    // uncommitted titles. A split volume stays independent even if its
    // lesson indices happen to start at zero.
    check(owner.completed===book.completed&&owner.incline===undefined&&owner.inclineDemo===undefined);
    if(owner.draft===true)check(owner.outline===undefined&&owner.slideCount===undefined);
    else check(owner.draft===undefined&&outline&&owner.outline.length===outline.length&&
      outline.every((name,i)=>name===owner.outline[i]),'Invalid draft progress or outline.');
  }
  if(outline){
    book.slideCount=owner.slideCount;
    book.outline=outline;
  }else book.draft=true;
}

function portable(owner,state,recovery,{reading=false,draft=false,studies=true}={}){
  record(owner);
  const pages=record(state).pages;
  check(Array.isArray(pages)&&pages.length,'A class file needs at least one section.');
  const budget={entities:new Map(),reading,studies,recovery,reason:'',objects:0,letters:0,payload:0,pixels:16*1024*1024};
  checkCount(budget,'pages',pages.length);
  check(new Set(pages.map(p=>key(record(p).id))).size===pages.length,'Duplicate section ID.');
  const book={topic:text(owner.topic,guards.CLASS_TOPIC_LIMIT),level:choice(owner.level,['Beginner','Intermediate','Advanced']),
    state:{index:integer(state.index,pages.length-1),pages:pages.map(p=>section(p,budget))}};
  const lessons=book.state.pages.filter(p=>p.lesson);
  const count=lessons.length;
  const incomplete='Finish the class and restore any deleted lesson sections before sharing.';
  check(new Set(lessons.map(p=>p.lesson.index)).size===count,'Duplicate lesson index.');
  if(lessons.some(p=>p.lesson.completeSquare))
    check(count===1&&lessons[0].lesson.index===0&&lessons[0].lesson.steps?.length===3,incomplete);
  book.completed=count;
  if(draft){
    draftMetadata(owner,book,reading);
    return {book};
  }
  check(!owner.draft,'Use an editable draft to keep this independent snapshot.','incomplete');
  check(((owner.completed===undefined&&!count)||owner.completed===count)&&
    lessons.every(p=>p.lesson.index<count),incomplete,'incomplete');
  if(count>1||owner.outline!==undefined||owner.slideCount!==undefined){
    check(count>=3&&count<=12&&owner.slideCount===count&&owner.outline?.length===count,incomplete,'incomplete');
    book.slideCount=count;
    list(owner.outline,12).forEach(sectionName);
    book.outline=lessons.slice().sort((a,b)=>a.lesson.index-b.lesson.index).map(page=>page.name);
  }
  if(owner.incline!==undefined){
    check(count===3&&book.outline&&lessons.every(p=>p.lesson.steps?.length===3),incomplete,'incomplete');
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
  return {book,reason:budget.reason};
}

function sizeError(message){
  return Object.assign(Error(message),{code:'fileSize'});
}
const utf8=new TextEncoder();
// Serialize the normalized book once. Both envelopes are ASCII and the first
// occurrence of the format name is always the one in our own header.
function fileVersion(book){
  return book.state.pages.some(p=>p.lesson?.study)?2:1;
}
function pack({book,reason},recovery,limitMessage='Choose a Whitescroll class file up to 2 MiB.'){
  const data=JSON.stringify({format,version:fileVersion(book),book});
  if(data.length>RECOVERY_FILE_LIMIT)throw sizeError(recovery?recoveryErrors.bytes:limitMessage);
  const bytes=utf8.encode(data).length;
  if(bytes>CLASS_FILE_LIMIT){
    check(recovery,limitMessage);
    reason ||= reasons.bytes;
  }
  if(!reason)return {data,bytes,reason};
  const size=bytes+recoveryFormat.length-format.length;
  if(size>RECOVERY_FILE_LIMIT)throw sizeError(recoveryErrors.bytes);
  return {data:data.replace(format,recoveryFormat),bytes:size,reason};
}

export function encodeClass(owner,state,limitMessage){
  return pack(portable(owner,state,false),false,limitMessage).data;
}

export function encodeBackup(owner,state){
  const normalized=portable(owner,state,true);
  try{return pack(normalized,true);}
  catch(error){
    // The current section is a view preference. At the absolute limit,
    // keep every section even if one extra index digit no longer fits.
    if(error.code!=='fileSize'||state.index<10)throw error;
    normalized.book.state.index=0;
    normalized.reason='To fit 16 MiB, this recovery file opens at the first section.';
    return pack(normalized,true);
  }
}

function packDraft(book){
  const data=JSON.stringify({format:draftFormat,version:fileVersion(book),book});
  if(data.length>RECOVERY_FILE_LIMIT)throw sizeError(recoveryErrors.bytes);
  const bytes=utf8.encode(data).length;
  if(bytes>RECOVERY_FILE_LIMIT)throw sizeError(recoveryErrors.bytes);
  return {data,bytes};
}

export function encodeDraft(owner,state){
  const {book}=portable(owner,state,true,{draft:true});
  try{return packDraft(book);}
  catch(error){
    if(error.code!=='fileSize'||state.index<10)throw error;
    book.state.index=0;
    return packDraft(book);
  }
}

export function reviewClass(text,fileBytes=0){
  check(typeof text==='string'&&text.length<=RECOVERY_FILE_LIMIT,recoveryErrors.bytes);
  const size=Math.max(fileBytes,utf8.encode(text).length);
  check(size<=RECOVERY_FILE_LIMIT,recoveryErrors.bytes);
  let file;
  try{file=JSON.parse(text);}catch{throw Error('This is not a valid JSON class file.');}
  const draft=file?.format===draftFormat,recovery=draft||file?.format===recoveryFormat;
  check(recovery||file?.format===format,'Choose a Whitescroll class, recovery or draft file.');
  check(file.version===1||file.version===2,'This version of the class file is not supported.');
  check(recovery||size<=CLASS_FILE_LIMIT,'Choose a class file up to 2 MiB.');
  const normalized=portable(file.book,file.book?.state,recovery,{reading:true,draft,studies:file.version===2});
  // Rebuilt IDs have fixed widths. Measure them before offering an import,
  // including the extra index digits a later section could require.
  const {bytes,reason=''}=draft?packDraft(normalized.book):pack(normalized,true);
  const owner={id:uid(),history:[],...normalized.book};
  const {pages,index}=owner.state;
  // Derive the study protocol from a validated, attached vector. Never
  // restore arbitrary model or generation settings from a shared file.
  if(pages.some(p=>p.lesson?.study))owner.svgOnly=true;
  const largest=bytes+String(pages.length-1).length-String(index).length;
  if(draft){
    if(!owner.draft)owner.resumedDraft=true;
    let warning=owner.draft?
      'Independent draft. Only the sections in this file are restored. Class generation cannot resume.':
      'Draft with '+owner.completed+' of '+owner.slideCount+' lessons. Resume in the full app sends lesson context to the configured model. Import does not start generation.';
    if(largest>RECOVERY_FILE_LIMIT)warning+=' A later export may open at the first section to keep all content.';
    return {owner,recovery,draft,reason,warning};
  }
  let warning='';
  if(!reason&&largest>CLASS_FILE_LIMIT)
    warning='A higher section number may push this class over 2 MiB. Export will then use a recovery file.';
  if(reason&&largest>RECOVERY_FILE_LIMIT)
    warning='At 16 MiB a later export may open at the first section to keep all content.';
  return {owner,recovery,reason,warning};
}

export function decodeClass(text){
  return reviewClass(text).owner;
}

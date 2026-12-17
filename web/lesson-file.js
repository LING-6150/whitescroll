// Portable classes carry lesson content, never a copy of the browser's shelf.
import {art,uid} from './scene.js';
import {dependents,withoutObjects} from './board.js';
import {inclineLesson} from './classroom.js';
import {embeddedImage} from './krea.js';

const format='whitescroll.class',version=1,maxBytes=4*1024*1024;
const types=new Set(['title','card','hub','art','picture','vector','equation','label','curve',
  'note','text','pen','marker','box','circle','arrow','link','node','bar','dot']);
const relations=new Set(['inside','below','aligned_with','points_to','moves_with','attached_to']);
function check(ok,message='Invalid Whitescroll class file.'){
  if(!ok)throw Error(message);
}
function string(value,limit=4000){
  check(typeof value==='string'&&value.length<=limit);
  return value;
}
function number(value){
  check(Number.isFinite(value)&&Math.abs(value)<=1e6);
  return value;
}
function index(value){
  check(Number.isInteger(value)&&value>=0&&value<=10000);
  return value;
}
function coordinates(points){
  check(Array.isArray(points)&&points.length%2===0&&points.length<=100000);
  return points.map(number);
}
function size(bytes){
  check(bytes<=maxBytes,'Class files can be up to 4 MiB. Try a class with fewer pictures.');
}

// Only inline PNGs are portable. A file may never start a rendering job or
// point at an external URL or a picture in the recipient's local library.
function png(value){
  check(typeof value==='string'&&/^data:image\/png;base64,iVBORw0KGgo[A-Za-z0-9+/]+=*$/.test(value),
    'Expected an embedded PNG illustration.');
  const header=atob(value.slice(22,54));
  const data=new DataView(Uint8Array.from(header,c=>c.charCodeAt(0)).buffer);
  check(header.slice(12,16)==='IHDR'&&[16,20].every(i=>data.getUint32(i)>0&&data.getUint32(i)<=4096));
  return value;
}

// Rebuild the supported drawing primitives in both directions. Several of
// these fields become SVG attributes, so copying arbitrary JSON is unsafe.
function objects(list,budget,nested=false){
  check(Array.isArray(list)&&(budget.left-=list.length)>=0);
  const ids=new Map(),shapes=new Set();
  function ref(key){
    check(string(key,100).length>0);
    if(!ids.has(key))ids.set(key,uid());
    return ids.get(key);
  }
  for(const o of list){
    check(o&&types.has(o.type)&&!ids.has(o.id));
    if(nested)check(!['link','picture','vector'].includes(o.type));
    ref(o.id);
    if(o.type!=='link')shapes.add(o.id);
  }
  function endpoint(key){
    check(shapes.has(key),'Missing drawing object in class file.');
    return ref(key);
  }
  return list.map(o=>{
    const type=o.type,result={id:ref(o.id),type};
    if(o.color!=null){
      check(/^#[a-f0-9]{6}$/i.test(string(o.color,7)));
      result.color=o.color;
    }
    for(const key of ['diagramId','vectorSource'])if(o[key]!=null)result[key]=ref(o[key]);
    if(o.labelFor!=null)result.labelFor=endpoint(o.labelFor);
    if(o.locked===true)result.locked=true;
    if(o.relations!=null){
      check(Array.isArray(o.relations)&&o.relations.length<=128);
      result.relations=o.relations.map(({kind,other})=>{
        check(relations.has(kind)&&other!==o.id);
        return {kind,other:endpoint(other)};
      });
    }
    if(type==='link'){
      check(o.a!==o.b);
      Object.assign(result,{a:endpoint(o.a),b:endpoint(o.b),arrow:o.arrow===true,editable:o.editable===true});
      if(o.via)Object.assign(result,{via:coordinates(o.via),dx:number(o.dx),dy:number(o.dy)});
      return result;
    }
    for(const key of ['x','y','w','h'])result[key]=number(o[key]);
    check(o.w>=0&&o.h>=0);
    if(o.size!=null){check(number(o.size)>=8&&o.size<=256);result.size=o.size;}
    if(o.weight!=null){check(number(o.weight)>0&&o.weight<=128);result.weight=o.weight;}
    for(const key of ['step','storyIndex','vectorStep'])if(o[key]!=null)result[key]=index(o[key]);
    if(['title','card','hub','equation','label','note','text','node'].includes(type))result.text=string(o.text);
    if(type==='label'||type==='card')result.detail=string(o.detail);
    if(type==='card'){
      result.index=index(o.index);
      result.layout=string(o.layout,40);
      if(o.icon){check(Object.hasOwn(art,string(o.icon,100)));result.icon=o.icon;}
      if(o.port){result.port=coordinates(o.port);check(result.port.length===2);}
      if(o.vertical===true)result.vertical=true;
    }
    if(type==='equation'&&o.layout==='completeSquare'){
      result.layout=o.layout;
      result.index=index(o.index);
      check(o.index<3);
    }
    if(type==='vector'){
      result.parts=objects(o.parts,budget,true);
      result.description=string(o.description||'');
    }
    if(type==='art'||type==='picture'){
      if(o.krea?.png)result.krea={png:png(o.krea.png)};
      else{
        check(type==='art'&&Object.hasOwn(art,string(o.name,100)),'Unknown illustration in class file.');
        result.name=o.name;
      }
    }
    if(type==='pen'||type==='marker'){
      result.points=coordinates(o.points);
      check(result.points.length>0);
    }
    if(type==='arrow')for(const key of ['ax','ay','bx','by'])result[key]=number(o[key]);
    if(type==='curve'){
      check(/^[MmLlQqCcZzHhVvSsTtAa0-9.,+eE\s-]+$/.test(string(o.d)));
      result.d=o.d;
    }
    return result;
  });
}

function lesson(source){
  const result={index:index(source.index),notes:string(source.notes),question:string(source.question),
    answer:string(source.answer)};
  if(source.example)result.example=string(source.example);
  if(source.narrative)result.narrative=string(source.narrative,16000);
  if(source.completeSquare===true)result.completeSquare=true;
  if(source.steps){
    check(Array.isArray(source.steps)&&source.steps.length<=100);
    result.steps=source.steps.map(step=>{
      const cue={text:string(step.text)};
      if(step.strokes!=null)cue.strokes=index(step.strokes);
      return cue;
    });
  }
  return result;
}

// Retain the editable source for charts as well as their board marks. Only
// the graph editor consumes these values and revalidates them on Preview.
function graphic(source,original,items,title){
  const {graph,ids}=source;
  check(Array.isArray(ids)&&ids.length<=5000);
  const marks=new Set(ids);
  const result={title:string(title,110),color:string(graph.color,20)};
  if(graph.points){
    check(Array.isArray(graph.points)&&graph.points.length<=96);
    result.type=string(graph.type,20);
    result.showValues=graph.showValues===true;
    for(const key of ['xLabel','yLabel'])if(graph[key])result[key]=string(graph[key],48);
    result.points=graph.points.map(([x,y])=>{
      check((typeof x==='string'||Number.isFinite(x))&&Number.isFinite(y));
      return [x,y];
    });
  }else{
    check(Array.isArray(graph.nodes)&&Array.isArray(graph.edges)&&graph.nodes.length<=12&&graph.edges.length<=24);
    result.layout=string(graph.layout,20);
    result.nodes=graph.nodes.map(n=>({id:string(n.id,32),label:string(n.label,48)}));
    result.edges=graph.edges.map(e=>({source:string(e.source,32),target:string(e.target,32)}));
  }
  return {graph:result,ids:items.filter((_,i)=>marks.has(original[i].id)).map(o=>o.id)};
}

function content(source){
  check(source&&Array.isArray(source.pages)&&source.pages.length>0&&source.pages.length<=100);
  check(['Beginner','Intermediate','Advanced'].includes(source.level));
  const budget={left:5000};
  const pages=source.pages.map(p=>{
    const page={name:string(p.name,500),objects:objects(p.objects,budget)};
    if(p.lesson)page.lesson=lesson(p.lesson);
    if(p.graphic)page.graphic=graphic(p.graphic,p.objects,page.objects,page.name);
    if(p.squareGraph&&page.lesson?.completeSquare){
      const {h,k}=p.squareGraph;
      check([h,k].every(n=>Number.isInteger(n)&&Math.abs(n)<=5));
      page.squareGraph={h,k};
    }
    return page;
  });
  const result={topic:string(source.topic,500),level:source.level,pages};
  if(source.incline){
    const {mass,gravity,mu,motion}=source.incline;
    result.incline={mass,gravity,mu,motion:string(motion,4)};
    const slides=inclineLesson(result.incline);
    inclineLesson({...result.incline,motion:motion==='up'?'down':'up'});
    check(slides.every((_,i)=>pages.filter(p=>p.lesson?.index===i).length===1),
      'Restore all three ramp slides before sharing this class.');
    result.inclineDemo=source.inclineDemo===true;
  }
  return result;
}

export async function classFile(owner,state){
  const pages=[];
  for(const page of state.pages){
    // A copied stroke can outlive its original tutor reply. Omit its
    // attachments too, even when they precede the stroke in drawing order.
    const hidden=page.objects.filter(o=>o.type==='followup'||o.sketch||o.privateSketch).map(o=>o.id);
    const visible=withoutObjects(page.objects,dependents(page.objects,hidden));
    const items=[];
    for(const o of visible){
      if(o.krea?.id)items.push({...o,krea:{png:await embeddedImage(o.krea.id)}});
      else if(o.krea?.scene)throw Error('Wait for the illustration to finish before sharing this class.');
      else items.push(o);
    }
    pages.push({...page,objects:items});
  }
  const file={format,version,...content({...owner,pages})};
  const blob=new Blob([JSON.stringify(file)],{type:'application/json'});
  size(blob.size);
  return blob;
}

export async function readClass(file){
  size(file.size);
  let data;
  try{data=JSON.parse(await file.text());}
  catch{throw Error('Choose a Whitescroll class JSON file.');}
  check(data?.format===format&&data.version===version,'Unsupported class format or version.');
  let checked;
  try{checked=content(data);}
  catch(error){
    if(error instanceof TypeError||error instanceof DOMException)throw Error('Invalid Whitescroll class file.');
    throw error;
  }
  const {pages,...fields}=checked;
  for(const page of pages)page.id=uid();
  const completed=pages.filter(p=>p.lesson).length;
  const owner={...fields,id:uid(),history:[],completed,state:{index:0,pages}};
  if(owner.incline){
    owner.slideCount=3;
    owner.outline=[0,1,2].map(i=>pages.find(p=>p.lesson?.index===i).name);
  }
  return owner;
}

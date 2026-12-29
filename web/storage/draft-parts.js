// A part is a standalone editable draft. Only aggregate limits allow retries.
// Every part, including fragments of an oversized section, goes through the
// same allowlist, ID remapping and byte accounting as the unsplit download.
import {boardIndex, encodeDraft, privateMarks} from './class-file.js';
import {uid} from '../board/scene.js';

const coordinates=32768;
const longStroke=o=>(o.type==='pen'||o.type==='marker')&&Array.isArray(o.points)&&o.points.length>coordinates;

function hasLongStroke({objects}){
  if(!objects.some(longStroke))return false;
  const omit=privateMarks(objects);
  return objects.some(o=>longStroke(o)&&!omit.has(o.id));
}

function groups(page){
  const {objects,graphic}=page;
  // Validate keys and raw relation lists before filtering. Computing privacy
  // separately on each part could expose a mark whose tutor answer moved.
  const byId=boardIndex(objects),omit=privateMarks(objects);
  const kept=objects.filter(o=>!omit.has(o.id)).map(o=>o.relations?.some(r=>omit.has(r.other))?
    {...o,relations:o.relations.filter(r=>!omit.has(r.other))}:o);

  // Union references, including group IDs that outlive their original shape.
  // A chart is a single editable unit, even after some marks were deleted.
  const parent=new Map(),chart=Symbol(),square=Symbol();
  function root(id){
    while(parent.has(id)){
      const next=parent.get(id);
      if(parent.has(next))parent.set(id,parent.get(next));
      id=next;
    }
    return id;
  }
  function join(a,b){
    if(b===undefined)return;
    const x=root(a),y=root(b);
    if(x!==y)parent.set(x,y);
  }
  for(const o of kept){
    join(o.id,o.labelFor);
    join(o.id,o.diagramId);
    join(o.id,o.vectorSource);
    if(o.type==='link'){join(o.id,o.a);join(o.id,o.b);join(o.id,o.screen);}
    for(const r of o.relations||[])join(o.id,r.other);
    if(o.layout==='completeSquare')join(o.id,square);
  }
  for(const id of graphic?.ids||[])if(byId.has(id)&&!omit.has(id))join(chart,id);

  const units=new Map();
  for(const o of kept){
    const key=root(o.id);
    if(!units.has(key))units.set(key,[]);
    units.get(key).push(o);
  }
  // Keep the original z order within every file, even for interleaved groups.
  const order=new Map(kept.map((o,i)=>[o,i]));
  const result=[];
  let graphAt=0;
  for(const [key,unit] of units){
    if(key===root(chart))graphAt=result.length;
    const stroke=unit.find(longStroke);
    if(!stroke){result.push(unit);continue;}
    if(unit.length!==1||key===root(chart)||stroke.diagramId!==undefined||stroke.vectorSource!==undefined||
       stroke.labelFor!==undefined||stroke.relations?.length)
      throw Error('A connected stroke exceeds 16,384 points and cannot be split safely.');
    // Keep relative coordinates and the original frame. Share the endpoint
    // at each seam so every segment of a legacy long stroke survives.
    for(let i=0;i<stroke.points.length-2;i+=coordinates-2){
      const piece={...stroke,id:i?uid():stroke.id,points:stroke.points.slice(i,i+coordinates)};
      order.set(piece,order.get(stroke));
      result.push([piece]);
    }
  }
  return {units:result,graphAt,order};
}

function fits(owner,state,parts,info){
  try{
    parts.push({...encodeDraft(owner,state),...info});
    return true;
  }catch(error){
    if(error.code==='fileSize'||error.code==='draftLimit')return false;
    if(!info.split&&info.first===info.last)throw Error('Section '+info.first+': '+error.message);
    throw error;
  }
}

function splitSection(owner,page,number,parts,long){
  const {units,graphAt,order}=groups(page);
  function divide(start,end){
    if(end-start<=1)throw Error('An object or connected group is too large for one recovery file and cannot be split safely.');
    const mid=Math.floor((start+end)/2);
    write(start,mid);
    write(mid,end);
  }
  function write(start,end){
    const objects=units.slice(start,end).flat().sort((a,b)=>order.get(a)-order.get(b));
    const graphic=start<=graphAt&&graphAt<end?page.graphic:undefined;
    const state={index:0,pages:[{...page,objects,graphic}]};
    if(!fits(owner,state,parts,{first:number,last:number,split:true}))divide(start,end);
  }
  // The unmodified section was already tried unless it had a long stroke.
  if(long)write(0,units.length);
  else divide(0,units.length);
}

export function draftParts(owner,state){
  const {pages,index}=state,parts=[];
  const draft={...owner,draft:true};
  function write(start,end){
    const whole=start===0&&end===pages.length;
    const slice=whole?state:{pages:pages.slice(start,end),index:index>=start&&index<end?index-start:0};
    const long=slice.pages.some(hasLongStroke);
    if(!long&&fits(whole?owner:draft,slice,parts,{first:start+1,last:end}))return;
    if(whole){
      // Splitting must not hide invalid references across the original book.
      if(!Number.isInteger(index)||index<0||index>=pages.length)throw Error('Invalid current section.');
      if(new Set(pages.map(p=>p.id)).size!==pages.length)throw Error('Duplicate section ID.');
      const lessons=pages.filter(p=>p.lesson);
      if(new Set(lessons.map(p=>p.lesson.index)).size!==lessons.length)throw Error('Duplicate lesson index.');
      if(lessons.length>1&&lessons.some(p=>p.lesson.completeSquare))throw Error('Invalid algebra lesson.');
    }
    if(end-start===1){
      try{splitSection(draft,pages[start],end,parts,long);}
      catch(error){throw Error('Section '+end+': '+error.message);}
      return;
    }
    // Bisection bounds repeated validation on large boards. Always try a
    // range of intact sections before considering any split within a page.
    const mid=Math.floor((start+end)/2);
    write(start,mid);
    write(mid,end);
  }
  write(0,pages.length);
  return parts;
}

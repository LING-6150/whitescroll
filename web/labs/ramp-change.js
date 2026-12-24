import {withoutObjects} from '../board/board.js';
import {inclineLesson,lessonPage} from '../lessons/classroom.js';
import {ungroupVector} from '../board/scene.js';

// Each drawn part of a ramp slide has a distinct shape and tint. A force
// can disappear at zero, so matching by array index would recycle its ID.
function redraw(vector,steps,group,loose){
  const old=group?.parts??loose;
  const parts=vector.parts.map(part=>{
    const previous=old.find(o=>o.type===part.type&&o.color===part.color);
    return previous?{...part,id:previous.id}:part;
  });
  if(group)return [{...group,diagramId:vector.diagramId,description:vector.description,parts}];

  // Recover a moved or resized illustration from its fixed ramp line or
  // first calculation label. Force endpoints themselves can change.
  const frame={...vector,parts};
  const strokes=ungroupVector(frame,steps,true);
  const first=strokes[0],anchor=loose.find(o=>o.id===first.id);
  if(!anchor)return strokes;
  const scale=anchor.h/first.h;
  frame.w=frame.h=vector.w*scale;
  frame.x=anchor.x+anchor.w/2-(first.x+first.w/2-vector.x)*scale;
  frame.y=anchor.y-(first.y-vector.y)*scale;
  return ungroupVector(frame,steps,true);
}

function replaceSlide(page,result,index){
  const fresh=lessonPage(result,index,'Friction on a 30° ramp',{svg:true,drawing:result.drawing});
  // The summary is independent of motion. Keep any edits to these notes.
  fresh.lesson.notes=page.lesson.notes??fresh.lesson.notes;
  const name=index===0&&/^A block slides (up|down)hill$/.test(page.name)?fresh.name:page.name;
  const id=page.objects.find(o=>o.type==='card'&&o.diagramId)?.diagramId
    ??page.objects.find(o=>o.diagramId)?.diagramId??page.objects.find(o=>o.vectorSource)?.vectorSource;
  const group=page.objects.filter(o=>id&&o.diagramId===id);
  const loose=page.objects.filter(o=>id&&o.vectorSource===id);
  const vector=group.find(o=>o.type==='vector');
  const cards=fresh.objects.filter(o=>o.type==='card');
  const drawing=fresh.objects.find(o=>o.type==='vector');
  const step=o=>o.storyIndex??o.index;
  const intact=group.some(o=>o.type==='title')&&(!drawing||vector||loose.length)&&
    cards.every((_,i)=>group.some(o=>o.type==='card'&&step(o)===i));

  // Keep the existing layout and links where possible. A cleared or
  // partly deleted diagram needs the renderer's complete set of objects.
  const diagram=(intact?group:fresh.objects).map(o=>{
    if(o.type==='title')return {...o,text:name};
    if(o.type==='card'){
      const {text,detail}=cards[step(o)];
      return {...o,text,detail};
    }
    return o;
  });
  if(drawing&&(vector||loose.length)){
    const frame=intact?{...drawing,diagramId:id}:drawing;
    const parts=redraw(frame,fresh.lesson.steps,vector,loose);
    const slot=diagram.findIndex(o=>o.type==='vector');
    if(slot<0)diagram.splice(diagram.findIndex(o=>o.type==='card'),0,...parts);
    else diagram.splice(slot,1,...parts);
  }
  const drop=new Set([...group,...loose,...page.objects.filter(o=>o.type==='followup'||o.sketch)].map(o=>o.id));
  const keep=page.objects.filter(o=>!drop.has(o.id));
  for(const o of diagram)drop.delete(o.id);
  return {...page,name,lesson:fresh.lesson,objects:withoutObjects([...diagram,...keep],drop)};
}

export function changeRamp(pages,inputs){
  const slides=inclineLesson(inputs);
  if(slides.some((_,i)=>pages.filter(p=>p.lesson?.index===i).length!==1))return null;
  return pages.map(page=>{
    const index=page.lesson?.index;
    return Number.isInteger(index)&&slides[index]?replaceSlide(page,slides[index],index):page;
  });
}

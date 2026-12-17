// Read and migrate a course library without owning classroom UI or playback.
import {apiFetch, demo} from './runtime.js';
import {bounds, title, uid} from './scene.js';

const key = demo?'whitescroll.demo.v1':'whitescroll.classes.v2';
// Saved classes from before the tutor chose a length used ten slides,
// even when only the first few headings had been generated.
export const legacyCount=10;
export function validCount(n){
  return Number.isInteger(n)&&n>=3&&n<=12;
}

function loadBooks(example,ramp) {
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (saved?.books?.length && saved.books[saved.active]) return saved;
  } catch {}
  if(demo){
    // The trial never migrates the local application's legacy shelf.
    return {active:0,books:[ramp()]};
  }
  const books = [example()];
  try {
    const legacy = JSON.parse(localStorage.getItem('whitescroll.v1'));
    if (legacy?.pages?.length) {
      const first = legacy.pages[0];
      const sameArt = list => JSON.stringify(list.map(({id,...content})=>content));
      if (legacy.pages.length === 1 && first.name === 'Photosynthesis' &&
          sameArt(first.objects) === sameArt(books[0].state.pages[0].objects)) {
        books[0].state.pages[0].objects = first.objects;
      } else {
        books.unshift({id:uid(),topic:'My whiteboard',level:'Beginner',history:[],state:legacy});
      }
    }
  } catch {}
  return {active:0,books};
}

// Old Qwen outlines sometimes contained only "title1", "title2", etc.
// Use existing lesson material offline. Keep authored names, ink and chat text.
function repairOutline(owner){
  if(!owner.outline)return;
  const placeholder=/^(?:(?:page|section|lesson|chapter|slide|topic|part)?[\s_-]*(?:title|heading)?[\s_#.:：-]*\d*|第?\d*[页章节课]?标题\d*|第?\d+[页章节课])$/i;
  const strip=s=>s.trim().replace(/^(?:title|heading|标题)\s*\d*\s*[:：]\s*/i,'');
  const roles=/\p{Script=Han}/u.test(owner.topic)?
    ['引入问题','核心术语','过程','对比','实例','应用','常见误区','练习','预测','复习']:
    ['Opening question','Key terms','How it works','Comparison','Worked example','Applications','Common mistakes','Practice','Prediction','Review'];
  const used=new Set();
  owner.outline=owner.outline.map((old,i)=>{
    const page=owner.state.pages.find(p=>p.lesson?.index===i);
    let name=strip(old);
    if(placeholder.test(name)){
      const labels=page?.objects.filter(o=>o.type==='card').map(o=>o.text.replace(/^[\s:：]+/,'')).filter(Boolean)||[];
      const lead=page?.lesson.notes.replace(/^[\s:：]+/,'').split(/[。！？!?]|\.\s/)[0];
      name=[labels.join(' · '),lead,labels[0]].find(s=>s&&s.length<=68&&!placeholder.test(s)&&!used.has(s.toLowerCase()))
        ||owner.topic.slice(0,60)+' · '+(roles[i]||String(i+1));
    }
    used.add(name.toLowerCase());
    if(old!==name&&page){
      if(page.name===old)page.name=name;
      for(const o of page.objects){
        if(o.text===old&&o.type==='title')o.text=page.name;
        if(o.text===old&&o.type==='hub')o.text=owner.topic.slice(0,68);
      }
      for(const turn of owner.history)if(turn.page===old)turn.page=page.name;
    }
    return name;
  });
}

function writeShelf(next){
  localStorage.setItem(key,JSON.stringify(next));
}

export async function openShelf({example,ramp,sample}){
  const shelf=loadBooks(example,ramp);
  // Add the new text to previously opened starter classes without replacing user edits.
  for(const owner of shelf.books){
    if(owner.outline&&!validCount(owner.slideCount))owner.slideCount=legacyCount;
    if(!owner.example&&!owner.volcanic)continue;
    for(const {lesson} of owner.state.pages){
      if(!lesson||lesson.narrative)continue;
      if(owner.example)lesson.narrative=sample[lesson.index]?.narrative;
      else if(lesson.index===0){
        try{
          const starter=await apiFetch('/api/volcanic-islands').then(r=>r.json());
          lesson.narrative=starter.lesson.narrative;
        }catch{} // The original notes still work offline.
      }
    }
  }
  if(!shelf.checkedHeadings){
    shelf.books.forEach(repairOutline);
    shelf.checkedHeadings=true;
  }
  // Before separate map headings, the central concept was the only title.
  // Leave all existing art, ink, and coordinates intact when opening old books.
  if (!shelf.separateHeadings) {
    for (const owner of shelf.books) for (const page of owner.state.pages) {
      if (page.objects.some(o=>o.type==='hub') && !page.objects.some(o=>o.type==='title')) {
        const {x,y,w}=bounds(page.objects);
        page.objects.unshift(title(page.name,x+w/2-445,y-128,890));
      }
    }
    shelf.separateHeadings = true;
  }
  const book=()=>shelf.books[shelf.active];
  function saveBooks(state,scrollOffset){
    book().state=state;
    book().offset=scrollOffset;
    writeShelf(shelf);
  }
  function saveImport(owner){
    // Persist the new shelf before changing the active view or its undo stack.
    // A failed write leaves the original class in place.
    const index=shelf.books.length;
    writeShelf({...shelf,active:index,books:[...shelf.books,owner]});
    shelf.books.push(owner);
    return index;
  }
  return {shelf,book,saveBooks,saveImport};
}

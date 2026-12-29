// Only a fixed, public asset can cross the network. Chat stays in the browser.
async function loadBundle(){
  const embedded=globalThis.document?.getElementById('demoData');
  if(embedded)return JSON.parse(embedded.textContent);
  const response=await fetch(new URL('../demo.json',import.meta.url));
  if(!response.ok)throw Error('Could not load the static demo.');
  return response.json();
}
const bundle=await loadBundle();
export const examples=bundle.examples??[];

// Imports can reorder object fields. Match all typed values, including the
// study version, before offering a precomputed reading.
const key=value=>JSON.stringify(value,(_,v)=>v&&typeof v==='object'&&!Array.isArray(v)?
  Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
const readings=examples.flatMap(({file,language,comparisons})=>comparisons.map(row=>({
  ...row,language,study:key(file.book.state.pages[row.page].lesson.study)
})));
export function readingOptions(study,target){
  const id=key(study);
  return readings.filter(row=>row.target===target&&row.study===id);
}

// Only compare full phrases from the same selection-specific lists as the server.
function explanation(question,rule){
  if(!rule||typeof question!=='string'||question.length>600)return;
  let q=question.trim().toLowerCase().replace(/−/g,'-').replace(/’/g,"'")
    .replace(/[０-９（）＋－，]/g,c=>c.normalize('NFKC'))
    .replace(/[?.？。！!]$/,'').trim();
  q=q.replace(/\s+/g,/[\u4e00-\u9fff]/.test(q)?'':' ').replace(/([+-]) /g,'$1');
  for(const [key,correction] of Object.entries(rule.groups)){
    const lang=bundle.questions[key].findIndex(phrases=>phrases.includes(q));
    if(lang!==-1)return (correction?.[lang]??'')+(lang===0?rule.en:rule.zh);
  }
}

function matchesForce(rule,topic,arrow,card){
  if(card?.type!=='card'||card.id===arrow.id||typeof card.text!=='string'||!card.text.trim()||
     typeof card.detail!=='string'||!Array.isArray(arrow.points)||arrow.points.length!==4||
     !arrow.points.every(n=>Number.isFinite(n)&&Math.abs(n)<=1e6))return false;
  const match=/^Friction on a ([\d.]+) kg wooden block sliding (up|down) a 30° ramp, μₖ = ([\d.]+), g = ([\d.]+) m\/s²\.$/.exec(topic);
  if(!match)return false;
  const [,mass,motion,mu,gravity]=match;
  if(rule.motion!==motion||![mass,mu,gravity].every(s=>/^(\d{1,3}(\.\d{1,18})?|\.\d{1,18})$/.test(s))||
     !Number(mass)||!Number(gravity)||(arrow.label==='Friction'&&!Number(mu)))return false;
  // Match force_explanation's tolerance, including moved or rescaled diagrams.
  const [x,y,u,v]=arrow.points,dx=u-x,dy=v-y,length=Math.hypot(dx,dy);
  return length>0&&Math.hypot(dx/length-rule.axis[0],dy/length-rule.axis[1])<=1e-3;
}

function answerFor(rules,data){
  const selection=data?.selection;
  if(data?.board!==true||!Array.isArray(selection?.objects)||!Array.isArray(selection.selectedIds))return;
  const {objects,stepId,selectedIds,pageId,revision,requestId}=selection;
  const [object,card]=objects;
  if(!object||objects.length!==(object.type==='arrow'?2:1)||selectedIds.length!==1||selectedIds[0]!==object.id||
     ![pageId,revision,requestId,...objects.map(o=>o?.id)].every(id=>typeof id==='string'&&/^[\w.:-]{1,100}$/.test(id)))return;
  const rule=rules.find(r=>r.type===object.type&&r.stepId===stepId&&r.label===object.label&&
    (r.type==='arrow'?matchesForce(r,data.topic,object,card):
     r.expression===object.expression&&r.part===object.part));
  return explanation(data.question,rule);
}

export async function demoFetch(path,options={}){
  const {method='GET',signal}=options;
  signal?.throwIfAborted();
  if(method==='GET'){
    if(path==='/api/status')return Response.json({state:'demo',provider:'local',local_available:false,
      busy:false,providers:[],image_models:[],krea:false,imagegen:false});
    if(path==='/api/illustrations')return Response.json([]);
    if(['/art.json','/api/resources','/api/example'].includes(path))return Response.json(bundle[path]);
  }
  if(method==='POST'&&path==='/api/measure'){
    let data;
    try{data=JSON.parse(options.body);}
    catch{return Response.json({error:'Invalid comparison request.'},{status:400});}
    const row=data&&Object.keys(data).length===4&&readingOptions(data.study,data.target)
      .find(r=>r.value===data.value&&r.language===data.language);
    return row?Response.json(row.reading):
      Response.json({error:'This change is unavailable offline.'},{status:422});
  }
  if(method==='POST'&&path==='/api/chat'){
    let data;
    try{data=JSON.parse(options.body);}
    catch{return Response.json({error:'Invalid chat request.'},{status:400});}
    const answer=answerFor(bundle.answers,data);
    const headers={'Content-Type':'application/x-ndjson'};
    if(answer){
      const events=[{event:'delta',text:answer,expand:false},
        {event:'done',requestId:data.selection.requestId,result:{answer,expand:false}}];
      headers['X-Whitescroll-Source']='local';
      return new Response(events.map(e=>JSON.stringify(e)+'\n').join(''),{headers});
    }
    if(new Headers(options.headers).get('X-Whitescroll-Local-Only')==='1')
      return new Response(null,{status:204,headers});
    return Response.json({error:'Select a force arrow or equation and use its question shortcut.'},{status:422});
  }
  return Response.json({error:'This feature requires the Whitescroll server.'},{status:404});
}

// The first screen can name a lesson, as in board.html#circuit. Open it through
// the page's own controls, so saving, reuse and playback follow a normal click.
const lessons={
  friction:{shows:owner=>owner.inclineDemo,open(shelf){
    const {books,lastRamp}=shelf,ramps=books.filter(lessons.friction.shows);
    // Try ramp only appears on the algebra lesson. Elsewhere, use the library.
    if(lessons.parabola.shows(books[shelf.active]))return byId('demoSwitch').click();
    byId('library').click();
    const saved=ramps.find(owner=>owner.id===lastRamp)??ramps[0];
    if(!saved)byId('resources').click();
    document.querySelector(`#resourceLibrary [data-choice="${saved?'book'+books.indexOf(saved):'inclineDemo'}"]`).click();
  }},
  parabola:{shows:owner=>owner.state.pages.some(page=>page.lesson?.completeSquare),
    open(){byId('demoSwitch').click();}},
  circuit:{shows:owner=>owner.exampleId===circuitId(),open(){
    const samples=byId('demoSamples');
    samples.value=circuitId();
    samples.dispatchEvent(new Event('change'));
  }}
};
const byId=id=>document.getElementById(id);
const circuitId=()=>examples.find(({label})=>label==='Series circuit').file.book.state.pages[0].id;
async function openLesson({shows,open}){
  try{
    const {shelf,book}=await import('../lessons/classroom.js');
    if(shows(book()))return;
    open(shelf);
    // Opening waits for the storage lock. Give up if saving is unavailable.
    for(let wait=0;wait<1500&&!shows(book());wait+=20)await new Promise(done=>setTimeout(done,20));
  }finally{reveal();}
}
const reveal=()=>document.documentElement.removeAttribute('data-opening');
if(globalThis.document){
  const name=location.hash.slice(1);
  if(Object.hasOwn(lessons,name)){
    // Forget the name once it is read. A reload then keeps the visitor's own place.
    history.replaceState(history.state,'',location.pathname+location.search);
    // Cover the lesson that was open before, so the page never flashes it.
    document.documentElement.setAttribute('data-opening','');
    setTimeout(reveal,4000);
    // The switch appears when the whiteboard has finished starting.
    new MutationObserver((_,observer)=>{
      observer.disconnect();
      openLesson(lessons[name]);
    }).observe(byId('demoSwitch'),{attributeFilter:['hidden']});
  }
}

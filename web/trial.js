// Only the single-file trial imports this adapter. All answers come from
// the bundled lesson rules, with the same selection and stream identifiers.
const {resources,forces,algebra}=JSON.parse(document.getElementById('trialData').textContent);
function explain({topic,selection,question}){
  const target=selection?.objects[0];
  if(!target)return;
  const zh=/\p{Script=Han}/u.test(question);
  if(target.type==='formula'){
    const line=target.part==='line';
    const prompts=line?['Why this step?','这一步为什么？']:['Why this term?','这一项是什么意思？'];
    if(!prompts.includes(question)&&!(target.part==='add'&&question==='为什么要加 4？')&&
       !(target.part==='subtract'&&question==='为什么要减 4？'))return;
    return algebra[line?selection.stepId:target.part]?.[Number(zh)];
  }
  if(!['Why does it point this way?','它为什么朝这个方向？'].includes(question))return;
  const [x,y,u,v]=target.points,length=Math.hypot(u-x,v-y);
  const row=forces.find(({label,axis,motion})=>label===target.label&&
    topic.includes('sliding '+motion+' a 30°')&&Math.hypot((u-x)/length-axis[0],(v-y)/length-axis[1])<1e-3);
  return row?.answers[Number(zh)];
}

export async function trialRequest(path,options={}){
  options.signal?.throwIfAborted();
  if(Object.hasOwn(resources,path))return Response.json(resources[path]);
  if(path==='/api/chat'){
    const data=JSON.parse(options.body),answer=explain(data);
    if(answer){
      const events=[{event:'delta',text:answer,expand:false},
        {event:'done',requestId:data.selection.requestId,result:{answer,expand:false}}];
      return new Response(events.map(event=>JSON.stringify(event)+'\n').join(''),
        {headers:{'Content-Type':'application/x-ndjson','X-Whitescroll-Source':'local'}});
    }
  }
  return Response.json({error:'Offline demo · Select a force or a term and use the Why button.'},{status:400});
}

export function startTrial(){
  const $=id=>document.getElementById(id);
  const ramp=()=>{
    $('library').click();
    $('resources').click();
    document.querySelector('[data-choice="inclineDemo"]').click();
  };
  const button=$('newClass');
  button.lastChild.textContent='Try ramp';
  button.title='Start a fresh ramp demo';
  button.onclick=ramp;
  $('model').disabled=true;
  $('model').title='Offline demo · No model, account or network connection';
  let saved=false;
  try{saved=!!localStorage.getItem('whitescroll.classes.v2');}catch{/* Allow a session without storage. */}
  if(!saved)ramp();
}

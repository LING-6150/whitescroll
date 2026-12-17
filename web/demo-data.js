// Only a fixed, public asset can cross the network. Chat stays in the browser.
async function loadBundle(){
  const embedded=globalThis.document?.getElementById('demoData');
  if(embedded)return JSON.parse(embedded.textContent);
  const response=await fetch(new URL('./demo.json',import.meta.url));
  if(!response.ok)throw Error('Could not load the static demo.');
  return response.json();
}
const bundle=await loadBundle();

function language(question,object){
  if(typeof question!=='string')return;
  const q=question.trim().replace(/\s+/g,' ');
  if(object.type==='arrow'){
    if(/^Why does (it|this arrow) point (this way|in this direction)[?.]?$/i.test(q))return 'en';
    if(/^(它|这个箭头|这支箭头)为什么(朝|指向)这个方向[？?。]?$/.test(q))return 'zh';
  }else if(object.part==='line'){
    if(/^Why this step[?.]?$/i.test(q))return 'en';
    if(/^(这一步为什么|为什么这样做|这一步怎么来的|这一步是什么意思)[？?。]?$/.test(q))return 'zh';
  }else{
    if(/^Why this term[?.]?$/i.test(q))return 'en';
    if(/^(这一?项是什么意思|这一?项怎么来的|为什么这一项)[？?。]?$/.test(q))return 'zh';
    if(object.part==='add'){
      if(/^Why (do we )?add 4[?.]?$/i.test(q))return 'en';
      if(/^为什么要?加 ?4[？?。]?$/.test(q))return 'zh';
    }
    if(object.part==='subtract'){
      if(/^Why (do we )?subtract 4[?.]?$/i.test(q))return 'en';
      if(/^为什么要?减 ?4[？?。]?$/.test(q))return 'zh';
    }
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
  const lang=language(data.question,object);
  if(!lang)return;
  const rule=rules.find(r=>r.type===object.type&&r.stepId===stepId&&r.label===object.label&&
    (r.type==='arrow'?matchesForce(r,data.topic,object,card):
     r.expression===object.expression&&r.part===object.part));
  return rule?.[lang];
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

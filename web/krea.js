import {imagePreference,imageLoginReady} from './model-settings.js';

// Keep only a content ID in saved drawings. The PNG stays in the local library.
const valid = id=>/^[a-f0-9]{64}$/.test(id);
const endpoint = '/api/illustrations/';
export const imageURL = id=>valid(id)?endpoint+id+'.png':'';
export function chartRequest(text){
  return /\b(?:(?:bar|column|line|scatter)[ -]?(?:chart|graph|plot)s?|scattergrams?)\b|柱状图|条形图|折线图|散点图/i.test(text)||
    (/\b(?:charts?|bars (?:for|with|showing))\b/i.test(text)&&/\d/.test(text)&&!/\bflow[ -]chart\b/i.test(text));
}
export const engineName = engine=>engine==='codex-plan'?'Codex':engine==='imagegen'?'ImageGen':'Krea2';
let legacy=false;

// A class keeps both values for its lifetime. One-off engine changes stay in their dialog.
export function imageSelection(select){
  const engine=select.value;
  return {engine,imageModel:engine==='imagegen'?select.dataset.model:undefined};
}

export function resetImageSelection(select){
  if(select.dataset.default===undefined)return;
  select.value=select.dataset.default;
  select.onchange();
}

export function configureImages(status){
  const preference=imagePreference();
  legacy=!!status.providers&&!('imagegen' in status);
  const model=preference.model||status.image_model;
  const supported=!preference.model||status.image_models?.includes(preference.model);
  const login=imageLoginReady(status.codex_plan);
  const available={imagegen:!!status.imagegen&&supported,krea2:!!status.krea,'codex-plan':login};
  const fallback=preference.engine==='auto'?(available.imagegen?'imagegen':available.krea2?'krea2':''):preference.engine;
  const enabled=Object.values(available).some(Boolean);
  const svgOnly=document.getElementById('svgOnly');
  document.getElementById('autoArt').disabled=!enabled;
  for(const [id,note] of [['imageEngine','imageNotice'],['classImageEngine','classImageNotice']]){
    const select=document.getElementById(id);
    const current=select.closest('dialog').open?select.value:'';
    select.replaceChildren(new Option('ImageGen · OpenAI API','imagegen'),new Option('Krea2 · Local','krea2'));
    if(login||fallback==='codex-plan'||current==='codex-plan')select.add(new Option('ImageGen · ChatGPT login','codex-plan'),0);
    for(const option of select.options)option.disabled=!available[option.value];
    select.dataset.default=fallback;
    if(model)select.dataset.model=model;
    else delete select.dataset.model;
    select.disabled=!enabled;
    if(!fallback&&available['codex-plan'])select.add(new Option('Choose an image model',''),0);
    select.value=current||fallback;
    function notice(){
      const hint=document.getElementById(note);
      const ready=!!available[select.value];
      if(id==='imageEngine'){
        const chart=chartRequest(document.getElementById('imageScene').value);
        const button=document.getElementById('renderImage');
        button.disabled=!chart&&!ready;
        button.textContent=chart?'Open graph editor':'Generate';
        document.getElementById('imageToGraph').hidden=chart;
        select.disabled=chart||!enabled;
        if(chart){
          hint.textContent='Check the chart data and preview editable marks in the graph editor.';
          return;
        }
      }
      hint.textContent=select.value==='imagegen'?(ready?(model?model+' · ':'')+'OpenAI receives each scene description. API charges may apply.':''):
        select.value==='krea2'?(ready?'Images render on this computer.':'Krea2 is unavailable. Choose another model. '):'';
      if(select.value==='codex-plan')hint.textContent=ready?'Codex receives the scene through your ChatGPT login. No image API key needed.':
        'Check your ChatGPT login and image access in Model settings.';
      else if(login&&!available.imagegen)hint.textContent+=' Choose ImageGen · ChatGPT login to use your plan.';
      else if(!supported)hint.textContent+=' Choose an available image model in Model settings.';
      else if(!available.imagegen)hint.textContent+=(legacy?' Restart Whitescroll to enable ImageGen.':
        ' Sign in with ChatGPT or add a Codex API key in Model settings for ImageGen.');
      if(id==='classImageEngine'){
        const autoArt=document.getElementById('autoArt');
        select.disabled=svgOnly.checked||!enabled;
        select.setCustomValidity(!svgOnly.checked&&autoArt.checked&&enabled&&!ready?'Choose an available image model or turn off illustrations.':'');
      }
    }
    select.onchange=notice;
    if(id==='imageEngine')document.getElementById('imageScene').oninput=notice;
    else document.getElementById('autoArt').onchange=notice;
    notice();
  }
}

async function json(url,options){
  const response=await fetch(url,options);
  const answer=await response.json();
  if(!response.ok)throw Error(answer.error||'Illustration unavailable.');
  return answer;
}

export async function gallery(){
  return (await json('/api/illustrations')).filter(valid);
}

export async function generate(scene,{progress=()=>{},signal,engine='krea2',imageModel,jobId,onSubmitted}={}){
  const timeout=()=>signal?AbortSignal.any([signal,AbortSignal.timeout(20000)]):AbortSignal.timeout(20000);
  const payload=legacy&&engine==='krea2'?{scene}:{scene,engine:engine==='codex-plan'?'imagegen':engine};
  const headers={'Content-Type':'application/json'};
  if(engine==='codex-plan')headers['X-Whitescroll-Image-Auth']='codex-plan';
  if(engine==='imagegen'&&imageModel)headers['X-Whitescroll-Image-Model']=imageModel;
  // After reload, poll a submitted job instead of issuing another paid request.
  if(jobId!==undefined&&!valid(jobId))throw Error('Invalid illustration job.');
  let job=jobId?await json(endpoint+jobId,{signal:timeout()}):
    await json('/api/illustrate',{method:'POST',headers,body:JSON.stringify(payload),signal:timeout()});
  if(!valid(job.id))throw Error('Invalid illustration response.');
  if(!jobId&&['queued','rendering'].includes(job.state))onSubmitted?.(job.id);
  while(job.state==='queued'||job.state==='rendering'){
    progress(engineName(engine)+(job.state==='queued'?' queued':' rendering…'));
    await new Promise(done=>setTimeout(done,2000));
    job=await json(endpoint+job.id,{signal:timeout()});
  }
  if(job.state!=='ready')throw Error(job.error||'Image unavailable. Retry from Library → Resources.');
  return job.id;
}

export async function embeddedImage(id){
  if(!valid(id))throw Error('Unknown illustration.');
  const response=await fetch(imageURL(id));
  if(!response.ok)throw Error('An illustration is missing from the local library.');
  const blob=await response.blob();
  return new Promise((resolve,reject)=>{
    const reader=new FileReader();
    reader.onload=()=>resolve(reader.result);
    reader.onerror=()=>reject(Error('Could not embed illustration.'));
    reader.readAsDataURL(blob);
  });
}

// SVG downloads and the PNG rasterizer need self-contained images.
export async function embedImages(svg,objects){
  const ids=new Set(objects.map(o=>o.krea?.id).filter(valid));
  const images=await Promise.all([...ids].map(async id=>[imageURL(id),await embeddedImage(id)]));
  for(const [url,data] of images)svg=svg.replaceAll('href="'+url+'"','href="'+data+'"');
  return svg;
}

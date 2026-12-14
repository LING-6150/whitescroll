// Keep only a content ID in saved drawings. The PNG stays in the local library.
const valid = id=>/^[a-f0-9]{64}$/.test(id);
const endpoint = '/api/illustrations/';
export const imageURL = id=>valid(id)?endpoint+id+'.png':'';
export const chartRequest = text=>/\b(?:(?:bar|column|line|scatter)[ -]?(?:chart|graph|plot)s?|scattergrams?)\b|柱状图|条形图|折线图|散点图/i.test(text);
export const engineName = engine=>engine==='imagegen'?'ImageGen':'Krea2';
let legacy=false;

export function configureImages(status){
  legacy=!!status.krea&&!('imagegen' in status);
  const available={imagegen:!!status.imagegen,krea2:!!status.krea};
  const fallback=available.imagegen?'imagegen':available.krea2?'krea2':'';
  document.getElementById('autoArt').disabled=!fallback;
  document.getElementById('renderImage').disabled=!fallback;
  for(const [id,note] of [['imageEngine','imageNotice'],['classImageEngine','classImageNotice']]){
    const select=document.getElementById(id);
    select.replaceChildren(new Option('ImageGen · OpenAI','imagegen'),new Option('Krea2 · Local','krea2'));
    for(const option of select.options)option.disabled=!available[option.value];
    select.disabled=!fallback;
    select.value=available[select.dataset.choice]?select.dataset.choice:fallback;
    function notice(){
      document.getElementById(note).textContent=select.value==='imagegen'?
        'OpenAI receives each scene description. API charges may apply.':
        select.value==='krea2'?'Images render on this computer. Add a Codex API key in Model settings for ImageGen.':
        'Add a Codex API key in Model settings for ImageGen or enable local Krea2.';
    }
    select.onchange=()=>{select.dataset.choice=select.value;notice();};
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

export async function generate(scene,progress=()=>{},signal,engine='krea2'){
  const timeout=()=>signal?AbortSignal.any([signal,AbortSignal.timeout(20000)]):AbortSignal.timeout(20000);
  const payload=legacy&&engine==='krea2'?{scene}:{scene,engine};
  let job=await json('/api/illustrate',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify(payload),signal:timeout()});
  if(!valid(job.id))throw Error('Invalid illustration response.');
  while(job.state==='queued'||job.state==='rendering'){
    progress(engineName(engine)+(job.state==='queued'?' queued':' rendering…'));
    await new Promise(done=>setTimeout(done,2000));
    job=await json(endpoint+job.id,{signal:timeout()});
  }
  if(job.state!=='ready')throw Error(job.error||'Image unavailable. Retry from Library → Resources.');
  return job.id;
}

// SVG downloads and the PNG rasterizer need self-contained images.
export async function embedImages(svg,objects){
  const ids=new Set(objects.map(o=>o.krea?.id).filter(valid));
  const images=await Promise.all([...ids].map(async id=>{
    const url=imageURL(id),response=await fetch(url);
    if(!response.ok)throw Error('An illustration is missing from the local library.');
    const blob=await response.blob();
    return new Promise((resolve,reject)=>{
      const reader=new FileReader();
      reader.onload=()=>resolve([url,reader.result]);
      reader.onerror=()=>reject(Error('Could not embed illustration.'));
      reader.readAsDataURL(blob);
    });
  }));
  for(const [url,data] of images)svg=svg.replaceAll('href="'+url+'"','href="'+data+'"');
  return svg;
}

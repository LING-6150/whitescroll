// Keep only a content ID in saved drawings. The PNG stays in the local library.
const valid = id=>/^[a-f0-9]{64}$/.test(id);
const endpoint = '/api/illustrations/';
export const imageURL = id=>valid(id)?endpoint+id+'.png':'';

async function json(url,options){
  const response=await fetch(url,options);
  const answer=await response.json();
  if(!response.ok)throw Error(answer.error||'Krea2 is unavailable.');
  return answer;
}

export async function gallery(){
  return (await json('/api/illustrations')).filter(valid);
}

export async function generate(scene,progress=()=>{},signal){
  const timeout=()=>signal?AbortSignal.any([signal,AbortSignal.timeout(20000)]):AbortSignal.timeout(20000);
  let job=await json('/api/illustrate',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({scene}),signal:timeout()});
  if(!valid(job.id))throw Error('Invalid illustration response.');
  while(job.state==='queued'||job.state==='rendering'){
    progress(job.state==='queued'?'Krea2 queued':'Krea2 rendering…');
    await new Promise(done=>setTimeout(done,2000));
    job=await json(endpoint+job.id,{signal:timeout()});
  }
  if(job.state!=='ready')throw Error(job.error||'Image unavailable. Retry from Library.');
  return job.id;
}

// SVG downloads and the PNG rasterizer need self-contained images.
export async function embedImages(svg,objects){
  const ids=new Set(objects.map(o=>o.krea?.id).filter(valid));
  const images=await Promise.all([...ids].map(async id=>{
    const url=imageURL(id),response=await fetch(url);
    if(!response.ok)throw Error('A Krea2 image is missing from the local library.');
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

// A draft is an explicit, editable snapshot. Never change the source book,
// persist a substitute image or submit a generation request from this path.
import {privateMarks, cleanDraftPng, RECOVERY_FILE_LIMIT} from './class-file.js';
import {draftParts} from './draft-parts.js';
import {raster, decodePng, pngBlob} from './class-transfer.js';

const $=id=>document.getElementById(id);

function placeholder(object,text){
  const {krea,description,name,...rest}=object;
  return {...rest,type:'text',color:'#99421f',text};
}

async function prepare(owner,state,signal){
  const images=new Map(),missing=[],separate=[],pages=[];
  for(const [i,page] of state.pages.entries()){
    const omit=privateMarks(page.objects),objects=[];
    for(const o of page.objects){
      if(omit.has(o.id)||(!o.krea&&o.type!=='picture')){
        objects.push(o);
        continue;
      }
      const image=o.krea,local=image?.id;
      let png;
      if(local||image?.png){
        const key=local||image;
        if(!images.has(key)){
          try{
            const raw=local?await raster(local,signal):image.png;
            png=cleanDraftPng(raw);
            if(!local)await decodePng(png);
          }catch{
            signal.throwIfAborted();
            png=null;
          }
          images.set(key,png);
        }
        png=images.get(key);
      }
      if(!png){
        missing.push(i+1);
        objects.push(placeholder(o,image?.scene?'[Image pending]':'[Image unavailable]'));
      }else if(png.length>RECOVERY_FILE_LIMIT-1024){
        // One indivisible image may be larger than an entire volume.
        separate.push({png,section:i+1});
        objects.push(placeholder(o,'[See separate image '+separate.length+']'));
      }else objects.push({...o,krea:{png}});
    }
    pages.push({...page,objects});
  }
  signal.throwIfAborted();
  // A group of related images cannot be split across editable files.
  // Retain its positions and relationships and offer the PNGs separately.
  try{return {parts:draftParts(owner,{...state,pages}),missing,separate};}
  catch(error){
    if(!pages.some(p=>p.objects.some(o=>o.krea?.png)))throw error;
    const linked=pages.map((page,index)=>{
      const omit=privateMarks(page.objects);
      return {...page,objects:page.objects.map(o=>{
        if(!o.krea?.png||omit.has(o.id))return o;
        separate.push({png:o.krea.png,section:index+1});
        return placeholder(o,'[See separate image '+separate.length+']');
      })};
    });
    return {parts:draftParts(owner,{...state,pages:linked}),missing,separate};
  }
}

// Each file has its own user gesture. Do not rely on a browser allowing a
// burst of downloads or treat a download request as a confirmed disk write.
export function draftDialog(download){
  const dialog=$('draftReview'),files=$('draftFiles'),status=$('draftStatus');
  const select=$('draftSource'),refresh=$('refreshDraft'),scope=$('draftSection');
  let pending;
  function clear(){
    pending?.abort();
    files.replaceChildren();
    status.textContent='';
    select.onchange=refresh.onclick=scope.onchange=null;
    scope.replaceChildren();
    $('draftScope').hidden=true;
  }
  $('closeDraft').onclick=()=>dialog.close();
  dialog.onclose=clear;
  return (sources,currentState,revision,background)=>{
    if(dialog.open||document.querySelector('dialog[open]'))return;
    clear();
    select.replaceChildren(...sources.map((owner,i)=>new Option(owner.topic+' · '+(i?'Background class '+i:'Current class'),i)));
    $('draftChoice').hidden=sources.length===1;
    if(background&&sources.length>1)select.selectedIndex=1;
    dialog.showModal();
    async function build(){
      pending?.abort();
      pending=new AbortController();
      const {signal}=pending,owner=sources[select.selectedIndex];
      const source=currentState(owner),start=revision();
      $('draftTopic').textContent=owner.topic;
      files.replaceChildren();
      status.textContent='Checking sections and pictures…';
      refresh.disabled=true;
      const length=source?.pages.length;
      const changed=()=>!source||source!==currentState(owner)||source.pages.length!==length||start!==revision();
      try{
        if(!source)throw Error('The class changed. Close this window and try again.');
        const one=Number(scope.value);
        const input=one?{pages:[source.pages[one-1]],index:0}:source;
        const {parts,missing,separate}=await prepare(one?{...owner,draft:true}:owner,input,signal);
        if(signal.aborted||!dialog.open)return;
        const split=parts.some(part=>part.split);
        const sections=[...new Set(missing)].join(', ');
        status.textContent=[
          one?'Only section '+one+' will be saved. Other sections are not included.':
            'Includes '+length+' existing section'+(length===1?'':'s')+'. Unfinished or deleted material cannot be recreated.',
          missing.length&&'Unavailable or pending images will become text placeholders ('+missing.length+' in '+(one?'this section':'sections '+sections)+'). Retry when they are available.',
          separate.length&&'Oversized pictures are separate PNGs. Download them too.',
          parts.length>1&&'Download all '+parts.length+' parts. Each opens as a separate class. They do not rejoin automatically.',
          split&&'Large sections or long strokes were split. Lesson text may repeat across files.',
          owner.incline&&'This draft keeps lesson pages without the interactive ramp controls.'
        ].filter(Boolean).join(' ');
        function offer(label,extension,makeBlob){
          const button=document.createElement('button');
          button.className='primary';
          button.textContent=label;
          button.onclick=()=>{
            if(changed()){
              files.replaceChildren();
              status.textContent='The class changed. Refresh the draft to include the latest edits.';
              return;
            }
            download(makeBlob(),extension,owner.topic);
            button.textContent='Download again · '+label;
          };
          files.append(button);
        }
        parts.forEach(({data,first,last},i)=>{
          const number=(i+1)+' of '+parts.length;
          const label=parts.length===1?'Download draft':'Part '+number+' · Section '+first+(first===last?'':'–'+last);
          offer(label,(one?'section-'+one+'.':'')+(parts.length>1?'part-'+(i+1)+'-of-'+parts.length+'.':'')+'whitescroll-draft.json',
            ()=>new Blob([data],{type:'application/json'}));
        });
        separate.forEach(({png,section},i)=>offer('Image '+(i+1)+' · Section '+(one||section),'image-'+(i+1)+'.png',
          ()=>pngBlob(png)));
      }catch(error){
        if(signal.aborted)return;
        status.textContent='Could not prepare this draft. '+error.message+' Keep this tab open.';
        if(length>1){
          status.textContent+=' You can recover other sections individually.';
          if(!scope.options.length){
            scope.add(new Option('All sections','0'));
            source.pages.forEach((p,i)=>scope.add(new Option((i+1)+' · '+p.name,i+1)));
          }
          $('draftScope').hidden=false;
        }
      }finally{
        if(!signal.aborted)refresh.disabled=false;
      }
    }
    select.onchange=()=>{
      $('draftScope').hidden=true;
      scope.replaceChildren();
      build();
    };
    scope.onchange=refresh.onclick=build;
    build();
  };
}

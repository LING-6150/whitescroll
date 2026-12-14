import {chooseModel} from './classroom.js';

const $ = id => document.getElementById(id);
const dialog=$('modelDialog'), provider=$('provider'), model=$('apiModel'), key=$('apiKey');

export function openSettings(status,refresh){
  let providers=status.providers;
  provider.replaceChildren(new Option(status.local_available?'Qwen · Local':'Off · No local model','local'));
  for(const [id,spec] of Object.entries(providers)){
    provider.add(new Option(id==='codex'?'Codex · OpenAI':spec.name,id));
  }
  provider.value=status.provider;

  function showProvider(){
    const spec=providers[provider.value];
    $('modelError').hidden=true;
    $('apiFields').hidden=!spec;
    key.disabled=model.disabled=!spec;
    key.value='';
    if(!spec){
      $('modelNotice').textContent=status.local_available?
        'Qwen processes prompts on this computer. No API key is needed.':
        'Text generation will be off. Start Whitescroll with a local Qwen model to use offline generation.';
      return;
    }
    model.value=provider.value===status.provider?status.model:spec.model;
    const session=spec.key_source==='session';
    $('forgetKey').hidden=!session;
    key.required=!spec.key_source;
    key.placeholder=session?'Using session key':spec.key_source?'Using '+spec.key_source:'Enter '+spec.env;
    $('keyHelp').textContent='Keys entered here stay in server memory until removed or restarted. '+
      'For future sessions, set '+spec.env+' before launch.';
    $('modelNotice').textContent=(provider.value==='codex'?'OpenAI':spec.name)+
      ' will receive your prompts, relevant board text and recent chat. API charges may apply. Krea2 stays local.';
  }
  async function updateKey(value){
    const response=await fetch('/api/model-settings',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({provider:provider.value,key:value})});
    const result=await response.json();
    if(!response.ok)throw Error(result.error);
    providers=result.providers;
  }
  async function run(action){
    $('modelError').hidden=true;
    const controls=dialog.querySelectorAll('button,select,input');
    const enabled=[...controls].filter(el=>!el.disabled);
    enabled.forEach(el=>el.disabled=true);
    dialog.oncancel=e=>e.preventDefault();
    try{await action();}
    catch(error){
      $('modelError').textContent=error.message;
      $('modelError').hidden=false;
    }finally{
      enabled.forEach(el=>el.disabled=false);
      dialog.oncancel=null;
    }
  }
  provider.onchange=showProvider;
  $('resetModel').onclick=()=>{model.value=providers[provider.value].model;model.focus();};
  $('forgetKey').onclick=()=>run(async()=>{
    await updateKey(null);
    showProvider();
    await refresh();
  });
  $('cancelModel').onclick=()=>dialog.close();
  dialog.onclose=()=>{key.value='';};
  $('modelForm').onsubmit=e=>{
    e.preventDefault();
    run(async()=>{
      const id=provider.value, modelId=model.value.trim();
      if(id!=='local'){
        if(!/^[a-z0-9][a-z0-9._:-]{0,127}$/i.test(modelId))throw Error('Enter a model ID, without a URL or spaces.');
        if(key.value)await updateKey(key.value.trim());
      }
      chooseModel(id,id==='local'?null:modelId);
      await refresh();
      dialog.close();
    });
  };
  showProvider();
  dialog.showModal();
}

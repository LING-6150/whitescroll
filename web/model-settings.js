import {chooseModel} from './classroom.js';

const $ = id => document.getElementById(id);
const dialog=$('modelDialog'), provider=$('provider'), model=$('apiModel'), key=$('apiKey');
const custom=$('customModel'), usage=$('modelUsage');
const remember=$('rememberKey'), password=$('masterPassword'), confirmPassword=$('confirmPassword');

function element(tag,text){
  const node=document.createElement(tag);
  node.textContent=text;
  return node;
}

function usageRow(title,value){
  const row=element('div','');
  row.className='usageRow';
  row.append(element('span',title),element('strong',value));
  usage.append(row);
}

function renderUsage({account,requests}){
  usage.replaceChildren();
  if(account?.state==='signed_in'){
    usage.append(element('h3','Codex usage'));
    const labels=new Map([[300,'5-hour'],[10080,'Weekly']]);
    for(const {minutes} of account.windows){
      if(!labels.has(minutes))labels.set(minutes,minutes%60?minutes+' min':minutes/60+'-hour');
    }
    for(const [minutes,label] of labels){
      const limit=account.windows.find(w=>w.minutes===minutes);
      usageRow(label,limit?limit.used+'% used':'Not reported');
      if(!limit)continue;
      const meter=document.createElement('progress');
      meter.max=100;
      meter.value=limit.used;
      meter.setAttribute('aria-label',label+' usage');
      usage.append(meter);
      if(limit.resets_at){
        const reset=new Date(limit.resets_at*1000);
        usage.append(element('small','Resets '+reset.toLocaleString(undefined,
          {weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})));
      }
    }
    usage.append(element('p','Signed-in Codex plan. Whitescroll uses your API key separately.'));
  }else if(account?.state==='unavailable'){
    usage.append(element('p','Could not read Codex usage.'));
  }
  if(requests){
    usage.append(element('h3','API requests'));
    usageRow('Last 5 hours',requests.five_hour.toLocaleString());
    usageRow('Last 7 days',requests.weekly.toLocaleString());
    usage.append(element('p','Whitescroll requests with this key since startup or a key change.'));
  }
  usage.hidden=!usage.childElementCount;
}

export function openSettings(status,refresh){
  let providers=status.providers, tokenState=status.token_state, action='';
  let choices=[],usageRequest,timer;
  provider.replaceChildren(new Option(status.local_available?'Qwen · Local':'Off · No local model','local'));
  for(const [id,spec] of Object.entries(providers)){
    provider.add(new Option(id==='codex'?'Codex · OpenAI':spec.name,id));
  }
  provider.value=status.provider;

  function stopUsage(){
    usageRequest?.abort();
    clearTimeout(timer);
    usage.replaceChildren();
    usage.hidden=true;
  }
  async function loadUsage(){
    const id=provider.value;
    if(id!=='codex'&&!providers[id]?.key_source)return;
    const {signal}=usageRequest=new AbortController();
    if(usage.hidden){
      usage.hidden=false;
      usage.append(element('p','Checking usage…'));
    }
    try{
      const response=await fetch('/api/model-usage',{headers:{'X-Whitescroll-Provider':id},signal});
      if(!response.ok)throw Error();
      const result=await response.json();
      if(signal.aborted)return;
      renderUsage(result);
      if(!usage.hidden){
        const resets=(result.account?.windows||[]).filter(w=>w.resets_at).map(w=>w.resets_at*1000-Date.now());
        timer=setTimeout(loadUsage,Math.max(1000,Math.min(60000,...resets)));
      }
    }catch{
      if(!signal.aborted)usage.replaceChildren(element('p','Usage is unavailable right now.'));
    }
  }

  function showModel(){
    const id=choices[model.value]||'Custom ID';
    $('modelValue').value=id;
    model.setAttribute('aria-valuetext',id);
    custom.hidden=custom.disabled=Number(model.value)!==choices.length;
    $('modelError').hidden=true;
  }

  function clearSecrets(){
    key.value=password.value=confirmPassword.value='';
    remember.checked=false;
  }

  function tokenAction(next){
    action=next;
    const spec=providers[provider.value], saving=action==='save', managing=action==='unlock'||action==='remove';
    const creating=saving&&tokenState==='empty';
    $('modelError').hidden=true;
    $('saveModel').textContent=({unlock:'Unlock',remove:'Remove key'})[action]||'Apply';
    $('saveModel').classList.toggle('removing',action==='remove');
    password.value=confirmPassword.value='';
    $('passwordFields').hidden=password.disabled=!action;
    $('confirmFields').hidden=confirmPassword.disabled=!creating;
    if(!spec)return;
    if(managing)key.value='';
    key.disabled=managing;
    key.required=saving||!spec.key_source;
    $('forgetKey').hidden=!!action||spec.key_source!=='session';
    $('removeKey').hidden=!!action||!spec.saved||spec.key_source==='session';
    $('tokenOptions').hidden=managing||!tokenState||tokenState==='disabled';
    $('toggleLock').hidden=saving||tokenState==='empty';
    $('toggleLock').textContent=tokenState==='locked'?'Unlock saved keys':'Lock saved keys';
    if(!tokenState){
      $('keyHelp').textContent='Restart Whitescroll to enable encrypted storage. New keys last for this session.';
    }else if(spec.key_source&&!['session','api-tokens.json'].includes(spec.key_source)){
      $('keyHelp').textContent=spec.key_source+' takes priority over saved keys.';
    }else{
      $('keyHelp').textContent='Remembered keys use AES-256-GCM in api-tokens.json. Other keys entered here last for this session.';
    }
    if(!action)return;
    $('masterLabel').textContent=creating?'Create a master password':'Master password';
    password.autocomplete=creating?'new-password':'off';
    $('passwordHelp').textContent=creating?
      'Use at least 12 characters. This password protects all saved keys and cannot be recovered.':
      action==='remove'?'Enter your password to delete the saved '+spec.name+' key.':
      saving?'This saves the new key and unlocks all saved keys on this server.':
      'All saved keys will be available to this server until you lock them or restart.';
    if(managing||key.value)password.focus();
    else key.focus();
  }

  function showProvider(){
    stopUsage();
    const spec=providers[provider.value];
    $('modelError').hidden=true;
    $('apiFields').hidden=!spec;
    key.disabled=model.disabled=!spec;
    clearSecrets();
    tokenAction('');
    custom.hidden=custom.disabled=true;
    custom.value='';
    if(!spec){
      $('modelNotice').textContent=status.local_available?
        'Qwen processes prompts on this computer. No API key is needed.':
        'Text generation will be off. Start Whitescroll with a local Qwen model to use offline generation.';
      return;
    }
    choices=[...new Set([spec.model,...(spec.choices||[])])];
    const selected=provider.value===status.provider?status.model:spec.model;
    model.max=choices.length;
    model.value=choices.includes(selected)?choices.indexOf(selected):choices.length;
    if(!choices.includes(selected))custom.value=selected;
    $('modelStops').replaceChildren(...[...choices,'Custom ID'].map((id,i)=>new Option(id,i)));
    showModel();
    const session=spec.key_source==='session';
    key.placeholder=session?'Using session key':spec.key_source?'Using '+spec.key_source:'Enter '+spec.env;
    $('modelNotice').textContent=(provider.value==='codex'?'OpenAI':spec.name)+
      ' will receive your prompts, relevant board text and recent chat. API charges may apply. Krea2 stays local.';
    loadUsage();
  }
  async function updateKey(payload){
    const response=await fetch('/api/model-settings',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(payload)});
    const result=await response.json();
    if(!response.ok)throw Error(result.error);
    providers=result.providers;
    tokenState=result.token_state;
  }
  async function changeKeys(payload){
    await updateKey(payload);
    showProvider();
    await refresh();
  }
  async function run(action){
    $('modelError').hidden=true;
    const controls=dialog.querySelectorAll('button,select');
    controls.forEach(el=>el.disabled=true);
    remember.disabled=password.readOnly=confirmPassword.readOnly=key.readOnly=custom.readOnly=model.disabled=true;
    dialog.oncancel=e=>e.preventDefault();
    try{await action();}
    catch(error){
      $('modelError').textContent=error.message;
      $('modelError').hidden=false;
      $('modelError').scrollIntoView({block:'center'});
    }finally{
      controls.forEach(el=>el.disabled=false);
      remember.disabled=password.readOnly=confirmPassword.readOnly=key.readOnly=custom.readOnly=false;
      model.disabled=provider.value==='local';
      dialog.oncancel=null;
    }
  }
  provider.onchange=showProvider;
  $('modelForm').oninput=()=>{$('modelError').hidden=true;};
  model.oninput=showModel;
  $('resetModel').onclick=()=>{model.value=0;showModel();model.focus();};
  $('useCustom').onclick=()=>{model.value=model.max;showModel();custom.focus();};
  remember.onchange=()=>tokenAction(remember.checked?'save':'');
  $('toggleLock').onclick=()=>tokenState==='locked'?tokenAction('unlock'):run(()=>changeKeys({action:'lock'}));
  $('removeKey').onclick=()=>tokenAction('remove');
  $('forgetKey').onclick=()=>run(()=>changeKeys({provider:provider.value,key:null}));
  $('cancelModel').onclick=()=>dialog.close();
  dialog.onclose=()=>{clearSecrets();stopUsage();};
  $('modelForm').onsubmit=e=>{
    e.preventDefault();
    run(async()=>{
      const id=provider.value, modelId=choices[model.value]||custom.value.trim();
      if(id!=='local'){
        if(action==='unlock')return changeKeys({action,password:password.value});
        if(action==='remove')return changeKeys({action,provider:id,password:password.value});
        if(!/^[a-z0-9][a-z0-9._:-]{0,127}$/i.test(modelId))throw Error('Enter a model ID, without a URL or spaces.');
        if(action==='save'){
          if(tokenState==='empty'&&password.value!==confirmPassword.value)throw Error('Master passwords do not match.');
          await updateKey({action,provider:id,key:key.value.trim(),password:password.value});
        }else if(key.value)await updateKey({provider:id,key:key.value.trim()});
      }
      chooseModel(id,id==='local'?null:modelId);
      await refresh();
      dialog.close();
    });
  };
  showProvider();
  dialog.showModal();
}

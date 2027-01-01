import {apiFetch, demo} from '../shared/runtime.js';
// Remember applied IDs only. New tabs inherit them, open tabs keep their own choices.
const textKey='whitescroll.model',pictureKey='whitescroll.image';
const validModelId=id=>typeof id==='string'&&/^[a-z0-9][a-z0-9._:-]{0,127}$/i.test(id);

function readChoice(store,key){
  try{
    const saved=JSON.parse(window[store].getItem(key));
    if(key===pictureKey){
      if(['auto','krea2','codex-plan'].includes(saved?.engine))return {engine:saved.engine};
      if(saved?.engine==='imagegen'&&validModelId(saved.model))return {engine:'imagegen',model:saved.model};
    }else{
      if(saved?.provider==='local')return {provider:'local',model:null};
      if(['kimi','minimax','deepseek','claude','codex','gemini','codex-plan'].includes(saved?.provider)
         &&validModelId(saved.model))return {provider:saved.provider,model:saved.model};
    }
  }catch{}
}

function rememberChoice(key,choice){
  const value=JSON.stringify(choice);
  try{sessionStorage.setItem(key,value);}catch{}
  try{
    localStorage.setItem(key,value);
    if(choice.model)localStorage.setItem(key+'.'+(choice.provider||choice.engine),choice.model);
  }catch{}
}

function restoreChoice(key){
  const tab=readChoice('sessionStorage',key),last=readChoice('localStorage',key);
  if(tab&&!last)rememberChoice(key,tab); // Migrate the previous per-tab format.
  if(!tab&&last)try{sessionStorage.setItem(key,JSON.stringify(last));}catch{}
  return tab||last;
}

function lastModel(key,id){
  try{
    const model=localStorage.getItem(key+'.'+id);
    if(validModelId(model))return model;
  }catch{}
}

let selection=demo?null:restoreChoice(textKey),picture=(!demo&&restoreChoice(pictureKey))||{engine:'auto'};
export function imagePreference(){
  return {...picture};
}
export const imageLoginReady=plan=>plan?.state==='signed_in'&&plan.imagegen===true;
export function imageLoginLabel(plan){
  if(!plan)return 'Checking local ChatGPT login…';
  if(imageLoginReady(plan))return 'ChatGPT signed in · ImageGen available';
  return ({signed_out:'ChatGPT signed out',signed_in:'ChatGPT signed in · No image access',
    not_installed:'Codex is not installed'})[plan.state]||'Could not check the ChatGPT login';
}
const modelChanges=new EventTarget();
export function onModelChange(listener){
  modelChanges.addEventListener('change',listener);
}
export function chooseModel(provider,model,remember=true){
  const changed=provider!==selection?.provider||model!==selection?.model;
  selection={provider,model};
  if(remember)rememberChoice(textKey,selection);
  if(changed)modelChanges.dispatchEvent(new Event('change'));
}
export function modelHeaders(){
  if(!selection)return {};
  const headers={'X-Whitescroll-Provider':selection.provider};
  if(selection.provider!=='local'&&selection.model)headers['X-Whitescroll-Model']=selection.model;
  return headers;
}

const $ = id => document.getElementById(id);
const dialog=$('modelDialog'), provider=$('provider'), model=$('apiModel'), key=$('apiKey');
const custom=$('customModel'), usage=$('modelUsage');
const imageProvider=$('imageProvider'),imageModel=$('imageModel'),imageKey=$('imageApiKey');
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

function renderUsage({account,requests},name){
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
    usage.append(element('p','Signed-in Codex plan. API key usage is separate.'));
  }else if(account?.state==='unavailable'){
    usage.append(element('p','Could not read Codex usage.'));
  }
  if(requests){
    usage.append(element('h3',name+' API requests'));
    usageRow('Last 5 hours',requests.five_hour.toLocaleString());
    usageRow('Last 7 days',requests.weekly.toLocaleString());
    usage.append(element('p','Whitescroll requests with this key since startup or a key change.'));
  }
  usage.hidden=!usage.childElementCount;
}

async function planRequest(action,id){
  const response=await apiFetch('/api/coding-plans',{method:'POST',headers:{
    'Content-Type':'application/json','X-Whitescroll-Settings':'1'},body:JSON.stringify({action,id})});
  const result=await response.json();
  if(!response.ok)throw Error(result.error||'Could not check coding plans.');
  return result;
}

export function openSettings(status,refresh,loginCheck){
  let providers=status.providers, tokenState=status.token_state, action='',removeProvider;
  let choices=[],usageRequest,timer,listRequest,edited=false;
  const listStatus=$('modelListStatus');
  provider.replaceChildren(new Option(status.local_available?'Qwen · Local':'Off · No local model','local'));
  for(const [id,spec] of Object.entries(providers)){
    provider.add(new Option(id==='codex'?'Codex · OpenAI':spec.name,id));
  }
  let plan=status.codex_plan,attempt,loginTimer,closed=false;
  const planOption=new Option('Codex · ChatGPT plan','codex-plan');
  const planImage=imageProvider.querySelector('[value="codex-plan"]');
  const loginLink=$('authorizePlan');
  $('providerSites').open=false;
  $('otherClients').hidden=true;
  function planStatus(message){
    $('planStatus').textContent=message;
    $('planStatus').hidden=!message;
  }
  function loginControls(busy=false){
    const supported='codex_plan' in status;
    $('findPlans').hidden=busy||!supported;
    $('checkImageLogin').hidden=busy||!supported;
    $('loginCodex').hidden=busy||!supported||plan?.state==='signed_in'||plan?.state==='not_installed';
    $('cancelLogin').hidden=loginLink.hidden=!attempt;
    if(!attempt)loginLink.removeAttribute('href');
  }
  function showImageLogin(){
    const ready=imageLoginReady(plan);
    const selected=imageProvider.value==='codex-plan';
    planImage.disabled=!ready;
    planImage.hidden=!ready&&!selected;
    $('imageLogin').hidden=!('codex_plan' in status);
    $('imageLogin').classList.toggle('ready',ready);
    $('imageLoginStatus').textContent=imageLoginLabel(plan);
    $('planImages').hidden=!ready||selected;
  }
  function showPlan(){
    const signed=plan?.state==='signed_in',text=signed&&!!plan.models?.length;
    if(text||status.provider==='codex-plan'||provider.value==='codex-plan'){
      if(!planOption.parentElement)provider.add(planOption);
      planOption.disabled=!text;
    }else planOption.remove();
    showImageLogin();
    $('usePlan').hidden=!text;
    $('planText').hidden=!text;
    loginControls();
    planStatus(!('codex_plan' in status)?'Restart Whitescroll to connect a coding plan.':
      signed?'Codex is signed in with ChatGPT. '+(text?plan.models.length+
        (plan.models.length===1?' instruction model available.':' instruction models available.'):'No instruction models available.'):
      ({not_installed:'Install the Codex CLI or its VS Code extension to sign in with ChatGPT.',
        signed_out:'Codex is installed. Sign in with ChatGPT to use your coding plan.',
        unavailable:'Could not check Codex. Check the CLI installation and try again.'})[plan?.state]||'');
  }
  const selectedImage=imagePreference();
  imageProvider.value=selectedImage.engine;
  showPlan();
  provider.value=status.provider;
  const imageModels=status.image_models||[];
  imageProvider.querySelector('[value="imagegen"]').disabled=!('imagegen' in status);
  imageProvider.querySelector('[value="krea2"]').disabled=!status.krea;
  imageModel.replaceChildren(...imageModels.map(id=>new Option(id,id)));
  const lastImage=selectedImage.model||lastModel(pictureKey,'imagegen');
  if(imageModels.includes(lastImage))imageModel.value=lastImage;
  const needsImageKey=()=>imageProvider.value==='imagegen'&&provider.value!=='codex';
  const usingPlan=()=>provider.value==='codex-plan';

  async function searchPlans(){
    loginCheck=null;
    loginControls(true);
    planStatus('Checking installed coding clients…');
    $('imageLoginStatus').textContent='Checking local ChatGPT login…';
    $('otherClients').hidden=true;
    try{
      const result=await planRequest('search');
      if(closed)return;
      plan=result.codex;
      showPlan();
      const other=[];
      for(const [id,state] of Object.entries(result.clients)){
        if(state!=='not_installed')other.push(providers[id].name+(state==='signed_in'?' signed in':
          state==='installed'?' installed':' unavailable'));
      }
      $('otherClients').textContent=other.length?other.join(' · ')+'. These providers use API keys here.':'';
      $('otherClients').hidden=!other.length;
      if(usingPlan())showProvider(true);
      else if(provider.value==='codex'||imageProvider.value==='codex-plan'){stopUsage();loadUsage();}
    }catch(error){
      if(!closed){loginControls();showImageLogin();planStatus(error.message);}
    }
  }
  function cancelLogin(){
    clearTimeout(loginTimer);
    if(attempt)planRequest('cancel',attempt).catch(()=>{});
    attempt=null;
    loginControls();
  }
  async function signIn(id){
    try{
      const result=await planRequest(id?'poll':'login',id);
      if(closed||id&&id!==attempt){
        if(!id&&result.state==='pending')planRequest('cancel',result.id).catch(()=>{});
        return;
      }
      if(result.state==='pending'){
        if(!id){
          attempt=result.id;
          loginLink.href=result.url;
          loginControls(true);
          planStatus('Continue to ChatGPT in a new tab. Whitescroll will check when sign-in finishes.');
        }
        loginTimer=setTimeout(()=>signIn(attempt),1600);
      }else{
        attempt=null;
        loginControls();
        if(result.state==='signed_in')await searchPlans();
        else planStatus('Sign-in ended. Check the Codex CLI and try again.');
      }
    }catch(error){
      if(!closed){cancelLogin();planStatus(error.message);}
    }
  }
  $('findPlans').onclick=$('checkImageLogin').onclick=searchPlans;
  $('loginCodex').onclick=()=>{
    loginCheck=null;
    loginControls(true);
    planStatus('Starting Codex sign-in…');
    signIn();
  };
  $('cancelLogin').onclick=()=>{cancelLogin();planStatus('Sign-in cancelled.');};
  $('planText').onclick=()=>{provider.value='codex-plan';showProvider();};
  $('planImages').onclick=()=>{imageProvider.value='codex-plan';showRoles();};

  function stopUsage(){
    usageRequest?.abort();
    clearTimeout(timer);
    usage.replaceChildren();
    usage.hidden=true;
  }
  async function loadUsage(){
    const id=provider.value;
    const planImages=imageProvider.value==='codex-plan';
    const codex=usingPlan()||planImages||id==='codex'||(id==='local'&&needsImageKey());
    const api=id!=='codex'&&providers[id]?.key_source;
    if(!codex&&!api)return;
    const {signal}=usageRequest=new AbortController();
    if(usage.hidden){
      usage.hidden=false;
      usage.append(element('p','Checking usage…'));
    }
    async function readUsage(providerId){
      const response=await apiFetch('/api/model-usage',{headers:{'X-Whitescroll-Provider':providerId},signal});
      if(!response.ok)throw Error();
      return response.json();
    }
    try{
      const [openai,instructions]=await Promise.all([codex&&readUsage('codex'),api&&readUsage(id)]);
      if(signal.aborted)return;
      const account=openai?.account;
      const requests=api?instructions.requests:
        (id==='codex'||imageProvider.value==='imagegen')?openai?.requests:null;
      renderUsage({account,requests},api?providers[id].name:'OpenAI');
      if(!usage.hidden){
        const resets=(account?.windows||[]).filter(w=>w.resets_at).map(w=>w.resets_at*1000-Date.now());
        timer=setTimeout(loadUsage,Math.max(1000,Math.min(60000,...resets)));
      }
    }catch{
      if(!signal.aborted)usage.replaceChildren(element('p','Usage is unavailable right now.'));
    }
  }

  function showModel(){
    const id=choices[model.value]||custom.value.trim()||'Custom ID';
    $('modelValue').value=id;
    model.setAttribute('aria-valuetext',id);
    custom.hidden=custom.disabled=usingPlan()||Number(model.value)!==choices.length;
  }

  function clearSecrets(){
    key.value=imageKey.value=password.value=confirmPassword.value='';
    remember.checked=false;
  }

  function credentials(){
    const entries=[];
    if(providers[provider.value])entries.push({id:provider.value,field:key,forget:'forgetKey',remove:'removeKey'});
    if(needsImageKey())entries.push({id:'codex',field:imageKey,forget:'forgetImageKey',remove:'removeImageKey'});
    return entries;
  }

  function tokenAction(next,removeId){
    action=next;
    removeProvider=removeId;
    const entries=credentials(),saving=action==='save', managing=action==='unlock'||action==='remove';
    const creating=saving&&tokenState==='empty';
    $('modelError').hidden=true;
    $('saveModel').textContent=({unlock:'Unlock',remove:'Remove key'})[action]||'Apply';
    $('saveModel').classList.toggle('removing',action==='remove');
    password.value=confirmPassword.value='';
    $('passwordFields').hidden=password.disabled=!action;
    $('confirmFields').hidden=confirmPassword.disabled=!creating;
    $('keyFields').hidden=!entries.length;
    $('instructionCredentials').hidden=key.disabled=!providers[provider.value];
    $('imageCredentials').hidden=imageKey.disabled=!needsImageKey();
    if(!entries.length)return;
    const env=[];
    for(const {id,field,forget,remove} of entries){
      const spec=providers[id],source=spec.key_source;
      if(managing)field.value='';
      field.disabled=managing;
      const changed=field===key?id!==status.provider:selectedImage.engine!=='imagegen';
      field.required=(saving&&entries.length===1)||(!source&&changed);
      field.placeholder=source==='session'?'Using session key':source?'Using '+source:'Enter '+spec.env;
      $(forget).hidden=!!action||source!=='session';
      $(remove).hidden=!!action||!spec.saved||source==='session';
      if(source&&!['session','api-tokens.json'].includes(source))env.push(source);
    }
    $('tokenOptions').hidden=managing||!tokenState||tokenState==='disabled';
    $('toggleLock').hidden=saving||tokenState==='empty';
    $('toggleLock').textContent=tokenState==='locked'?'Unlock saved keys':'Lock saved keys';
    if(tokenState==='disabled'){
      $('keyHelp').textContent='Keys entered here last for this server session.';
    }else if(!tokenState){
      $('keyHelp').textContent='Restart Whitescroll to enable encrypted storage. New keys last for this session.';
    }else if(env.length){
      $('keyHelp').textContent='Environment settings take priority over saved keys ('+env.join(', ')+').';
    }else{
      $('keyHelp').textContent='Remembered keys use AES-256-GCM in api-tokens.json. Other keys entered here last for this session.';
    }
    if(!action)return;
    $('masterLabel').textContent=creating?'Create a master password':'Master password';
    password.autocomplete=creating?'new-password':'off';
    $('passwordHelp').textContent=creating?
      'Use at least 12 characters. This password protects all saved keys and cannot be recovered.':
      action==='remove'?'Enter your password to delete the saved '+providers[removeProvider].name+' key.':
      saving?'This saves the entered keys and unlocks all saved keys on this server.':
      'All saved keys will be available to this server until you lock them or restart.';
    if(managing||entries.some(entry=>entry.field.value))password.focus();
    else entries[0].field.focus();
  }

  function showRoles(){
    stopUsage();
    showImageLogin();
    const spec=providers[provider.value];
    const engine=imageProvider.value,shared=provider.value==='codex';
    const auto=engine==='auto';
    const hosted=engine==='imagegen'||(auto&&'imagegen' in status&&!!providers.codex.key_source);
    $('imageModelFields').hidden=engine!=='imagegen'||!imageModels.length;
    $('imageHelp').textContent=engine==='codex-plan'?'Uses your ChatGPT plan through Codex. No image API key needed.':auto?
      'Uses ImageGen with an OpenAI key. Otherwise, images render locally with Krea2.':
      hosted?(shared?'Uses the same OpenAI key as Codex.':'Uses your OpenAI API key independently of the instruction model.'):
      'Krea2 renders images on this computer.';
    if(!('imagegen' in status))$('imageHelp').textContent='Restart Whitescroll to enable ImageGen.';
    else if(!imageModels.length&&hosted)$('imageHelp').textContent='Restart Whitescroll to choose an ImageGen model ID.';
    if(!needsImageKey())imageKey.value='';
    remember.checked=false;
    tokenAction('');
    if(spec)document.querySelector('label[for="apiKey"]').textContent=(shared?'OpenAI':spec.name)+' API key';
    const text=usingPlan()&&engine==='codex-plan'?'Codex receives prompts, class context and illustration scenes through your ChatGPT plan.':
      usingPlan()?'Codex receives prompts and class context through your ChatGPT plan.':
      spec?(shared?'OpenAI':spec.name)+' receives your prompts, relevant board text and recent chat.':
      status.local_available?'Qwen processes instructions on this computer.':'Start a local Qwen model to use offline instructions.';
    $('modelNotice').textContent=text+(engine==='codex-plan'&&!usingPlan()?' Codex receives illustration scenes.':
      hosted?' OpenAI receives illustration scenes.':'')+
      (spec||hosted?' API charges may apply.':'');
    loadUsage();
  }

  function setChoices(ids,selected,keepCustom=false){
    choices=ids;
    if(usingPlan()&&!choices.includes(selected))selected=choices[0];
    const index=keepCustom?-1:choices.indexOf(selected);
    $('useCustom').hidden=usingPlan();
    model.max=choices.length-(usingPlan()?1:0);
    model.value=index<0?choices.length:index;
    if(index<0&&!keepCustom)custom.value=selected;
    const stops=usingPlan()?choices:[...choices,'Custom ID'];
    $('modelStops').replaceChildren(...stops.map((id,i)=>new Option(id,i)));
    showModel();
  }
  async function loadChoices(id,remembered){
    const {signal}=listRequest=new AbortController();
    listStatus.hidden=false;
    listStatus.textContent='Checking available models…';
    try{
      const response=await apiFetch('/api/model-choices',{signal,headers:{
        'X-Whitescroll-Provider':id,'X-Whitescroll-Settings':'1'}});
      const result=await response.json();
      if(signal.aborted||closed)return;
      if(!response.ok)throw Error(result.error);
      const ids=result.choices;
      if(!Array.isArray(ids)||!ids.length||!ids.every(validModelId))throw Error('No models returned.');
      // The slider may have moved or the user may be typing while the request was in flight.
      const selected=choices[model.value]??custom.value;
      const keepCustom=edited&&!custom.hidden;
      const preserve=edited||remembered||ids.includes(selected);
      setChoices(ids,preserve?selected:ids[0],keepCustom);
      listStatus.textContent=ids.length+(ids.length===1?' model':' models')+' listed by '+providers[id].name+'.';
    }catch(error){
      if(!signal.aborted&&!closed)listStatus.textContent=(error.message||'Could not load models.')+' Using presets.';
    }
  }
  function showProvider(keepSelection=false){
    listRequest?.abort();
    listStatus.hidden=true;
    listStatus.textContent='';
    const id=provider.value;
    const planModels=plan?.models||[];
    const spec=usingPlan()?(planModels.length?{model:planModels[0],choices:planModels}:null):providers[id];
    const remembered=keepSelection?(choices[model.value]??custom.value):
      id===status.provider?status.model:lastModel(textKey,id);
    edited=keepSelection&&edited;
    $('apiFields').hidden=model.disabled=!spec;
    key.value='';
    showRoles();
    if(!keepSelection)custom.value='';
    const keepCustom=edited&&!custom.hidden;
    custom.hidden=custom.disabled=true;
    if(!spec)return;
    setChoices([...new Set([spec.model,...(spec.choices||[])])],remembered??spec.model,keepCustom);
    if(spec.key_source&&spec.discovery)loadChoices(id,remembered);
  }
  async function updateKey(payload){
    const response=await apiFetch('/api/model-settings',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(payload)});
    const result=await response.json();
    if(!response.ok)throw Error(result.error);
    providers=result.providers;
    tokenState=result.token_state;
  }
  async function changeKeys(payload){
    await updateKey(payload);
    clearSecrets();
    showProvider(true);
    await refresh();
  }
  async function run(action){
    $('modelError').hidden=true;
    const controls=dialog.querySelectorAll('button,select');
    controls.forEach(el=>el.disabled=true);
    remember.disabled=password.readOnly=confirmPassword.readOnly=key.readOnly=imageKey.readOnly=custom.readOnly=model.disabled=true;
    dialog.oncancel=e=>e.preventDefault();
    try{await action();}
    catch(error){
      $('modelError').textContent=error.message;
      $('modelError').hidden=false;
      $('modelError').scrollIntoView({block:'center'});
    }finally{
      controls.forEach(el=>el.disabled=false);
      remember.disabled=password.readOnly=confirmPassword.readOnly=key.readOnly=imageKey.readOnly=custom.readOnly=false;
      model.disabled=provider.value==='local';
      dialog.oncancel=null;
    }
  }
  provider.onchange=()=>showProvider();
  imageProvider.onchange=showRoles;
  $('modelForm').oninput=()=>{$('modelError').hidden=true;};
  function editModel(){edited=true;showModel();$('modelError').hidden=true;}
  model.oninput=custom.oninput=editModel;
  $('resetModel').onclick=()=>{model.value=0;editModel();model.focus();};
  $('useCustom').onclick=()=>{model.value=model.max;editModel();custom.focus();};
  remember.onchange=()=>tokenAction(remember.checked?'save':'');
  $('toggleLock').onclick=()=>tokenState==='locked'?tokenAction('unlock'):run(()=>changeKeys({action:'lock'}));
  $('removeKey').onclick=()=>tokenAction('remove',provider.value);
  $('removeImageKey').onclick=()=>tokenAction('remove','codex');
  $('forgetKey').onclick=()=>run(()=>changeKeys({provider:provider.value,key:null}));
  $('forgetImageKey').onclick=()=>run(()=>changeKeys({provider:'codex',key:null}));
  $('cancelModel').onclick=()=>dialog.close();
  dialog.onclose=()=>{closed=true;listRequest?.abort();cancelLogin();clearSecrets();stopUsage();};
  $('modelForm').onsubmit=e=>{
    e.preventDefault();
    run(async()=>{
      const id=provider.value, modelId=choices[model.value]||custom.value.trim();
      if(action==='unlock')return changeKeys({action,password:password.value});
      if(action==='remove')return changeKeys({action,provider:removeProvider,password:password.value});
      if(usingPlan()&&!plan?.models?.includes(modelId))throw Error('Find local logins and select an available Codex plan.');
      if(imageProvider.value==='codex-plan'&&!imageLoginReady(plan))
        throw Error('Check your ChatGPT login and image access under Image model.');
      if(id!=='local'&&!validModelId(modelId))
        throw Error('Enter a model ID, without a URL or spaces.');
      const updates=credentials().filter(({field})=>field.value).map(({id,field})=>({provider:id,key:field.value.trim()}));
      if(updates.some(entry=>!/^[!-~]+$/.test(entry.key)))throw Error('Enter API keys without spaces or line breaks.');
      if(action==='save'){
        if(!updates.length)throw Error('Enter an API key to remember.');
        if(tokenState==='empty'&&password.value!==confirmPassword.value)throw Error('Master passwords do not match.');
      }
      for(const entry of updates)await updateKey(action==='save'?{...entry,action,password:password.value}:entry);
      chooseModel(id,id==='local'?null:modelId);
      const engine=imageProvider.value;
      picture=engine==='imagegen'?{engine,model:imageModel.value}:{engine};
      rememberChoice(pictureKey,picture);
      await refresh();
      dialog.close();
    });
  };
  showProvider();
  dialog.showModal();
  if('codex_plan' in status)loginCheck?.then(result=>{
    // A manual recheck or interactive sign-in takes priority over the opening lookup.
    if(closed||!loginCheck)return;
    plan=result;
    showPlan();
    if(usingPlan())showProvider(true);
  });
}

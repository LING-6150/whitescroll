import {apiFetch} from '../shared/runtime.js';
import {uid} from '../board/scene.js';
import {modelHeaders} from '../models/model-settings.js';

export async function stream(kind, data, signal, onEvent=()=>{}, {localOnly=false,backgroundId,interruptId,resumeId}={}) {
  const headers={'Content-Type':'application/json',Accept:'application/x-ndjson',
    'X-Whitescroll-Provider':'local',...(!localOnly&&modelHeaders())};
  if(localOnly)headers['X-Whitescroll-Local-Only']='1';
  if(backgroundId)headers['X-Whitescroll-Background']=backgroundId;
  if(kind==='lesson'&&resumeId&&headers['X-Whitescroll-Provider']==='deepseek')
    headers['X-Whitescroll-Resume']=resumeId;
  // A second question can arrive between slide attempts. A fresh ID lets
  // the server release a cancelled chat without targeting another slide.
  if(kind==='chat'&&!localOnly&&headers['X-Whitescroll-Provider']==='local')
    headers['X-Whitescroll-Interrupt']=interruptId??uid();
  const response = await apiFetch('/api/'+kind, {method:'POST',headers,body:JSON.stringify(data),signal});
  if(localOnly&&response.status===204)return null;
  if (!response.ok) throw Error((await response.json()).error);
  if(kind==='graphic'&&response.headers.get('Content-Type')?.startsWith('application/json'))
    return {result:await response.json()};
  const header=kind==='chat'&&response.headers.get('X-Whitescroll-Source');
  const source=header==='local'||header==='model'?header:undefined;
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let pending = '';
  for (;;) {
    const part = await reader.read();
    if (part.done) break;
    pending += part.value;
    const lines = pending.split('\n');
    pending = lines.pop();
    for (const line of lines) {
      const message = JSON.parse(line);
      if (message.error){
        const error=Error(message.error);
        if(kind==='lesson'&&message.diagnostic?.page===data.index+1)
          error.diagnostic=message.diagnostic;
        throw error;
      }
      if (backgroundId&&message.event==='interrupted')return message;
      // Keep the attribution line at the same height while a sketch is streaming.
      if(kind==='chat')message.source=source;
      if(message.event==='done')return message;
      await onEvent(message);
    }
  }
  throw Error('The response was interrupted. Please retry.');
}

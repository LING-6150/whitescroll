// Keep file compatibility independent of the browser's save state. Editing
// and switching pages can change the actual UTF-8 size of the download.
import {recoveryLimits, privateMarks, RECOVERY_FILE_LIMIT} from './class-file.js';
import {classStatus, recoverySizeError} from './class-transfer.js';

const $=id=>document.getElementById(id);
let pending,timer;
function showFileIssue(reason,blocked){
  const heading=blocked?'Export unavailable':'Recovery file';
  $('fileHeading').textContent=heading;
  $('fileReason').textContent=reason;
  $('fileIssue').hidden=!reason;
  $('fileHelp').hidden=blocked;
  $('recoverDraft').hidden=!blocked;
  $('exportUnsaved').textContent=reason&&!blocked?'Download recovery file':'Export class';
  $('fileIssue').open=false;
}

export function showExportResult(reason,blocked=false){
  pending?.abort();
  clearTimeout(timer);
  showFileIssue(reason,blocked);
  if(reason)$('fileIssue').open=true;
}

// Defer full validation until a pause in drawing. Never update a new
// class or a more recent edit with the result of an old image request.
export function checkFileStatus(owner,state,interacting,opening=false){
  pending?.abort();
  clearTimeout(timer);
  if(opening)showFileIssue('',false);
  pending=new AbortController();
  const {signal}=pending;
  timer=setTimeout(async function check(){
    if(interacting()||document.querySelector('dialog[open]')){
      timer=setTimeout(check,500);
      return;
    }
    try{
      const reason=await classStatus(owner,state,signal);
      if(!signal.aborted)showFileIssue(reason,false);
    }catch(error){
      if(!signal.aborted)showFileIssue(error.message,true);
    }
  },500);
}

// The ordinary share limits trigger a recovery file. Protect its larger
// structural limits too, without serializing the class on every pointerup.
// Page object arrays are replaced on edits. Krea updates do not change counts.
const counts=new WeakMap();
function size(objects){
  if(counts.has(objects))return counts.get(objects);
  const omit=privateMarks(objects);
  const direct=objects.length-omit.size;
  let total=direct,letters=0,extra=0;
  function measure(o){
    letters+=(o.text?.length||0)+(o.detail?.length||0);
    extra+=26*(o.points?.length||0)+128*(o.relations?.length||0);
    if(o.krea?.png)extra+=o.krea.png.length;
    if(o.krea?.id)extra+=RECOVERY_FILE_LIMIT;
  }
  for(const o of objects){
    if(omit.has(o.id))continue;
    measure(o);
    if(o.type==='vector')for(const part of o.parts||[]){
      total++;
      measure(part);
    }
  }
  const result={direct,total,letters,extra};
  // Pending images can resolve in place after an earlier capacity check.
  if(!objects.some(o=>o.krea))counts.set(objects,result);
  return result;
}

export function capacityError(owner,before,after,nextOwner=owner){
  const limit=recoveryLimits;
  if(after.pages.length>limit.pages&&after.pages.length>before.pages.length)
    return 'Recovery files allow up to '+limit.pages+' sections. Start a new class.';
  let total=0,letters=0,extra=0;
  for(const page of after.pages){
    const usage=size(page.objects);
    if(usage.direct>limit.perPage&&usage.direct>size(before.pages.find(p=>p.id===page.id)?.objects||[]).direct)
      return 'Recovery files allow up to '+limit.perPage+' objects per section. Use another section.';
    total+=usage.total;
    letters+=usage.letters;
    extra+=usage.extra;
    if(page.lesson)extra+=640*1024;
    if(page.graphic)extra+=64*1024;
  }
  // Allow repairs to a legacy board that is already over a limit.
  if(total>limit.objects&&total>before.pages.reduce((n,p)=>n+size(p.objects).total,0))
    return 'Recovery files allow up to '+limit.objects+' objects. Start a new class.';
  if(letters>limit.letters&&letters>before.pages.reduce((n,p)=>n+size(p.objects).letters,0))
    return 'This would exceed the recovery file’s board text limit. Shorten the text or use a new class.';
  // Skip expensive encoding for small boards. Reserve space for normalized
  // IDs, metadata and escaped labels. Only the real encoder may refuse an edit.
  if(extra+total*2048+letters*4+after.pages.length*1024+8192>=RECOVERY_FILE_LIMIT)
    return recoverySizeError(owner,before,after,nextOwner);
  return '';
}

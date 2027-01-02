// Render failure metadata separately from the lesson, never as board content.
const get=id=>document.getElementById(id);

export function showLessonDiagnostic(error,saved,topic,background=false){
  const d=error.diagnostic;
  const panel=get('diagnosticRows'),dialog=get('lessonDiagnostic');
  panel.replaceChildren();
  function row(label,value){
    const key=document.createElement('dt'),detail=document.createElement('dd');
    key.textContent=label;
    detail.textContent=value;
    panel.append(key,detail);
    return detail;
  }
  get('diagnosticTitle').textContent='Slide '+d.page+' · '+d.stage;
  get('diagnosticMessage').textContent=error.message;
  get('diagnosticNext').textContent=saved?
    saved+(saved===1?' slide is':' slides are')+' saved. '+(background?'Open this class to resume. ':'')+
      'Resume requests slide '+(saved+1)+' again.':
    d.category==='missing inputs'?'Add the missing information to the topic before trying again.':
    'The opening slide was not saved. Review the topic or retry the slide.';
  row('Reason',d.reason||d.category);
  const last=d.readings?.at(-1);
  const rejectedGoal=last?.goal==='mismatch'&&last.call===d.reviewCalls&&d.lastReview?.state==='received';
  if(d.stage==='statement review'&&rejectedGoal&&d.operation)
    row('Goal','Check that the worksheet includes every requested result and any required explanation or diagram.');
  if(d.stage==='section review'&&rejectedGoal)
    row('Goal','Check that the new explanation, example and quiz answer serve the assigned section and follow from its assumptions.');
  if(d.operation)row('Worksheet',d.operation);
  if(d.presentation){
    const p=d.presentation;
    const parts=[p.principle&&'principle',p.circuit&&'series diagram',p.previousDiagram&&'prior diagram'].filter(Boolean);
    row('Review context',parts.length?parts.join(', '):'Cards only');
  }
  if(d.finishReason)row('Finish reason',d.finishReason);
  if(d.tokenUsage){
    const {input,output,reasoning}=d.tokenUsage;
    if(input!=null)row('Input tokens',input);
    if(output!=null)row('Output tokens',output);
    if(reasoning!=null)row('Reasoning tokens',reasoning+' (included in output)');
  }
  if(typeof d.toolStarted==='boolean')
    row('Tool call',d.toolStarted?'Started but incomplete':'No tool call received');
  if(d.field){
    const {name,length,limit}=d.field;
    row('Field',name+' · '+(length==null?'non-text value':length+' characters')+' · limit '+limit);
  }
  if(d.replacements)row('Prose rewrites',[d.replacements,d.rewriteReason].filter(Boolean).join(' · '));
  for(const r of d.readings||[]){
    const facts=[];
    for(const key of ['goal','givens','conditions','units']){
      if(r[key])facts.push(key+' '+r[key]);
    }
    if(r.calculation)facts.push({missing:'missing inputs',required:'calculation required',qualitative:'qualitative'}[r.calculation]);
    if(r.status)facts.push('status '+r.status);
    if(r.citation)facts.push('citation '+r.citation);
    const label=d.replacements?'Draft '+r.draft+' · #'+r.call:'Check '+r.call;
    row(label,facts.join(' · '));
    // Resolve the reviewer's selection from the original topic only on this device.
    if(r.citation==='request'&&Array.isArray(r.span)&&typeof topic==='string'){
      const [start,end]=r.span,chars=Array.from(topic);
      if(Number.isInteger(start)&&Number.isInteger(end)&&start>=0&&end>start&&end<=chars.length)
        row('Cited text','“'+chars.slice(start,end).join('')+'”').style.whiteSpace='pre-wrap';
    }
  }
  if(d.lastReview)row('Last check',[d.lastReview.tool,d.lastReview.component,d.lastReview.state].filter(Boolean).join(' · '));
  row('Source',[d.provider,d.model].filter(Boolean).join(' · '));
  if(d.outputTokenCap)row('Output limit',d.outputTokenCap+' tokens');
  if(d.resumeOutputTokenCap)
    row('Retry limit',d.resumeOutputTokenCap+' tokens for the previously truncated stage on this slide'+
      (d.resumeOutputTokenCap===d.outputTokenCap?' (maximum)':''));
  if(d.resumeSection)
    row('Draft','Resume can recheck this draft on the same server with the same lesson and model.');
  row('Elapsed',(d.elapsedMs/1000).toFixed(1)+' s');
  row('Reference',d.id);
  const copy=get('copyDiagnostic');
  const report=JSON.stringify(d,null,2);
  const fallback=get('diagnosticReport');
  fallback.hidden=true;
  fallback.value='';
  copy.textContent='Copy details';
  copy.onclick=async()=>{
    try{
      await navigator.clipboard.writeText(report);
      copy.textContent='Copied';
    }catch{
      fallback.value=report;
      fallback.hidden=false;
      fallback.focus();
      fallback.select();
      copy.textContent='Copy selected text manually';
    }
  };
  dialog.onclose=()=>{
    panel.replaceChildren();
    get('diagnosticMessage').textContent='';
    fallback.value='';
    copy.onclick=null;
  };
  dialog.showModal();
  dialog.scrollTop=0;
}

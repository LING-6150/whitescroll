import {uid} from './scene.js';
import {modelHeaders} from '../models/model-settings.js';
import {stepPacer,stream} from '../lessons/classroom.js';

const examples={
  bar:{title:'Fruit count',points:[['Apples',8],['Pears',3],['Plums',6]]},
  line:{title:'Distance from home',xLabel:'Time (min)',yLabel:'Distance (m)',
    points:[[0,0],[2,120],[5,450],[8,450],[10,630]]},
  network:{title:'A stream splits and rejoins',
    nodes:[{id:'a',label:'Spring'},{id:'b',label:'East channel'},{id:'c',label:'West channel'},{id:'d',label:'Lake'}],
    edges:[{source:'a',target:'b'},{source:'a',target:'c'},{source:'b',target:'d'},{source:'c',target:'d'}]}
};

// Each primitive becomes a regular board object. Keep all external ids in
// the source graph and use fresh UUIDs for the live nodes and their links.
function boardObjects(marks){
  const objects=[];
  for(const mark of marks){
    const {type,x,y,w,h,color,text,points,weight,size}=mark;
    if(type==='link')continue;
    if(type==='line'){
      const xs=points.filter((_,i)=>i%2===0),ys=points.filter((_,i)=>i%2);
      const x=Math.min(...xs),y=Math.min(...ys);
      objects.push({id:uid(),type:'pen',x,y,w:Math.max(...xs)-x,h:Math.max(...ys)-y,color,weight,
        points:points.map((v,i)=>v-(i%2?y:x))});
    }else if(['text','title','node','bar','dot'].includes(type)){
      const height=type==='title'?84:h;
      objects.push({id:uid(),type,x:x-w/2,y:y-height/2,w,h:height,color,text,size,
        ...(mark.symbol?{symbol:mark.symbol}:{}),...(mark.ring?{ring:true}:{})});
    }
  }
  const nodes=objects.filter(o=>o.type==='node');
  const links=marks.filter(m=>m.type==='link').map(m=>{
    const a=nodes[m.a],b=nodes[m.b];
    return {id:uid(),type:'link',a:a.id,b:b.id,color:m.color,arrow:m.arrow??true,
      ...(m.undirected?{undirected:true}:{}),
      ...(m.wire?{wire:m.wire}:{}),...(m.label?{label:m.label}:{}),dx:b.x-a.x,dy:b.y-a.y,
      via:m.via.map((v,i)=>v-(i%2?a.y:a.x))};
  });
  return [...links,...objects];
}

function sourceText(graph){
  return '{\n'+Object.entries(graph).map(([key,value])=>{
    const body=Array.isArray(value)?'[\n    '+value.map(item=>JSON.stringify(item)).join(',\n    ')+'\n  ]':JSON.stringify(value);
    return '  '+JSON.stringify(key)+': '+body;
  }).join(',\n')+'\n}';
}

// The renderer emits one node per declaration, in graph.nodes order. Check
// every saved label and wire against a fresh render before using this order.
export function matchesCircuit(items,marks){
  const expected=boardObjects(marks);
  if(items.length!==expected.length)return false;
  const ids=new Map(expected.map((o,i)=>[o.id,items[i]?.id]));
  return expected.every((o,i)=>{
    const item=items[i];
    if(!item||item.type!==o.type)return false;
    if(o.type==='node')return item.symbol===o.symbol&&item.text===o.text;
    if(o.type==='link')return item.a===ids.get(o.a)&&item.b===ids.get(o.b)&&
      item.wire===o.wire&&item.arrow===o.arrow;
    return true;
  });
}

export function openGraphic({source,prompt,prepared,responseReview,save,readOnly=false}){
  const $=id=>document.getElementById(id);
  const dialog=$('graphicDialog'),form=$('graphicForm'),instruction=$('graphicInstruction'),data=$('graphicData');
  const apply=$('applyGraphic'),status=$('graphicStatus'),preview=$('graphicPreview'),image=preview.querySelector('img');
  const headers={'X-Whitescroll-Provider':'local',...modelHeaders()};
  const provider=headers['X-Whitescroll-Provider'];
  let result,pending;
  const panel=prepared?.series,zh=panel?.language==='zh';
  function showInputs(){
    $('seriesPanel').hidden=true;
    $('graphicInputs').hidden=$('previewGraphic').hidden=false;
    $('graphicHeading').textContent='Chart or graph';
    $('cancelGraphic').textContent='Cancel';
    apply.hidden=false;
  }
  showInputs();
  function reviewStatus(review){
    const checks=[];
    if(review?.confirmedLoops){
      const count=review.confirmedLoops;
      checks.push(count+' self-loop'+(count===1?'':'s')+' confirmed from your request');
    }
    if(review?.language)checks.push('Language checked ('+review.language+')');
    return checks.length?checks.join(' · ')+'. Review before adding.':
      'Check the generated data. Edit it here and preview again to make changes.';
  }
  instruction.value=prompt;
  data.value=source?sourceText(source):'';
  apply.textContent=source?'Update graph':'Add to board';
  function reset(){
    result=null;apply.disabled=true;
    image.hidden=true;preview.querySelector('span').hidden=false;
    status.className='';
    status.textContent=source?'Updating redraws the graph from its data. Other drawings stay in place.':'';
    $('graphicRoute').textContent=data.value.trim()?
      'Data stays local. A style instruction goes to the selected text model. Clear it for offline rendering.':
      provider==='local'?'Local Qwen can plan the graph from an instruction. Paste data to skip the model.':
      provider==='codex-plan'?'With no graph data, the instruction goes to your Codex plan.':
      'With no graph data, the instruction goes to '+headers['X-Whitescroll-Model']+' via API.';
  }
  function busy(value){
    for(const el of form.elements)if(el!==apply&&el!==$('cancelGraphic'))el.disabled=value;
    $('previewGraphic').textContent=value?'Working…':'Preview';
  }
  function picture(svg,description){
    image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);
    image.alt=description;
    image.hidden=false;preview.querySelector('span').hidden=true;
  }
  async function render(){
    reset();
    const input=instruction.value.trim(),raw=data.value.trim(),payload={};
    if(input)payload.instruction=instruction.value;
    const request=pending=new AbortController();
    try{
      if(raw)payload.graph=JSON.parse(raw);
      else if(!input)throw Error('Describe a chart or diagram, paste data or pick an example.');
      busy(true);
      status.textContent=raw?(input?'Planning style changes…':'Rendering locally…'):'Planning the graph…';
      const pace=stepPacer(request.signal);
      let steps=0;
      const {result:answer,responseReview:review}=await stream('graphic',payload,request.signal,async event=>{
        if(event.event!=='preview')return;
        // Cap the time spent showing a burst of up to 96 data points.
        await pace(++steps<=8?210:steps<=16?85:18);
        picture(event.svg,event.status);
        status.textContent=event.status;
      });
      if(steps)await pace(170);
      if(request.signal.aborted)return;
      if(input){
        data.value=sourceText(answer.graph);
        instruction.value='';
        reset();
      }
      result=answer;
      picture(answer.svg,answer.graph.title);
      status.textContent=!raw?reviewStatus(review):
        source?'Updating redraws the graph. Other drawings stay in place.':'Each part will be editable on the board.';
      apply.disabled=false;
    }catch(error){
      if(request.signal.aborted)return;
      reset();
      status.className='error';
      status.textContent=error instanceof SyntaxError?'Check the graph JSON for missing quotes, commas or brackets.':error.message;
    }finally{
      if(!request.signal.aborted)busy(false);
      pending=null;
    }
  }
  form.oninput=reset;
  form.onsubmit=e=>{e.preventDefault();if(!readOnly&&$('seriesPanel').hidden)render();};
  for(const button of form.querySelectorAll('[data-example]'))button.onclick=()=>{
    data.value=sourceText(examples[button.dataset.example]);
    render();
  };
  $('cancelGraphic').onclick=()=>dialog.close();
  dialog.onclose=()=>{
    pending?.abort();busy(false);image.removeAttribute('src');
  };
  apply.onclick=()=>{
    if(!result||readOnly)return;
    const objects=boardObjects(result.marks);
    dialog.close();
    save(result.graph,objects,$('seriesPanel').hidden?null:panel.language);
  };
  reset();dialog.showModal();
  if(prepared){
    instruction.value='';
    data.value=sourceText(prepared.graph);
    reset();
    result=prepared;
    picture(result.svg,result.graph.title);
    status.textContent=reviewStatus(responseReview);
    apply.disabled=false;
    if(panel){
      const views=$('seriesViews'),readings=$('seriesReadings');
      const names=zh?['原电路','更换后']:['Original','Proposed'];
      const options=panel.proposed?[prepared,panel.proposed]:[prepared];
      const heading=zh?'串联电路':'Series circuit';
      $('graphicInputs').hidden=$('previewGraphic').hidden=true;
      $('seriesPanel').hidden=false;
      $('graphicHeading').textContent=heading;
      views.setAttribute('aria-label',heading);
      $('seriesReason').textContent=panel.explanation;
      $('cancelGraphic').textContent=zh?'关闭':'Close';
      $('editSeries').textContent=zh?'编辑电路数据':'Edit graph data';
      $('editSeries').hidden=apply.hidden=readOnly;
      apply.disabled=readOnly;
      status.textContent=readOnly?(zh?'仅供比较，原图保持不变。':'Preview only. Your board stays unchanged.'):'';
      function select(i){
        result=options[i];
        data.value=sourceText(result.graph);
        picture(result.svg,result.graph.title+' · '+names[i]);
        Array.from(views.children).forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
        readings.replaceChildren(...(i?panel.after:panel.steps).map(line=>{
          const row=document.createElement('div');
          row.textContent=line;return row;
        }));
        apply.textContent=zh?(i?'添加更换后的电路':'添加原电路'):'Add '+names[i].toLowerCase()+' to board';
      }
      views.replaceChildren(...options.map((_,i)=>{
        const button=document.createElement('button');
        button.type='button';button.textContent=names[i];button.onclick=()=>select(i);
        return button;
      }));
      views.hidden=options.length===1;
      $('editSeries').onclick=()=>{
        showInputs();apply.textContent='Add to board';
        status.textContent=reviewStatus(responseReview);data.focus();
      };
      select(0);
      if(readOnly)$('cancelGraphic').focus();
      else if(options.length>1)views.firstChild.focus();
      else apply.focus();
    }
  }else if(source)render();
}

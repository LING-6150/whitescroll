const $=id=>document.getElementById(id);
const labels={up:'uphill',down:'downhill',none:'no friction'};
const instruction='Draw an arrow from the block or choose below.';

function predictionReason(motion,guess,actual){
  if(actual==='none'){
    const zero='With μₖ = 0, the block slides without friction in either direction.';
    if(guess==='none')return 'Correct. '+zero;
    const effect=guess===motion?'follows':'opposes';
    return `Not quite. Your ${labels[guess]} arrow ${effect} the slide. ${zero}`;
  }
  const rule=`Kinetic friction opposes the ${labels[motion]} slide, so it points ${labels[actual]}.`;
  if(guess===actual)return 'Correct. '+rule;
  if(guess==='none')return 'Not quite. The block presses against the ramp and μₖ > 0, so friction acts. '+rule;
  return `Not quite. Your ${labels[guess]} arrow matches the blue motion arrow. ${rule}`;
}

function drawArrow(arrow,direction){
  arrow.dataset.direction=direction;
  arrow.setAttribute('display',direction==='none'?'none':'inline');
  arrow.setAttribute('transform','rotate('+(direction==='up'?210:30)+')');
}

// Project the stroke onto the ramp only after release. During the drag the
// student sees the actual angle, even for a stroke that needs another try.
function enableDrawing(ramp,arrow,select,signal){
  let start;
  ramp.addEventListener('pointerdown',e=>{
    if(start||!e.isPrimary||e.button!==0)return;
    ramp.setPointerCapture(e.pointerId);
    start=e;
    select('');
  },{signal});
  ramp.addEventListener('pointermove',e=>{
    if(e.pointerId!==start?.pointerId)return;
    const x=e.clientX-start.clientX,y=e.clientY-start.clientY;
    const length=Math.hypot(x,y)*400/ramp.getBoundingClientRect().width;
    arrow.setAttribute('display',length<4?'none':'inline');
    arrow.setAttribute('transform','rotate('+Math.atan2(y,x)*180/Math.PI+') scale('+Math.min(1,length/124)+')');
  },{signal});
  ramp.addEventListener('pointerup',e=>{
    if(e.pointerId!==start?.pointerId)return;
    const x=e.clientX-start.clientX,y=e.clientY-start.clientY;
    start=null;
    if(Math.hypot(x,y)<24)return select('','Draw a longer arrow or choose below.');
    // The ramp descends 30° to the right. Allow about 25° of drawing error.
    const along=x*Math.sqrt(3)+y,across=y*Math.sqrt(3)-x;
    if(Math.abs(across)>0.47*Math.abs(along))return select('','Try again along the slope or choose below.');
    select(along<0?'up':'down');
  },{signal});
  ramp.addEventListener('lostpointercapture',e=>{
    if(e.pointerId!==start?.pointerId)return;
    start=null;
    select('');
  },{signal});
}

// Inputs describe the new slide direction. The board stays intact until
// Continue so that Escape and Cancel work even after checking a prediction.
export function predictFriction({motion,mu}){
  const dialog=$('predictionDialog'),form=$('predictionForm'),ramp=$('predictionRamp');
  const guessArrow=$('predictionGuess'),answerArrow=$('predictionAnswer');
  const hint=$('predictionHint'),feedback=$('predictionFeedback'),choices=form.querySelector('.predictionChoices');
  const check=$('checkPrediction'),next=$('continuePrediction'),drawing=new AbortController();
  let result;
  function select(value,message=instruction){
    if(value)form.elements.prediction.value=value;
    else form.reset();
    check.disabled=!value;
    hint.textContent=message;
    drawArrow(guessArrow,value||'none');
  }

  $('predictionMotion').textContent=labels[motion];
  $('predictionMu').textContent=mu;
  $('motionArrow').setAttribute('transform',motion==='up'?'rotate(180)':'rotate(0)');
  guessArrow.removeAttribute('stroke-dasharray');
  drawArrow(answerArrow,'none');
  choices.hidden=hint.hidden=check.hidden=false;
  feedback.hidden=next.hidden=true;
  $('predictionChosen').textContent=$('predictionActual').textContent=$('predictionReason').textContent='';
  select('');
  enableDrawing(ramp,guessArrow,select,drawing.signal);
  form.onchange=e=>select(e.target.value);
  form.onsubmit=e=>{
    e.preventDefault();
    if(check.disabled||result)return;
    drawing.abort();
    const guess=form.elements.prediction.value;
    // Inputs are validated decimal strings. Preserve arbitrarily small μₖ.
    const actual=/[1-9]/.test(mu)?(motion==='up'?'down':'up'):'none';
    const correct=guess===actual;
    result={guess,correct};
    drawArrow(guessArrow,correct?'none':guess);
    if(!correct)guessArrow.setAttribute('stroke-dasharray','7 9');
    drawArrow(answerArrow,actual);

    const chosen=$('predictionChosen'),answer=$('predictionActual');
    chosen.hidden=correct;
    chosen.textContent='You predicted '+labels[guess];
    chosen.classList.toggle('hasArrow',guess!=='none');
    answer.textContent=actual==='none'?'No friction':'Friction points '+labels[actual];
    answer.classList.toggle('hasArrow',actual!=='none');
    $('predictionReason').textContent=predictionReason(motion,guess,actual);
    choices.hidden=hint.hidden=check.hidden=true;
    feedback.hidden=next.hidden=false;
    $('predictionReason').focus();
  };

  return new Promise(resolve=>{
    let confirmed=false;
    next.onclick=()=>{confirmed=true;dialog.close();};
    $('cancelPrediction').onclick=()=>dialog.close();
    dialog.onclose=()=>{
      drawing.abort();
      resolve(confirmed?result:null);
    };
    dialog.showModal();
  });
}

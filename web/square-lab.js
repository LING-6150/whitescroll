import {mountInk} from './square-ink.js';
import {graphPreview, mountGraph, vertexForm} from './square-graph.js';

const $=id=>document.getElementById(id);

export function savedGraph(page){
  const graph=page.squareGraph;
  if(page.lesson?.completeSquare&&graph&&[graph.h,graph.k].every(n=>Number.isInteger(n)&&Math.abs(n)<=5))
    return graph;
}

export function graphNotes(page){
  const saved=savedGraph(page);
  if(!saved)return '';
  const {h,k}=saved;
  return '<figure class="savedSquare"><figcaption>Your graph <strong>'+vertexForm(h,k)+
    '</strong></figcaption>'+graphPreview(h,k)+'</figure>';
}

// Practice uses a separate preview so checking an answer never moves the draft.
function practiceVertex(pad,back){
  const examples=[[-3,-2],[2,3],[4,-1],[-2,4]];
  const number=n=>String(n).replace('-','−');
  function question(index){
    const [h,k]=examples[index],a=Math.abs(h),b=Math.abs(k);
    const inside='x '+(h<0?'+ ':'− ')+a;
    pad.innerHTML=`<h2 id="practiceHeading" tabindex="-1" aria-describedby="practiceEquation">Where is the vertex?</h2>
      <div id="practiceEquation" class="practiceEquation">${vertexForm(h,k)}</div>
      <div class="practiceChoices" role="group" aria-labelledby="practiceHeading"></div>
      <div class="practiceHint" role="status">Choose a point, then check it on the graph.</div>
      <figure class="practicePlot" hidden>
        <figcaption>The dashed curve is the original parabola.</figcaption>
      </figure>
      <footer>
        <button type="button" id="practiceBack">Back to graph</button>
        <button type="button" class="primary" id="practiceVerify" disabled>Verify on graph</button>
        <button type="button" class="primary" id="practiceNext" hidden>Next question</button>
      </footer>`;
    const choices=pad.querySelector('.practiceChoices'),hint=pad.querySelector('.practiceHint');
    const verify=$('practiceVerify'),next=$('practiceNext');
    for(const [x,y] of [[-a,b],[a,b],[-a,-b],[a,-b]]){
      const button=document.createElement('button');
      button.type='button';
      button.textContent=`(${number(x)}, ${number(y)})`;
      button.setAttribute('aria-pressed','false');
      button.onclick=()=>{
        for(const option of choices.children)option.setAttribute('aria-pressed',option===button);
        const correct=x===h&&y===k;
        choices.classList.toggle('correct',correct);
        hint.textContent=correct?`Correct. At x = ${number(h)}, the square is zero, so y = ${number(k)}.`:
          x!==h&&y!==k?`Check both signs. Solve ${inside} = 0, then keep the sign outside the square.`:
          x!==h?`The height is right. Which x makes ${inside} equal zero? Try again.`:
          `The x-coordinate is right. From y = 0, move ${b} ${b===1?'unit':'units'} ${k<0?'down':'up'}. Try again.`;
        verify.disabled=false;
      };
      choices.append(button);
    }
    $('practiceBack').onclick=()=>back();
    verify.onclick=()=>{
      const preview=pad.querySelector('.practicePlot');
      preview.insertAdjacentHTML('afterbegin',graphPreview(h,k));
      preview.hidden=false;
      verify.hidden=true;
      next.hidden=false;
      next.focus();
    };
    next.onclick=()=>question((index+1)%examples.length);
    $('practiceHeading').focus();
  }
  question(0);
}

// Keep drafts outside the page and its undo history until Save graph.
export function exploreSquare(page){
  const dialog=$('squareLab'),plot=$('squarePlot');
  let draft=savedGraph(page)??{h:2,k:-1};
  const editor=$('squareEditor'),pad=$('squarePad');
  const graph=mountGraph(plot,{...draft,onChange:next=>{draft=next;},onWrite:write});
  const practice=document.createElement('button');
  practice.type='button';
  practice.id='practiceVertex';
  practice.textContent='Predict vertex';
  practice.onclick=()=>practiceVertex(pad,openPad(practice,'practiceHeading'));
  $('squareHeading').after(practice);

  function openPad(trigger,heading){
    const cancelGraph=dialog.oncancel;
    function back(focus=trigger){
      pad.hidden=true;
      editor.hidden=false;
      pad.replaceChildren();
      dialog.setAttribute('aria-labelledby','squareHeading');
      dialog.oncancel=cancelGraph;
      focus.focus();
    }
    editor.hidden=true;
    pad.hidden=false;
    dialog.setAttribute('aria-labelledby',heading);
    dialog.oncancel=e=>{e.preventDefault();back();};
    dialog.scrollTop=0;
    return back;
  }
  function write(parameter){
    const back=openPad(plot.querySelector('[data-write="'+parameter+'"]'),'inkHeading');
    mountInk(pad,{parameter,value:draft[parameter],onCancel:back,onConfirm(value){
      draft={...draft,[parameter]:value};
      graph.set(draft);
      // Bring the new point into view even on a phone with stacked controls.
      back(plot.querySelector('.squareVertex'));
      dialog.scrollTop=0;
    }});
    $('inkWrite').focus();
  }
  return new Promise(resolve=>{
    // The close event is queued. Finish synchronously so it cannot clear
    // a second graph opened immediately after Escape or Save.
    function finish(value){
      dialog.oncancel=$('cancelSquare').onclick=$('applySquare').onclick=null;
      dialog.close();
      practice.remove();
      plot.replaceChildren();
      resolve(value);
    }
    dialog.oncancel=e=>{e.preventDefault();finish();};
    $('cancelSquare').onclick=()=>finish();
    $('applySquare').onclick=()=>{
      const {h,k}=draft;
      const changed=h!==page.squareGraph?.h||k!==page.squareGraph?.k;
      finish(changed?{h,k}:null);
    };
    dialog.showModal();
  });
}

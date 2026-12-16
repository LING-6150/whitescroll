import {graphPreview, mountGraph, vertexForm} from './square-graph.js';

const $=id=>document.getElementById(id);

function savedGraph(page){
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

export function graphContext(page){
  const saved=savedGraph(page);
  if(!saved)return '';
  const {h,k}=saved;
  return 'Separate graph experiment: '+vertexForm(h,k)+', vertex ('+h+', '+k+'). The lesson and quiz use the original equation.';
}

// Keep drafts outside the page and its undo history until Save graph.
export function exploreSquare(page){
  const dialog=$('squareLab'),plot=$('squarePlot');
  let draft=savedGraph(page)??{h:2,k:-1};
  mountGraph(plot,{...draft,onChange:next=>{draft=next;}});
  return new Promise(resolve=>{
    // The close event is queued. Finish synchronously so it cannot clear
    // a second graph opened immediately after Escape or Save.
    function finish(value){
      dialog.oncancel=$('cancelSquare').onclick=$('applySquare').onclick=null;
      dialog.close();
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

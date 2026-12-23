import {bounds} from './scene.js';

function growing(view){
  if(view.playingLesson)return false;
  return !!view.draft||view.page.objects.some(o=>o.type==='followup'||o.sketch);
}

export function expanded(view){
  if(view.playingLesson)return false;
  return view.draft?.expand===true||view.page.objects.some(o=>o.sketch||(o.type==='followup'&&o.expand===true));
}

export const leftMargin=()=>innerWidth<=540?12:innerWidth<=800?65:96;

export function boardPoint(board,camera,x,y){
  const rect=board.getBoundingClientRect();
  return {x:Math.round((x-rect.left-camera.x)/camera.z),y:Math.round((y-rect.top-camera.y)/camera.z)};
}

export function zoomAt(board,scrollArea,camera,z,x,y){
  const rect=board.getBoundingClientRect();
  x=x===undefined?rect.width/2:x-rect.left;
  if(y===undefined){
    const pane=scrollArea.getBoundingClientRect();
    y=(Math.max(rect.top,pane.top)+Math.min(rect.bottom,pane.bottom))/2-rect.top;
  }else y-=rect.top;
  z=Math.max(.08,Math.min(z,5));
  camera.x=x-(x-camera.x)*z/camera.z;camera.y=y-(y-camera.y)*z/camera.z;
  camera.z=z;
}

export function createViewport({scrollArea,current,onCamera,jump}){
  function sizeBoard(view){
    const large=growing(view);
    view.section.classList.toggle('growing',large);
    if(!large){view.svg.style.minHeight='';return;}
    const area=bounds(view.page.objects),d=view.draft;
    const bottom=Math.max(area.y+area.h,d?d.y+d.h:-Infinity,view.sketchBottom??-Infinity);
    const room=view.section.classList.contains('expanded')?scrollArea.clientHeight*.4:84;
    const height=view.camera.y+bottom*view.camera.z+room;
    view.svg.style.minHeight=Math.ceil(Math.max(view.baseHeight,height))+'px';
  }

  function applyCamera(view) {
    const {x,y,z}=view.camera;
    const transform='translate('+x+' '+y+') scale('+z+')';
    view.layer.setAttribute('transform',transform);
    view.selection.setAttribute('transform',transform);
    view.preview?.setAttribute('transform',transform);
    sizeBoard(view);
    const spacing=22*z*2**Math.round(Math.log2(1/z));
    view.svg.style.backgroundPosition=x+'px '+y+'px';
    view.svg.style.backgroundSize=spacing+'px '+spacing+'px';
    if(view===current())onCamera(view);
  }

  function fitView(view){
    // Measure the slide without the extra writing space. A growing board fits
    // across the screen and scrolls vertically, even after many questions.
    view.section.classList.toggle('expanded',expanded(view));
    // Apply the lesson's sticky surface before measuring its visible height.
    view.section.classList.toggle('growing',growing(view));
    view.svg.style.minHeight='';
    view.baseHeight=view.svg.clientHeight;
    const scene=view.playingLesson?view.page.objects.filter(o=>o.type!=='followup'&&!o.sketch&&!o.privateSketch):view.page.objects;
    let {w,h,x,y}=bounds(view.draft?[...scene,view.draft]:scene);
    const left=leftMargin();
    const width=view.svg.clientWidth-left-14,height=view.baseHeight-20;
    const large=growing(view);
    // Reframe the projection only. Hit testing, pen and selection share this transform.
    const primary=view.playingLesson&&!view.wholeLesson&&scene.find(o=>
      (o.type==='vector'||o.type==='art'&&o.krea)&&!o.privateSketch);
    const focus=!!primary&&(view.svg.clientHeight>scrollArea.clientHeight||Math.min(width/(w+14),height/(h+10))*primary.w*19/420<14);
    view.section.classList.toggle('followFigure',focus);
    if(focus||view.focusFigure)for(const node of view.layer.children)
      node.classList.toggle('focusFigure',focus&&node.dataset.id===primary.id);
    view.focusFigure=focus;
    if(focus){
      ({x,y,w,h}=primary);
    }
    let fitHeight=large?Infinity:height/(h+10);
    // In landscape the toolbars can leave less room than one equation.
    // Replay scrolls between lines and needs 8 px clear on each side.
    if(!large&&view.page.lesson?.completeSquare){
      for(const o of scene)if(o.layout==='completeSquare'&&o.h>0)
        fitHeight=Math.min(fitHeight,(scrollArea.clientHeight-16)/o.h);
    }
    const z=scene.length||view.draft?Math.max(.08,Math.min(1.24,width/(w+14),fitHeight)):1;
    view.camera={x:left+width/2-(x+w/2)*z,y:10+Math.max(0,(height-h*z)/2)-y*z,z};
    view.autoFit=true;
    applyCamera(view);
  }

  function fitPage(){
    const view=current();
    if(view.playingLesson)view.wholeLesson=!view.wholeLesson;
    fitView(view);
    jump();
  }

  // The tutor's sketches can push the lesson several screens below its diagram.
  // Temporarily fit the original lesson while those replies are hidden by Replay.
  function frameLesson(){
    const view=current();
    if(view.draft||(!growing(view)&&!view.page.objects.some(o=>
      o.type==='vector'||o.type==='art'&&o.krea)))return;
    const previous={...view.camera},manual=!view.autoFit;
    view.playingLesson=true;
    if(!view.page.lesson?.completeSquare&&view.page.objects.some(o=>o.type==='vector'||o.type==='art'&&o.krea))
      view.section.classList.add("figureReplay");
    view.wholeLesson=false;
    fitView(view);
    jump();
    return ()=>{
      view.playingLesson=false;
      view.section.classList.remove("figureReplay");
      view.wholeLesson=false;
      if(!view.section.isConnected)return;
      const offset=scrollArea.scrollTop-current().section.offsetTop;
      fitView(view);
      if(manual){
        view.camera=previous;
        view.autoFit=false;
        applyCamera(view);
      }
      if(view!==current())jump(offset);
    };
  }

  // Width follows the teacher's writing on this slide, including undo and redo.
  function layoutBoard(view){
    const classes=view.section.classList;
    const restoreSquare=view.autoFit&&view.page.lesson?.completeSquare&&classes.contains('growing')&&!growing(view);
    if(restoreSquare||expanded(view)!==classes.contains('expanded'))fitView(view);
    else sizeBoard(view);
  }

  return {applyCamera,fitView,fitPage,frameLesson,layoutBoard};
}

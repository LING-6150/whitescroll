// The English patterns of ramp_inputs in src/drawing/vectors.py. The page can
// read a supported ramp problem without a model and leaves all others alone.
const number='([+-]?(?:\\d+(?:\\.\\d+)?|\\.\\d+))';
const patterns={
  mass:[number+'[\\s-]*(?:kg\\b|kilograms?\\b)','2'],
  gravity:['(?:\\bg\\b|gravity)\\s*(?:=|is|of|:)?\\s*'+number,'9.8'],
  mu:['(?:μ(?:[_ ]?[kₖ])?|\\bmu(?:_?k)?\\b|coefficient(?: of (?:kinetic )?friction)?)\\s*(?:=|is|of|:)?\\s*'+number,'0.20'],
};

export function rampInputs(topic){
  const text=topic.toLowerCase().replaceAll('−','-').replaceAll('µ','μ');
  const all=pattern=>[...text.matchAll(new RegExp(pattern,'g'))].map(match=>match[1]);
  if(!/\bfriction\b|μ/.test(text)||!/\b(?:ramp|slope|incline[ds]?|slide)\b/.test(text)||
     !/\b(?:block|box|crate)\b/.test(text)||
     /\b(?:static|rolling|stationary|rest|pulley|spring|applied|pull|push|horizontal|vertical|pounds?|lb|grams?)\b/.test(text))return;
  const angles=all(number+'[\\s-]*(?:°|degrees?|deg\\b)');
  if(angles.length?angles.length!==1||!/^30(?:\.0+)?$/.test(angles[0]):
     /angle|degrees?|rad(?:ians?)?\b|°/.test(text))return;
  const up=/\bup(?:hill|wards?)?\b/.test(text);
  if(up&&/\bdown(?:hill|wards?)?\b/.test(text))return;
  const inputs={motion:up?'up':'down'};
  for(const [name,[pattern,initial]] of Object.entries(patterns)){
    const found=all(pattern),value=found[0]??initial;
    if(found.length>1||!/^(?:\d{1,3}(?:\.\d{1,18})?|\.\d{1,18})$/.test(value))return;
    if(name!=='mu'&&!Number(value))return;
    inputs[name]=value;
  }
  return inputs;
}

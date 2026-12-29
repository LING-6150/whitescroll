// Local layer diagnostics. Only exact owner and part IDs join revisions.
// The 64-bit similarity fingerprint measures the size of an edit after that join.
const fields={
  text:['text','label','detail','description'],
  position:['x','y'],
  size:['w','h'],
  geometry:['type','points','d','via','dx','dy','ax','ay','bx','by','port','symbol','icon','name','arrow','wire'],
  links:['a','b','screen','constraint','at','labelFor','relations'],
  style:['color','weight','size','align','font','fill','layout','vertical','gridColumns','locked']
};

// Two independent 32-bit votes avoid floating-point loss in bit operations.
function mix(word){
  word=Math.imul(word^(word>>>16),0x7feb352d);
  word=Math.imul(word^(word>>>15),0x846ca68b);
  return word^(word>>>16);
}

export function simHash(features){
  const votes=new Int32Array(64);
  function vote(feature){
    let a=2166136261,b=5381;
    for(let i=0;i<feature.length;i++){
      const c=feature.charCodeAt(i);
      a=Math.imul(a^c,16777619);
      b=Math.imul(b,33)^c;
    }
    a=mix(a);b=mix(b);
    for(let i=0;i<32;i++){
      votes[i]+=((a>>>i)&1)?1:-1;
      votes[i+32]+=((b>>>i)&1)?1:-1;
    }
  }
  for(const [key,value] of Object.entries(features)){
    if(typeof value==='string'){
      // Overlapping Unicode trigrams retain local order, spaces and punctuation.
      const chars=['',...value,''];
      for(let i=2;i<chars.length;i++)vote(JSON.stringify([key,...chars.slice(i-2,i+1)]));
    }else if(Array.isArray(value)){
      for(let i=0;i<value.length;i++)vote(JSON.stringify([key,i,value[i]]));
    }else vote(JSON.stringify([key,value]));
  }
  let result='';
  for(let i=0;i<64;i+=4){
    let n=0;
    for(let j=0;j<4;j++)if(votes[i+j]>0)n|=1<<j;
    result+=n.toString(16);
  }
  return result;
}

export function bitDistance(a,b){
  let count=0;
  for(let i=0;i<16;i++){
    let bits=parseInt(a[i],16)^parseInt(b[i],16);
    while(bits){bits&=bits-1;count++;}
  }
  return count;
}

function index(objects){
  const byId=new Map(objects.map(o=>[o.id,o])),parts=new Map();
  return layer=>{
    const parent=byId.get(layer.owner);
    if(!parent)return;
    let item=parent;
    if(layer.id!==layer.owner||parent.type==='vector'&&!layer.backdrop){
      if(!parent.parts)return;
      if(!parts.has(parent))parts.set(parent,new Map(parent.parts.map(p=>[p.id,p])));
      item=parts.get(parent).get(layer.id);
      if(!item)return;
    }
    const scope=parts.get(parent)??byId;
    return {item,parent,a:scope.get(item.a),b:scope.get(item.b),screen:scope.get(item.screen)};
  };
}

function features({item,parent,a,b,screen}){
  const result={};
  for(const [group,keys] of Object.entries(fields)){
    for(const key of keys){
      if(item.layout==='recall'&&['detail','description'].includes(key))continue;
      if(item[key]!==undefined)result[group+'.'+key]=item[key];
    }
  }
  if(item.krea?.id)result['geometry.image']=item.krea.id;
  // A vector part follows its parent. A connector follows all its parents.
  for(const [key,o] of [['parent',parent],['from',a],['to',b],['screen',screen]]){
    if(!o||o===item)continue;
    for(const field of ['x','y','w','h']){
      if(o[field]!==undefined)result[(field==='x'||field==='y'?'position':'size')+'.'+key+field]=o[field];
    }
  }
  return result;
}

function changedGroups(current,prior){
  const changed=new Set();
  for(const key of new Set([...Object.keys(current),...Object.keys(prior)])){
    const a=current[key],b=prior[key];
    if(a!==b&&JSON.stringify(a)!==JSON.stringify(b))changed.add(key.split('.')[0]);
  }
  return [...changed];
}

// Compare directed connectors attached to the very same object. A reused
// caption may be a legitimate relationship type, so report it without editing.
function inspectLinks(active){
  const exits=new Map();
  for(const [layer,{current:{item,parent,a,b}}] of active){
    if(item!==parent||item.type!=='link'||item.wire||item.arrow===false||!a||!b)continue;
    if(!exits.has(a))exits.set(a,[]);
    const label=item.label||'';
    if(label.trim())layer.labelHash=simHash({'text.label':label});
    const others=exits.get(a);
    for(const other of others){
      if(other.b===b){
        layer.duplicatePair=other.layer.number;
        other.layer.duplicatePair=layer.number;
      }
      if(!layer.labelHash||!other.layer.labelHash)continue;
      const bits=bitDistance(layer.labelHash,other.layer.labelHash);
      for(const [left,right] of [[layer,other.layer],[other.layer,layer]]){
        if(!left.closestLabel||bits<left.closestLabel.bits||
            (bits===left.closestLabel.bits&&label===other.label)){
          left.closestLabel={number:right.number,bits,identical:label===other.label};
        }
      }
    }
    others.push({layer,label,b});
  }
}

// Walk the existing undo history on inspection only. No new snapshot store or
// exported fields. Undo, redo and branching edits use the same timeline as the UI.
export function trackEdits(layers,objects,priorPages){
  const lookup=index(objects),active=new Map();
  for(const layer of layers){
    const current=lookup(layer);
    if(!current)continue;
    const data=features(current);
    layer.simHash=simHash(data);
    layer.edits=0;
    active.set(layer,{current,data});
  }
  inspectLinks(active);
  for(const page of priorPages){
    if(!page||!active.size)break;
    const prior=index(page.objects);
    for(const [layer,entry] of active){
      const previous=prior(layer);
      if(!previous){
        layer.added=true;
        active.delete(layer);
        continue;
      }
      if(['item','parent','a','b','screen'].every(k=>entry.current[k]===previous[k]))continue;
      const data=features(previous),changes=changedGroups(entry.data,data);
      if(changes.length){
        if(!layer.edits){
          layer.changes=changes;
          layer.distance=bitDistance(layer.simHash,simHash(data));
        }
        layer.edits++;
      }
      entry.current=previous;
      entry.data=data;
    }
  }
}

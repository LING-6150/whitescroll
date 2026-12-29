// Each scene ties one sentence to one figure. Numbers and coordinates come from
// `data`, saved by src/demo_start.py from the engine. Only the parabola is
// computed here, with the functions of labs/square-graph.js.
const color={ink:'#10231f',soft:'#566b65',green:'#087966',red:'#c8372b',blue:'#1d5fb8',
  sun:'#ffb11f',umbra:'#24124d',partial:'#8c7bc0',guess:'#7a4bb5',mark:'#ffe04a'};
const serif={'font-family':'Literata,Georgia,serif','font-weight':500};
const round=n=>+n.toFixed(1);
const clamp=(n,low,high)=>Math.min(high,Math.max(low,n));
const range=(low,high)=>Array.from({length:high-low+1},(_,i)=>low+i);
export const minus=n=>String(n).replace('-','−');
const article=n=>[8,8.5,11,18].includes(n)?'an':'a';
const Article=n=>article(n)==='an'?'An ':'A ';
const other=direction=>direction==='up'?'down':'up';

const tag=(name,attributes,body='')=>
  `<${name} ${Object.entries(attributes).map(([k,v])=>`${k}="${v}"`).join(' ')}>${body}</${name}>`;
const line=(x,y,u,v,more={})=>
  tag('path',{d:`M${round(x)} ${round(y)}L${round(u)} ${round(v)}`,fill:'none','stroke-linecap':'round',...more});
const text=(x,y,body,size,more={})=>
  tag('text',{x:round(x),y:round(y),'font-size':round(size),'font-weight':600,'text-anchor':'middle',fill:color.ink,...more},body);
function arrow(x,y,u,v,stroke,width){
  const length=Math.hypot(u-x,v-y);
  if(length<2)return '';
  const dx=(u-x)/length,dy=(v-y)/length,head=Math.min(width*3.4,length*.7);
  const corner=side=>`${round(u-dx*head-dy*side)} ${round(v-dy*head+dx*side)}`;
  return line(x,y,u-dx*head*.8,v-dy*head*.8,{stroke,'stroke-width':width,'stroke-linecap':'butt'})+
    tag('path',{d:`M${round(u)} ${round(v)}L${corner(head/2)} ${corner(-head/2)}Z`,fill:stroke});
}

const term=n=>n?(n<0?' − ':' + ')+Math.abs(n):'';
const vertexForm=(h,k)=>'y = '+(h?'(x'+term(-h)+')²':'x²')+term(k);
const expanded=(h,k)=>'y = x²'+(h?term(-2*h)+'x':'')+term(h*h+k);
function curve(h,k){
  const x=h*32,y=-k*32,half=32*Math.sqrt(8-k);
  return 'M'+(x-half)+' -256 Q'+x+' '+(2*y+256)+' '+(x+half)+' -256';
}
// Exact fractions stay exact in words. The drawing shows a short decimal.
function short(value){
  if(!value.includes('/'))return minus(value);
  const [a,b]=value.split('/');
  return '≈ '+(a/b).toFixed(2);
}

// A small double arrow and a word, shown until the visitor first drags in a scene.
function cue(x,y,body,u,{vertical=false,start=false}={}){
  const size=14*u,half=8*u,tip=3.5*u,ax=start?x+half:x-body.length*3.9*u-half,ay=y-size*.35;
  const d=vertical?
    `M${ax} ${ay-half}V${ay+half}M${ax-tip} ${ay-half+tip}L${ax} ${ay-half}L${ax+tip} ${ay-half+tip}M${ax-tip} ${ay+half-tip}L${ax} ${ay+half}L${ax+tip} ${ay+half-tip}`:
    `M${ax-half} ${ay}H${ax+half}M${ax-half+tip} ${ay-tip}L${ax-half} ${ay}L${ax-half+tip} ${ay+tip}M${ax+half-tip} ${ay-tip}L${ax+half} ${ay}L${ax+half-tip} ${ay+tip}`;
  return tag('g',{class:'cue'},tag('path',{d,fill:'none',stroke:color.ink,'stroke-width':1.8*u,'stroke-linecap':'round','stroke-linejoin':'round'})+
    text(start?ax+half+5*u:x+half,y,body,size,start?{'text-anchor':'start'}:{}));
}

/* `view` holds what the page knows: {narrow, width, hint, guess} and, for a case
   the engine declines, {edge, before, changed}. In `words`, an object is an
   editable word and `v` names the value it changes. `links` ties each handle in
   the figure to its words. */
export function makeScenes(data){
  const {eclipse:sky,circuit:wires,ramp:slope}=data;
  const [cx,cy]=slope.center;

  // What each engine refusal means: the result on Earth in two short lines, and in one sentence.
  const verdicts=[
    [/^The full shadow ends/,'No total','eclipse','No total eclipse'],
    [/^The shadow footprint/,'Too thin','to draw','Total eclipse too thin to draw'],
    [/^Both shadow boundaries/,'Too wide','to draw','Partial shadow too wide to draw'],
    [/./,'Too close','to draw','Moon and Earth too close to draw']
  ];

  const eclipse={
    name:'Eclipse',shape:'wide',state:{r:30,k:250},links:{moon:['k','r']},handleAxis:view=>view.narrow?'y':'x',
    vars:{r:{list:sky.moons,label:'Moon radius',px:9},k:{list:sky.distances,label:'Moon to Earth distance',px:2}},
    words:s=>['A Moon of radius ',{v:'r',t:s.r},' passes ',{v:'k',t:s.k},' from Earth. Where does its shadow fall?'],
    row:s=>sky.rows[sky.distances.indexOf(s.k)][sky.moons.indexOf(s.r)],
    drawn:s=>Array.isArray(eclipse.row(s)),
    call:s=>({tool:'render_shadow',keys:['blockerRadius','sourceDistance','receiverDistance'],
      input:{op:'shadow',args:{source:'Sun',blocker:'Moon',receiver:'Earth',surface:'sphere',
        umbra:'Total eclipse',penumbra:'Partial eclipse',geometry:{sourceRadius:sky.sun,blockerRadius:s.r,
          receiverRadius:sky.earth,sourceDistance:sky.total-s.k,receiverDistance:s.k}}}}),
    // The closest state the engine does draw, changing one value.
    edge(s,order){
      for(const v of order){
        const {list}=eclipse.vars[v],from=list.indexOf(s[v]);
        for(let step=1;step<list.length;step++)for(const i of [from-step,from+step])
          if(i in list&&eclipse.drawn({...s,[v]:list[i]}))return {v,state:{...s,[v]:list[i]}};
      }
    },
    svg(s,view){
      // Phones turn the row of bodies upright. Only the axes swap.
      const up=view.narrow,at=(x,y)=>up?[y,x]:[x,y];
      const box=up?[-90,66,540,820]:[56,56,836,272],u=box[2]/view.width;
      const drawn=eclipse.drawn(s),moon=770-s.k,small=view.width<560;
      const path=(...points)=>{
        let d='';
        for(let i=0;i<points.length;i+=2){
          const [x,y]=at(points[i],points[i+1]);
          d+=(i?'L':'M')+round(x)+' '+round(y);
        }
        return d;
      };
      const disc=(x,r,more)=>{const [px,py]=at(x,180);return tag('circle',{cx:px,cy:py,r,...more});};
      const mirror=y=>360-y;
      const arc=(x,y)=>{const [px,py]=at(x,y);return `A${sky.earth} ${sky.earth} 0 0 ${up?1:0} ${round(px)} ${round(py)}`;};
      // The saved rays for one state the engine drew, and where they touch the Moon.
      const rays=state=>{
        const [a,b,c,d,e,f,g,h]=eclipse.row(state),x0=770-state.k; // inner ray a,b to c,d and outer ray e,f to g,h
        // Rays touch the Moon at the foot of the perpendicular from its center.
        const touch=(x,y,p,q)=>{
          const t=((x0-x)*(p-x)+(180-y)*(q-y))/((p-x)**2+(q-y)**2);
          return [x+t*(p-x),y+t*(q-y)];
        };
        const [ix,iy]=touch(a,b,c,d),[ox,oy]=touch(e,f,g,h),top=Math.min(h,mirror(h));
        return {a,b,c,d,e,f,g,h,x0,ix,iy,ox,oy,top,bottom:mirror(top)};
      };
      // Light and shadow for the current state: [behind Earth, on Earth, labels].
      const light=()=>{
        const {a,b,c,d,e,f,g,h,ix,iy,ox,oy,top,bottom}=rays(s);
        const shade=(d,fill)=>tag('path',{class:'shade',d,fill});
        const ray=(x,y,p,q,inner)=>line(...at(x,y),...at(p,q),{class:'ray',pathLength:1,
          stroke:inner?'#e08a00':'#b9a16a','stroke-width':(inner?1.8:1.1)*u});
        const band=(from,to,stroke)=>tag('path',{class:'shade',d:path(...from)+arc(...to),fill:'none',stroke,
          'stroke-width':7*u,'stroke-linecap':'butt'});
        const behind=tag('path',{d:path(a,b,ix,iy,ix,mirror(iy),a,mirror(b))+'Z',fill:'#fff3c4'})+
          shade(path(ox,Math.min(oy,mirror(oy)),g,top)+arc(g,bottom)+
            path(ox,Math.max(oy,mirror(oy))).replace('M','L')+'Z','url(#hatch)')+
          shade(path(ix,iy,c,d)+arc(c,mirror(d))+path(ix,mirror(iy)).replace('M','L')+'Z',color.umbra)+
          ray(e,f,g,h)+ray(e,mirror(f),g,mirror(h))+ray(a,b,c,d,true)+ray(a,mirror(b),c,mirror(d),true);
        const bands=band([g,top],[c,d],color.partial)+band([c,mirror(d)],[g,bottom],color.partial)+
          band([c,d],[c,mirror(d)],color.umbra);
        const total={fill:color.umbra,class:'shade'},partial={fill:'#5e4ca0',class:'shade','text-anchor':'start'};
        const labels=up?text(180,c+30*u,'Total',14*u,total)+text(bottom+16*u,g-4*u,'Partial',14*u,partial):
          text(c+16*u,180+5*u,small?'Total':'Total eclipse',15*u,{...total,'text-anchor':'start'})+
          text(g+20*u,(top+d)/2-3+5*u,'Partial',15*u,partial);
        return [behind,bands,labels];
      };
      // The closest state the engine did draw, as outlines only. Solid shapes always show the current state.
      const reference=({v,state})=>{
        const {a,b,c,d,g,h,x0,ox,oy,top,bottom}=rays(state),ink='#6a57a8';
        const dash=(d,width)=>tag('path',{d,fill:'none',stroke:ink,'stroke-width':width*u,'stroke-dasharray':`${6*u} ${4*u}`});
        const pair=(x,y,p,q)=>path(x,y,p,q)+path(x,mirror(y),p,mirror(q));
        const [lx,ly]=up?[bottom+3*u,g-5*u]:[ox+.7*(g-ox),Math.min(oy,mirror(oy))*.3+top*.7-3*u],
          end=up?[180+sky.earth+4*u,ly]:[lx,56+(small?12:34)*u];
        const name=eclipse.named(v,state),note={fill:'#5e4ca0'};
        return [dash(pair(a,b,c,d),1.3)+dash(pair(ox,oy,g,h),1.1)+
            (v==='k'?disc(x0,state.r,{fill:'none',stroke:ink,'stroke-width':1.3*u,'stroke-dasharray':`${4*u} ${3*u}`}):''),
          dash(path(c,d)+arc(c,mirror(d)),4)+line(lx,ly,...end,{stroke:ink,'stroke-width':u})+
            (up?text(end[0]+5*u,ly+1*u,'Reference',13*u,{...note,'text-anchor':'start'})+
              text(end[0]+5*u,ly+17*u,name,13*u,{...note,'text-anchor':'start'}):
              text(small?705:lx,end[1]-6*u,'Reference · '+name,14*u,{...note,...(small?{'text-anchor':'end'}:{})}))];
      };
      // The result for the current state, where a total eclipse would be named.
      const result=()=>{
        const [,first,second]=eclipse.verdict(s),size=up?Math.min(14*u,36):15*u,[x,y]=at(770,180);
        const third=up||small?'':text(x,y+size*1.75,'at '+eclipse.named(eclipse.cause(view),s),14*u,{'font-weight':500});
        const base=y-(third?size*.75:size*.25);
        return text(x,base,first,size,{'font-weight':700})+text(x,base+size*1.22,second,size,{'font-weight':700})+third;
      };
      const earth=disc(770,sky.earth,{fill:'#dbe8fb',stroke:color.blue,'stroke-width':2*u});
      let out='';
      if(drawn){
        const [behind,bands,labels]=light();
        out+=behind+earth+bands+labels;
      }else if(view.edge){
        const [behind,front]=reference(view.edge);
        out+=tag('g',{class:'ghost'},behind)+earth+tag('g',{class:'ghost'},front)+result();
      }else out+=earth+result();
      out+=disc(130,sky.sun,{fill:color.sun})+tag('g',{'data-handle':'moon'},
        disc(moon,Math.max(s.r+20,34*u),{fill:'transparent'})+
        disc(moon,s.r+5.5*u,{class:'ring',fill:'none',stroke:color.mark,'stroke-width':8*u})+disc(moon,s.r,{fill:color.ink}));
      out+=up?text(180-sky.sun-34*u,135,'Sun',15*u)+text(180-s.r-46*u,moon+5*u,'Moon',15*u)+
          text(180-sky.earth-10*u,834,'Earth',15*u,{'text-anchor':'end'}):
        text(130,266,'Sun',15*u)+text(moon,180+s.r+32*u,'Moon',15*u)+text(770,316,'Earth',15*u);
      if(view.hint&&drawn)out+=up?cue(180+s.r+24*u,moon+5*u,'Drag',u,{vertical:true,start:true}):
        cue(moon,180-s.r-26*u,'Drag the Moon',u);
      const defs=tag('defs',{},tag('pattern',{id:'hatch',width:3.6*u,height:3.6*u,patternUnits:'userSpaceOnUse'},
        '<rect width="100%" height="100%" fill="#efeaf9"/>'+tag('path',{stroke:'#7a68b3','stroke-width':.9*u,
          d:up?`M${1.8*u} 0V${3.6*u}`:`M0 ${1.8*u}H${3.6*u}`})));
      return {box,body:defs+out,label:drawn?'The Sun, Moon and Earth in line. The Moon’s shadow falls on Earth.':
        `The Sun, Moon and Earth. ${eclipse.verdict(s)[3]} at radius ${s.r} and distance ${s.k}.`+
          (view.edge?` The dashed shadow is a reference at ${eclipse.named(view.edge.v,view.edge.state)}.`:'')};
    },
    named:(v,state)=>v==='k'?`distance ${state.k}`:`radius ${state.r}`,
    verdict:s=>verdicts.find(([pattern])=>pattern.test(sky.refusals[eclipse.row(s)].message)),
    // The value to blame: the one last changed, or for a shared link the one the reference changes.
    cause:({changed,edge})=>changed??edge?.v??'r',
    say(s,view){
      const row=eclipse.row(s),across=(state,i=3)=>round(2*Math.abs(eclipse.row(state)[i]-180));
      if(Array.isArray(row))
        return `<p>Total eclipse across <span class="val">${across(s)}</span> of Earth’s ${2*sky.earth}, partial across <span class="val">${across(s,7)}</span>. Model sizes, not real ones.</p>`;
      const {why}=sky.refusals[row],{edge,before}=view,v=eclipse.cause(view),[pattern,,,verdict]=eclipse.verdict(s);
      const start=before&&eclipse.drawn(before)&&before[v]!==edge?.state[v]&&
        Object.keys(s).every(key=>key===v||before[key]===s[key])?before:null;
      const narrows=pattern===verdicts[0][0]||pattern===verdicts[1][0];
      // Both widths are saved engine results, so the trend needs no new calculation.
      const trend=narrows&&start&&edge?.v===v&&across(start)>across(edge.state)?
        `The full shadow narrows from <span class="val">${across(start)}</span> at ${eclipse.named(v,start)} to <span class="val">${across(edge.state)}</span> at ${edge.state[v]}. `:'';
      const go=(name,label)=>`<button data-go="${name}">${label}</button>`;
      return `<p class="what"><b>${verdict} at radius ${s.r} and distance ${s.k}.</b>${edge?`<span class="ref"> The dashed shadow is a reference at ${eclipse.named(edge.v,edge.state)}.</span>`:''}</p>
        <p class="more" id="why"${view.why?' data-open':''}>${trend}${why}</p>
        <p class="ways">${edge?go('edge',`Use ${eclipse.named(edge.v,edge.state)}`):''}${start?go('before',`Back to ${start[v]}`):''}<button data-why aria-expanded="${!!view.why}" aria-controls="why">Why?</button></p>`;
    },
    drag:(s,handle,p,start,view)=>({k:clamp(Math.round(770-(view.narrow?p.y:p.x)),sky.distances[0],sky.distances.at(-1))}),
  };

  const circuit={
    name:'Circuit',shape:'wide',state:{v:12,a:4,b:8},links:{v:['v'],a:['a'],b:['b']},
    vars:{v:{list:wires.volts,label:'Battery voltage',unit:' V',px:16},
      a:{list:wires.ohms,label:'First resistor',unit:' Ω',px:9},b:{list:wires.ohms,label:'Second resistor',unit:' Ω',px:9}},
    words:s=>[Article(s.v),{v:'v',t:s.v+' V'},' battery drives '+article(s.a)+' ',{v:'a',t:s.a+' Ω'},
      ' and '+article(s.b)+' ',{v:'b',t:s.b+' Ω'},' resistor in series. Where does the voltage go?'],
    row:s=>wires.rows[wires.volts.indexOf(s.v)][wires.ohms.indexOf(s.a)][wires.ohms.indexOf(s.b)].split('|'),
    call:s=>({tool:'solve_science',keys:['volts','ohms'],input:{op:'series_dc',args:{volts:s.v,ohms:[s.a,s.b]}}}),
    svg(s,view){
      const up=view.width<560,box=up?[-12,6,822,372]:[-24,26,846,292],u=box[2]/view.width;
      const [current,first,second]=circuit.row(s),size=(up?19:25)*u,high=size*1.42;
      const label=(x,y,body,more)=>text(x,y,body,size,{...serif,...more});
      const chip=(x,y,wide,body)=>tag('rect',{x:round(x-wide/2),y:round(y-high),width:round(wide),height:round(high),
        rx:round(7*u),fill:color.mark,class:'ring'})+label(x,y-high*.29,body);
      let out=wires.paths.map(([d],i)=>tag('path',{d,fill:'none',stroke:i?color.green:color.ink,'stroke-width':3,
        'stroke-linejoin':'round','stroke-linecap':'round'})).join('');
      for(const [x,ohms,drop,handle] of [[306,s.a,first,'a'],[492,s.b,second,'b']]){
        out+=tag('g',{'data-handle':handle},tag('rect',{x:x-60,y:130,width:120,height:140,fill:'transparent'})+
          tag('path',{d:'M-32 0 H-24 V-11 H24 V11 H-24 V0 M24 0 H32',transform:`translate(${x} 240)`,class:'ring',fill:color.mark,
            stroke:color.ink,'stroke-width':3,'stroke-linejoin':'round'})+chip(x,214,(up?66:78)*u,ohms+' Ω'))+
          label(x+(up?(handle==='a'?-16:16):0),262+size*1.1,short(drop)+' V',{fill:color.green});
      }
      // Phones have no room for a third reading under the wire.
      const [ax,ay]=up?[620,104-size*.55]:[602,262+size*1.1];
      out+=[120,678].map(x=>tag('circle',{cx:x,cy:240,r:6,fill:color.ink})).join('')+
        tag('g',{'data-handle':'v'},tag('rect',{x:349,y:40,width:100,height:92,fill:'transparent'})+
          chip(399,72,(up?74:84)*u,s.v+' V'))+label(ax,ay,short(current)+' A',{fill:color.green});
      if(view.hint)out+=cue(up?399:306,up?262+size*1.1+30*u:214-high-12*u,up?'Drag a yellow value':'Drag to change',u);
      return {box,body:out,label:`Series circuit. ${s.v} volts, ${s.a} ohms and ${s.b} ohms, ${current} amperes.`};
    },
    say(s){
      const [current,first,second]=circuit.row(s).map(minus);
      return `<p>The same <span class="val">${current} A</span> flows everywhere. The drops are <span class="val">${first} V</span> and <span class="val">${second} V</span>, and they add up to ${s.v} V.</p>`;
    },
    drag:(s,handle,p,start)=>({[handle]:handle==='v'?
      clamp(start.state.v+3*Math.round((p.x-start.x)/22),wires.volts[0],wires.volts.at(-1)):
      clamp(Math.round(start.state[handle]+(p.x-start.x)/14),wires.ohms[0],wires.ohms.at(-1))}),
  };

  const friction={
    name:'Friction',shape:'square',state:{m:2,dir:'up',mu:.2},links:{flip:['dir']},
    vars:{m:{list:slope.masses,label:'Mass',unit:' kg',px:9},dir:{flip:['up','down'],label:'Direction of motion'},
      mu:{list:slope.frictions,label:'Coefficient of kinetic friction',px:9,digits:2}},
    words:s=>[Article(s.m),{v:'m',t:s.m+' kg'},' block slides ',{v:'dir',t:s.dir+'hill'},
      ' on a 30° ramp with <span class="nowrap">μ<sub>k</sub> = ',{v:'mu',t:s.mu.toFixed(2)},'.</span> Which way does friction point?'],
    row:s=>slope.rows[s.dir][slope.masses.indexOf(s.m)][slope.frictions.indexOf(s.mu)],
    call:s=>({tool:'ramp_inputs',keys:['mass','mu','motion'],
      input:{mass:String(s.m),gravity:'9.8',mu:s.mu.toFixed(2),motion:s.dir},
      note:'Read straight from the sentence. No model needed.'}),
    svg(s,view){
      const {guess}=view,box=[8,26,384,364],u=box[2]/view.width,uphill=s.dir==='up',side=uphill?1:-1;
      const [,,,,,weight,normal,force]=friction.row(s);
      const polygon=(points,more)=>tag('path',{d:'M'+points.slice(0,-2).join(' ')+'Z','stroke-linejoin':'round',...more});
      const label=(x,y,body,fill)=>text(x,y,body,14.5*u,{fill});
      let out=polygon(slope.ramp,{fill:'#eaf1ef',stroke:color.ink,'stroke-width':2.4*u})+
        polygon(slope.block,{fill:'#ffd9a3',stroke:'#a65a10','stroke-width':2.2*u})+label(262,318,'30°',color.soft)+
        arrow(cx,cy,...weight,color.blue,4*u)+label(weight[0],weight[1]+17*u,'Weight',color.blue)+
        arrow(cx,cy,...normal,color.green,4*u)+label(normal[0]-36*u,normal[1]+6,'Normal',color.green);
      // The motion arrow sits clear of the forces and parallel to the slope.
      const [mx,my]=[318,150];
      out+=tag('g',{'data-handle':'flip',style:'cursor:pointer'},
        line(mx-38.1,my-22,mx+38.1,my+22,{class:'ring',stroke:color.mark,'stroke-width':22*u})+
        arrow(mx+side*31.2,my+side*18,mx-side*34.6,my-side*20,color.ink,3.2*u)+label(mx+18,my-24*u,'Motion',color.ink));
      if(guess){
        const [x,y]=guess.point;
        out+=line(cx,cy,x,y,{stroke:color.guess,'stroke-width':4*u,'stroke-dasharray':guess.done?`${8*u} ${8*u}`:'none'})+
          arrow(cx+(x-cx)*.8,cy+(y-cy)*.8,x,y,color.guess,4*u);
      }
      if(force&&(!guess||guess.done)){
        const [x,y]=force;
        out+=tag('g',{'data-handle':'friction'},line(cx,cy,x,y,{stroke:'transparent','stroke-width':34*u})+
          tag('circle',{cx:x,cy:y,r:22*u,fill:'transparent'})+tag('circle',{cx:x,cy:y,r:10*u,class:'ring',fill:color.mark})+
          arrow(cx,cy,x+side*6.1*u,y+side*3.5*u,color.red,5*u))+
          (uphill?label(Math.max(x+34*u,298),Math.max(y-10*u,212),'Friction',color.red):
            label(Math.min(x-34*u,110),Math.min(y-12*u,138),'Friction',color.red));
      }
      return {box,body:out,label:`A block sliding ${s.dir}hill. Friction ${friction.row(s)[2]}.`};
    },
    facts(s){
      const names=['Weight','Normal','Friction','Net force','Acceleration'],[weight,normal,force,net,acceleration]=friction.row(s);
      const colors=[color.blue,color.green,color.red,color.ink,color.ink];
      return [weight,normal,force,net,acceleration].map((value,i)=>{
        const [amount,unit,...direction]=value.split(' ');
        return `<div><dt style="color:${colors[i]}">${names[i]}</dt><dd>${amount} ${unit} <small>${direction.join(' ')}</small></dd></div>`;
      }).join('');
    },
    say(s,view){
      if(!s.mu)return '<p>With μₖ = 0 the block slides without friction in either direction.</p>';
      const {guess}=view,actual=other(s.dir);
      if(!guess?.done)return '<p>Think it points the other way? <b>Pull the red arrow</b> there and see.</p>';
      const right=guess.direction===actual;
      return `<p><b style="color:${right?color.green:color.red}">${right?'Correct.':'Not quite.'}</b> Friction opposes the ${s.dir}hill slide, so it points ${actual}hill.</p>`;
    },
    drag(s,handle,p,start,view){
      if(handle!=='friction')return {};
      const length=Math.hypot(p.x-cx,p.y-cy)||1,scale=Math.min(110,length)/length;
      view.guess={point:[cx+(p.x-cx)*scale,cy+(p.y-cy)*scale]};
      return {};
    },
    // Judge the arrow the visitor drew, then show the engine's arrow beside it.
    drop(s,handle,view){
      if(handle==='flip')return {state:{dir:other(s.dir)}};
      if(!view.guess)return {};
      const [x,y]=[view.guess.point[0]-cx,view.guess.point[1]-cy];
      const along=x*Math.sqrt(3)+y,across=y*Math.sqrt(3)-x,side=Math.sign(along);
      if(Math.hypot(x,y)<24||Math.abs(across)>.47*Math.abs(along)){
        view.guess=null;
        return {notice:'<p><b>Try again along the slope.</b> Friction acts parallel to the ramp.</p>'};
      }
      view.guess={done:true,direction:along<0?'up':'down',point:[cx+side*74.5,cy+side*43]};
      return {};
    },
  };

  const parabola={
    name:'Parabola',shape:'square',state:{h:2,k:-1},links:{vertex:['h','k']},
    vars:{h:{list:range(-5,5),label:'Horizontal position of the vertex',px:14},
      k:{list:range(-5,5),label:'Vertical position of the vertex',px:14}},
    words:s=>['Draw a parabola that opens upward with its vertex <span class="nowrap">at (',{v:'h',t:minus(s.h)},', ',
      {v:'k',t:minus(s.k)},').</span>'],
    call:s=>({keys:['h','k'],input:{h:s.h,k:s.k},note:'Your browser computes the curve and both equations from these two values.'}),
    svg(s,view){
      const box=[-262,-256,524,486],u=box[2]/view.width,x=32*s.h,y=-32*s.k;
      let grid='',out='';
      for(let n=-7;n<=7;n++)if(n)grid+=`M${n*32} -256V224M-256 ${n*32}H256`;
      out+=tag('path',{d:grid,stroke:'#e3ebe8','stroke-width':u,fill:'none'})+
        tag('path',{d:'M-256 0H256M0 224V-256',stroke:'#7d938d','stroke-width':1.6*u,fill:'none'});
      // Write the vertex beside the point, away from the y-axis and off the x-axis.
      const side=s.h<0?-1:1;
      let base=y+20*u;
      if(base>-5*u&&base<13*u)base=15*u;
      // Leave out a tick number that would touch the vertex label or the curve.
      const height=px=>-32*((px/32-s.h)**2+s.k);
      const clear=(px,py)=>{
        const along=(px-x)*side;
        if(Math.hypot(px-x,py-y)<=30*u||Math.abs(px-x)<=1||
           along>0&&along<96*u&&Math.abs(py-(base-5*u))<20*u)return false;
        const near=[height(px-13),height(px+13),height(clamp(x,px-13,px+13))];
        return Math.min(...near)>=py+14||Math.max(...near)<=py-14;
      };
      const tick={fill:color.soft,'font-weight':500};
      for(const n of [-6,-4,-2,2,4,6]){
        if(clear(32*n,18))out+=text(32*n,20,minus(n),12.5*u,tick);
        if(clear(-18,-32*n))out+=text(-18,-32*n+5,minus(n),12.5*u,tick);
      }
      out+=tag('path',{d:curve(s.h,s.k),fill:'none',stroke:color.green,'stroke-width':4.5*u})+
        tag('g',{'data-handle':'vertex'},tag('circle',{cx:x,cy:y,r:30*u,fill:'transparent'})+
          tag('circle',{cx:x,cy:y,r:17*u,class:'ring',fill:color.mark})+tag('circle',{cx:x,cy:y,r:8*u,fill:color.ink}))+
        text(x+side*24*u,base,`(${minus(s.h)}, ${minus(s.k)})`,15*u,{'text-anchor':side<0?'end':'start',stroke:'#fff','stroke-width':5*u,'paint-order':'stroke'});
      return {box,body:out,label:`${vertexForm(s.h,s.k)}, vertex at ${minus(s.h)}, ${minus(s.k)}`};
    },
    facts:s=>`<div><dt>Vertex form</dt><dd>${vertexForm(s.h,s.k)}</dd></div><div><dt>Expanded form</dt><dd>${expanded(s.h,s.k)}</dd></div>`,
    say:()=>'<p><b>Drag the vertex.</b> Both equations and the sentence follow it.</p>',
    drag:(s,handle,p)=>({h:clamp(Math.round(p.x/32),-5,5),k:clamp(Math.round(-p.y/32),-5,5)}),
  };

  return {eclipse,circuit,friction,parabola};
}

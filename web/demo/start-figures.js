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

/* `view` holds what the page knows: {narrow, width, hint, guess}. In `words`,
   an object is an editable word and `v` names the value it changes. */
export function makeScenes(data){
  const {eclipse:sky,circuit:wires,ramp:slope}=data;
  const [cx,cy]=slope.center;

  const eclipse={
    name:'Eclipse',shape:'wide',state:{r:30,k:250},handleAxis:view=>view.narrow?'y':'x',
    vars:{r:{list:sky.moons,label:'Moon radius',px:9},k:{list:sky.distances,label:'Moon to Earth distance',px:2}},
    words:s=>['A Moon of radius ',{v:'r',t:s.r},' passes ',{v:'k',t:s.k},' from Earth. Where does its shadow fall?'],
    row:s=>sky.rows[sky.distances.indexOf(s.k)][sky.moons.indexOf(s.r)],
    drawn:s=>Array.isArray(eclipse.row(s)),
    call:s=>({tool:'render_shadow',keys:['blockerRadius','sourceDistance','receiverDistance'],
      input:{op:'shadow',args:{source:'Sun',blocker:'Moon',receiver:'Earth',surface:'sphere',
        umbra:'Total eclipse',penumbra:'Partial eclipse',geometry:{sourceRadius:sky.sun,blockerRadius:s.r,
          receiverRadius:sky.earth,sourceDistance:sky.total-s.k,receiverDistance:s.k}}}}),
    svg(s,view){
      // Phones turn the row of bodies upright. Only the axes swap.
      const up=view.narrow,at=(x,y)=>up?[y,x]:[x,y];
      const box=up?[-90,64,540,772]:[56,56,836,272],u=box[2]/view.width;
      const row=eclipse.row(s),drawn=Array.isArray(row),moon=770-s.k;
      const path=(...points)=>{
        let d='';
        for(let i=0;i<points.length;i+=2){
          const [x,y]=at(points[i],points[i+1]);
          d+=(i?'L':'M')+round(x)+' '+round(y);
        }
        return d;
      };
      const disc=(x,r,more)=>{const [px,py]=at(x,180);return tag('circle',{cx:px,cy:py,r,...more});};
      let out='';
      if(drawn){
        const [a,b,c,d,e,f,g,h]=row; // inner ray a,b to c,d and outer ray e,f to g,h
        const mirror=y=>360-y;
        // Rays touch the Moon at the foot of the perpendicular from its center.
        const touch=(x,y,p,q)=>{
          const t=((moon-x)*(p-x)+(180-y)*(q-y))/((p-x)**2+(q-y)**2);
          return [x+t*(p-x),y+t*(q-y)];
        };
        const [ix,iy]=touch(a,b,c,d),[ox,oy]=touch(e,f,g,h);
        const arc=(x,y)=>{const [px,py]=at(x,y);return `A${sky.earth} ${sky.earth} 0 0 ${up?1:0} ${round(px)} ${round(py)}`;};
        const top=Math.min(h,mirror(h)),bottom=mirror(top);
        const shade=(d,fill)=>tag('path',{class:'shade',d,fill});
        const ray=(x,y,p,q,inner)=>line(...at(x,y),...at(p,q),{class:'ray',pathLength:1,
          stroke:inner?'#e08a00':'#b9a16a','stroke-width':(inner?1.8:1.1)*u});
        const band=(from,to,stroke)=>tag('path',{class:'shade',d:path(...from)+arc(...to),fill:'none',stroke,
          'stroke-width':7*u,'stroke-linecap':'butt'});
        out+=tag('path',{d:path(a,b,ix,iy,ix,mirror(iy),a,mirror(b))+'Z',fill:'#fff3c4'})+
          shade(path(ox,Math.min(oy,mirror(oy)),g,top)+arc(g,bottom)+
            path(ox,Math.max(oy,mirror(oy))).replace('M','L')+'Z','url(#hatch)')+
          shade(path(ix,iy,c,d)+arc(c,mirror(d))+path(ix,mirror(iy)).replace('M','L')+'Z',color.umbra)+
          ray(e,f,g,h)+ray(e,mirror(f),g,mirror(h))+ray(a,b,c,d,true)+ray(a,mirror(b),c,mirror(d),true)+
          disc(770,sky.earth,{fill:'#dbe8fb',stroke:color.blue,'stroke-width':2*u})+
          band([g,top],[c,d],color.partial)+band([c,mirror(d)],[g,bottom],color.partial)+
          band([c,d],[c,mirror(d)],color.umbra);
        const total={fill:color.umbra,class:'shade'},partial={fill:'#5e4ca0',class:'shade','text-anchor':'start'};
        out+=up?text(180,c+30*u,'Total',14*u,total)+text(bottom+16*u,g-4*u,'Partial',14*u,partial):
          text(c+16*u,180+5*u,'Total eclipse',15*u,{...total,'text-anchor':'start'})+
          text(g+20*u,(top+d)/2-3+5*u,'Partial',15*u,partial);
      }else out+=disc(770,sky.earth,{fill:'none',stroke:color.blue,'stroke-width':2*u,'stroke-dasharray':`${5*u} ${6*u}`});
      out+=disc(130,sky.sun,{fill:color.sun})+tag('g',{'data-handle':'moon'},
        disc(moon,Math.max(s.r+20,34*u),{fill:'transparent'})+
        disc(moon,s.r+5.5*u,{fill:'none',stroke:color.mark,'stroke-width':8*u})+disc(moon,s.r,{fill:color.ink}));
      out+=up?text(180-sky.sun-34*u,135,'Sun',15*u)+text(180-s.r-46*u,moon+5*u,'Moon',15*u)+
          text(180-sky.earth-12*u,800,'Earth',15*u,{'text-anchor':'end'}):
        text(130,266,'Sun',15*u)+text(moon,180+s.r+32*u,'Moon',15*u)+text(770,316,'Earth',15*u);
      if(view.hint){
        const tip={fill:color.soft,'font-weight':500},side=180+s.r+52*u;
        out+=tag('g',{class:'swap'},up?text(side,moon-3*u,'Drag the',14*u,tip)+text(side,moon+15*u,'Moon',14*u,tip):
          text(moon,180-s.r-26*u,'Drag the Moon',15*u,tip));
      }
      if(up)out=tag('g',{'clip-path':'url(#cut)'},out);
      const defs=tag('defs',{},'<clipPath id="cut"><rect x="-400" y="-400" width="1200" height="1236"/></clipPath>'+
        tag('pattern',{id:'hatch',width:3.6*u,height:3.6*u,patternUnits:'userSpaceOnUse'},
          '<rect width="100%" height="100%" fill="#efeaf9"/>'+tag('path',{stroke:'#7a68b3','stroke-width':.9*u,
            d:up?`M${1.8*u} 0V${3.6*u}`:`M0 ${1.8*u}H${3.6*u}`})));
      return {box,body:defs+out,label:drawn?'The Sun, Moon and Earth in line. The Moon’s shadow falls on Earth.':
        'The Sun, Moon and Earth without a shadow, because this case is not drawn.'};
    },
    say(s){
      const row=eclipse.row(s);
      if(!Array.isArray(row)){
        const {message,why}=sky.refusals[row];
        return `<p><b>Whitescroll won’t draw this one.</b> <q>${message}</q> ${why} <button data-back>Back to the last figure</button></p>`;
      }
      const across=y=>round(2*Math.abs(y-180));
      return `<p>Total eclipse across <span class="val">${across(row[3])}</span> of Earth’s ${2*sky.earth}, partial across <span class="val">${across(row[7])}</span>. Sizes are for the model, not astronomical.</p>`;
    },
    drag:(s,handle,p,start,view)=>({k:clamp(Math.round(770-(view.narrow?p.y:p.x)),sky.distances[0],sky.distances.at(-1))}),
  };

  const circuit={
    name:'Circuit',shape:'wide',state:{v:12,a:4,b:8},
    vars:{v:{list:wires.volts,label:'Battery voltage',unit:' V',px:16},
      a:{list:wires.ohms,label:'First resistor',unit:' Ω',px:9},b:{list:wires.ohms,label:'Second resistor',unit:' Ω',px:9}},
    words:s=>[Article(s.v),{v:'v',t:s.v+' V'},' battery drives '+article(s.a)+' ',{v:'a',t:s.a+' Ω'},
      ' and '+article(s.b)+' ',{v:'b',t:s.b+' Ω'},' resistor in series. Where does the voltage go?'],
    row:s=>wires.rows[wires.volts.indexOf(s.v)][wires.ohms.indexOf(s.a)][wires.ohms.indexOf(s.b)].split('|'),
    call:s=>({tool:'solve_science',keys:['volts','ohms'],input:{op:'series_dc',args:{volts:s.v,ohms:[s.a,s.b]}}}),
    svg(s,view){
      const up=view.narrow,box=up?[-12,6,822,340]:[-24,26,846,292],u=box[2]/view.width;
      const [current,first,second]=circuit.row(s),size=(up?19:25)*u,high=size*1.42;
      const label=(x,y,body,more)=>text(x,y,body,size,{...serif,...more});
      const chip=(x,y,wide,body)=>tag('rect',{x:round(x-wide/2),y:round(y-high),width:round(wide),height:round(high),
        rx:round(7*u),fill:color.mark})+label(x,y-high*.29,body);
      let out=wires.paths.map(([d],i)=>tag('path',{d,fill:'none',stroke:i?color.green:color.ink,'stroke-width':3,
        'stroke-linejoin':'round','stroke-linecap':'round'})).join('');
      for(const [x,ohms,drop,handle] of [[306,s.a,first,'a'],[492,s.b,second,'b']]){
        out+=tag('g',{'data-handle':handle},tag('rect',{x:x-60,y:130,width:120,height:140,fill:'transparent'})+
          tag('path',{d:'M-32 0 H-24 V-11 H24 V11 H-24 V0 M24 0 H32',transform:`translate(${x} 240)`,fill:color.mark,
            stroke:color.ink,'stroke-width':3,'stroke-linejoin':'round'})+chip(x,214,(up?66:78)*u,ohms+' Ω'))+
          label(x+(up?(handle==='a'?-16:16):0),262+size*1.1,short(drop)+' V',{fill:color.green});
      }
      // Phones have no room for a third reading under the wire.
      const [ax,ay]=up?[620,104-size*.55]:[602,262+size*1.1];
      out+=[120,678].map(x=>tag('circle',{cx:x,cy:240,r:6,fill:color.ink})).join('')+
        tag('g',{'data-handle':'v'},tag('rect',{x:349,y:40,width:100,height:92,fill:'transparent'})+
          chip(399,72,(up?74:84)*u,s.v+' V'))+label(ax,ay,short(current)+' A',{fill:color.green});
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
    name:'Friction',shape:'square',state:{m:2,dir:'up',mu:.2},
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
        line(mx-38.1,my-22,mx+38.1,my+22,{stroke:color.mark,'stroke-width':22*u})+
        arrow(mx+side*31.2,my+side*18,mx-side*34.6,my-side*20,color.ink,3.2*u)+label(mx+18,my-24*u,'Motion',color.ink));
      if(guess){
        const [x,y]=guess.point;
        out+=line(cx,cy,x,y,{stroke:color.guess,'stroke-width':4*u,'stroke-dasharray':guess.done?`${8*u} ${8*u}`:'none'})+
          arrow(cx+(x-cx)*.8,cy+(y-cy)*.8,x,y,color.guess,4*u);
      }
      if(force&&(!guess||guess.done)){
        const [x,y]=force;
        out+=tag('g',{'data-handle':'friction'},line(cx,cy,x,y,{stroke:'transparent','stroke-width':34*u})+
          tag('circle',{cx:x,cy:y,r:22*u,fill:'transparent'})+tag('circle',{cx:x,cy:y,r:10*u,fill:color.mark})+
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
    name:'Parabola',shape:'square',state:{h:2,k:-1},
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
          tag('circle',{cx:x,cy:y,r:17*u,fill:color.mark})+tag('circle',{cx:x,cy:y,r:8*u,fill:color.ink}))+
        text(x+side*24*u,base,`(${minus(s.h)}, ${minus(s.k)})`,15*u,{'text-anchor':side<0?'end':'start',stroke:'#fff','stroke-width':5*u,'paint-order':'stroke'});
      return {box,body:out,label:`${vertexForm(s.h,s.k)}, vertex at ${minus(s.h)}, ${minus(s.k)}`};
    },
    facts:s=>`<div><dt>Vertex form</dt><dd>${vertexForm(s.h,s.k)}</dd></div><div><dt>Expanded form</dt><dd>${expanded(s.h,s.k)}</dd></div>`,
    say:()=>'<p><b>Drag the vertex.</b> Both equations and the sentence follow it.</p>',
    drag:(s,handle,p)=>({h:clamp(Math.round(p.x/32),-5,5),k:clamp(Math.round(-p.y/32),-5,5)}),
  };

  return {eclipse,circuit,friction,parabola};
}

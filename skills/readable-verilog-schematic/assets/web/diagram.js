// Scene geometry is independent of the source graph: moved blocks never alter HDL edges.
const diagram = (() => {
  const engine=new ELK();
  const colors={
    module:['#eff6ff','#638fde','#194fa7'],always:['#ecfbf9','#42a493','#066e62'],
    assign:['#f6f2ff','#9572d6','#6443a4'],missing:['#fff6e5','#d6a05b','#96581d'],
    port:['#f1f6ff','#879ebe','#254674'],expression:['#fff4e2','#d7a259','#965a20']
  };
  const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const measure=document.createElement('canvas').getContext('2d');
  function width(label,size=14){
    measure.font=size+'px Arial, Microsoft YaHei, sans-serif';
    return Math.ceil(measure.measureText(label).width);
  }
  const short=(s,n=30)=>s.length<=n?s:s.slice(0,n-1)+'…';
  // A scalar stays bare. Keep the true packed bounds, including [0:N] and [H:L].
  const bit=p=>p.range&&p.range!=='[0:0]'?p.range:p.width>1?'['+(p.width-1)+':0]':'';
  const text=(x,y,str,size=14,fill='#213551',anchor='middle',weight=400)=>
    '<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="'+fill+'" font-size="'+size+'" font-weight="'+weight+'" font-family="Arial, Microsoft YaHei, sans-serif">'+esc(str)+'</text>';
  function shape(node,index){
    const ext=node.kind==='port', keys=[0,0],sizes=[0,0];
    const pins=node.pins.map((pin,j)=>{
      const side=Number(pin.dir==='Out'), row=keys[side]++;
      const label=short(pin.label,24)+bit(pin);
      sizes[side]=Math.max(sizes[side],width(label));
      return {...pin,side,label,raw:pin.label,pid:'p'+index+'_'+j,y:ext?16:58+row*26};
    });
    const caption=ext?short(node.name,27)+bit(node):short(node.name,33);
    const type=short(node.title,33);
    const w=ext?width(caption)+34:Math.max(176,sizes[0]+sizes[1]+54,width(caption,16)+63,width(type)+24);
    const h=ext?32:76+(Math.max(...keys,1)-1)*26+29;
    for(const p of pins)p.x=p.side?w:0;
    return {...node,idx:index,nid:'m'+index,pins,w,h,caption,type,ext};
  }

  function shapes(graph){
    const blocks=graph.nodes.map(shape);
    const byId=new Map(blocks.map(n=>[n.id,n]));
    const edges=graph.edges.map((edge,i)=>{
      const a=byId.get(edge.source),b=byId.get(edge.target);
      return {...edge,idx:i,a,b,outPin:a.pins[edge.out],inPin:b.pins[edge.in],
        key:JSON.stringify([edge.signal,a.id,a.pins[edge.out].raw,b.id,b.pins[edge.in].raw])};
    });
    return {blocks,edges};
  }

  // Presentation data and source locations can change without changing this level's topology.
  function topology({blocks,edges}){
    return JSON.stringify([
      blocks.map(n=>[n.id,n.kind,n.title,n.path,n.w,n.h,n.range,
        n.pins.map(p=>[p.raw,p.dir,p.width,p.range,p.expr?.replace(/\s/g,'')])]),
      edges.map(e=>e.key)
    ]);
  }

  async function reconcile(graph,previous,layout){
    const next=shapes(graph);
    if(!previous||topology(next)!==topology(previous)){
      // A saved segment has two attachment points. Honour them unless a module was
      // moved separately. These temporary constraints never become user edits.
      const positions={...layout.positions};
      for(const e of next.edges){
        const points=layout.bends[e.key];
        if(!points)continue;
        for(const [n,p,[x,y]] of [[e.a,e.outPin,points[0]],[e.b,e.inPin,points.at(-1)]]){
          positions[n.id]??=[x-p.x,y-p.y];
        }
      }
      const result=await arrange(graph,{...layout,positions});
      // Preserve the original undo destination of an explicitly moved node.
      const old=new Map(previous?.blocks.map(n=>[n.id,n.home]));
      for(const n of result.blocks){
        if(layout.positions[n.id]&&old.has(n.id))n.home=old.get(n.id);
        else if(positions[n.id])n.home=positions[n.id];
      }
      result.rearranged=true;
      return result;
    }
    // Same ordered IDs and port keys. Refresh the RTL text and links only.
    next.blocks.forEach((n,i)=>{n.home=previous.blocks[i].home});
    next.edges.forEach((e,i)=>{e.original=previous.edges[i].original});
    position(next.blocks,layout);
    return next;
  }

  function candidate(blocks,edges,i,mirror){
    return engine.layout({
      id:'root',layoutOptions:{
        'elk.algorithm':'layered','elk.direction':'RIGHT','elk.edgeRouting':'ORTHOGONAL',
        'elk.layered.spacing.nodeNodeBetweenLayers':'88','elk.spacing.nodeNode':'42',
        'elk.spacing.edgeNode':'18','elk.layered.spacing.edgeNodeBetweenLayers':'17',
        'elk.layered.spacing.edgeEdgeBetweenLayers':'10','elk.spacing.edgeEdge':'10',
        'elk.layered.mergeEdges':'true','elk.layered.nodePlacement.strategy':i<2?'NETWORK_SIMPLEX':'BRANDES_KOEPF',
        'elk.layered.considerModelOrder.strategy':i===0?'NODES_AND_EDGES':'NONE',
        ...(i?{'elk.layered.thoroughness':'12','elk.randomSeed':String(1+i)}:{}),
        'elk.padding':'[top=24,left=25,bottom=24,right=25]'
      },
      children:blocks.map(n=>({id:n.nid,width:n.w,height:n.h,
        layoutOptions:{'elk.portConstraints':'FIXED_POS',
          ...(n.ext&&(i%2===0||!n.pins[0].side)?{'elk.layered.layering.layerConstraint':n.pins[0].side?'FIRST':'LAST'}:{})},
        ports:n.pins.map(p=>({id:p.pid,x:p.x,y:mirror?n.h-p.y:p.y,width:0,height:0,
          layoutOptions:{'elk.port.side':p.side?'EAST':'WEST'}}))})),
      edges:edges.map(e=>({id:'e'+e.idx,sources:[e.outPin.pid],targets:[e.inPin.pid]}))
    });
  }

  // Keep the original ELK placement separate from explicit user coordinates.
  function place(result,option,layout,shift){
    const {blocks,edges}=result;
    const [dx,dy]=shift;
    for(const c of option.children){
      const n=blocks[Number(c.id.slice(1))];
      n.home=[c.x+dx,c.y+dy];
    }
    position(blocks,layout);
    const fixed=blocks.filter(n=>layout.positions[n.id]);
    if(fixed.length){
      const near=(x,y,n,b)=>x+n.w+22>b.x&&b.x+b.w+22>x&&y+n.h+18>b.y&&b.y+b.h+18>y;
      for(const n of blocks){
        if(layout.positions[n.id]||!fixed.some(b=>near(n.x,n.y,n,b)))continue;
        // Slide only a conflicting free block to the nearest vacant side of its neighbours.
        const others=blocks.filter(b=>b!==n);
        const choices=[];
        for(const b of others){
          choices.push([b.x+b.w+32,n.y],[b.x-n.w-32,n.y],[n.x,b.y+b.h+28],[n.x,b.y-n.h-28]);
        }
        const dist=([x,y])=>Math.abs(x-n.x)+Math.abs(y-n.y);
        choices.sort((a,b)=>dist(a)-dist(b));
        const free=choices.find(([x,y])=>!others.some(b=>near(x,y,n,b)));
        if(free){
          n.home=free;
          [n.x,n.y]=free;
        }
      }
    }
    for(const wire of option.edges||[]){
      const e=edges[Number(wire.id.slice(1))];
      const section=wire.sections?.[0];
      if(!section)continue;
      e.original=[section.startPoint,...(section.bendPoints||[]),section.endPoint].map(p=>[p.x+dx,p.y+dy]);
    }
  }

  function segments(points){
    const lines=[];
    for(let i=1;i<points.length;i++){
      const [x,y]=points[i-1],[X,Y]=points[i];
      if(x===X&&y===Y)continue;
      lines.push({vertical:x===X,l:Math.min(x,X),r:Math.max(x,X),t:Math.min(y,Y),b:Math.max(y,Y)});
    }
    return lines;
  }
  const obstructed=(line,blocks)=>blocks.some(n=>
    line.l<n.x+n.w&&line.r>n.x&&line.t<n.y+n.h&&line.b>n.y);
  function intersects(a,b){
    return a.vertical!==b.vertical&&a.l<b.r&&a.r>b.l&&a.t<b.b&&a.b>b.t;
  }
  function parallel(a,b){
    if(a.vertical!==b.vertical)return false;
    return a.vertical?Math.abs(a.l-b.l)<6&&a.t<b.b&&a.b>b.t:
      Math.abs(a.t-b.t)<6&&a.l<b.r&&a.r>b.l;
  }

  // Measure real routes after applying manual coordinates, not the ideal ELK result.
  function quality({blocks,edges},layout){
    let blocked=0,parallelRuns=0,cost=0;
    const seen=[],crossings=new Set();
    for(const e of edges){
      const lines=segments(route(e,layout));
      cost+=Math.max(0,lines.length-1)*28;
      for(const line of lines){
        if(obstructed(line,blocks))blocked++;
        cost+=line.r-line.l+line.b-line.t;
        for(const other of seen){
          if(other.signal===e.signal)continue;
          if(intersects(line,other)){
            const v=line.vertical?line:other,h=line.vertical?other:line;
            crossings.add(v.l+','+h.t);
          }else if(parallel(line,other))parallelRuns++;
        }
        line.signal=e.signal;
        seen.push(line);
      }
    }
    // Score in drawing units. Overlapping unrelated wires visually hide signals,
    // so penalize them more than an ordinary crossing or a short detour.
    return [blocked,crossings.size*560+cost+parallelRuns*2250];
  }

  function better(a,b){
    if(!b)return true;
    const i=a.findIndex((v,i)=>v!==b[i]);
    return i>=0&&a[i]<b[i];
  }

  // Recheck the chosen path in canvas coordinates. ELK does not know where a
  // user-pinned block will land. Try short doglegs and channels beside obstacles.
  function reroute({blocks,edges},layout){
    const tracks=edges.map(e=>segments(route(e,layout)));
    const ys=new Set(blocks.flatMap(n=>[n.y-14,n.y+n.h+16]));
    for(const e of edges){
      if(layout.bends[e.key]||e.a===e.b)continue;
      if(edges.length>65&&!tracks[e.idx].some(line=>obstructed(line,blocks)))continue;
      const others=tracks.filter((_,i)=>edges[i].signal!==e.signal).flat();
      function penalty(lines){
        let score=28*lines.length;
        for(const line of lines){
          if(obstructed(line,blocks))return Infinity;
          score+=line.r-line.l+line.b-line.t;
          for(const other of others){
            if(parallel(line,other))score+=4000;
            if(intersects(line,other))score+=125;
          }
        }
        return score;
      }
      const current=route(e,layout);
      const [x,y]=current[0],[X,Y]=current.at(-1);
      let best=penalty(tracks[e.idx]);
      if(best===Math.abs(X-x)+28)continue;
      function tryPath(points){
        const lines=segments(points);
        const cost=penalty(lines);
        if(cost<best){
          best=cost;
          e.original=points;
          tracks[e.idx]=lines;
        }
      }
      if(X-x>24&&y!==Y){
        for(const u of [x+14,X-14,(x+X)/2,x+24,X-24]){
          if(x+10<=u&&u<=X-10)tryPath([[x,y],[u,y],[u,Y],[X,Y]]);
        }
      }
      if(best<Math.abs(X-x)+Math.abs(Y-y)+160)continue;
      for(const offset of [14,24,34]){
        const u=x+offset,v=X-offset;
        if(X>x&&u>=v)continue;
        for(const row of ys){
          if(Math.abs(row-y)<8||Math.abs(row-Y)<8)continue;
          if(Math.abs(x-u)+Math.abs(u-v)+Math.abs(v-X)+Math.abs(y-row)+Math.abs(Y-row)+140>=best)continue;
          tryPath([[x,y],[u,y],[u,row],[v,row],[v,Y],[X,Y]]);
        }
      }
    }
  }

  async function arrange(graph,layout={positions:{},bends:{}}){
    const base=shapes(graph);
    const {blocks,edges}=base;
    if(!blocks.length)return base;
    // Bound the work per update. Mirror the small, fully connected cases to
    // explore a reversed layer order without changing the visible pin order.
    const small=edges.length<=65;
    const attempts=edges.length<5||edges.length>180?1:(small&&!graph.unresolved.length?8:4);
    let best,score;
    for(let i=0;i<attempts;i++){
      const option=await candidate(blocks,edges,i%4,i>=4);
      if(i>=4){
        for(const n of option.children)n.y=option.height-n.y-n.height;
        for(const e of option.edges)for(const s of e.sections||[]){
          for(const point of [s.startPoint,...(s.bendPoints||[]),s.endPoint])point.y=option.height-point.y;
        }
      }
      const shifts=[[0,0]];
      // Align a candidate with a fixed block before moving any of its neighbours.
      for(const c of option.children){
        const xy=layout.positions[blocks[Number(c.id.slice(1))].id];
        if(!xy)continue;
        const dx=xy[0]-c.x,dy=xy[1]-c.y;
        if((dx||dy)&&Math.abs(dx)<option.width&&Math.abs(dy)<option.height)shifts.push([dx,dy]);
        if(shifts.length===4)break;
      }
      for(const shift of shifts){
        const result=shapes(graph);
        place(result,option,layout,shift);
        if(edges.length>180){
          if(Object.keys(layout.positions).length)reroute(result,layout);
          return result;
        }
        let q=quality(result,layout);
        if(q[0]||small){
          const paths=result.edges.map(e=>e.original);
          reroute(result,layout);
          const revised=quality(result,layout);
          if(better(revised,q))q=revised;
          else result.edges.forEach((e,j)=>{e.original=paths[j]});
        }
        if(better(q,score)){
          best=result;
          score=q;
        }
      }
    }
    return best;
  }

  function position(blocks,layout){
    for(const n of blocks){
      const xy=layout.positions[n.id];
      [n.x,n.y]=Array.isArray(xy)&&xy.length===2&&xy.every(Number.isFinite)?xy:n.home;
    }
  }
  function route(e,layout){
    const {a,b,outPin:s,inPin:t}=e;
    const start=[a.x+s.x,a.y+s.y],end=[b.x+t.x,b.y+t.y];
    let points=layout.bends[e.key]||e.original;
    if(points?.length>=4){
      points=points.map(p=>p.slice());
      points[0]=start;points[1][1]=start[1];
      points[points.length-1]=end;points[points.length-2][1]=end[1];
      if(a===b&&!layout.bends[e.key]){
        const [ox,oy]=e.original[0];
        points=e.original.map(([x,y])=>[x+start[0]-ox,y+start[1]-oy]);
      }
      return points;
    }
    if(start[0]>=end[0]){
      const low=Math.max(a.y+a.h,b.y+b.h)+18;
      return [start,[start[0]+20,start[1]],[start[0]+20,low],[end[0]-20,low],[end[0]-20,end[1]],end];
    }
    const x=(start[0]+end[0])/2;
    if(start[1]===end[1]){
      const dx=(end[0]-start[0])*.2;
      return [start,[start[0]+dx,start[1]],[start[0]+dx,start[1]],[end[0]-dx,end[1]],[end[0]-dx,end[1]],end];
    }
    return [start,[x,start[1]],[x,end[1]],end];
  }
  function block(n,selected,locked){
    const [fill,stroke,accent]=colors[n.kind];
    const edge=selected?'#095ce2':stroke, w=n.w,h=n.h;
    let s='<g data-node="'+n.idx+'" transform="translate('+n.x+' '+n.y+')" aria-label="'+esc(n.name)+'"><title>'+esc(n.name+' · '+n.title)+'</title>';
    if(n.ext){
      s+='<path class="shell" fill="'+(selected?'#d5e8ff':fill)+'" stroke="'+edge+'" stroke-width="1.6" d="M0 0H'+(w-10)+'L'+w+' 16 '+(w-10)+' 32H0L7 16Z"/>';
      return s+text(w/2,21,n.caption,14,accent,'middle',550)+'</g>';
    }
    // Use layered SVG geometry so exported drawings share the same depth and contrast.
    s+='<rect x="1" y="6" width="'+w+'" height="'+h+'" rx="10" fill="#183e73" opacity=".065"/>'+
      '<rect y="3.5" width="'+w+'" height="'+h+'" rx="9" fill="'+stroke+'" stroke="'+edge+'" stroke-width=".8"/>';
    s+='<rect class="shell" width="'+w+'" height="'+h+'" rx="9" stroke="'+edge+'" stroke-width="'+(selected?2.6:1.6)+'" fill="'+fill+'" '+(n.kind==='missing'?'stroke-dasharray="6 4"':'')+'/>';
    s+='<path fill="'+stroke+'" opacity=".37" d="M1 35V8Q1 1 8 1H'+(w-8)+'Q'+(w-1)+' 1 '+(w-1)+' 8V35Z"/>'+
      '<rect x="1" y="1" width="'+(w-2)+'" height="'+(h-2)+'" rx="6" fill="url(#bevel)" stroke="white" stroke-opacity=".7"/>'+
      '<path stroke="white" stroke-width="1.6" d="M1 36H'+(w-1)+'"/>'+
      '<path stroke="'+stroke+'" opacity=".75" d="M0 35H'+w+'"/>'+
      '<rect x="9" y="7" width="21" height="21" rx="5.5" fill="'+accent+'"/>'+
      '<rect x="9" y="7" width="21" height="21" rx="5.5" fill="url(#gloss)"/>';
    const glyph={module:'M7 0L14 3.5V10.5L7 14L0 10.5V3.5Z M0 3.5L7 7L14 3.5M7 7V14',always:'M0 9H3V2H9V12H14',assign:'M0 4H14M0 10H14',expression:'M0 7H14M7 0V14',missing:'M3 4Q3-1 8 0Q16 2 7 8V10M7 12V14'};
    s+='<path d="'+glyph[n.kind]+'" transform="translate(13 11) scale(.91)" stroke="white" stroke-width="1.8" stroke-linejoin="round" fill="none"/>';
    s+=text(38,23,n.caption,15.5,accent,'start',600);
    if(locked)s+='<path transform="translate('+(w-19)+' 11)" fill="none" stroke="#44617d" stroke-width="1.6" d="M0 6h11v8H0zM2 6V3a3.5 3.5 0 017 0v3"/>';
    for(const p of n.pins){
      const d=p.side?1:-1,x=p.x;
      s+='<g data-pin="'+esc(p.pid)+'"><title>'+esc(p.raw+bit(p)+(p.expr?'  '+p.expr:''))+'</title>'+
        '<path d="M'+x+' '+p.y+'h'+d*8+'" stroke="'+(p.width>1?'#315d9a':'#364961')+'" stroke-width="'+(p.width>1?3.5:1.9)+'"/>'+
        '<rect x="'+(x-(p.side?Math.max(25,width(p.label)+9):0))+'" y="'+(p.y-10)+'" width="'+Math.max(25,width(p.label)+9)+'" height="20" fill="transparent"/>'+
        text(x-d*10,p.y+5,p.label,14,'#1c3550',p.side?'end':'start')+'</g>';
    }
    s+='<path d="M12 '+(h-29)+'H'+(w-12)+'" stroke="'+stroke+'" opacity=".42"/>';
    return s+text(w/2,h-10,n.type,13.5,accent,'middle',500)+'</g>';
  }
  function wiring(wires,layout,net,selected){
    // Paint an insulating margin per signal, then its branches together. Other nets
    // cross with a small break, while same-net junctions stay connected.
    const groups=new Map();
    for(const e of wires){
      if(!groups.has(e.signal))groups.set(e.signal,[]);
      groups.get(e.signal).push([e,route(e,layout)]);
    }
    let svg='<defs><linearGradient id="bevel" x2="0" y2="1">'+
      '<stop stop-color="white" stop-opacity=".66"/><stop offset=".2" stop-color="white" stop-opacity=".04"/>'+
      '<stop offset="1" stop-color="#153957" stop-opacity=".055"/></linearGradient>'+
      '<linearGradient id="gloss" x2=".2" y2="1"><stop stop-color="#fff" stop-opacity=".45"/>'+
      '<stop offset=".62" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#122c6b" stop-opacity=".25"/></linearGradient></defs>';
    for(const group of groups.values()){
      const paths=group.map(([,pts])=>'M'+pts.map(p=>p.join(' ')).join('L')).join('');
      svg+='<path d="'+paths+'" fill="none" stroke="white" stroke-width="7" stroke-linejoin="round" pointer-events="none"/>';
      for(const [e,points] of group){
        svg+=wire(e,points,e===net,net?e.signal===net.signal:e.a===selected||e.b===selected);
      }
      // Junctions derive from actual geometry, including after manual edits.
      const joints=new Set();
      for(const [,points] of group){
        for(const [x,y] of points.slice(1,-1)){
          if(joints.has(x+','+y))continue;
          const branches=new Set();
          for(const [,pts] of group){
            for(let i=1;i<pts.length;i++){
              const [a,b]=pts[i-1],[c,d]=pts[i];
              if(x<Math.min(a,c)||x>Math.max(a,c)||y<Math.min(b,d)||y>Math.max(b,d))continue;
              if(Math.min(a,c)<x)branches.add('west');
              if(Math.max(a,c)>x)branches.add('east');
              if(Math.min(b,d)<y)branches.add('north');
              if(Math.max(b,d)>y)branches.add('south');
            }
          }
          if(branches.size>2){
            joints.add(x+','+y);
            svg+='<circle cx="'+x+'" cy="'+y+'" r="3.3" fill="#304f71" pointer-events="none"/>';
          }
        }
      }
    }
    return svg;
  }
  function wire(e,points,picked,related){
    const bus=e.outPin.width>1 || e.inPin.width>1;
    const color=picked||related?'#006ffa':bus?'#326ab0':'#506881';
    const path='M'+points.map(p=>p.join(' ')).join('L');
    let s='<g class="net" data-net="'+e.idx+'"><title>'+esc(e.signal+' · '+e.a.name+' → '+e.b.name)+'</title>'+
      '<path d="'+path+'" stroke="transparent" fill="none" stroke-width="12"/>'+
      '<path d="'+path+'" fill="none" stroke="'+color+'" stroke-linejoin="round" stroke-width="'+((bus?3.2:1.6)+(picked?1.8:0))+'"/>';
    if(picked){
      for(let i=1;i<points.length-2;i++){
        const a=points[i],b=points[i+1];
        if(Math.hypot(a[0]-b[0],a[1]-b[1])<10)continue;
        s+='<rect class="handle" data-axis="'+(a[0]===b[0]?'x':'y')+'" data-seg="'+i+'" x="'+((a[0]+b[0])/2-6)+'" y="'+((a[1]+b[1])/2-6)+'" width="12" height="12" rx="2"/>';
      }
    }
    return s+'</g>';
  }
  return {arrange,reconcile,position,route,block,wiring,esc,bit};
})();

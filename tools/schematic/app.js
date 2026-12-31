"use strict";
const $=id=>document.getElementById(id);
const ico=name=>'<svg class="ico" aria-hidden="true"><use href="#i-'+name+'"></use></svg>';
const act=(name,icon,title)=>'<button class="icon" data-act="'+name+'" title="'+title+'" aria-label="'+title+'">'+ico(icon)+'</button>';
const esc=art.escape;
document.querySelectorAll('[data-icon]').forEach(e=>e.outerHTML=ico(e.dataset.icon));
document.querySelectorAll('button[title]').forEach(b=>{if(!b.hasAttribute('aria-label'))b.setAttribute('aria-label',b.title)});
const canvas=$('canvas'), board=$('board'), scene=$('scene'), side=$('side');
const media=matchMedia('(max-width:920px)');
const portrait=matchMedia('(max-width:700px) and (min-height:650px)');
const key='verilog-generator.schematic.demo.layout';
const base=()=>({positions:{},bends:{},extras:[],address:structuredClone(design.address)});
let state=base(), snap=true, grid=false, labels=true, tab='diagram', mode='select', treeOpen=true;
let saved, past=[], future=[], selected=null, drag=null, space=false, toastTimer, timer=null;
let view={x:0,y:0,s:1}, fitScale=1, fitted=true;
let frame=10, preview=true;
const frames=[
  [0,0,[]],[8,0,[]],[16,1,[]],[25,1,[]],[32,2,['cpu']],
  [39,2,['cpu','clk','rst']],[46,2,['cpu','clk','rst','dbg','mem']],
  [52,2,null],[60,3,null],[68,3,null],[75,4,null],[84,4,null],[91,5,null],[100,6,null]
];
const steps=['规格确认','参考模型','RTL 模块生成','模块互连','仿真验证','设计手册'];
const times=['00:12','00:24','01:36','00:18','00:42','00:16'];
const activeIDs=()=>frames[frame][2];
const visibleNodes=()=>[...design.blocks.filter(n=>!activeIDs()||activeIDs().includes(n.id)),...state.extras]
  .map(n=>({...n,...state.positions[n.id]}));
const findNode=id=>visibleNodes().find(n=>n.id===id);
const activeNets=()=>{
  if(frame<8)return [];
  const nodes=visibleNodes();
  const pool=design.nets.filter(net=>net.pins.every(r=>!r.includes('.')||nodes.some(n=>r.startsWith(n.id+'.'))));
  return frame<10?pool.slice(0,frame===8?8:13):pool;
};
function toast(str){
  clearTimeout(toastTimer);
  $('toast').textContent=str;$('toast').hidden=false;
  toastTimer=setTimeout(()=>$('toast').hidden=true,2400);
}
const storage={
  load(){
    try {
      const data=JSON.parse(localStorage.getItem(key));
      if(data?.positions && data?.bends && Array.isArray(data.extras)&&data.address?.length===3)state=data;
    } catch {}
    saved=JSON.stringify(state);
  },
  save(){
    try { const raw=JSON.stringify(state);localStorage.setItem(key,raw); saved=raw; historyUI();toast('布局和地址已保存在当前浏览器'); }
    catch {toast('浏览器无法保存，请使用导出菜单下载布局。')}
  }
};
function historyUI(){
  document.querySelector('[data-act=undo]').disabled=!past.length;
  document.querySelector('[data-act=redo]').disabled=!future.length;
  $('dirty').textContent=JSON.stringify(state)===saved?'':'•';
}
function remember(old){
  if(JSON.stringify(state)===JSON.stringify(old))return;
  past.push(old);
  if(past.length>64)past.shift();
  future=[];historyUI();
}
function edit(fn){
  const old=structuredClone(state);fn();remember(old);render();
}
function historyMove(undo){
  const from=undo?past:future,to=undo?future:past;
  if(!from.length)return;
  to.push(state);state=from.pop();selected=null;render();toast(undo?'已撤销':'已重做');
}
function bounds(){
  const points=[[0,12],[1280,607]];
  for(const n of visibleNodes())points.push([n.x-18,n.y-32],[n.x+n.w+18,n.y+n.h+32]);
  for(const net of activeNets()){
    if(state.bends[net.id])points.push(...routing(net,coordinates())[0].points);
  }
  const xs=points.map(p=>p[0]), ys=points.map(p=>p[1]);
  const x=Math.min(...xs),y=Math.min(...ys);
  return {x,y,w:Math.max(...xs)-x,h:Math.max(...ys)-y};
}
function viewport(){
  scene.setAttribute('transform','translate('+view.x+' '+view.y+') scale('+view.s+')');
  $('scale').textContent=Math.round(100*view.s/fitScale)+'%';
  const step=Math.max(9,20*view.s);
  canvas.style.backgroundSize=step+'px '+step+'px';
  canvas.style.backgroundPosition=(view.x-step/2)+'px '+(view.y-step/2)+'px';
}
function fit(){
  if(!canvas.clientWidth)return;
  const b=bounds(),w=canvas.clientWidth,h=canvas.clientHeight;
  fitScale=Math.max(.12,Math.min((w-24)/b.w,(h-39)/b.h));
  view={s:fitScale,x:(w-b.w*fitScale)/2-b.x*fitScale,y:(h-b.h*fitScale)/2-b.y*fitScale-6};
  fitted=true;viewport();
}
function zoom(factor,x=canvas.clientWidth/2,y=canvas.clientHeight/2){
  const s=Math.max(fitScale*.25,Math.min(fitScale*6,view.s*factor));
  view={x:x-(x-view.x)*s/view.s,y:y-(y-view.y)*s/view.s,s};
  fitted=false;viewport();
}
function localPoint(e){
  const b=board.getBoundingClientRect();
  return [(e.clientX-b.left-view.x)/view.s,(e.clientY-b.top-view.y)/view.s];
}
function coordinates(){
  const pos={};
  for(const n of visibleNodes())for(const p of n.pins)pos[p.ref]=[n.x+(p.side?n.w+10:-10),n.y+p.dy];
  for(const p of design.external)pos[p.ref]=[p.x+(p.out?-11:11),p.y];
  return pos;
}
function routing(net,pos){
  const get=key=>Array.isArray(key)?key:pos[key];
  return net.branches.map(([start,end,via])=>{
    const a=get(start), b=get(end);
    const span=b[0]-a[0];
    let turns=state.bends[net.id]||via||[(a[0]+b[0])/2];
    if(!state.bends[net.id] && net.branches.length===1){
      if(span<0&&!via){
        const low=typeof start==='string'?findNode(start.split('.')[0]):null;
        const high=typeof end==='string'?findNode(end.split('.')[0]):null;
        const level=Math.max(low?low.y+low.h:a[1],high?high.y+high.h:b[1])+38;
        turns=[a[0]+16,level,b[0]-16];
      }else if(!via&&a[1]===b[1]){
        turns=[a[0]+span*.18,a[1],b[0]-span*.18];
      }else if(turns.length===1&&(turns[0]<a[0]||turns[0]>b[0])){
        turns=[a[0]+span/2];
      }
    }
    let [x,y]=a;
    const points=[a];
    for(let i=0;i<turns.length;i++){
      if(i%2)y=turns[i];else x=turns[i];
      points.push([x,y]);
    }
    points.push([x,b[1]],b);
    return {points,turns};
  });
}
function draw(){
  const nodes=visibleNodes(),nets=activeNets(),pos=coordinates();
  const picked=nets.find(n=>n.id===selected);
  const hot=new Set(picked?.pins||[]);
  const pieces=[];
  if(activeIDs())for(const n of design.blocks.filter(n=>!activeIDs().includes(n.id))){
    pieces.push('<rect class="ghost" x="'+n.x+'" y="'+n.y+'" width="'+n.w+'" height="'+n.h+'" rx="7"/>');
  }
  for(const n of [...nets].sort((a,b)=>Number(a===picked)-Number(b===picked))){
    pieces.push(art.wire(n.id,routing(n,pos),n.bus,n===picked,n.dots,n.branches.length===1));
  }
  if(frame>=5)for(const p of design.external){
    if(frame<7 && p.out)continue;
    pieces.push(art.port(p,hot.has(p.ref)||p.ref===selected));
  }
  for(const n of [...nodes].sort((a,b)=>Number(a.id===selected)-Number(b.id===selected))){
    pieces.push(art.block(n,n.id===selected,hot,labels));
  }
  scene.innerHTML=pieces.join('');
  $('counts').textContent=nodes.length+' 个模块　·　'+nets.length+' 个网络　·　'+(frame<5?0:frame<7?2:4)+' 个外部端口';
  $('statusText').textContent=findNode(selected)?.name||picked?.name||'就绪';
}
function dock(show){
  side.hidden=!show;
  $('miniProgress').hidden=show;
  document.querySelector('main').classList.toggle('show',show);
  $('toggleDock').innerHTML=ico(show?'PanelRightClose':'PanelRightOpen');
  $('toggleDock').title=show?'收起任务面板':'展开任务面板';
  if(show)side.scrollTop=0;
}
function choose(id,locate=false){
  selected=id;draw();inspect();
  if(portrait.matches&&id&&side.hidden)dock(true);
  if(!id)return;
  if(locate){
    switchTab('diagram');
    const n=findNode(id);
    if(n){
      const x=n.x+n.w/2,y=n.y+n.h/2;
      const s=Math.max(view.s,Math.min(1.65,canvas.clientWidth/(n.w*1.5)));
      view={x:canvas.clientWidth/2-x*s,y:canvas.clientHeight/2-y*s,s};
      fitted=false;viewport();
    }
  }
  $('inspect').scrollTop=0;
}
function interactMode(next){
  mode=next;
  board.classList.toggle('pan',space||mode==='pan');
  for (const id of ['select','pan'])document.querySelector('[data-act='+id+']').setAttribute('aria-pressed',id===mode);
}
const snapped=n=>snap?Math.round(n/5)*5:Math.round(n);
function start(e){
  if(e.button>1 || drag)return;
  if(e.target.closest('[data-memory]')){openMemory();return}
  board.focus({preventScroll:true});
  $('searchBox').hidden=true;
  const [x,y]=localPoint(e);
  const hit=e.target.closest('[data-node],[data-net],[data-port]');
  let type='pan',id,turn;
  if(hit&&!space&&mode==='select'&&e.button===0){
    id=hit.dataset.node||hit.dataset.net||hit.dataset.port;
    if(e.target.dataset.turn!=null){
      type='bend';turn=Number(e.target.dataset.turn);
    }else if(hit.dataset.node){
      type='move';
      const pin=e.target.closest('[data-pin]');
      if(pin){
        const net=activeNets().find(n=>n.pins.includes(pin.dataset.pin));
        if(net){id=net.id;type='pick'}
      }
    }else{
      type='pick';
      if(hit.dataset.port)id=activeNets().find(n=>n.pins.includes(hit.dataset.port))?.id||id;
    }
    choose(id);
  }
  drag={type,id,turn,x,y,cx:e.clientX,cy:e.clientY,base:findNode(id),view:{...view},before:structuredClone(state)};
  board.setPointerCapture(e.pointerId);
  if(type==='pan')board.classList.add('drag');
}
function motion(e){
  const [x,y]=localPoint(e);
  $('coord').textContent='X '+Math.round(x)+'   Y '+Math.round(y);
  if(!drag)return;
  const dx=e.clientX-drag.cx,dy=e.clientY-drag.cy;
  if(!drag.moved && Math.hypot(dx,dy)<3)return;
  drag.moved=true; fitted=false;
  if(drag.type==='pan'){
    view.x=drag.view.x+dx;view.y=drag.view.y+dy;viewport();
  }else if(drag.type==='move'){
    state.positions[drag.id]={x:snapped(drag.base.x+x-drag.x),y:snapped(drag.base.y+y-drag.y)};
    draw();
  }else if(drag.type==='bend'){
    const net=activeNets().find(n=>n.id===drag.id);
    if(!net)return;
    const bends=routing(net,coordinates())[0].turns.slice();
    bends[drag.turn]=snapped(drag.turn%2?y:x);
    state.bends[drag.id]=bends;draw();
  }
}
function finish(e){
  if(!drag)return;
  if(e.type==='pointercancel'){state=drag.before;draw()}
  else if(drag.moved)remember(drag.before);
  else if(drag.type==='pan'&&mode==='select'&&!space)choose(null);
  if(drag?.type==='move'||drag?.type==='bend')inspect();
  drag=null;board.classList.remove('drag');
}
board.addEventListener('wheel',e=>{
  e.preventDefault();
  const b=board.getBoundingClientRect();
  zoom(Math.exp(-Math.sign(e.deltaY)*.115),e.clientX-b.left,e.clientY-b.top);
},{passive:false});
board.addEventListener('pointerdown',start);
board.addEventListener('pointermove',motion);
board.addEventListener('pointerup',finish);
board.addEventListener('pointercancel',finish);
board.addEventListener('pointerleave',()=>$('coord').textContent='');
board.addEventListener('dblclick',e=>{
  if(e.target===board)fit();
  else if(selected){dock(true);side.scrollTop=side.scrollHeight;}
});

function inspect(){
  const title=(str,icon,button)=>'<div class="paneTitle">'+ico(icon)+str+'<div class="grow"></div>'+button+'</div>';
  const detail=(k,v)=>'<dt>'+k+'</dt><dd>'+esc(v)+'</dd>';
  const item=findNode(selected);
  const net=activeNets().find(n=>n.id===selected);
  side.classList.toggle('inspecting',!!(item||net));
  const close=act('back','X','返回设计层次');
  const pane=$('inspect');
  if(item){
    const lines=item.pins.map(p=>{
      const wire=activeNets().find(w=>w.pins.includes(p.ref));
      const role=p.kind==='bus'?'接口':p.side?'输出':'输入';
      return '<button class="detailRow" '+(wire?'data-pick="'+wire.id+'"':'disabled')+'><span>'+esc(p.label)+'</span><span class="role">'+role+' · '+(wire?'已连接':'未连接')+'</span></button>';
    }).join('');
    pane.innerHTML=title('模块属性','Cpu',close)+'<div class="details"><h3>'+esc(item.name)+'</h3><p>'+esc(item.type)+'</p><dl>'+
      detail('功能',item.spec)+detail('位置',item.x+' , '+item.y)+
      (state.address.find(r=>r.id===selected)?detail('基地址',hex(state.address.find(r=>r.id===selected).base)):'')+
      '</dl>'+(item.id==='mem'?'<button class="link" data-act="memory">查看内部结构</button>':'')+lines+(item.extra?'<button class="btn secondary" data-act="remove">'+ico('Trash2')+' 移除此模块</button>':'')+'</div>';
  }else if(net){
    pane.innerHTML=title('网络属性','Cable',close)+'<div class="details"><h3>'+esc(net.name)+'</h3><p>'+
      (net.bus?'接口总线':'普通信号')+' · '+net.pins.length+' 个端点</p><p>'+
      (net.branches.length===1?'拖动连线上的方块可调整折点。':'共享网络的分支点固定，移动模块可调整端口连线。')+'</p>'+
      net.pins.map(pin=>{
        const [id,port]=pin.split('.');
        const n=findNode(id);
        return '<button class="detailRow" '+(n?'data-pick="'+id+'"':'disabled')+'><span>'+esc(n?.name||'外部端口')+'</span><span class="role">'+esc(port||pin)+'</span></button>';
      }).join('')+(state.bends[net.id]?'<button class="btn secondary" data-act="clearBend">恢复默认走线</button>':'')+'</div>';
  }else{
    const list=[...design.blocks,...state.extras].map(n=>{
      const done=Boolean(findNode(n.id));
      return '<button class="'+(done?'':'waiting')+'" data-pick="'+n.id+'" '+(!done?'disabled':'')+' title="'+esc(n.type)+'">'+ico(n.id==='mem'?'Boxes':'Box')+'<span>'+esc(n.name)+'</span></button>';
    }).join('');
    pane.innerHTML=title('设计层次','ListTree',act('treeFind','Search','查找模块'))+
      '<div class="tree"><button class="treeRoot" aria-expanded="'+treeOpen+'" data-act="tree">'+ico(treeOpen?'ChevronDown':'ChevronRight')+ico('Folder')+
      'design_1</button><div class="treeItems" '+(treeOpen?'':'hidden')+'>'+list+'</div></div>';
  }
}
function failures(){
  const errors=[];
  const nets=activeNets(),pos=coordinates();
  if(nets.length!==design.nets.length)errors.push('演示尚未完成模块互连。');
  for(const n of nets)for(const pin of n.pins)if(!pos[pin])errors.push(n.name+' 端口不存在');
  for(const m of state.extras)errors.push(m.name+' 尚未连接至系统。');
  for(const row of state.address)if(addressError(row))errors.push(findNode(row.id)?.name+' 地址'+addressError(row));
  return errors;
}
function notice(){
  const banner=$('notice'), active=frames[frame][1];
  const issues=failures();
  const pending=frame<10;
  const copy=pending?['正在确认接口与时钟配置。','正在准备参考模型。','正在生成 RTL 模块。','正在连接总线和时钟复位网络。'][active]:
    issues.length?'有 '+issues.length+' 项连接或地址问题需要处理。':'模块互连已完成，支持自动整理原理图。';
  banner.classList.toggle('attention',!pending&&!!issues.length);
  banner.querySelector('.noticeText').textContent=copy;
  banner.querySelector('.link').textContent=pending?'跳至完整设计':issues.length?'查看详情':'自动布局';
}
function progress(){
  const [pct,active]=frames[frame];
  $('miniProgress').textContent='任务 '+pct+'%';
  $('percentage').textContent=pct+'%';$('bar').style.width=pct+'%';
  $('bar').parentElement.setAttribute('aria-valuenow',pct);
  $('demoState').textContent=timer?'演示中':pct===100?'已完成':preview?'演示预览':'已暂停';
  $('hint').hidden=frame>3;
  $('hint').textContent=frame<2?'正在确认 AXI 接口与地址空间…':'参考模型准备中，即将放置处理器…';
  $('demoState').classList.toggle('running',!!timer);
  $('steps').innerHTML=steps.map((name,i)=>{
    const done=i<active,now=i===active;
    return '<li class="'+(done?'done':now?'active':'todo')+'"><span class="mark">'+(done?ico('Check'):'')+'</span>'+
           name+'<small>'+(done?times[i]:now?(timer?'进行中':'当前阶段'):'待开始')+'</small></li>';
  }).join('');
  $('play').innerHTML=timer?ico('Pause')+' 暂停演示':pct===100?ico('RotateCcw')+' 重新演示':ico('Play')+(preview?' 播放演示':' 继续演示');
  document.querySelector('[data-act=advance]').disabled=pct===100;
  document.querySelector('[data-act=add]').disabled=frame<10;
  notice();
}
function render(){
  historyUI();progress();draw();inspect();
  if(tab==='address')addressPage();
}
function pause(){
  clearInterval(timer);timer=null;progress();
}
function advance(){
  if(drag||$('dialog').open)return;
  preview=false;
  if(frame<frames.length-1)frame++;
  if(frame===frames.length-1)pause();
  if(!findNode(selected)&&!activeNets().some(n=>n.id===selected))selected=null;
  render();
}
function play(restart){
  if(timer&&!restart){pause();return}
  pause();
  if(preview||restart||frame===frames.length-1){frame=0;selected=null;fit()}
  preview=false;
  timer=setInterval(advance,1320);
  render();
}
function switchTab(next){
  tab=next;
  $('diagram').hidden=tab!=='diagram';$('address').hidden=tab!=='address';
  for(const id of ['address','diagram'])$(id+'Tab').setAttribute('aria-selected',id===next);
  if(tab==='address'){pause();addressPage()}
  else if(fitted)fit();
}
const hex=num=>'0x'+num.toString(16).toUpperCase().padStart(8,'0');
function addressError(row){
  if(row.base%row.size!==0)return '未对齐';
  if(row.base+row.size>2**32)return '越界';
  return state.address.some(r=>r.id!==row.id && row.base<r.base+r.size && row.base+row.size>r.base)?'重叠':'';
}
function addressPage(){
  const html=state.address.map(r=>{
    const error=addressError(r);
    const n=design.blocks.find(b=>b.id===r.id);
    return '<tr class="'+(error?'error':'')+'"><td><button class="link" data-locate="'+r.id+'">'+n.name+'</button></td><td>'+r.port+
      '</td><td><input aria-label="'+n.name+' 基地址" spellcheck="false" data-address="'+r.id+'" value="'+hex(r.base)+'"></td><td><code>'+
      hex(r.base+r.size-1)+'</code></td><td>'+(r.size/1024)+' KiB</td><td class="'+(error?'error':'ok')+'">'+(error||'已分配')+'</td></tr>';
  }).join('');
  $('address').innerHTML='<div class="addressHeader"><div><h2>MicroBlaze 地址空间</h2><p>修改基地址后按 Enter 确认，分配范围按 64 KiB 对齐。</p></div><div class="grow"></div><button class="btn secondary" data-act="defaultAddress">'+ico('RotateCcw')+'恢复默认地址</button></div><table><thead><tr><th>实例</th><th>接口</th><th>基地址</th><th>高地址</th><th>范围</th><th>状态</th></tr></thead><tbody>'+html+'</tbody></table>';
}
$('address').addEventListener('change',e=>{
  const input=e.target;
  if(!input.dataset.address)return;
  const value=input.value.trim();
  if(!/^0x[0-9a-f]{1,8}$/i.test(value)){toast('请输入 0x 开头的 32 位十六进制地址');addressPage();return}
  edit(()=>state.address.find(a=>a.id===input.dataset.address).base=Number(value));
});
function results(){
  const query=$('query').value.trim().toLowerCase();
  $('results').innerHTML=visibleNodes().filter(n=>(n.name+' '+n.type).toLowerCase().includes(query))
    .map(n=>'<button class="result" data-locate="'+n.id+'">'+ico(n.icon)+'<span>'+esc(n.name)+'</span></button>').join('');
}
$('query').addEventListener('input',results);
function popup(anchor,options){
  const m=$('menu');
  m.innerHTML=options.map(([key,label,icon])=>'<button data-act="'+key+'">'+(icon?ico(icon):'')+label+'</button>').join('');
  m.hidden=false;
  const r=anchor.getBoundingClientRect();
  m.style.top=Math.min(innerHeight-m.offsetHeight-10,r.bottom+6)+'px';
  m.style.left=Math.max(8,Math.min(r.left,innerWidth-m.offsetWidth-9))+'px';
}
function modal(title,content){
  const m=$('dialog');
  m.innerHTML='<div class="dialogHead" id="modalTitle">'+title+'<div class="grow"></div>'+act('close','X','关闭')+'</div><div class="dialogBody">'+content+'</div>';
  m.showModal();
}
function openMemory(){
  const parts=[
    design.make("i","ilmb_bram_if_cntlr","LMB BRAM Interface","Box",32,38,202,100,[["ILMB",50,"bus"]],[["BRAM",50,"bus"]]),
    design.make("d","dlmb_bram_if_cntlr","LMB BRAM Interface","Box",32,212,202,100,[["DLMB",50,"bus"]],[["BRAM",50,"bus"]]),
    design.make("ram","lmb_bram","Block Memory Generator","Box",343,109,185,130,[["BRAM_PORTA",36,"bus"],["BRAM_PORTB",94,"bus"]],[])
  ];
  modal('local_memory · 内部结构','<svg class="miniDiagram" viewBox="0 0 560 355"><path fill="none" stroke="#3765a6" stroke-width="4" d="M244 88H285V145H333M244 262H285V203H333"/>'+
    parts.map(n=>art.block(n,false,new Set(),true)).join('')+'</svg><p>指令与数据通过两路 LMB 控制器访问同一块双端口存储器。示意图省略了时钟与复位信号。</p>');
}
function validate(){
  const errors=failures();
  modal('检查设计',errors.length?'<h4 class="error">发现 '+errors.length+' 个待处理项</h4><ul>'+errors.map(s=>'<li>'+esc(s)+'</li>').join('')+'</ul>':
    '<h4 class="ok">模块互连与地址检查通过</h4><p>已核对示例中 '+activeNets().length+' 条网络的端点，以及 '+state.address.length+' 个地址段的范围与对齐。</p><p>本页仅对演示数据做连接检查，未运行 RTL 仿真或综合。</p>');
}
const catalog=[
  ['axi_timer','AXI Timer','Clock3','计时与脉冲输出',['S_AXI','s_axi_aclk','s_axi_aresetn'],['interrupt']],
  ['axi_gpio','AXI GPIO','SlidersHorizontal','通用输入输出',['S_AXI','s_axi_aclk','s_axi_aresetn'],['GPIO']],
  ['axi_uartlite','AXI UART Lite','Radio','异步串行通信',['S_AXI','s_axi_aclk','s_axi_aresetn'],['UART','interrupt']],
  ['blk_mem_gen','Block Memory Generator','Database','双端口存储器',['BRAM_PORTA','BRAM_PORTB'],[]]
];
function addIP(index){
  const [baseName,type,icon,spec,ins,outs]=catalog[index];
  const nodes=visibleNodes();
  let num=0;
  while(nodes.some(n=>n.name===baseName+'_'+num))num++;
  const name=baseName+'_'+num;
  const position=(pins)=>pins.map((s,i)=>[s,30+36*i,s.endsWith('clk')?'clk':s.endsWith('resetn')?'low':s===s.toUpperCase()?'bus':'signal']);
  const node=design.make(name,name,type,icon,Math.round(bounds().x+bounds().w+30),200,246,136,position(ins),position(outs),spec);
  node.extra=true;
  edit(()=>state.extras.push(node));fit();choose(name);toast('已添加示例 IP，可拖动调整位置');
}
function download(kind){
  let blob;
  if(kind==='svg'){
    const b=bounds();
    const xml='<svg xmlns="http://www.w3.org/2000/svg" width="'+(b.w+28)+'" height="'+(b.h+28)+'" viewBox="'+[b.x-14,b.y-14,b.w+28,b.h+28].join(' ')+'"><rect x="'+(b.x-14)+'" y="'+(b.y-14)+'" width="100%" height="100%" fill="white"/>';
    const old=selected;selected=null;draw();
    const svg=scene.cloneNode(true);
    svg.querySelectorAll('.ghost').forEach(n=>n.remove());
    blob=new Blob([xml+svg.innerHTML+'</svg>'],{type:'image/svg+xml;charset=utf-8'});
    selected=old;draw();
  }else blob=new Blob([JSON.stringify({design:'design_1',...state},null,2)],{type:'application/json'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob);a.download='design_1.'+kind;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2500);
}
function find(){
  switchTab('diagram');if(media.matches&&!portrait.matches)dock(false);
  $('searchBox').hidden=false;$('query').value='';results();$('query').focus();
}
function run(key,button){
  const flag=x=>x?'Check':null;
  const actions={
    memory:openMemory,
    diagram:()=>switchTab('diagram'),address:()=>switchTab('address'),dock:()=>dock(side.hidden),
    select:()=>interactMode('select'),pan:()=>interactMode('pan'),
    zoomIn:()=>zoom(1.2),zoomOut:()=>zoom(1/1.2),fit,
    zoomMenu:()=>popup(button,[...([50,75,100,125,150,200].map(n=>['z'+n,n+'%',flag(Math.round(100*view.s/fitScale)===n)])),['fit','适应画布','Maximize']]),
    undo:()=>historyMove(true),redo:()=>historyMove(false),validate,find,treeFind:find,
    closeSearch:()=>$('searchBox').hidden=true,
    snap:()=>{snap=!snap;$('snap').setAttribute('aria-pressed',snap)},
    grid:()=>{grid=!grid;canvas.classList.toggle('dotted',grid)},
    labels:()=>{labels=!labels;draw()},
    settings:()=>popup(button,[['grid','显示网格',flag(grid)],['labels','端口名称',flag(labels)],['snap','网格吸附',flag(snap)],['dock','任务面板',flag(!side.hidden)]]),
    layout:()=>{
      const changed=Object.keys(state.positions).length+Object.keys(state.bends).length;
      edit(()=>{state.positions={};state.bends={};state.extras.forEach((n,i)=>{n.x=1300+280*Math.floor(i/3);n.y=55+(i%3)*194})});
      fit();toast(changed?'已整理模块与连线，可撤销':'已按默认布局适应画布');
    },
    dismiss:()=>{$('notice').hidden=true},
    assist:()=>{if(frame<10){pause();frame=10;preview=false;render();fit()}else if(failures().length)validate();else actions.layout()},
    restart:()=>{switchTab('diagram');play(true)},play:()=>{switchTab('diagram');play(false)},advance:()=>{switchTab('diagram');pause();advance()},
    tree:()=>{treeOpen=!treeOpen;inspect()},back:()=>choose(null),
    save:()=>{if(failures().some(e=>e.includes('地址')))toast('请先修正地址冲突');else storage.save()},
    export:()=>popup(button,[['svg','原理图 SVG','ImageDown'],['json','布局 JSON','FileJson']]),
    svg:()=>download('svg'),json:()=>download('json'),close:()=>$('dialog').close(),
    defaultAddress:()=>edit(()=>state.address=structuredClone(design.address)),
    clearBend:()=>edit(()=>delete state.bends[selected]),
    remove:()=>{if(findNode(selected)?.extra)edit(()=>{state.extras=state.extras.filter(b=>b.id!==selected);delete state.positions[selected];selected=null})},
    project:()=>modal('microblaze_system','<p>交互演示工程。图中展示处理器、调试接口、时钟与复位、本地存储和两个 AXI 外设。</p><dl><dt>顶层</dt><dd>design_1</dd><dt>系统时钟</dt><dd>100 MHz</dd><dt>数据来源</dt><dd>内置演示数据</dd></dl><p>点击重新演示可以从空画布回放设计过程。编辑只改变本地视图，不读取工程或修改 RTL。</p><button class="btn primary" data-act="fromStart">重新演示</button>'),
    fromStart:()=>{$('dialog').close();switchTab('diagram');play(true)},
    add:()=>modal('添加 IP','<p>选择一个模块放入画布，拖到需要的位置。附加模块仅作布局演示，不会自动接入现有总线。</p>'+catalog.map((c,i)=>'<button class="rowButton" data-add="'+i+'">'+ico(c[2])+'<span>'+c[1]+'<small>'+c[3]+'</small></span><div class="grow"></div>'+ico('Plus')+'</button>').join('')),
    help:()=>modal('操作说明','<p>这里使用演示数据。右侧的回放按钮从头展示模块与连线逐步出现的过程，可暂停或单步查看。</p><p>点选模块查看属性，拖动更改位置。选中点对点网络后，拖动方形手柄调整线段。分支网络保持固定分线点。地址编辑器用于修改示例地址。</p><dl><dt>选择 / 平移</dt><dd><kbd>V</kbd> / <kbd>H</kbd> 或按住空格</dd><dt>缩放 / 适应画布</dt><dd>滚轮 / <kbd>F</kbd></dd><dt>微调位置</dt><dd>方向键</dd><dt>查找模块</dt><dd><kbd>Ctrl + F</kbd></dd><dt>撤销 / 重做</dt><dd><kbd>Ctrl + Z / Y</kbd></dd><dt>保存到本机</dt><dd><kbd>Ctrl + S</kbd></dd><dt>取消选择</dt><dd><kbd>Esc</kbd></dd></dl>')
  };
  if(/^z\d+$/.test(key))zoom(Number(key.slice(1))/100*fitScale/view.s);
  else actions[key]?.();
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button');
  const wasMenu=$('menu').dataset.owner;
  const open=!$('menu').hidden;
  $('menu').hidden=true;
  if(e.target===$('dialog')){$('dialog').close();return}
  if(!b){
    if(media.matches&&e.target.matches('main'))dock(false);
    return;
  }
  if(b.dataset.add!=null){$('dialog').close();addIP(Number(b.dataset.add))}
  if(b.dataset.pick)choose(b.dataset.pick);
  if(b.dataset.locate){
    $('searchBox').hidden=true;
    if(media.matches&&!portrait.matches)dock(false);
    choose(b.dataset.locate,true);
  }
  if(!b.dataset.act)return;
  if(open&&b.dataset.act===wasMenu)return;
  $('menu').dataset.owner=b.dataset.act;
  run(b.dataset.act,b);
});
document.addEventListener('keydown',e=>{
  if($('dialog').open)return;
  const k=e.key.toLowerCase(),ctrl=e.ctrlKey||e.metaKey;
  if(k==='escape'){
    $('menu').hidden=true;$('searchBox').hidden=true;choose(null);if(media.matches&&!portrait.matches)dock(false);return;
  }
  if(e.target.matches('input,select')){
    if(k==='enter'){
      if(e.target.id==='query')$('results').querySelector('button')?.click();
      else e.target.blur();
    }
    return;
  }
  const shortcut=ctrl?{s:'save',z:e.shiftKey?'redo':'undo',y:'redo',f:'find'}[k]:
    {v:'select',h:'pan',f:'fit','+':'zoomIn','=':'zoomIn','-':'zoomOut','?':'help',delete:'remove'}[k];
  if(shortcut){e.preventDefault();run(shortcut);return}
  if(k===' '&&!e.target.matches('button')){e.preventDefault();space=true;interactMode(mode)}
  const move={arrowleft:[-1,0],arrowright:[1,0],arrowdown:[0,1],arrowup:[0,-1]}[k];
  const node=findNode(selected);
  if(move&&node){
    e.preventDefault(); const d=e.shiftKey?20:snap?5:1;
    edit(()=>state.positions[node.id]={x:node.x+d*move[0],y:node.y+d*move[1]});
  }
});
document.addEventListener('keyup',e=>{if(e.key===' '){space=false;interactMode(mode)}});
window.addEventListener('blur',()=>{space=false;interactMode(mode)});
new ResizeObserver(()=>{if(fitted)fit()}).observe(canvas);
const adapt=()=>dock(!media.matches||portrait.matches);
media.addEventListener('change',adapt);
portrait.addEventListener('change',adapt);
storage.load();adapt();render();fit();

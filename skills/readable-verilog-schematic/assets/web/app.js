"use strict";
const $=id=>document.getElementById(id);
const ico=name=>'<svg class="ico" aria-hidden="true"><use href="#i-'+name+'"></use></svg>';
const esc=diagram.esc;
const act=(name,icon,label)=>'<button class="btn secondary" data-act="'+name+'">'+ico(icon)+esc(label)+'</button>';
document.querySelectorAll('[data-icon]').forEach(e=>e.outerHTML=ico(e.dataset.icon));
document.querySelectorAll('button[title]').forEach(b=>b.setAttribute('aria-label',b.title));
const board=$('board'),canvas=$('canvas'),scene=$('scene'),side=$('side'),modal=$('dialog');
const small=matchMedia('(max-width:920px)');
let sourceDraft=null;
let design, path, layout, graph, blocks=[],edges=[], selected=null, net=null, layouts={}, ancestry=[];
const views=new Map();
let view={x:0,y:0,s:1},fitScale=1,drag,mode='select',space=false,snap=true,grid=false,fitMode=true;
let past=[],future=[],saved='',loadNum=0,noticeTimer,tab='diagram';
const folded=new Set();
const fresh=()=>({positions:{},bends:{},locks:[]});
function toast(msg){
  $('toast').textContent=msg;$('toast').hidden=false;
  clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('toast').hidden=true,3000);
}
async function api(action,data){
  const r=await fetch('/api/'+action,data?{method:'POST',headers:{'Content-Type':'application/json','X-Schematic':'1'},
                             body:JSON.stringify({revision:design.revision,...data})}:{});
  const result=await r.json();
  if(!r.ok)throw Error(result.error||'请求失败');
  return result;
}
const toolbox=id=>document.querySelector('[data-act="'+id+'"]');
function historyUI(){
  toolbox('undo').disabled=!past.length;toolbox('redo').disabled=!future.length;
  $('dirty').textContent=saved!==JSON.stringify(layouts)?'•':'';
}
function record(before){
  if(JSON.stringify(before)===JSON.stringify(layout))return;
  past.push(before);if(past.length>60)past.shift();
  future=[];layouts[path]=layout;historyUI();
}
function edit(fn){
  const before=structuredClone(layout);fn();record(before);draw();details();
}
function moveHistory(back){
  const src=back?past:future,dest=back?future:past;
  if(!src.length)return;
  dest.push(layout);layout=src.pop();layouts[path]=layout;historyUI();draw();details();
}
function geometry(){
  const coords=blocks.flatMap(n=>[[n.x,n.y],[n.x+n.w,n.y+n.h]]);
  for(const e of edges)coords.push(...diagram.route(e,layout));
  if(!coords.length)coords.push([0,0],[500,320]);
  let x=Infinity,y=Infinity,X=-Infinity,Y=-Infinity;
  for(const [a,b] of coords){x=Math.min(x,a);X=Math.max(X,a);y=Math.min(y,b);Y=Math.max(Y,b)}
  return {x:x-23,y:y-23,w:X-x+46,h:Y-y+46};
}
function transform(){
  scene.setAttribute('transform','translate('+view.x+' '+view.y+') scale('+view.s+')');
  $('scale').textContent=Math.round(100*view.s/fitScale)+'%';
  canvas.style.backgroundSize=Math.max(10,20*view.s)+'px '+Math.max(10,20*view.s)+'px';
  canvas.style.backgroundPosition=view.x+'px '+view.y+'px';
}
function fit(){
  if(!graph||!canvas.clientWidth)return;
  const b=geometry(),w=canvas.clientWidth,h=canvas.clientHeight;
  fitScale=Math.max(.03,Math.min(w/b.w,(h-32)/b.h,1.45));
  view={x:(w-b.w*fitScale)/2-b.x*fitScale,y:(h-b.h*fitScale)/2-b.y*fitScale-7,s:fitScale};
  fitMode=true;transform();
}
function zoom(factor,x=canvas.clientWidth/2,y=canvas.clientHeight/2){
  const s=Math.max(fitScale*.2,Math.min(Math.max(4,fitScale*5),view.s*factor));
  view={x:x-(x-view.x)*s/view.s,y:y-(y-view.y)*s/view.s,s};fitMode=false;transform();
}
function draw(){
  diagram.position(blocks,layout);
  const wires=[...edges].sort((a,b)=>Number(a.signal===net?.signal)-Number(b.signal===net?.signal));
  scene.innerHTML=diagram.wiring(wires,layout,net,selected)+
    blocks.map(n=>diagram.block(n,n===selected,layout.locks.includes(n.id))).join('');
  $('statusText').textContent=net?.signal||selected?.name||'解析完成';
  $('counts').textContent=blocks.filter(n=>!n.ext).length+' 个节点　·　'+edges.length+' 条连接　·　'+graph.ports.length+' 个端口';
}
function choose(node,wire){
  selected=node||null;net=wire||null;draw();details();
}
function center(n){
  const z=Math.max(view.s,Math.min(1.35,canvas.clientWidth/(n.w+120)));
  view={s:z,x:canvas.clientWidth/2-(n.x+n.w/2)*z,y:canvas.clientHeight/2-(n.y+n.h/2)*z};fitMode=false;transform();
}
function chain(target){
  const out=[target];
  while(target!==design.top){
    const parent=Object.values(design.graphs).find(g=>g.nodes.some(n=>n.path===target));
    if(!parent)break;
    target=parent.path;out.unshift(target);
  }
  return out;
}
const scenes=new Map();
let loading=false;
function updateSummary(){
  const hint=$('hint');
  const config=toolbox('config');
  config.querySelector('span').textContent=graph.params.some(p=>!p.local)?'参数配置':'端口信息';
  config.title=config.querySelector('span').textContent;
  config.setAttribute('aria-label',config.title);
  $('summary').textContent=graph.unresolved.length?'有未解析模块':blocks.length>35?'点击查找或 Ctrl+F 聚焦节点':'双击编辑逻辑或信号 · 右键进入模块';
  hint.hidden=!!blocks.length;hint.textContent='当前模块没有可显示的端口或逻辑';
}
async function enter(target){
  const g=design.graphs[target];
  if(!g)return;
  const token=++loadNum;
  loading=true;
  const hint=$('hint');
  hint.textContent='正在排列电路…';hint.hidden=false;
  hideFloating();diagramTab();
  try{
    const old=scenes.get(target);
    const layoutResult=await diagram.reconcile(g,old,layouts[target]||fresh());
    if(token!==loadNum)return;
    if(graph)views.set(path,fitMode?null:{view:{...view},fitScale});
    scenes.set(target,layoutResult);
    path=target;graph=g;ancestry=chain(path);
    ({blocks,edges}=layoutResult);
    layout=layouts[path]||fresh();
    past=[];future=[];net=null;selected=null;
    for(const parent of ancestry)folded.delete(parent);
    $('filename').textContent=graph.src?.file||graph.module;
    $('path').innerHTML=ancestry.map((a,i)=>'<button data-path="'+esc(a)+'">'+esc(i?a.slice(ancestry[i-1].length+1):a)+'</button>').join(ico('ChevronRight'));
    toolbox('up').disabled=ancestry.length<=1;
    updateSummary();
    tree();historyUI();draw();details();
    const previous=views.get(path);
    if(previous){view=previous.view;fitScale=previous.fitScale;fitMode=false;transform()}else fit();
    document.title=path+' · Verilog Generator';
    if(small.matches)dock(false);
  }catch(e){hint.textContent='布局失败 · '+e.message;console.error(e)}
  finally{if(token===loadNum){loading=false;flush()}}
}
function tree(){
  function branch(id,label,level){
    const item=design.graphs[id],kids=item.nodes.filter(n=>n.path);
    const exp=folded.has(id)?'ChevronRight':'ChevronDown';
    let s='<div class="entry '+(path===id?'current':'')+'" style="--level:'+level+'">'+
      '<button class="exp" data-fold="'+esc(id)+'" '+(kids.length?'':'disabled')+' title="展开或收起">'+ico(exp)+'</button>'+
      '<button data-path="'+esc(id)+'" title="'+esc(item.module)+'">'+ico(level?'Box':'Boxes')+esc(label)+'</button></div>';
    if(!folded.has(id))for(const n of kids)s+=branch(n.path,n.name,level+1);
    return s;
  }
  $('tree').innerHTML=branch(design.top,design.top,0);
}
function details(){
  const n=selected;
  const g=n?.path?design.graphs[n.path]:n?null:graph;
  const row=(k,v)=>'<dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd>';
  const open=act('open','CornerDownRight','进入内部');
  let head=net?'信号属性':n?'节点属性':'当前模块';
  let s='<div class="paneTitle">'+ico('SlidersHorizontal')+head+'<div class="grow"></div>'+
    ((n||net)?'<button data-act="back" class="icon" title="返回模块概览">'+ico('X')+'</button>':'')+'</div><div class="details">';
  if(net){
    s+='<h3>'+esc(net.signal)+'</h3><p>同名信号的所有连接已高亮。</p>';
    for(const e of edges.filter(e=>e.signal===net.signal)){
      s+='<h4>驱动与负载</h4>';
      for(const [b,p] of [[e.a,e.outPin],[e.b,e.inPin]]){
        s+='<button class="detailRow" data-focus="'+b.idx+'"><span>'+esc(b.name)+'</span><span class="role">'+esc(p.raw+diagram.bit(p))+'</span></button>';
      }
    }
    if(internal(net.signal))s+=act('editSignal','Code2','编辑信号与注释');
    s+='<p>拖动选中线段上的方块调整走线。</p>';
    if(layout.bends[net.key])s+=act('clear','RotateCcw','恢复走线');
  }else{
    s+='<h3>'+esc(n?.name||graph.path)+'</h3>'+(n||graph.module!==graph.path?'<p>'+esc(n?.title||graph.module)+'</p>':'');
    if(g){
      s+='<div class="quick">'+act('params','SlidersHorizontal',g.params.some(p=>!p.local)?'参数配置':'端口信息')+(n?open:act('source','FileCode2','源码'))+'</div>';
      if(g.params.length){
        s+='<h4>参数</h4><dl>'+g.params.map(p=>row(p.name,p.value)).join('')+'</dl>';
      }
      s+='<h4>内部结构</h4><dl>';
      for(const [k,title] of [['module','子模块'],['always','always 过程'],['assign','连续赋值'],['expression','连接表达式'],['missing','未解析']]){
        const count=g.nodes.filter(b=>b.kind===k).length;
        if(count||k!=='missing')s+=row(title,count);
      }
      s+='</dl>';
      if(!n&&design.rtlEdit&&g.signals.length){
        s+='<h4>内部信号</h4>'+g.signals.map((label,i)=>'<button class="detailRow" data-signal="'+i+'"><code>'+esc(label)+'</code>'+ico('Code2')+'</button>').join('');
      }
    }
    if(logic(n))s+=act('editLogic','Code2','编辑 '+n.kind);
    if(n?.kind==='missing')s+='<p>未找到模块定义，端口方向和内部结构待核实。</p>';
    if(n?.statements?.length)s+='<h4>赋值语句</h4>'+n.statements.map(x=>'<code>'+esc(x)+'</code>').join('');
    const ports=n?n.pins:g.ports;
    if(ports.length){
      s+='<h4>'+(n?.kind==='always'||n?.kind==='assign'?'读写信号':'端口')+'</h4>';
      for(const p of ports){
        const edge=edges.find(e=>n?(e.outPin===p||e.inPin===p):e.a.name===p.label||e.b.name===p.label);
        const msg=p.expr||(({In:'输入',Out:'输出',InOut:'双向'})[n?.ext?n.title:p.dir]||'未知');
        s+='<button class="detailRow" '+(edge?'data-edge="'+edge.idx+'"':'disabled')+' title="'+esc(msg)+'"><span>'+esc((p.raw||p.label)+diagram.bit(p))+'</span><span class="role">'+esc(msg)+'</span></button>';
      }
    }
    if(n)s+=act('focus','Focus','聚焦此节点');
    if(n?.src||g?.src)s+='<h4>源码位置</h4><button class="link" data-act="source">'+ico('FileCode2')+esc((n?.src||g.src).file)+' · L'+(n?.src||g.src).line+'</button>';
    if(n?.path)s+=act('definition','FileCode2','查看模块定义');
    if(n)s+=act('lock',layout.locks.includes(n.id)?'UnlockKeyhole':'LockKeyhole',layout.locks.includes(n.id)?'解锁位置':'锁定位置');
  }
  $('inspect').innerHTML=s+'</div>';$('inspect').scrollTop=0;
}
function dock(show){
  side.hidden=!show;
  document.querySelector('main').classList.toggle('show',show);
  $('toggleDock').innerHTML=ico(show?'PanelRightClose':'PanelRightOpen');
  $('toggleDock').title=show?'收起设计面板':'展开设计面板';
  $('toggleDock').setAttribute('aria-label',$('toggleDock').title);
}
function hideFloating(){$('menu').hidden=true;$('searchBox').hidden=true}
function diagramTab(){
  if(graph)$('filename').textContent=graph.src?.file||graph.module;
  tab='diagram';$('source').hidden=true;$('diagram').hidden=false;
  $('diagramTab').setAttribute('aria-selected',true);$('sourceTab').setAttribute('aria-selected',false);
  if(fitMode)fit();
}
function source(loc){
  if(!loc||!design.files[loc.file]){toast('当前节点没有可定位的工程源文件');return}
  if(modal.open)modal.close();
  hideFloating();tab='source';
  if(small.matches)dock(false);
  $('source').hidden=false;$('diagram').hidden=true;
  $('diagramTab').setAttribute('aria-selected',false);$('sourceTab').setAttribute('aria-selected',true);
  $('filename').textContent=loc.file;
  const opts=Object.keys(design.files).map(f=>'<option '+(f===loc.file?'selected':'')+'>'+esc(f)+'</option>').join('');
  const writable=design.workspaceEdit&&design.rtlFiles.includes(loc.file);
  const lines=design.files[loc.file].split(/\r?\n/).map((line,i)=>{
    const mark=i+1>=loc.line&&i+1<=loc.end;
    const code=highlight(line);
    return '<div class="'+(mark?'current':'')+'"><span class="num">'+(i+1)+'</span><span class="sourceRun">'+code+'</span></div>';
  });
  $('source').innerHTML='<div class="srcbar"><select aria-label="选择源文件">'+opts+'</select><span>L'+loc.line+(writable?'':' · 只读')+'</span><div class="grow"></div>'+(writable?'<button class="btn primary" id="editSource">'+ico('Code2')+'编辑 RTL</button>':'')+act('diagram','Workflow','原理图')+'</div><div class="code">'+lines.join('')+'</div>';
  if(writable)$('editSource').onclick=()=>startFileEditor(loc);
  const active=$('source').querySelector('.current');
  if(active)active.parentElement.scrollTop=Math.max(0,active.offsetTop-active.parentElement.offsetTop-80);
  $('source').querySelector('select').onchange=e=>source({file:e.target.value,line:1,end:1});
}

function show(title,html,instance,icon='Workflow'){
  const heading=instance?
    '<span class="moduleIcon">'+ico('Cpu')+'</span><div class="moduleHeading">'+
      '<strong>'+esc(title)+'</strong><span>'+ico(icon)+esc(instance)+'</span></div>':esc(title);
  modal.classList.toggle('moduleDialog',!!instance);
  modal.innerHTML='<div class="dialogHead" id="modalTitle">'+heading+'<div class="grow"></div>'+
    '<button data-act="close" class="icon" title="关闭" aria-label="关闭">'+ico('X')+'</button></div>'+
    '<div class="dialogBody">'+html+'</div>';
  if(!modal.open)modal.showModal();
}

function configure(target){
  const g=design.graphs[target];
  if(!g){toast('模块定义未解析，无法配置');return}
  const editable=g.params.some(p=>p.editable);
  const showPorts=!g.params.length||(g.params.every(p=>p.local)&&g.ports.length>0);
  const canSave=editable&&design.parameterWrite;
  const lockIcon=p=>'<span class="paramLock" title="'+esc(p.locked||'只读')+'" aria-label="'+esc(p.locked||'只读')+'">'+ico('LockKeyhole')+'</span>';
  const params=g.params.map((p,i)=>'<tr><td><code>'+esc(p.name)+'</code>'+(!p.editable?lockIcon(p):'')+'</td><td>'+esc(p.default||'—')+
    '</td><td>'+esc(p.local?'localparam':p.binding||'默认')+'</td><td>'+esc(p.value)+'</td>'+
    (editable?'<td>'+(p.editable?'<input data-param="'+i+'" aria-label="'+esc(p.name)+'" value="'+esc(p.value)+'">':'只读')+'</td>':'')+'</tr>');
  const directions={In:['输入','LogIn'],Out:['输出','ArrowRight'],InOut:['双向','Cable']};
  const ports=g.ports.map(p=>{
    const [label,icon]=directions[p.dir]||[p.dir,'Cable'];
    return '<tr><td><code>'+esc(p.label)+'</code></td><td><span class="direction" data-dir="'+esc(p.dir)+'">'+
      ico(icon)+esc(label)+'</span></td><td>'+esc(p.width)+' 位</td><td><code>'+esc(p.range||'—')+'</code></td></tr>';
  });
  const tabButton=(key,icon,label,count)=>'<button data-tab="'+key+'">'+ico(icon)+label+'<small>'+count+'</small></button>';
  const info=Object.entries(directions).map(([dir,[label]])=>{
    const count=g.ports.filter(p=>p.dir===dir).length;
    return count?'<span>'+label+' <b>'+count+'</b></span>':'';
  }).join('');
  const controls=editable?'<div id="delta" role="status" class="previewBar" hidden></div>'+

    '<div class="paramBtns">'+act('defaults','RotateCcw','恢复默认值')+
    '<div class="grow"></div><button class="btn secondary" data-act="close">取消</button>'+
    '<button class="btn '+(canSave?'secondary':'primary')+'" id="preview" disabled>'+ico('ScanEye')+'预览修改</button>'+
    (canSave?'<button class="btn primary" id="saveParams" disabled>'+ico('Save')+'应用并保存</button>':'')+'</div>':'';
  show(g.module,
    '<div class="paramTabs">'+(params.length?tabButton('parameters','SlidersHorizontal',editable?'参数配置':'参数信息',params.length):'')+
    tabButton('ports','Cable','端口信息',ports.length)+'<div class="grow"></div>'+
    '<button data-tab="code">'+ico('FileCode2')+'RTL 源码'+ico('ArrowRight')+'</button></div>'+
    '<section id="parameters" hidden><div class="scroll"><table><thead><tr><th>参数名</th><th>声明默认值</th><th>当前绑定</th>'+
    '<th>实际值</th>'+(editable?'<th>新值</th>':'')+'</tr></thead><tbody>'+params.join('')+'</tbody></table></div>'+controls+'</section>'+
    '<section id="ports" hidden>'+(ports.length?'<div class="scroll"><table><thead><tr><th>端口名称</th><th>方向</th><th>位宽</th><th>范围</th></tr></thead>'+
    '<tbody>'+ports.join('')+'</tbody></table></div>':'<p>此模块没有外部端口。</p>')+
    '<div class="portInfo">'+info+'<div class="grow"></div>'+ico('LockKeyhole')+'只读</div></section>',target===design.top?(g.src?.file||'顶层模块'):target,target===design.top?'FileCode2':'Workflow');
  function switchTab(key){
    if(key==='code'){source(g.src);return}
    for(const b of modal.querySelectorAll('[data-tab]:not([data-tab=code])')){
      b.setAttribute('aria-pressed',b.dataset.tab===key);
    }
    $('ports').hidden=key!=='ports';
    $('parameters').hidden=key!=='parameters';
  }
  for(const b of modal.querySelectorAll('[data-tab]'))b.onclick=()=>switchTab(b.dataset.tab);
  switchTab(showPorts?'ports':'parameters');
  if(!editable)return;
  const inputs=Array.from(modal.querySelectorAll('[data-param]'));
  const changed=()=>Object.fromEntries(inputs.filter(x=>x.value!==g.params[x.dataset.param].value)
     .map(x=>[g.params[x.dataset.param].name,x.value]));
  const save=$('saveParams'),preview=$('preview'),delta=$('delta');
  let version=0;
  function update(){
    version++;
    preview.disabled=!Object.keys(changed()).length;
    if(save)save.disabled=preview.disabled;
    delta.hidden=true;
  }
  inputs.forEach(x=>x.oninput=update);
  const reset=modal.querySelector('[data-act=defaults]');
  if(reset)reset.onclick=()=>{for(const x of inputs){
    const p=g.params[x.dataset.param];x.value=/^-?\d+$/.test(p.default)?p.default:p.value;
  }update()};
  if(save)save.onclick=async()=>{
    const values=changed();
    if(!Object.keys(values).length)return;
    version++;
    const controls=Array.from(modal.querySelectorAll('button,input')).filter(e=>!e.disabled);
    controls.forEach(e=>e.disabled=true);
    delta.hidden=false;
    delta.classList.remove('error');
    delta.textContent='正在检查完整设计…';
    try{
      const result=await api('parameters',{path:target,values});
      if(delta.isConnected)modal.close();
      receive(result.live);
      if(design.rtlEdit)$('revisionPanel').open=true;
      toast('已保存 '+result.saved);
    }catch(error){
      delta.classList.add('error');
      delta.textContent=error.message;
    }finally{
      controls.forEach(e=>e.disabled=false);
    }
  };
  preview.onclick=async()=>{
    const token=++version;
    const diff=(name,before,after)=>'<div class="change"><code>'+esc(name)+'</code><span>'+esc(before)+'</span>'+
      ico('ArrowRight')+'<b>'+esc(after)+'</b></div>';
    delta.hidden=false;delta.textContent='正在重新展开参数…';delta.classList.remove('error');
    try{
      const r=await api('preview',{path:target,values:changed()});
      if(token!==version)return;
      const lines=[];
      for(const p of r.params){
        const old=g.params.find(q=>q.name===p.name);
        if(old&&old.value!==p.value)lines.push(diff(p.name,old.value,p.value));
      }
      for(const p of r.ports){
        const old=g.ports.find(q=>q.label===p.label);
        if(old&&(old.width!==p.width||old.range!==p.range))lines.push(diff(p.label,old.range||old.width,p.range||p.width));
      }
      delta.innerHTML='<div class="previewHead"><strong>预览结果</strong><small>下级实例 '+esc(r.instances)+'</small></div>'+
        (lines.length?lines.join(''):'参数和端口宽度未变化');
    }catch(e){if(token===version){delta.classList.add('error');delta.textContent=e.message}}
  };
}
const revisionLabels={reset:'复位',source:'RTL 源码',rename:'信号改名',comment:'注释',parameter:'参数',always:'always',assign:'assign'};
const revisionStates={pending:'待 AI 审阅',reviewed:'AI 已审阅',verified:'已验证'};
function diffHtml(text){
  return '<pre class="diff">'+text.split('\n').map(line=>{
    const type=line.startsWith('+')?'plus':line.startsWith('-')?'minus':line.startsWith('@@')?'location':'';
    return '<span class="'+type+'">'+esc(line)+'</span>';
  }).join('\n')+'</pre>';
}

async function revisions(stamp){
  try{
    const rows=await api('revisions');
    if(statusNow.history!==stamp)return;
    const count=rows.filter(r=>r.state==='pending'||r.state==='reviewing').length;
    $('revisionCount').textContent=count?count+' 条待审阅':rows.length+' 条';
    $('revisionList').innerHTML=rows.length?rows.reverse().map(r=>
      '<button data-rev="'+r.id+'"><span><strong>'+esc(revisionLabels[r.kind])+'</strong> '+esc(r.target.replace(/^(always|assign):/,''))+'</span>'+
      '<small>'+esc(design.workspaceEdit?reviewState(r):revisionStates[r.state])+'</small></button>').join(''):'<p>暂无修订</p>';
    for(const button of $('revisionList').querySelectorAll('button')){
      const row=rows.find(r=>r.id===Number(button.dataset.rev));
      button.onclick=()=>design.workspaceEdit?reviewDialog(row):show('修订 #'+row.id+'　'+revisionLabels[row.kind],
        '<p>'+esc(row.path)+'　'+esc(revisionStates[row.state])+'</p><p>'+esc(row.file)+'　'+
        esc(new Date(row.time).toLocaleString())+'</p>'+diffHtml(row.diff));
    }
  }catch(e){$('revisionList').textContent=e.message}
}

const internal=name=>design.rtlEdit&&graph.signals?.includes(name);
const logic=n=>design.rtlEdit&&n&&['always','assign'].includes(n.kind)&&n.type!=='wire';
function highlight(text){
  return text.split('\n').map(line=>{
    const slash=line.indexOf('//'),cut=slash<0?line.length:slash;
    return esc(line.slice(0,cut))
      .replace(/\b\d+(?:'[bBoOdDhH][\da-fA-F_xXzZ]+)?\b/g,value=>'<span class="number">'+value+'</span>')
      .replace(/\b(module|endmodule|wire|reg|logic|input|output|inout|generate|endgenerate|parameter|localparam|integer|signed|genvar|for|function|endfunction|task|endtask|always(?:_ff|_comb|_latch)?|assign|begin|end|if|else|case|endcase|posedge|negedge)\b/g,'<b>$1</b>')+
      '<em>'+esc(line.slice(cut))+'</em>';
  }).join('\n');
}

async function editRTL(kind,object){
  const req={kind,object,path};
  const isName=kind==='signal';
  const title=isName?'编辑信号':'编辑 '+kind;
  show(title,'<p>正在定位源码…</p>',object,'Code2');
  const loadingNode=modal.querySelector('p');
  let original;
  try{
    original=await api('selection',req);
  }catch(e){loadingNode.textContent=e.message;return}
  if(!loadingNode.isConnected||!modal.open)return;
  const loc=original.file+'　L'+original.line;
  const shared=original.instances>1?' · 此定义共用 '+original.instances+' 个实例':'';
  const field=isName?'<label class="editField">内部信号名<input id="rename" spellcheck="false"></label>':
    '<div class="rtlEditor"><pre id="lineNos" aria-hidden="true"></pre><pre id="paint" aria-hidden="true"></pre>'+
    '<textarea id="logicCode" wrap="off" spellcheck="false" aria-label="RTL 代码"></textarea></div>';
  show(title,
    '<div class="editContext"><span>'+esc(original.module+shared)+'</span>'+act('source','FileCode2','定位源码')+'</div>'+
    field+(original.comment!==null?'<label class="editField">注释<input id="note"></label>':'')+
    '<div id="editResult" role="status" hidden></div><div class="paramBtns">'+act('restore','RotateCcw','恢复原文')+
    '<div class="grow"></div><button class="btn secondary" data-act="close">取消</button>'+
    '<button class="btn secondary" id="viewDiff">预览差异</button>'+
    '<button class="btn primary" id="writeRTL">应用并保存</button></div>',loc,'Code2');
  modal.querySelector('[data-act=source]').onclick=e=>{
    e.stopPropagation();
    source({file:original.file,line:original.line,end:original.line+original.code.split('\n').length-1});
  };
  const value=$(isName?'rename':'logicCode'),note=$('note'),output=$('editResult');
  const reset=modal.querySelector('[data-act=restore]'),save=$('writeRTL'),preview=$('viewDiff');
  const initial=isName?original.name:original.code;
  let version=0;
  function update(){
    version++;
    output.hidden=true;
    save.disabled=preview.disabled=value.value===initial&&(!note||note.value===original.comment);
    if(!isName){
      $('paint').innerHTML=highlight(value.value)+'\n';
      $('lineNos').textContent=value.value.split('\n').map((_,i)=>original.line+i).join('\n')+'\n';
      value.onscroll();
    }
  }
  if(!isName){
    value.onscroll=()=>{
      $('paint').scrollTo(value.scrollLeft,value.scrollTop);
      $('lineNos').scrollTop=value.scrollTop;
    };
    value.onkeydown=e=>{
      if(e.key==='Tab'&&!e.shiftKey){
        e.preventDefault();
        value.setRangeText('\t',value.selectionStart,value.selectionEnd,'end');
        update();
      }
    };
  }
  reset.onclick=()=>{
    value.value=initial;
    if(note)note.value=original.comment;
    update();
  };
  reset.onclick();
  value.oninput=update;
  if(note)note.oninput=update;
  async function submit(write){
    const serial=++version;
    const body={...req,[isName?'name':'code']:value.value};
    if(note)body.comment=note.value;
    output.hidden=false;
    output.textContent='正在检查完整设计…';
    if(write)for(const el of [save,preview,reset,value,note])if(el)el.disabled=true;
    try{
      const response=await api(write?'edit':'diff',body);
      if(write){
        if(output.isConnected)modal.close();
        receive(response.live);
        $('revisionPanel').open=true;
        toast('已保存 '+response.saved);
      }else if(version===serial)output.innerHTML=diffHtml(response.diff);
    }catch(e){
      if(version===serial)output.innerHTML='<p class="error">'+esc(e.message)+'</p>';
    }finally{
      if(write)for(const el of [save,preview,reset,value,note])if(el)el.disabled=false;
    }
  }
  preview.onclick=()=>submit(false);
  save.onclick=()=>submit(true);
}

function popup(x,y,items){
  const m=$('menu');
  m.innerHTML=items.map(([id,title,icon])=>'<button data-act="'+id+'">'+(icon?ico(icon):'')+esc(title)+'</button>').join('');
  m.hidden=false;
  m.style.left=Math.max(6,Math.min(x,innerWidth-m.offsetWidth-8))+'px';
  m.style.top=Math.max(6,Math.min(y,innerHeight-m.offsetHeight-8))+'px';
}
function lock(){
  if(!selected)return;
  edit(()=>{
    const id=selected.id;
    if(layout.locks.includes(id))layout.locks=layout.locks.filter(k=>k!==id);
    else{layout.locks.push(id);layout.positions[id]=[selected.x,selected.y]}
  });
}
function menuFor(n,x,y){
  const choices=[];
  if(logic(n))choices.push(['editLogic','编辑 '+n.kind,'Code2']);
  if(n.path)choices.push(['params',design.graphs[n.path].params.some(p=>!p.local)?'配置模块参数':'查看端口信息','SlidersHorizontal'],['open','进入模块内部','CornerDownRight'],['definition','查看模块定义','FileCode2']);
  choices.push(['focus','聚焦此节点','Focus'],['source','定位 RTL 源码','Code2'],['lock',layout.locks.includes(n.id)?'解锁位置':'锁定位置','LockKeyhole'],['inspect','查看属性','PanelRightOpen']);
  popup(x,y,choices);
}
function setMode(newMode){
  mode=newMode;board.classList.toggle('pan',space||mode==='pan');
  for(const k of ['pan','select'])toolbox(k).setAttribute('aria-pressed',mode===k);
}
function local(e){
  const b=board.getBoundingClientRect();
  return [(e.clientX-b.left-view.x)/view.s,(e.clientY-b.top-view.y)/view.s];
}
const snapped=v=>snap?Math.round(v/5)*5:Math.round(v);
function start(e){
  if(e.button===2||drag||loading||!graph)return;
  hideFloating();board.focus({preventScroll:true});
  const n=e.target.closest('[data-node]'),w=e.target.closest('[data-net]');
  const [x,y]=local(e);
  let kind='pan',segment,axis,points,node;
  if(mode==='select'&&!space&&e.button===0){
    if(n){
      node=blocks[Number(n.dataset.node)];
      kind=layout.locks.includes(node.id)?'pick':'move';
      const now=performance.now();
      const pid=e.target.closest('[data-pin]')?.dataset.pin;
      const signal=node.pins.find(p=>p.pid===pid)?.raw;
      if(lastPick?.id===node.id && now-lastPick.time<420 && Math.hypot(lastPick.x-e.clientX,lastPick.y-e.clientY)<6){
        lastPick=null;
        choose(node);
        if(!node.path&&internal(signal))editRTL('signal',signal);
        else if(node.path)configure(node.path);
        else if(logic(node))editRTL(node.kind,node.id);
        else if(node.src)source(node.src);
        return;
      }
      lastPick={id:node.id,time:now,x:e.clientX,y:e.clientY};
      choose(node);
    } else if(w){
      const wire=edges[Number(w.dataset.net)];
      kind='pick';
      const now=performance.now();
      if(internal(wire.signal)&&lastPick?.wire===wire.key&&now-lastPick.time<420&&e.target.dataset.seg==null){
        lastPick=null;
        choose(null,wire);
        editRTL('signal',wire.signal);
        return;
      }
      lastPick={wire:wire.key,time:now};
      if(e.target.dataset.seg!=null){
        kind='bend';segment=Number(e.target.dataset.seg);axis=e.target.dataset.axis;
        points=diagram.route(wire,layout).map(v=>v.slice());
      }
      choose(null,wire);
    }else lastPick=null;
  }
  drag={kind,segment,axis,points,node,x,y,orig:node?[node.x,node.y]:[],cx:e.clientX,cy:e.clientY,view:{...view},before:structuredClone(layout)};
  board.setPointerCapture(e.pointerId);board.classList.toggle('drag',kind==='pan');
}
let lastPick;
function motion(e){
  const [x,y]=local(e);
  $('coord').textContent='X '+Math.round(x)+'   Y '+Math.round(y);
  if(!drag)return;
  const dx=e.clientX-drag.cx,dy=e.clientY-drag.cy;
  if(!drag.moved&&Math.hypot(dx,dy)<3)return;
  drag.moved=true;fitMode=false;lastPick=null;
  if(drag.kind==='pan'){
    view.x=drag.view.x+dx;view.y=drag.view.y+dy;transform();
  }else if(drag.kind==='move'){
    layout.positions[drag.node.id]=[snapped(drag.orig[0]+x-drag.x),snapped(drag.orig[1]+y-drag.y)];
    draw();
  }else if(drag.kind==='bend'){
    const i=drag.segment,k=drag.axis==='x'?0:1;
    drag.points[i][k]=drag.points[i+1][k]=snapped(k?y:x);
    layout.bends[net.key]=drag.points;draw();
  }
}
function finish(e){
  if(!drag)return;
  if(e.type==='pointercancel'){layout=drag.before;draw()}
  else if(drag.moved)record(drag.before);
  else if(drag.kind==='pan'&&mode==='select'&&!space)choose(null);
  drag=null;board.classList.remove('drag');flush();
}
board.addEventListener('pointerdown',start);
board.addEventListener('pointermove',motion);
board.addEventListener('pointerup',finish);
board.addEventListener('pointercancel',finish);
board.addEventListener('contextmenu',e=>{
  e.preventDefault();lastPick=null;
  const target=e.target.closest('[data-node]');
  if(target){const n=blocks[Number(target.dataset.node)];choose(n);menuFor(n,e.clientX,e.clientY)}
  else popup(e.clientX,e.clientY,[['config','当前模块参数','SlidersHorizontal'],['fit','适应画布','Maximize'],['layout','自动布局','RefreshCw']]);
});
board.addEventListener('dblclick',e=>{if(e.target===board&&!selected&&!net)fit()});
board.addEventListener('wheel',e=>{e.preventDefault();const b=board.getBoundingClientRect();zoom(Math.exp(-Math.sign(e.deltaY)*.115),e.clientX-b.left,e.clientY-b.top)},{passive:false});

function searchResults(){
  const q=$('query').value.toLowerCase().trim();
  const results=[];
  for(const n of blocks)if((n.name+' '+n.title).toLowerCase().includes(q))
    results.push('<button class="result" data-focus="'+n.idx+'">'+ico('Box')+'<span>'+esc(n.name)+'</span></button>');
  for(const e of edges)if(e.signal.toLowerCase().includes(q))
    results.push('<button class="result" data-edge="'+e.idx+'">'+ico('Cable')+'<span>'+esc(e.signal+' → '+e.b.name)+'</span></button>');
  $('results').innerHTML=results.join('');
}
$('query').oninput=searchResults;
function find(){
  diagramTab();$('searchBox').hidden=false;searchResults();$('query').focus();$('query').select();
}
function fileOut(type){
  let b;
  if(type==='svg'){
    const {x,y,w,h}=geometry(),old=selected,wire=net;selected=null;net=null;draw();
    b=new Blob(['<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="'+[x,y,w,h].join(' ')+'">'+scene.innerHTML+'</svg>'],{type:'image/svg+xml;charset=utf-8'});
    selected=old;net=wire;draw();
  }else b=new Blob([JSON.stringify({top:design.top,layouts},null,2)],{type:'application/json'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(b);a.download=path+'.'+type;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2500);
}
async function run(key,b){
  if(key==='close'){modal.close();return}
  if(key==='dock'){dock(side.hidden);return}
  if(!design||loading||(!graph&&key!=='refresh'))return;
  const menu=rows=>{const r=b.getBoundingClientRect();popup(r.left,r.bottom+5,rows)};
  const actions={
    diagram:()=>{diagramTab();$('filename').textContent=graph.src?.file||graph.module},
    editSignal:()=>editRTL('signal',net.signal),
    editLogic:()=>editRTL(selected.kind,selected.id),
    source:()=>source(selected?.src||graph.src),definition:()=>source(design.graphs[selected.path].src),
    resetSettings:()=>resetDialog(),
    config:()=>configure(path),params:()=>configure(selected?.path||path),
    up:()=>{if(ancestry.length>1)enter(ancestry.at(-2))},
    open:()=>{if(selected?.path)enter(selected.path)},lock,
    focus:()=>{diagramTab();if(selected)center(selected);if(small.matches)dock(false)},
    back:()=>choose(null),inspect:()=>dock(true),
    tree:()=>{
      if(folded.size)folded.clear();else Object.keys(design.graphs).forEach(x=>folded.add(x));tree()
    },
    save:async()=>{
      const current=JSON.stringify(layouts);
      await api('layout',{layout:layouts});saved=current;historyUI();toast('已保存本工程各层布局');
    },
    refresh:async()=>{
      const next=await api('refresh',{});
      receive(next.live);
      toast('已重新解析 RTL');
    },
    layout:async()=>{
      loading=true;
      const target=graph;
      try{
        const pinned=Object.fromEntries(Object.entries(layout.positions).filter(([id])=>layout.locks.includes(id)));
        const result=await diagram.arrange(target,{positions:pinned,bends:{}});
        if(graph!==target)return;
        const before=structuredClone(layout);
        for(const n of blocks)before.positions[n.id]=[n.x,n.y];
        scenes.set(path,result);
        ({blocks,edges}=result);
        selected=blocks.find(n=>n.id===selected?.id)||null;net=null;
        layout.positions=pinned;
        layout.bends={};
        record(before);draw();details();fit();
        toast('已恢复自动布局，锁定位置保持不变');
      }finally{loading=false;flush()}
    },
    select:()=>setMode('select'),pan:()=>setMode('pan'),undo:()=>moveHistory(true),redo:()=>moveHistory(false),
    clear:()=>edit(()=>delete layout.bends[net.key]),
    zoomIn:()=>zoom(1.2),zoomOut:()=>zoom(1/1.2),fit,
    zoomMenu:()=>menu([50,75,100,125,150,200].map(n=>['z'+n,n+'%',n===Math.round(view.s/fitScale*100)?'Check':null])),
    settings:()=>menu([['grid','显示网格',grid?'Check':null],['snap','网格吸附',snap?'Check':null],['dock','设计面板',side.hidden?null:'Check']]),
    snap:()=>{snap=!snap;$('snap').setAttribute('aria-pressed',snap)},
    grid:()=>{grid=!grid;canvas.classList.toggle('dotted',grid)},find,closeSearch:hideFloating,
    export:()=>menu([['svg','当前层原理图 SVG','ImageDown'],['json','全部布局 JSON','FileJson']]),
    svg:()=>fileOut('svg'),json:()=>fileOut('json'),
    project:()=>show('工程信息','<dl><dt>工程目录</dt><dd>'+esc(design.project)+'</dd><dt>设计顶层</dt><dd>'+esc(design.top)+'</dd><dt>已解析实例</dt><dd>'+Object.keys(design.graphs).length+'</dd><dt>源码版本</dt><dd><code>'+design.revision.slice(0,12)+'</code></dd></dl>'+
      Object.keys(design.files).map((f,i)=>'<button class="rowButton" data-file="'+i+'">'+ico('FileCode2')+esc(f)+'</button>').join('')),
    help:()=>show('原理图操作','<p>双击子模块查看端口和参数。右键选择“进入模块内部”，或用右侧层次树切换实例。双击 always 或 assign 编辑逻辑，双击内部连线编辑信号与注释。端口可定位源码。单击信号高亮连接，拖动方块调整线段。</p><p>图中展示源级读写关系。多位信号按展开范围标注，表达式和切片可在节点属性中查看。预览只展开当前模块，点击“应用并保存”才写入 RTL。文件变化后自动更新，刷新 RTL 可立即重读，保存布局只写当前工程的布局文件。</p><dl><dt>上一级</dt><dd><kbd>Alt + ↑</kbd></dd><dt>缩放与定位</dt><dd>滚轮 / <kbd>F</kbd></dd><dt>平移</dt><dd>按住空格或拖动空白</dd><dt>查找</dt><dd><kbd>Ctrl + F</kbd></dd><dt>撤销与重做</dt><dd><kbd>Ctrl + Z / Y</kbd></dd><dt>保存布局</dt><dd><kbd>Ctrl + S</kbd></dd></dl>'),
  };
  if(/^z\d+$/.test(key)){zoom(Number(key.slice(1))/100*fitScale);return}
  try{await actions[key]?.()}catch(err){toast(err.message)}
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button');
  if(!e.target.closest('#menu'))$('menu').hidden=true;
  if(e.target===modal){modal.close();return}
  if(!b){if(small.matches&&e.target.matches('main'))dock(false);return}
  const d=b.dataset;
  if(sourceDraft&&(d.path||d.file!=null||d.edge!=null||d.focus!=null||d.signal!=null||
      (d.act&&!['help','dock','close','tree','save'].includes(d.act)))){
    toast('请先保存或退出源码编辑');return;
  }
  if(d.signal!=null)editRTL('signal',graph.signals[Number(d.signal)]);
  if(d.path)enter(d.path);
  if(d.fold){if(folded.has(d.fold))folded.delete(d.fold);else folded.add(d.fold);tree()}
  if(d.focus!=null){
    const n=blocks[Number(d.focus)];hideFloating();diagramTab();choose(n);center(n);
  }
  if(d.edge!=null){
    const edge=edges[Number(d.edge)];
    hideFloating();diagramTab();choose(null,edge);
    if(b.classList.contains('result'))center(edge.b);
  }
  if(d.file!=null)source({file:Object.keys(design.files)[Number(d.file)],line:1,end:1});
  if(d.act){$('menu').hidden=true;run(d.act,b)}
});
document.addEventListener('keydown',e=>{
  if(!graph||modal.open)return;
  if(sourceDraft){
    if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){
      e.preventDefault();$('saveSource').click();
    }
    return;
  }
  const k=e.key.toLowerCase(),ctrl=e.ctrlKey||e.metaKey;
  if(k==='escape'){hideFloating();flush();choose(null);if(small.matches)dock(false);return}
  if(e.target.matches('input,select')){
    if(k==='enter'&&e.target.id==='query')$('results').querySelector('button')?.click();
    return;
  }
  const cmd=ctrl?{s:'save',z:e.shiftKey?'redo':'undo',y:'redo',f:'find'}[k]:
    {v:'select',h:'pan',f:'fit','+':'zoomIn','=':'zoomIn','-':'zoomOut','?':'help'}[k];
  if(cmd){e.preventDefault();run(cmd);return}
  if(e.altKey&&k==='arrowup'){e.preventDefault();run('up');return}
  if(k===' '&&!e.target.matches('button')){e.preventDefault();space=true;setMode(mode)}
});
window.addEventListener('beforeunload',e=>{
  if(sourceDraft?.dirty){e.preventDefault();e.returnValue=''}
});
window.addEventListener('keyup',e=>{if(e.key===' '){space=false;setMode(mode)}});
window.addEventListener('blur',()=>{space=false;setMode(mode)});
new ResizeObserver(()=>{if(fitMode)fit()}).observe(canvas);
small.addEventListener('change',()=>dock(!small.matches));
// A progress notification never enters the layout path. Fetch HDL only for a new revision.
let statusNow, pending, reading=false;
const drafts=new Map();
function sync(mode,label){
  $('sync').dataset.mode=mode;
  $('sync').querySelector('span').textContent=label;
}
function statusUpdate(status){
  const prior=statusNow;
  statusNow=status;
  if(sourceDraft&&status.revision!==design.revision){
    $('fileWarning').hidden=false;
    $('fileWarning').textContent='磁盘源码已更新，保留当前草稿。请先复制修改再退出编辑并核对冲突。';
  }
  if(design?.rtlEdit&&prior?.history!==status.history)revisions(status.history);
  const {health,progress:p}=status;
  sync(health,{ready:'自动刷新 5s',waiting:'等待源码',error:'解析异常'}[health]);
  $('problem').hidden=health!=='error';
  $('problem').textContent=graph?'解析未通过，保留上次有效原理图 · 查看详情':'解析未通过 · 查看详情';
  if(!graph&&!loading){
    $('hint').hidden=false;
    $('hint').textContent=health==='error'?'等待修正 RTL':'等待 RTL 源文件';
    $('statusText').textContent='监视中';
  }
  const stamp=ms=>new Date(ms).toLocaleTimeString('zh-CN',{hour12:false});
  $('checked').textContent=status.checked?'上次检查 '+stamp(status.checked):'等待检查';
  if(prior&&JSON.stringify(prior.progress)===JSON.stringify(p)&&prior.health===health)return;
  $('stepCount').textContent=p?p.completed+' / '+p.rows.length:'';
  const area=$('progressBody');
  $('stepCount').hidden=!p;
  if(!p){
    area.innerHTML='<p>此目录暂无任务调度记录</p>';
    return;
  }
  const scroll=area.scrollTop;
  $('stepCount').classList.toggle('complete',p.state==='已完成');
  area.innerHTML='<div class="stageHead"><strong class="'+(p.stale?'caution':'')+'">'+esc(p.state)+'</strong>'+
    '<small title="'+esc(new Date(p.recorded).toLocaleString('zh-CN'))+'">上次调度 '+stamp(p.recorded)+'</small></div>'+
    '<progress value="'+p.completed+'" max="'+p.rows.length+'"></progress><ol>'+
    p.rows.map(({state,title},i)=>'<li class="'+esc(state)+'"><b>'+(state==='completed'?ico('Check'):i+1)+'</b>'+
      esc(title)+(state==='in_progress'?'<small>当前</small>':'')+'</li>').join('')+'</ol>';
  area.scrollTop=scroll;
}
$('sync').onclick=$('problem').onclick=()=>{
  const time=statusNow?.updated;
  show('实时监视','<p>'+esc($('sync').textContent)+'　'+esc(design?.top||'等待顶层')+'</p>'+
    '<p>最近成功解析　'+(time?new Date(time).toLocaleTimeString():'暂无')+'</p>'+
    '<p>每 5 秒检查 RTL，任务进度取自当前工程的 last-run.json。源码写入期间保留上次有效图，解析成功后自动接续。</p>'+
    (statusNow?.message?'<p class="error">'+esc(statusNow.message)+'</p>':''));
};
async function applyDesign(next){
  const switched=design?.top!==next.top;
  // Build offscreen. Do not publish a stale level or interrupt an edit while ELK runs.
  let result;
  if(graph&&!switched&&Object.hasOwn(next.graphs,path)){
    const target=path,token=loadNum,preferences=JSON.stringify(layout);
    result=await diagram.reconcile(next.graphs[path],scenes.get(path),structuredClone(layout));
    if(statusNow.revision!==next.revision)return;
    // A repeated notification of this revision while arranging needs no second fetch.
    if(pending?.revision===next.revision)pending=null;
    if(target!==path||token!==loadNum||preferences!==JSON.stringify(layout)||sourceDraft||drag||modal.open||!$('menu').hidden){
      pending=statusNow;
      return;
    }
  }
  if(!design||!design.revision||switched){
    if(design?.revision)drafts.set(design.top,{layouts,saved});
    layouts=drafts.get(next.top)?.layouts||next.layout||{};
    saved=drafts.get(next.top)?.saved??JSON.stringify(layouts);
  }
  design=next;
  $('resetSettings').hidden=!design.workspaceEdit;
  $('revisionPanel').hidden=!design.rtlEdit;
  if(design.parameterWrite)document.querySelector('.top .tag').innerHTML=ico('SlidersHorizontal')+(design.rtlEdit?'RTL 编辑':'RTL 参数');
  const levels=Object.values(next.graphs);
  const stats=[['源文件','FileCode2',Object.keys(next.files).length],['子实例','Boxes',Math.max(0,levels.length-1)],
    ['各层连接','Cable',levels.reduce((count,g)=>count+g.edges.length,0)]];
  $('rtlStats').innerHTML=stats.map(([title,icon,value])=>
    '<span>'+ico(icon)+'<b>'+value+'</b><small>'+title+'</small></span>').join('');
  document.querySelector('.project span').textContent=design.top||design.project;
  if(!design.revision)return;
  if(!graph||switched||!Object.hasOwn(design.graphs,path)){
    const parent=ancestry.slice().reverse().find(id=>Object.hasOwn(design.graphs,id));
    await enter(switched?design.top:parent||design.top);
    return;
  }
  const scroll=$('inspect').scrollTop,treeScroll=$('tree').scrollTop;
  graph=design.graphs[path];
  scenes.set(path,result);
  ({blocks,edges}=result);
  selected=blocks.find(n=>n.id===selected?.id)||null;
  net=edges.find(e=>e.key===net?.key)||null;
  updateSummary();
  tree();draw();details();historyUI();
  if(fitMode&&tab==='diagram'&&result.rearranged)fit();
  $('inspect').scrollTop=scroll;$('tree').scrollTop=treeScroll;
  if(!$('searchBox').hidden)searchResults();
  if(tab==='source'){
    const code=$('source').querySelector('.code');
    const file=$('filename').textContent;
    const {scrollLeft,scrollTop}=code;
    const loc=selected?.src||graph.src;
    if(loc?.file===file||Object.hasOwn(design.files,file)){
      source(loc?.file===file?loc:{file,line:1,end:1});
      $('source').querySelector('.code').scrollTo(scrollLeft,scrollTop);
    }else diagramTab();
  }else $('filename').textContent=graph.src?.file||graph.module;
}
// Deliver only the latest notification after pointer capture, an open form or initial ELK.
async function flush(){
  if(!pending||sourceDraft||drag||loading||reading||modal.open||!$('menu').hidden)return;
  reading=true;
  pending=null;
  try{
    const next=await api('design');
    if(next.revision===statusNow.revision&&next.revision!==design?.revision){
      if(sourceDraft||drag||loading||modal.open||!$('menu').hidden)pending=next.live;
      else await applyDesign(next);
    }
  }catch(e){
    toast(e.message);
    if(!pending)pending=statusNow;
    setTimeout(flush,1800);
    return;
  }finally{reading=false}
  if(pending)flush();
}
function receive(status){
  statusUpdate(status);
  pending=status.revision&&status.revision!==design?.revision?status:null;
  flush();
}
modal.addEventListener('close',flush);
document.addEventListener('click',()=>queueMicrotask(flush));
async function boot(){
  dock(!small.matches);
  document.querySelector('.project span').id='projectName';
  try{
    const first=await api('design');
    await applyDesign(first);
    statusUpdate(first.live);
  }catch(e){$('hint').textContent=e.message;$('hint').hidden=false}
  const stream=new EventSource('/api/events');
  stream.onmessage=e=>receive(JSON.parse(e.data));
  stream.onerror=()=>sync('offline','正在重连');
}
boot();

"use strict";

// Reuse the block editor's monospace geometry and escaped source highlighting.
function startFileEditor(loc){
  const pane=$('source'),bar=pane.querySelector('.srcbar'),viewer=pane.querySelector('.code');
  const file=loc.file,old=design.files[file].replace(/^\uFEFF/,'').replace(/\r\n/g,'\n');
  const scroll=viewer.scrollTop, horizontal=viewer.scrollLeft;
  viewer.hidden=true;
  bar.innerHTML=ico('FileCode2')+'<strong class="editingName">'+esc(file)+'</strong><span id="sourceLine"></span>'+
    '<div class="grow"></div><button class="btn secondary" id="cancelSource">退出编辑</button>'+
    '<button class="btn secondary" id="diffSource">预览差异</button>'+
    '<button class="btn primary" title="Ctrl+S" id="saveSource">'+ico('Save')+'保存 RTL</button>';
  pane.insertAdjacentHTML('beforeend','<div id="fileWarning" role="status" hidden></div>'+
    '<div class="rtlEditor fileEditor"><pre class="gutter" aria-hidden="true"></pre><pre class="paint" aria-hidden="true"></pre>'+
    '<textarea id="sourceText" spellcheck="false" wrap="off" aria-label="编辑 RTL 源文件"></textarea></div>');
  const text=$('sourceText'),save=$('saveSource'),preview=$('diffSource'),cancel=$('cancelSource');
  const paint=pane.querySelector('.paint'),gutter=pane.querySelector('.gutter'),warning=$('fileWarning');
  text.value=old;
  const draft={file,dirty:false};
  sourceDraft=draft;
  function atCursor(){
    const lines=text.value.slice(0,text.selectionStart).split('\n');
    let col=0;
    for(const ch of lines.at(-1)){
      if(ch==='\t')col+=4-col%4;
      else col+=/[\u2e80-\u9fff\uac00-\ud7a3\uf900-\ufaff\ufe30-\ufe4f\uff01-\uff60\uffe0-\uffe6]/u.test(ch)?2:1;
    }
    $('sourceLine').textContent='L'+lines.length+'  C'+(col+1);
  }
  function update(){
    draft.dirty=text.value!==old;
    save.disabled=preview.disabled=!draft.dirty;
    cancel.textContent=draft.dirty?'放弃修改':'退出编辑';
    paint.innerHTML=highlight(text.value)+'\n';
    gutter.textContent=text.value.split('\n').map((_,i)=>i+1).join('\n')+'\n';
    atCursor();
    text.onscroll();
  }
  text.onscroll=()=>{
    paint.scrollTo(text.scrollLeft,text.scrollTop);
    gutter.scrollTop=text.scrollTop;
  };
  text.oninput=update;
  text.onkeyup=text.onclick=atCursor;
  text.onkeydown=e=>{
    if(e.key==='Tab'&&!e.shiftKey||e.key==='Enter'&&!e.isComposing){
      e.preventDefault();
      const current=text.value.slice(0,text.selectionStart).split('\n').at(-1);
      const indent=current.match(/^[ \t]*/)[0];
      const extra=/\b(begin|case|generate)\s*$/.test(current)?(indent.includes('\t')||old.includes('\n\t')?'\t':'    '):'';
      const value=e.key==='Tab'?'\t':'\n'+indent+extra;
      if(!document.execCommand('insertText',false,value)){
        text.setRangeText(value,text.selectionStart,text.selectionEnd,'end');
        update();
      }
    }
  };
  function leave(){
    sourceDraft=null;
    source(loc);
    const code=pane.querySelector('.code');
    code.scrollTo(text.scrollLeft,text.scrollTop);
    flush();
  }
  cancel.onclick=()=>{
    if(!draft.dirty||confirm('放弃本次尚未保存的 RTL 修改？'))leave();
  };
  async function send(write){
    if(!draft.dirty||text.readOnly)return;
    const body={kind:'source',file,code:text.value};
    text.readOnly=true;
    save.disabled=preview.disabled=cancel.disabled=true;
    try{
      const result=await api(write?'workspace-save':'workspace-diff',body);
      if(!write){
        show('源码差异',diffHtml(result.changes[0].diff),file,'FileCode2');
        return;
      }
      leave();
      receive(result.live);
      $('revisionPanel').open=true;
      toast('已保存 '+file);
    }catch(e){
      warning.hidden=false;
      warning.textContent=e.message;
      const line=e.message.match(/\.s?v:(\d+):(\d+)/i);
      if(line){
        const prior=text.value.split('\n').slice(0,Number(line[1])-1);
        const offset=prior.reduce((s,v)=>s+v.length+1,0)+Number(line[2])-1;
        text.focus();text.setSelectionRange(offset,offset);
        text.scrollTop=Math.max(0,Number(line[1])-4)*23;
        atCursor();
      }
    }finally{
      text.readOnly=false;
      save.disabled=preview.disabled=cancel.disabled=false;
    }
  }
  save.onclick=()=>send(true);
  preview.onclick=()=>send(false);
  text.focus();
  const start=old.split('\n').slice(0,loc.line-1).reduce((s,v)=>s+v.length+1,0);
  text.setSelectionRange(start,start);
  update();text.scrollTo(horizontal,scroll);
}

function resetChoices(current){
  return Object.entries({'':'保持当前','sync-high':'同步 · 高有效','sync-low':'同步 · 低有效',
    'async-high':'异步 · 高有效','async-low':'异步 · 低有效'}).map(([value,title])=>
    '<option value="'+value+'" '+(current===value?'selected':'')+'>'+title+'</option>').join('');
}

async function resetDialog(){
  show('复位配置','<p>正在分析复位端口和时钟沿…</p>');
  const init=modal.querySelector('p');
  let result;
  try{result=await api('reset-options',{})}
  catch(e){init.textContent=e.message;return}
  if(!modal.open||!init.isConnected)return;
  const rows=result.modules;
  if(!rows.length){
    init.textContent='当前层次未找到可安全转换的单比特复位。'+result.skipped.join('、');
    return;
  }
  show('复位配置','<label class="resetDefault">工程默认<select id="resetAll">'+resetChoices('')+'</select></label>'+
    '<div class="scroll"><table><thead><tr><th>模块定义</th><th>复位信号</th><th>实例数</th><th>当前</th><th>独立设置</th></tr></thead><tbody>'+
    rows.map((r,i)=>'<tr><td><code>'+esc(r.module)+'</code></td><td>'+esc(r.pin)+'</td><td>'+r.instances.length+
      '</td><td>'+(r.forward?'转接':r.mode.startsWith('sync')?'同步':'异步')+' / '+(r.mode.endsWith('low')?'低':'高')+
      '</td><td>'+(r.blocked?'<span class="error">'+esc(r.blocked)+'</span>':
      '<select data-reset="'+i+'" aria-label="'+esc(r.module)+'"><option value="follow">跟随工程</option>'+
      resetChoices(null)+'</select>')+'</td></tr>').join('')+'</tbody></table></div>'+
    (result.skipped.length?'<p>未自动处理　'+esc(result.skipped.join('、'))+'</p>':'')+
    '<div id="resetPreview" role="status"></div><div class="paramBtns">'+act('close','X','取消')+
    '<div class="grow"></div><button id="resetDiff" class="btn secondary" disabled>预览差异</button>'+
    '<button id="resetSave" class="btn primary" disabled>应用并保存</button></div>',design.top,'RotateCcw');
  const controls=[...modal.querySelectorAll('select')];
  const all=$('resetAll'),preview=$('resetDiff'),save=$('resetSave'),out=$('resetPreview');
  let token;
  function settings(){
    const changes={};
    for(const sel of controls.slice(1)){
      const r=rows[sel.dataset.reset];
      let mode=sel.value==='follow'?all.value:sel.value;
      if(r.forward&&mode)mode='sync-'+mode.split('-')[1];
      if(mode&&mode!==r.mode)changes[r.module]=mode;
    }
    return changes;
  }
  function invalidate(){
    token=null;
    save.disabled=true;
    preview.disabled=!Object.keys(settings()).length;
    out.textContent='';
  }
  for(const select of controls)select.onchange=invalidate;
  async function submit(write){
    const body={kind:'reset',settings:settings(),token};
    for(const c of [...controls,save,preview])c.disabled=true;
    try{
      const r=await api(write?'workspace-save':'workspace-diff',body);
      if(write){
        if(out.isConnected)modal.close();
        receive(r.live);$('revisionPanel').open=true;
        toast('已保存 '+r.saved.length+' 份 RTL 文件');
      }else{
        token=r.token;
        const active=rows.filter(row=>!row.forward).map(row=>body.settings[row.module]||row.mode);
        const mixed=new Set(active.map(v=>v.split('-')[0])).size>1;
        out.innerHTML=(mixed?'<p class="resetWarning">同步与异步复位混用。短脉冲可能只清除部分寄存器，请核对最短脉宽、复位释放及有效位对齐。</p>':'')+
          r.changes.map(row=>'<h4>'+esc(row.file)+'</h4><p>'+esc(row.instances.join('、'))+'</p>'+diffHtml(row.diff)).join('');
      }
    }catch(e){invalidate();out.innerHTML='<p class="error">'+esc(e.message)+'</p>'}
    finally{
      controls.forEach(c=>c.disabled=false);
      save.disabled=!token;
      preview.disabled=false;
    }
  }
  preview.onclick=()=>submit(false);
  save.onclick=()=>submit(true);
}

const verdicts={approved:'审阅通过',suggestion:'存在建议',question:'等待用户确认',issue:'发现问题'};
const replies={accept:'采纳建议',keep:'保留我的修改',reply:'回复 AI'};
function reviewState(row){
  if(row.state==='pending')return '等待审阅';
  if(row.state==='reviewing')return '正在审阅';
  if(row.state==='verified')return '已验证';
  return verdicts[row.conversation?.at(-1)?.verdict]||'旧回执 · 无评语';
}
function reviewDialog(row){
  const history=row.conversation||[],last=history.at(-1);
  const list=history.map(r=>{
    if(r.type==='user')return '<div class="userReply"><b>你 · '+esc(replies[r.mode])+'</b><p>'+esc(r.text)+'</p></div>';
    return '<section class="opinion"><h4>AI · '+esc(verdicts[r.verdict])+'</h4>'+
      Object.entries({reason:'审阅理由',function:'功能影响',timing:'时序影响',resources:'资源影响',suggestion:'修改建议',question:'待确认问题'})
        .filter(([key])=>r[key]).map(([key,label])=>'<div><strong>'+label+'</strong><span>'+esc(r[key])+'</span></div>').join('')+
      (r.code?'<pre class="diff">'+esc(r.code)+'</pre>':'')+'</section>';
  }).join('');
  const respond=last?.type==='review'&&row.state!=='reviewing';
  show('修订 #'+row.id+'　'+revisionLabels[row.kind],
    '<p>'+esc(row.path)+'　'+esc(reviewState(row))+'　'+esc(new Date(row.time).toLocaleString())+'</p>'+
    '<details class="changeSet" '+(!history.length?'open':'')+'><summary>查看差异　'+esc(row.file)+'</summary>'+diffHtml(row.diff)+'</details>'+
    list+(respond?'<textarea id="replyText" aria-label="回复 AI" placeholder="说明你的决定或补充要求" maxlength="4000"></textarea>'+
    '<div id="replyStatus" role="status"></div><div class="paramBtns">'+
    Object.entries(replies).filter(([key])=>key!=='accept'||last.suggestion).map(([key,label])=>
      '<button class="btn '+(key==='reply'?'primary':'secondary')+'" data-reply="'+key+'">'+label+'</button>').join('')+'</div>':''),
    row.target,'FileCode2');
  const buttons=[...modal.querySelectorAll('[data-reply]')];
  const info=$('replyStatus');
  for(const b of buttons)b.onclick=async()=>{
    for(const el of buttons)el.disabled=true;
    try{
      const r=await api('reply',{id:row.id,turn:history.length,mode:b.dataset.reply,text:$('replyText').value});
      if(info.isConnected)modal.close();
      receive(r.live);
      toast('回复已保存，下次调度时交给 AI');
    }catch(e){info.textContent=e.message}
    finally{buttons.forEach(el=>el.disabled=false)}
  };
}

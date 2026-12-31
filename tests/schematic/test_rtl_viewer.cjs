// Exercise the production viewer against a disposable RTL project and real Python process.
const {test,before,after} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {chromium} = require('playwright');
const repo=path.resolve(__dirname,'../..');
const project=fs.mkdtempSync(path.join(os.tmpdir(),'schematic-view-'));
const fixture=path.join(project,'rtl','pipeline.v');
const rtl=`module stage #(parameter W=8)(input clk, input [W-1:0] d, output reg [W-1:0] q);
wire [W-1:0] n;
assign n=~d;
always @(posedge clk) q<=n;
endmodule
module host(input clk, input [5:0] data, output [5:0] out);
stage #(.W(6)) pipe(.clk(clk),.d(data),.q(out));
endmodule`;
let service, browser, url, python;
before(async()=>{
  fs.mkdirSync(path.dirname(fixture));
  fs.writeFileSync(fixture,rtl);
  python=process.env.RVG_PYTHON||path.join(repo,'.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python');
  const harness=[
    'import threading,sys',
    'from verilog_generator.schematic.server import create_server',
    'with create_server(sys.argv[1]) as s:',
    '    t=threading.Thread(target=s.serve_forever,daemon=True)',
    '    t.start()',
    '    print(f"http://127.0.0.1:{s.server_port}/",flush=True)',
    '    sys.stdin.read()',
    '    s.shutdown()',
    '    t.join()'
  ].join('\n');
  service=spawn(python,['-B','-X','utf8','-c',harness,project],
    {cwd:repo,windowsHide:true,stdio:['pipe','pipe','pipe'],env:{...process.env,PYTHONPATH:path.join(repo,'skills/readable-verilog-generator/scripts')}});
  service.stderr.on('data',s=>process.stderr.write(s));
  const [line]=await once(service.stdout,'data',{signal:AbortSignal.timeout(12000)});
  url=line.toString().match(/http:\/\/127\.0\.0\.1:\d+\//)[0];
  browser=await chromium.launch({executablePath:process.env.PLAYWRIGHT_BROWSER_PATH||undefined});
});
after(async()=>{
  await browser?.close();
  if(service?.pid && service.exitCode===null){
    const stopped=once(service,'exit',{signal:AbortSignal.timeout(7000)});
    service.stdin.end();
    await stopped;
  }
  if(fs.readFileSync(fixture,'utf8')===rtl)fs.rmSync(project,{recursive:true,force:true});
});
async function open(t){
  const p=await browser.newPage({viewport:{width:1366,height:768}});
  const errors=[];
  p.setDefaultTimeout(9000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('request',r=>{if(!r.url().startsWith(url))errors.push(r.url())});
  t.after(async()=>{await p.close();assert.deepEqual(errors,[]);assert.equal(fs.readFileSync(fixture,'utf8'),rtl)});
  await p.goto(url);
  await p.waitForSelector('[data-node][aria-label="pipe"]');
  return p;
}
const node='[data-node][aria-label="pipe"]';
test('双击配置实例参数，预览后源文件和当前电路不变',async t=>{
  const p=await open(t);
  await p.locator(node).dblclick();
  assert.match(await p.locator('#modalTitle').innerText(),/host.pipe/);
  assert.equal(await p.locator('[data-param]').inputValue(),'6');
  await p.locator('[data-param]').fill('10');
  await p.click('[data-tab=ports]');
  assert.equal(await p.locator('#ports tbody tr').count(),3);
  assert.equal(await p.locator('#preview').isVisible(),false);
  await p.click('[data-tab=parameters]');
  assert.equal(await p.locator('[data-param]').inputValue(),'10');
  await p.click('#preview');
  await p.waitForFunction(()=>document.getElementById('delta').textContent.includes('[9:0]'));
  await p.keyboard.press('Escape');
  assert.equal(await p.locator('#path').innerText(),'host');
  assert.match(await p.locator(node).textContent(),/d\[5:0\]/);
});
test('无公开参数直接展示端口，窄屏可读，源码高亮保持原文',async t=>{
  const p=await open(t);
  await p.setViewportSize({width:390,height:844});
  await p.click('[data-act=config]');
  await p.waitForSelector('#ports');
  assert.equal(await p.locator('#preview,[data-act=defaults],[data-tab=parameters]').count(),0);
  assert.equal(await p.locator('#ports tbody tr').count(),3);
  assert.match(await p.locator('#ports tbody tr').nth(1).innerText(),/\[5:0\]/);
  assert.equal(await p.locator('#dialog').evaluate(el=>el.scrollWidth<=el.clientWidth),true);
  await p.click('[data-tab=code]');
  await p.waitForSelector('.code');
  const rows=await p.locator('.code>div').evaluateAll(lines=>lines.map(line=>
    Array.from(line.childNodes).slice(1).map(n=>n.textContent).join('')));
  assert.equal(rows.join('\n'),rtl);
  await p.click('#diagramTab');
  await p.click('#toggleDock');
  assert.ok(await p.locator('#tree').isVisible());
});
test('右键进内部，定位 always 源码，返回顶层',async t=>{
  const p=await open(t);
  await p.locator(node).click({button:'right'});
  await p.click('#menu [data-act=open]');
  await p.waitForSelector('[data-node][aria-label="n"]');
  assert.equal(await p.locator('#path button').count(),2);
  assert.equal(await p.locator('#board [data-net]').count(),4);
  await p.locator('[data-node][aria-label="q"]:has(.shell)').filter({hasText:'always'}).dblclick();
  await p.waitForSelector('#logicCode');
  assert.match(await p.inputValue('#logicCode'),/always/);
  await p.click('dialog [data-act=source]');
  await p.waitForSelector('.code .current');
  assert.match(await p.locator('.code .current').first().textContent(),/always/);
  await p.click('#diagramTab');
  await p.click('[data-act=up]');
  await p.waitForSelector(node);
});
test('实时写入保留拖动、折点、视角和撤销，调度独立更新',async t=>{
  const p=await open(t);
  const block=p.locator(node);
  const transform=()=>block.getAttribute('transform');
  const before=await transform();
  const point=await block.boundingBox();
  const drag=async(x,y,dx,dy)=>{
    await p.mouse.move(x,y);
    await p.mouse.down();
    await p.mouse.move(x+dx,y+dy,{steps:5});
    await p.mouse.up();
  };
  await drag(point.x+40,point.y+22,26,39);
  const moved=await transform();
  assert.notEqual(before,moved);
  await p.click('#inspect [data-edge]');
  const handle=p.locator('.handle').first();
  const h=await handle.boundingBox();
  await drag(h.x+h.width/2,h.y+h.height/2,14,15);
  const wire=p.locator('.net:has(.handle) path').first();
  const route=await wire.getAttribute('d');
  await p.click('[data-act=zoomIn]');
  const camera=await p.locator('#scene').getAttribute('transform');
  const requests=[];
  p.on('request',r=>requests.push(r.url()));
  try{
    const dispatch=(...args)=>{
      const r=require('node:child_process').spawnSync(python,
        ['-B','-X','utf8','-m','verilog_generator','dispatch','--work-dir',project,'--brief',...args],
        {cwd:repo,windowsHide:true,encoding:'utf8',env:{...process.env,PYTHONPATH:path.join(repo,'skills/readable-verilog-generator/scripts')}});
      assert.equal(r.status,1,r.stderr);
      return JSON.parse(r.stdout).status;
    };
    assert.equal(dispatch('--goal','Design a pipeline'),'select_spec_questions');
    await p.waitForSelector('#progressBody strong:has-text("进行中")');
    assert.equal(dispatch('--spec-question','Choose width','6','8'),'await_scope_confirmation');
    await p.waitForSelector('#progressBody strong:has-text("等待确认")');
    assert.equal(requests.filter(u=>u.endsWith('/api/design')).length,0);
    fs.writeFileSync(fixture,'module host(');
    await p.waitForSelector('#problem:visible');
    assert.equal(await transform(),moved);
    fs.writeFileSync(fixture,rtl.replace('stage #(.W(6))','wire flag; assign flag=clk; stage #(.W(6))'));
    await p.waitForSelector('[data-node][aria-label="flag"]');
    assert.equal(await p.locator('#problem').isVisible(),false);
    assert.equal(await transform(),moved);
    assert.equal(await wire.getAttribute('d'),route);
    assert.equal(await p.locator('#scene').getAttribute('transform'),camera);
    assert.equal(await p.locator('#dirty').innerText(),'•');
    await p.keyboard.press('Control+z');
    assert.notEqual(await wire.getAttribute('d'),route);
    await p.keyboard.press('Control+z');
    assert.equal(await transform(),before);
  }finally{
    fs.writeFileSync(fixture,rtl);
    await p.waitForSelector('[data-node][aria-label="flag"]',{state:'detached'});
  }
});
test('子模块补齐后自动重排，注释变更不重排，拖动时不替换当前图',async t=>{
  const p=await open(t);
  const host=rtl.slice(rtl.indexOf('module host'));
  const comments='// source only\n'+rtl;
  // Observe the public layout calls without changing their arguments or return values.
  await p.evaluate(()=>{
    window.arrangements=0;
    const original=diagram.reconcile;
    diagram.reconcile=async(...args)=>{
      const old=args[1];
      const result=await original(...args);
      if(result.blocks.some((n,i)=>n.home!==old?.blocks[i]?.home))window.arrangements++;
      return result;
    };
  });
  const refresh=async text=>{
    fs.writeFileSync(fixture,text);
    await p.click('[data-act=refresh]');
    await p.waitForFunction(expected=>design.files['rtl/pipeline.v']===expected,text);
  };
  try{
    await refresh(host);
    await p.waitForSelector(node+' [stroke-dasharray]');
    assert.equal(await p.evaluate(()=>window.arrangements),1);
    const point=await p.locator(node).boundingBox();
    await p.mouse.move(point.x+20,point.y+16);
    await p.mouse.down();
    await p.mouse.move(point.x+55,point.y+32,{steps:4});
    const moved=await p.locator(node).getAttribute('transform');
    fs.writeFileSync(fixture,rtl);
    await p.waitForFunction(()=>!!pending);
    assert.equal(await p.locator(node+' [stroke-dasharray]').count(),1);
    await p.mouse.up();
    await p.waitForSelector('#tree [data-path="host.pipe"]');
    assert.equal(await p.locator(node).getAttribute('transform'),moved);
    assert.equal(await p.evaluate(()=>window.arrangements),2);
    assert.equal(await p.locator('#board [data-net]').count(),3);
    const geometry=()=>p.locator('#scene [data-node]').evaluateAll(ns=>ns.map(n=>n.getAttribute('transform')));
    const placed=await geometry();
    await refresh(comments);
    assert.equal(await p.evaluate(()=>window.arrangements),2);
    assert.deepEqual(await geometry(),placed);
    await p.click('#tree [data-path="host.pipe"]');
    await p.waitForSelector('[data-node][aria-label="n"]');
    await p.click('[data-act=up]');
    await p.waitForSelector(node);
    assert.deepEqual(await geometry(),placed);
  }finally{
    await p.mouse.up();
    fs.writeFileSync(fixture,rtl);
  }
});
test('实际写入只影响当前实例，重新打开可读回，冲突时拒绝覆盖',async t=>{
  const p=await open(t);
  const unbound=rtl.replace('parameter W=8','parameter W=6, parameter MASK=0')
    .replace('assign n=~d;', 'assign n=~d ^ MASK;').replace('stage #(.W(6)) pipe','stage pipe');
  async function loadSource(text){
    fs.writeFileSync(fixture,text);
    await p.click('[data-act=refresh]');
    await p.waitForFunction(s=>design.files['rtl/pipeline.v']===s,text);
  }
  try{
    await loadSource(unbound);
    await p.locator(node).dblclick();
    assert.equal(await p.locator('.dialogBody .hint').count(),0);
    await p.fill('input[aria-label=MASK]','3');
    await p.click('#saveParams');
    const added=unbound.replace('stage pipe','stage #(.MASK(3)) pipe');
    await p.waitForFunction(s=>design.files['rtl/pipeline.v']===s,added);
    assert.equal(fs.readFileSync(fixture,'utf8'),added);
    await p.reload();
    await p.locator(node).dblclick();
    assert.equal(await p.inputValue('input[aria-label=MASK]'),'3');
    await p.fill('input[aria-label=W]','8');
    await p.click('#saveParams');
    await p.waitForSelector('#delta.error:has-text("位宽")');
    assert.equal(fs.readFileSync(fixture,'utf8'),added);
    await p.fill('input[aria-label=W]','6');
    await p.fill('input[aria-label=MASK]','5');
    await p.click('#saveParams');
    const updated=added.replace('.MASK(3)', '.MASK(5)');
    await p.waitForFunction(s=>design.files['rtl/pipeline.v']===s,updated);
    await p.locator(node).dblclick();
    await p.fill('input[aria-label=MASK]','9');
    const concurrent=updated+'\n// concurrent edit';
    fs.writeFileSync(fixture,concurrent);
    await p.click('#saveParams');
    await p.waitForSelector('#delta.error:has-text("改变")');
    assert.equal(fs.readFileSync(fixture,'utf8'),concurrent);
    await p.keyboard.press('Escape');
  }finally{
    fs.writeFileSync(fixture,rtl);
    await p.request.post(url+'api/refresh',{headers:{'X-Schematic':'1'},data:{revision:(await (await p.request.get(url+'api/design')).json()).revision}});
  }
});
test('拖动后跨层返回和重新打开，锁定坐标不被整理覆盖',async t=>{
  const p=await open(t);
  const block=p.locator(node);
  const point=await block.boundingBox();
  const old=await block.getAttribute('transform');
  await p.mouse.move(point.x+40,point.y+22);
  await p.mouse.down();
  await p.mouse.move(point.x+73,point.y+58,{steps:4});
  await p.mouse.up();
  const moved=await block.getAttribute('transform');
  assert.notEqual(moved,old);
  await p.click('#inspect [data-act=lock]');
  await p.click('[data-act=layout]');
  assert.equal(await block.getAttribute('transform'),moved);
  await p.click('#tree [data-path="host.pipe"]');
  await p.waitForSelector('[data-node][aria-label="n"]');
  await p.click('[data-act=up]');await block.waitFor();
  assert.equal(await block.getAttribute('transform'),moved);
  await p.click('#save'); await p.waitForSelector('#toast:has-text("已保存")');
  await p.reload();await block.waitFor();
  assert.equal(await block.getAttribute('transform'),moved);
});

test('内部信号和逻辑编辑，差异预览不写入，保存后可回看',async t=>{
  const p=await open(t);
  try{
    await p.click('#tree [data-path="host.pipe"]');
    await p.click('[data-signal="0"]');
    await p.fill('#rename','stage_data');
    await p.fill('#note','组合反相值');
    await p.click('#viewDiff');
    await p.waitForSelector('#editResult .diff');
    assert.equal(fs.readFileSync(fixture,'utf8'),rtl);
    await p.click('#writeRTL');
    await p.waitForSelector('[data-node][aria-label="stage_data"]');
    assert.match(fs.readFileSync(fixture,'utf8'),/q<=stage_data/);
    await p.locator('[data-node][aria-label="stage_data"]').dblclick({position:{x:30,y:14}});
    await p.fill('#logicCode','assign stage_data=;');
    await p.click('#writeRTL');
    await p.waitForSelector('#editResult .error');
    await p.click('[data-act=restore]');
    assert.match(await p.inputValue('#logicCode'),/assign stage_data=~d/);
    await p.fill('#logicCode','assign stage_data = ~d;');
    await p.click('#writeRTL');
    await p.waitForSelector('#dialog',{state:'hidden'});
    await p.waitForSelector('#revisionList [data-rev]:has-text("assign")');
    await p.click('#revisionList [data-rev]:has-text("assign")');
    assert.match(await p.innerText('dialog .diff'),/assign stage_data = ~d;/);
    await p.keyboard.press('Escape');
  }finally{
    fs.writeFileSync(fixture,rtl);
  }
});

test('源码整页编辑，尾注同列，保存前验证与外部冲突保护',async t=>{
  const p=await open(t);
  const model=rtl.replace("wire [W-1:0] n;","\t//---内部信号---//\n\twire [W-1:0] n; // 注释");
  const refresh=async()=>{
    const revision=(await (await p.request.get(url+'api/design')).json()).revision;
    await p.request.post(url+'api/refresh',{headers:{'X-Schematic':'1'},data:{revision}});
  };
  try{
    fs.writeFileSync(fixture,model);
    await refresh();
    await p.waitForFunction(expected=>design.files['rtl/pipeline.v']===expected,model);
    await p.click('#sourceTab');
    const distance=async selector=>p.evaluate(sel=>{
      const elements=Array.from(document.querySelectorAll(sel+' em')).filter(e=>e.textContent.includes('//'));
      const offsets=elements.map(e=>{
        const range=document.createRange();
        const i=e.textContent.lastIndexOf('//');
        range.setStart(e.firstChild,i);range.setEnd(e.firstChild,i+1);
        return range.getBoundingClientRect().left;
      });
      return Math.abs(offsets[0]-offsets[1]);
    },selector);
    await p.evaluate(()=>document.fonts.ready);
    assert.ok(await distance('.sourceRun')<1);
    await p.click('#editSource');
    assert.ok(await distance('.paint')<1);
    assert.equal(await p.inputValue('#sourceText'),model);
    await p.fill('#sourceText','module bad(');
    await p.click('#saveSource');
    await p.waitForSelector('#fileWarning:visible');
    assert.equal(fs.readFileSync(fixture,'utf8'),model);
    const changed=model.replace('注释','这次只改注释');
    await p.fill('#sourceText',changed);
    await p.click('#diffSource');
    await p.waitForSelector('dialog .diff');
    assert.equal(fs.readFileSync(fixture,'utf8'),model);
    await p.keyboard.press('Escape');
    await p.locator('#sourceText').press('Control+s');
    await p.waitForFunction(expected=>design.files['rtl/pipeline.v']===expected,changed);
    assert.equal(fs.readFileSync(fixture,'utf8'),changed);
    await p.click('#editSource');
    await p.fill('#sourceText',model);
    fs.writeFileSync(fixture,changed+'\n// external');
    await refresh();
    await p.waitForSelector('#fileWarning:visible');
    await p.click('#saveSource');
    await p.waitForSelector('#fileWarning:has-text("改变")');
    assert.equal(await p.inputValue('#sourceText'),model);
    assert.equal(fs.readFileSync(fixture,'utf8'),changed+'\n// external');
  }finally{
    fs.writeFileSync(fixture,rtl);
    await refresh();
  }
});

test('结构化意见显示理由、疑问和建议，回复回到下一次调度',async t=>{
  const p=await open(t);
  function dispatch(args,opinions){
    const r=require('node:child_process').spawnSync(python,
      ['-B','-X','utf8','-m','verilog_generator','dispatch','--work-dir',project,'--brief',...args],
      {cwd:repo,windowsHide:true,encoding:'utf8',input:opinions?JSON.stringify(opinions):undefined,
       env:{...process.env,PYTHONPATH:path.join(repo,'skills/readable-verilog-generator/scripts')}});
    assert.ok([0,1].includes(r.status),r.stderr);
    return JSON.parse(r.stdout);
  }
  await p.click('#sourceTab');
  await p.click('#editSource');
  const updated=rtl+'\n// review this change\n';
  try{
    await p.fill('#sourceText',updated);
    await p.click('#saveSource');
    await p.waitForFunction(s=>design.files['rtl/pipeline.v']===s,updated);
    const {changes,token}=dispatch(['--check-edits']).next_action;
    dispatch(['--start-review',token]);
    await p.waitForSelector('#revisionList button:has-text("正在审阅")');
    const opinions=changes.map(({id})=>({id,verdict:'approved',reason:'test review'}));
    Object.assign(opinions.at(-1),{verdict:'question',question:'保留注释吗？',suggestion:'补充说明',reason:'测试注释'});
    dispatch(['--ack-edits',token,'--review-file','-'],opinions);
    await p.click('#revisionList button:has-text("等待用户确认")');
    assert.match(await p.innerText('dialog'),/测试注释/);
    await p.fill('#replyText','保留注释');
    await p.click('[data-reply=reply]');
    await p.waitForSelector('#dialog',{state:'hidden'});
    const batch=dispatch(['--check-edits']).next_action;
    assert.equal(batch.changes.at(-1).conversation.at(-1).text,'保留注释');
    assert.equal(fs.readFileSync(fixture,'utf8'),updated);
  }finally{fs.writeFileSync(fixture,rtl)}
});

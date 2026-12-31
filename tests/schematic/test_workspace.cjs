// Run with Node's test runner and the local Playwright installation.
const {test, before, after} = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

const url = pathToFileURL(path.resolve(__dirname, '../../tools/schematic/index.html')).href;
let browser;
before(async () => {
  browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_BROWSER_PATH || undefined});
});
after(async () => browser?.close());
async function visit(t,width=1440,height=900) {
  const page=await browser.newPage({viewport:{width,height}});
  const errors=[], remote=[];
  page.setDefaultTimeout(3500);
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(/^https?:/.test(r.url()))remote.push(r.url())});
  t.after(async()=>{
    await page.close();
    assert.deepEqual(errors,[]);
    assert.deepEqual(remote,[]);
  });
  await page.goto(url);
  await page.waitForSelector('[data-node=cpu]');
  return page;
}
function action(p, key){return p.locator('[data-act="'+key+'"]:visible').first().click()}
const attr=(p,selector,name='transform')=>p.locator(selector).first().getAttribute(name);
async function drag(p,locator,dx,dy){
  const b=await locator.boundingBox();
  const x=b.x+b.width*.5,y=b.y+b.height*.5;
  await p.mouse.move(x,y); await p.mouse.down();
  await p.mouse.move(x+dx,y+dy,{steps:5}); await p.mouse.up();
}
test('八个模块与十七条网络，展开存储器，搜索与层次选择',async t=>{
  const p=await visit(t);
  assert.equal(await p.locator('#board [data-node]').count(),8);
  assert.equal(await p.locator('#board [data-net]').count(),17);
  await p.locator('[data-memory]').click();
  assert.equal(await p.locator('dialog [data-node]').count(),3);
  await p.keyboard.press('Escape');
  await action(p,'find');
  await p.locator('#query').fill('uart');
  assert.equal(await p.locator('.result').count(),1);
  await p.keyboard.press('Enter');
  assert.equal(await p.locator('.details h3').textContent(),'axi_uartlite_0');
  await action(p,'back');
  await p.locator('[data-pick=cpu]').click();
  assert.equal(await p.locator('.details h3').textContent(),'microblaze_0');
});
test('拖动、线段跟随、撤销重做、保存、重载与自动布局',async t=>{
  const p=await visit(t);
  const node='[data-node=cpu]', link='[data-net=n9] .visible';
  const before=await attr(p,node), wire=await attr(p,link,'d');
  await drag(p,p.locator(node+' .shell'),25,-30);
  const moved=await attr(p,node);
  assert.notEqual(moved,before);
  assert.notEqual(await attr(p,link,'d'),wire);
  await action(p,'undo');assert.equal(await attr(p,node),before);
  await action(p,'redo');assert.equal(await attr(p,node),moved);
  await action(p,'save');await p.reload();
  assert.equal(await attr(p,node),moved);
  await action(p,'layout');assert.equal(await attr(p,node),before);
  assert.equal(await attr(p,link,'d'),wire);
  await action(p,'undo');assert.equal(await attr(p,node),moved);
});
test('移动直线中段，恢复默认走线',async t=>{
  const p=await visit(t);
  const net=p.locator('[data-net=n9] .visible'), orig=await net.getAttribute('d');
  // A horizontal SVG path has a zero-height geometric bounding box.
  const pos=await net.evaluate(line=>{
    const pt=line.getPointAtLength(line.getTotalLength()/2).matrixTransform(line.getScreenCTM());
    return [pt.x,pt.y];
  });
  await p.mouse.click(...pos);
  await drag(p,p.locator('[data-net=n9] [data-axis=y]'),0,34);
  assert.notEqual(await net.getAttribute('d'),orig);
  await action(p,'clearBend');
  assert.equal(await net.getAttribute('d'),orig);
});
test('缩放、平移、适应、折叠、网格设置',async t=>{
  const p=await visit(t);
  const original=await attr(p,'#scene');
  await action(p,'zoomIn');assert.equal(await p.locator('#scale').textContent(),'120%');
  await action(p,'zoomOut');await action(p,'pan');
  await drag(p,p.locator('#board'),50,50);
  assert.notEqual(await attr(p,'#scene'),original);
  await action(p,'fit');assert.equal(await attr(p,'#scene'),original);
  await action(p,'settings');await action(p,'grid');
  assert.match(await attr(p,'#canvas','class'),/dotted/);
  await action(p,'dock');assert.equal(await p.locator('#side').isVisible(),false);
  await p.locator('#miniProgress').click();assert.equal(await p.locator('#side').isVisible(),true);
});
test('回放可暂停和单步，按阶段生成原理图',async t=>{
  const p=await visit(t);
  await action(p,'play');await action(p,'play');
  assert.equal(await p.locator('#board [data-node]').count(),0);
  for(let i=0;i<5;i++)await action(p,'advance');
  assert.equal(await p.locator('#board [data-node]').count(),3);
  await action(p,'assist');
  assert.equal(await p.locator('#board [data-net]').count(),17);
  for(let i=0;i<3;i++)await action(p,'advance');
  assert.equal(await p.locator('#percentage').textContent(),'100%');
});
test('地址范围冲突与恢复，附加 IP 的检查与移除',async t=>{
  const p=await visit(t);
  await action(p,'address');
  const a=p.locator('[data-address=uart]');
  await a.fill('0x40000000');await a.press('Enter');
  assert.equal(await p.locator('#address tr.error').count(),2);
  await action(p,'defaultAddress');
  assert.equal(await p.locator('#address tr.error').count(),0);
  await action(p,'diagram');await action(p,'add');
  await p.locator('[data-add="0"]').click();
  assert.equal(await p.locator('#board [data-node]').count(),9);
  await action(p,'validate');assert.match(await p.locator('dialog').innerText(),/尚未连接/);
  await action(p,'close');await action(p,'remove');
  assert.equal(await p.locator('#board [data-node]').count(),8);
});
test('导出文件与当前画布相符',async t=>{
  const p=await visit(t);
  for(const kind of ['svg','json']){
    await action(p,'export');
    const [d]=await Promise.all([p.waitForEvent('download'),action(p,kind)]);
    const data=require('node:fs').readFileSync(await d.path(),'utf8');
    if(kind==='json')assert.equal(JSON.parse(data).design,'design_1');
    else assert.equal(await p.evaluate(raw=>{
      const doc=new DOMParser().parseFromString(raw,'image/svg+xml');
      if(doc.querySelector('parsererror'))return -1;
      return doc.querySelectorAll('[data-node]').length;
    },data),8);
  }
});
test('窄屏可以打开属性，工具栏无横向溢出',async t=>{
  const p=await visit(t,390,844);
  assert.equal(await p.locator('#steps').isVisible(),true);
  assert.equal(await p.evaluate(()=>['.top','.toolbar','.tabs','footer'].every(k=>{
    const e=document.querySelector(k);return e.scrollWidth<=e.clientWidth;
  })),true);
  await p.locator('[data-node=cpu] .shell').click();
  assert.equal(await p.locator('.details h3').textContent(),'microblaze_0');
});

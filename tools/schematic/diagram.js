// Declarative sample. No file access, HDL elaboration or connection to an external process.
const design = (() => {
  const make = (id, name, type, icon, x, y, w, h, inputs, outputs, spec) => ({
    id, name, type, icon, x, y, w, h, spec,
    pins: [inputs, outputs].flatMap((items, side) => items.map(([label, dy, kind = "signal"]) =>
      ({label, dy, side, kind, ref: id + "." + label})))
  });
  const blocks = [
    make("cpu", "microblaze_0", "MicroBlaze", "Cpu", 395, 58, 350, 164,
      [["INTERRUPT",32,"bus"],["DEBUG",64,"bus"],["Clk",107,"clk"],["Reset",135]],
      [["DLMB",32,"bus"],["ILMB",64,"bus"],["M_AXI_DP",128,"bus"]], "32 位软核处理器"),
    make("mem", "local_memory", "Local Memory", "Database", 895, 58, 209, 152,
      [["DLMB",32,"bus"],["ILMB",64,"bus"],["LMB_Clk",100,"clk"],["SYS_Rst",132]], [], "64 KiB 双端口本地存储"),
    make("dbg", "mdm_0", "MicroBlaze Debug Module", "CircuitBoard", 110, 84, 186, 114,
      [], [["MBDEBUG_0",38,"bus"],["Debug_SYS_Rst",81]], "处理器调试与系统复位"),
    make("clk", "clk_wiz_0", "Clocking Wizard", "Clock3", 116, 398, 180, 127,
      [["clk_in1",37,"clk"],["resetn",87,"low"]], [["clk_out1",37],["locked",87]], "100 MHz 系统时钟"),
    make("rst", "rst_clk_wiz_0_100M", "Processor System Reset", "RotateCcw", 368, 344, 302, 181,
      [["mb_debug_sys_rst",32],["ext_reset_in",63,"low"],["slowest_sync_clk",91,"clk"],["dcm_locked",141]],
      [["mb_reset",32],["bus_struct_reset",63],["interconnect_aresetn",125,"low"],["peripheral_aresetn",156,"low"]], "同步释放各时钟域复位"),
    make("axi", "axi_smc", "AXI SmartConnect", "Network", 738, 344, 180, 181,
      [["S00_AXI",30,"bus"],["aclk",91,"clk"],["aresetn",125,"low"]],
      [["M00_AXI",65,"bus"],["M01_AXI",149,"bus"]], "1 路从接口 · 2 路主接口"),
    make("gpio", "axi_gpio_0", "AXI GPIO", "SlidersHorizontal", 1002, 267, 178, 117,
      [["S_AXI",25,"bus"],["s_axi_aclk",67,"clk"],["s_axi_aresetn",94,"low"]],
      [["GPIO",43,"bus"]], "8 位通用输入输出"),
    make("uart", "axi_uartlite_0", "AXI UART Lite", "Radio", 1002, 444, 178, 117,
      [["S_AXI",25,"bus"],["s_axi_aclk",67,"clk"],["s_axi_aresetn",94,"low"]],
      [["UART",43,"bus"],["interrupt",85]], "115200 baud · 8N1")
  ];
  const external = [
    {ref:"sys_clk",x:85,y:435}, {ref:"sys_rst_n",x:85,y:485},
    {ref:"GPIO",x:1208,y:310,out:true},{ref:"UART",x:1208,y:487,out:true}
  ];
  const nets = [];
  function net(name, bus, pins, branches, dots=[]) {
    nets.push({id:"n"+nets.length, name, bus, pins, branches, dots});
  }
  // Each branch starts horizontally. Successive turn coordinates alternate X and Y.
  const pair=(name,bus,a,b,turns)=>net(name,bus,[a,b],[[a,b,turns]]);
  pair("sys_clk", false, "sys_clk","clk.clk_in1");
  net("sys_rst_n", false, ["sys_rst_n","clk.resetn","rst.ext_reset_in"],
    [["sys_rst_n",[100,485]], [[100,485],"clk.resetn"], [[100,485],"rst.ext_reset_in",[100,570,350]]], [[100,485]]);
  pair("clk_wiz_0_locked",false,"clk.locked","rst.dcm_locked");
  pair("debug_sys_rst",false,"dbg.Debug_SYS_Rst","rst.mb_debug_sys_rst",[340]);
  pair("mb_reset",false,"rst.mb_reset","cpu.Reset",[688,297,374]);
  pair("bus_struct_reset",false,"rst.bus_struct_reset","mem.SYS_Rst",[702,281,844]);
  pair("interconnect_aresetn",false,"rst.interconnect_aresetn","axi.aresetn");
  net("peripheral_aresetn",false,["rst.peripheral_aresetn","gpio.s_axi_aresetn","uart.s_axi_aresetn"],
    [["rst.peripheral_aresetn",[972,538],[690,573,972]], [[972,538],"gpio.s_axi_aresetn",[972]], [[972,538],"uart.s_axi_aresetn"]],[[972,538]]);
  // Fixed junctions separate clock distribution from individual port stubs.
  net("clk_100MHz",false,["clk.clk_out1","rst.slowest_sync_clk","cpu.Clk","mem.LMB_Clk","axi.aclk","gpio.s_axi_aclk","uart.s_axi_aclk"],[
    ["clk.clk_out1",[317,435]], [[317,435],"rst.slowest_sync_clk"],
    [[317,435],[357,264],[317]], [[357,264],"cpu.Clk",[357]],
    [[357,264],[709,264]], [[709,264],[860,246],[860]], [[860,246],"mem.LMB_Clk",[860]],
    [[709,264],"axi.aclk",[709]], [[860,246],[954,334],[954]],
    [[954,334],"gpio.s_axi_aclk"], [[954,334],"uart.s_axi_aclk",[954]]
  ],[[317,435],[357,264],[709,264],[860,246],[954,334]]);
  pair("MBDEBUG_0",true,"dbg.MBDEBUG_0","cpu.DEBUG");
  pair("DLMB",true,"cpu.DLMB","mem.DLMB");
  pair("ILMB",true,"cpu.ILMB","mem.ILMB");
  pair("M_AXI_DP",true,"cpu.M_AXI_DP","axi.S00_AXI",[775,314,720]);
  pair("M00_AXI",true,"axi.M00_AXI","gpio.S_AXI",[935]);
  pair("M01_AXI",true,"axi.M01_AXI","uart.S_AXI",[935]);
  pair("GPIO",true,"gpio.GPIO","GPIO");
  pair("UART",true,"uart.UART","UART");
  const address = [
    {id:"mem",port:"DLMB / ILMB",base:0,size:65536},
    {id:"gpio",port:"S_AXI",base:0x40000000,size:65536},
    {id:"uart",port:"S_AXI",base:0x40600000,size:65536}
  ];
  return {make,blocks,nets,external,address};
})();

// All visual information needed by the exported SVG is stored on the shapes themselves.
const art = (() => {
  const ink = "#15283f", blue = "#315f9f";
  const escape = value => String(value).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
  const label = (x,y,str,size=14,color=ink,anchor="middle",weight=400) =>
    '<text x="'+x+'" y="'+y+'" fill="'+color+'" font-size="'+size+'" text-anchor="'+anchor+'" font-weight="'+weight+'" font-family="Arial, Microsoft YaHei, sans-serif">'+escape(str)+'</text>';
  const glyph = (x,y,content) => '<g transform="translate('+x+' '+y+')" fill="none" stroke="#4975a8" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">'+content+'</g>';
  function symbol(node){
    const x=node.w/2, y=node.h/2;
    switch(node.id){
      case 'cpu':
        return label(x+3,y+12,"MicroBlaze",30,"#37577b","middle",500)+
          '<g fill="#5483bb" transform="translate(232 56) skewX(-28)"><path d="M0 0h9v7H0zm11 0h9v7h-9zm0 9h9v7h-9z"/><path fill="#75a9d7" d="M0 9h9v7H0z"/></g>';
      case 'mem':
        return glyph(154,80,'<g fill="#e5f1ff"><rect x="-21" y="-31" width="49" height="20" rx="3"/><rect x="-21" y="-5" width="49" height="20" rx="3"/><rect x="-21" y="21" width="49" height="20" rx="3"/></g><path d="M-13-21h5m-5 26h5m-5 26h5M9-21h10M9 5h10M9 31h10"/>');
      case 'dbg':
        return glyph(32,y,'<rect x="-13" y="-16" width="26" height="32" rx="3" fill="#d6e6fa"/><path d="M-18-9h5m-5 9h5m-5 9h5m26-18h5m-5 9h5m-5 9h5M-5-7l6 6-6 6m7 2h5"/>');
      case 'axi':
        return glyph(98,98,'<g fill="#416c9e" stroke="none"><path d="M-24-24h10v10h-10zM14-24h10v10H14zM-24 14h10v10h-10zM14 14h10v10H14zM-24-5h10V5h-10zM14-5h10V5H14z"/></g><path d="M-10-19h20m-20 38h20M-10 0h20M-9-14 9-5M9-14-9-5M-9 5l18 9M9 5l-18 9"/>');
      case 'clk':
        return glyph(x,y,'<path d="M-25 8h8V-8h16V8h16V-8h10" stroke-width="2.6"/>');
      case 'rst':
        return glyph(155,92,'<path d="M-15-13v12h12M-14-1A15 15 0 1 1-11 10" stroke-width="2.5"/>');
      case 'gpio':
        return glyph(136,80,'<path d="M-15-9h30m-30 9h30m-30 9h30"/><g fill="#e8f4fe"><circle cx="-5" cy="-9" r="3"/><circle cx="7" cy="0" r="3"/><circle cx="-9" cy="9" r="3"/></g>');
      default: return "";
    }
  }
  function block(n,selected,hot,ports){
    const w=n.w,h=n.h;
    let s='<g data-node="'+n.id+'" transform="translate('+n.x+' '+n.y+')" aria-label="'+n.name+'">';
    s+=label(w/2,-10,n.name,16,"#142438","middle",550);
    s+='<rect class="shell" width="'+w+'" height="'+h+'" rx="7" fill="'+(selected?'#dcecff':n.id==='mem'?'#c7defa':'#ebf5fe')+'" stroke="'+(selected?'#2069da':'#7499c6')+'" stroke-width="'+(selected?2.5:1.6)+'"/>';
    if(selected)for(const a of [0,w])for(const b of [0,h])s+='<rect x="'+(a-3.5)+'" y="'+(b-3.5)+'" width="7" height="7" rx="1" stroke="#216cd6" fill="white"/>';
    if(n.id==='mem')s+='<g data-memory="true"><rect x="7" y="6" width="15" height="15" rx="3" fill="#41699c"/><path d="M10 13.5h9M14.5 9v9" stroke="white" stroke-width="1.7"/></g>';
    s+=symbol(n);
    for(const p of n.pins){
      const x=p.side?w:0, d=p.side?1:-1, y=p.dy;
      const bus=p.kind==='bus', color=hot.has(p.ref)?"#0869e9":bus?blue:ink;
      s+='<g data-pin="'+p.ref+'"><g transform="translate('+x+' '+y+') scale('+d+' 1)">';
      if(bus) {
        s+='<path d="M2-9v18M6-9v18M10-9v18" stroke="'+color+'" stroke-width="2.2"/>'+
          '<path d="M-16 0h10m-5-5V5" stroke="'+color+'" stroke-width="1.8"/>';
      }else{
        s+='<path d="M0 0H12" stroke="'+color+'" stroke-width="2.6"/>';
        if(p.kind==='low')s+='<circle r="3.7" cx="4" fill="white" stroke="'+color+'" stroke-width="2.2"/>';
        if(p.kind==='clk')s+='<path d="M0 -5L6 0 0 5" transform="scale(-1 1)" fill="none" stroke="#355673" stroke-width="1.5"/>';
      }
      s+='<rect x="-20" y="-11" width="34" height="22" fill="transparent"/></g>';
      if(ports)s+=label(x-d*(bus?22:p.kind==='clk'?11:8),y+4.8,p.label,bus?14:13.8,hot.has(p.ref)?color:ink,p.side?"end":"start",bus?500:400);
      s+='</g>';
    }
    s+=label(w/2,h+20,n.type,15.4,"#3e659c");
    return s+'</g>';
  }
  function port(p,active){
    const fill=p.out?"#cbede6":"#e3e9f2";
    return '<g data-port="'+p.ref+'" transform="translate('+p.x+' '+p.y+')">'+
      '<path d="M-11-7H4L11 0 4 7H-11Z" fill="'+fill+'" stroke="'+(active?"#116fe8":p.out?"#336f78":"#697c94")+'" stroke-width="2"/>'+
      label(p.out?18:-18,5,p.ref,15,ink,p.out?'start':'end',550)+'</g>';
  }
  // The associated route is an alternating list of X and Y bends in world coordinates.
  function wire(id,paths,bus,selected,dots,draggable){
    let s='<g data-net="'+id+'">';
    paths.forEach(({points,turns},index)=>{
      const d='M'+points.map(a=>a.join(' ')).join('L');
      const color=selected?'#0878ff':bus?'#3765a6':'#354354', weight=bus?3.8:1.65;
      s+='<path d="'+d+'" fill="none" stroke="transparent" stroke-width="13"/>'+
        '<path class="visible" d="'+d+'" fill="none" stroke="'+color+'" stroke-linejoin="round" stroke-width="'+(weight+(selected?1.7:0))+'"/>';
      if(selected&&draggable)turns.forEach((t,j)=>{
        const a=points[j+1],b=points[j+2],x=(a[0]+b[0])/2,y=(a[1]+b[1])/2;
        if(turns.length>1&&Math.hypot(a[0]-b[0],a[1]-b[1])<10)return;
        s+='<rect data-turn="'+j+'" data-axis="'+(j%2?'y':'x')+'" x="'+(x-6)+'" y="'+(y-6)+'" width="12" height="12" rx="2" fill="#fff" stroke="#1268df" stroke-width="2"/>';
      });
    });
    for(const [x,y] of dots)s+='<circle cx="'+x+'" cy="'+y+'" r="3.6" fill="'+(selected?'#0878ff':'#283e56')+'"/>';
    return s+'</g>';
  }
  return {block,wire,port,escape};
})();

"""Embedded frontend for Railway deployment"""
INDEX_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=no">
<title>见微风险 · 大宗风险诊断</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;min-height:100vh;background:#0a0e1a;color:#e0e0e0}
.container{max-width:480px;margin:0 auto;padding:20px 16px}

/* 进度条 */
.bar{height:4px;background:#1e293b;border-radius:4px;margin-bottom:8px;overflow:hidden}
.fill{height:100%;background:linear-gradient(90deg,#3b82f6,#06b6d4);transition:width .4s;border-radius:4px}
.hint{font-size:12px;color:#475569;text-align:right;margin-bottom:20px}

/* 分组标题 */
.gt{font-size:18px;color:#f1f5f9;font-weight:700;margin-bottom:4px}
.gd{font-size:13px;color:#64748b;margin-bottom:24px}

/* 题目 */
.qt{font-size:16px;color:#e2e8f0;font-weight:600;line-height:1.6;margin-bottom:16px}

/* 选项按钮 */
.opts{margin-bottom:24px}
.opt{display:block;width:100%;padding:14px 16px;margin-bottom:8px;background:#111827;border:1.5px solid #1e293b;border-radius:12px;color:#94a3b8;font-size:15px;text-align:left;cursor:pointer;transition:all .2s}
.opt:active{transform:scale(.98)}
.opt.sel{border-color:#3b82f6;background:rgba(59,130,246,.1);color:#93c5fd;font-weight:500}
.opt.sel::after{content:" ✓";color:#3b82f6}

/* 按钮 */
.btn{display:block;width:100%;padding:15px;border:none;border-radius:12px;font-size:16px;font-weight:600;cursor:pointer;transition:all .2s}
.bp{background:linear-gradient(135deg,#3b82f6,#06b6d4);color:#fff}
.bp:disabled{opacity:.3;cursor:not-allowed}
.bp:not(:disabled):hover{transform:translateY(-1px);box-shadow:0 4px 16px rgba(59,130,246,.25)}
.bb{background:transparent;color:#475569;margin-top:10px;border:1px solid #1e293b;font-size:14px}

/* 结果页 */
.rh{text-align:center;padding:32px 0 20px}
.re{font-size:48px;margin-bottom:12px}
.rt{font-size:20px;font-weight:700;color:#f1f5f9;margin-bottom:6px}
.rs{font-size:13px;color:#64748b}

/* 发现卡片 */
.dc{background:#111827;border:1px solid #1e293b;border-radius:16px;padding:22px;margin-bottom:14px;text-align:left}
.dn{font-size:12px;color:#3b82f6;font-weight:700;letter-spacing:1.5px;margin-bottom:12px}
.dt{font-size:15px;color:#e2e8f0;line-height:1.85}

/* 风险排名 */
.rc{background:linear-gradient(135deg,#0f172a,#1e293b);border:1px solid #334155;border-radius:16px;padding:20px;margin:20px 0;text-align:center}
.rl{font-size:12px;color:#64748b;margin-bottom:8px}
.rv{font-size:28px;font-weight:800;color:#f1f5f9;margin-bottom:4px}
.rd{font-size:13px;color:#94a3b8}

/* 分享 */
.vs{background:#111827;border:1px solid #1e293b;border-radius:16px;padding:24px;margin-top:20px;text-align:center}
.vt{font-size:16px;font-weight:600;color:#f1f5f9;margin-bottom:8px}
.vd{font-size:13px;color:#64748b;margin-bottom:20px;line-height:1.6}
.vb{display:inline-block;padding:14px 32px;background:linear-gradient(135deg,#3b82f6,#06b6d4);color:#fff;border:none;border-radius:12px;font-size:15px;font-weight:600;cursor:pointer}

/* 组队 */
.ts{background:#111827;border:1px dashed #334155;border-radius:16px;padding:24px;margin-top:14px;text-align:center}
.tt{font-size:15px;font-weight:600;color:#f1f5f9;margin-bottom:6px}
.tdd{font-size:13px;color:#64748b;margin-bottom:16px;line-height:1.6}
.tl{display:block;padding:14px;background:#0a0e1a;border:1px solid #1e293b;border-radius:10px;color:#93c5fd;font-size:13px;word-break:break-all;margin-bottom:12px;text-decoration:none}
.tc{padding:10px 24px;background:#1e293b;color:#94a3b8;border:none;border-radius:10px;font-size:13px;cursor:pointer}
.tst{margin-top:16px;text-align:left;display:none}
.tsr{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #1e293b;font-size:13px}
.tsl{color:#94a3b8}
.tsv{color:#f1f5f9;font-weight:600}

/* 公众号引导 */
.wg{background:linear-gradient(135deg,#0f172a,#162032);border:1px solid #1e3a5f;border-radius:16px;padding:28px 24px;margin-top:20px;text-align:center}
.wgt{font-size:16px;font-weight:700;color:#f1f5f9;margin-bottom:6px}
.wgd{font-size:13px;color:#94a3b8;margin-bottom:20px;line-height:1.6}
.wgqr{width:180px;height:180px;background:#1e293b;border-radius:12px;margin:0 auto 16px;display:flex;align-items:center;justify-content:center;color:#475569;font-size:13px;border:2px dashed #334155}
.ci{width:100%;padding:14px;background:#0a0e1a;border:1.5px solid #1e293b;border-radius:10px;color:#e2e8f0;font-size:15px;margin-bottom:10px;font-family:inherit}
.ci:focus{outline:none;border-color:#3b82f6}
.ci::placeholder{color:#475569}
.ci.error{border-color:#ef4444}
.ty{background:#0f1d13;border:1px solid #166534;border-radius:12px;padding:16px;margin-top:14px;font-size:14px;color:#22c55e;text-align:center;display:none}
.wgh{font-size:12px;color:#64748b}
.wgh span{color:#3b82f6}
.powered{text-align:center;font-size:11px;color:#334155;margin-top:32px;padding-bottom:20px}
.fade-in{animation:fadeIn .35s ease}
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
</style>
</head>
<body>
<div id="app"></div>
<script>
// 小程序版4组递进题（完全对齐）
var GROUPS=[
  {title:"基础画像",desc:"先了解你的业务基本面",questions:[
    {key:"q1",text:"你主要做哪个品种？",options:["有色金属","黑色系","农产品","能源化工","其他"]},
    {key:"q2",text:"你的年贸易规模大概在？",options:["500万以下","500万-2000万","2000万-1亿","1亿以上"]},
    {key:"q3",text:"你的交易模式主要是？",options:["基本现货","现货为主偶尔对冲","期现结合","期货为主"]}
  ]},
  {title:"决策习惯",desc:"你怎么判断一笔生意该不该做",questions:[
    {key:"q4",text:"你做交易决策主要靠？",options:["拍板直觉","算利润","系统模型","综合评估"]},
    {key:"q5",text:"过去一年，你因为没想到的事情吃过亏吗？",options:["没有","有但不大","有且不小","经常"]},
    {key:"q6",text:"最近一次意外损失大概是什么类型？",options:["价格突变","物流延误","客户违约","供应商问题","没有过"]}
  ]},
  {title:"运营暴露",desc:"你的业务链条里有哪些薄弱环节",questions:[
    {key:"q7",text:"你的货物从发货到到货一般多久？",options:["一周内","1-2周","1-3月","3月以上"]},
    {key:"q8",text:"运输过程中遇到意外状况的频率？",options:["很少","偶尔","经常","常态"]},
    {key:"q9",text:"你的前三大客户占总业务量？",options:["30%以下","30-50%","50-70%","70%以上"]}
  ]},
  {title:"风险意识",desc:"最后一个部分",questions:[
    {key:"q10",text:"如果你的主要供应商突然断供，你的应急方案？",options:["有备选方案","能找到但需要时间","很难找到","不可能"]},
    {key:"q11",text:"你上次认真调整风险策略是什么时候？",options:["最近3个月","半年左右","一年以前","没怎么调过"]},
    {key:"q12",text:"你觉得自己的业务最弱的环节是？",options:["市场判断","资金流动性","物流供应链","说不清"]},
    {key:"q13",text:"你想了解系统化的风险管理方法吗？",options:["很想","可以了解","无所谓","不需要"]}
  ]}
];

var ans={},curG=0,curQ=0,disco=[],stats={},dId="",tm=[];
var uP=new URLSearchParams(window.location.search);
var inv=uP.get("inv")||"",tid=uP.get("team")||"",src=uP.get("src")||"直接访问";

// 当前题目在全局中的索引
function globalIdx(){var idx=0;for(var i=0;i<curG;i++)idx+=GROUPS[i].questions.length;return idx+curQ;}
function totalQ(){var n=0;for(var i=0;i<GROUPS.length;i++)n+=GROUPS[i].questions.length;return n;}

function render(){
  var g=GROUPS[curG],q=g.questions[curQ];
  var gi=globalIdx(),tq=totalQ(),p=((gi+1)/tq*100).toFixed(1);
  var isFirstGroup=curG===0, isFirstQ=curQ===0;
  var isLastQ=curG===GROUPS.length-1&&curQ===g.questions.length-1;
  var answered=!!ans[q.key];

  var h='<div class="container">';
  h+='<div class="hint">'+(gi+1)+'/'+tq+'</div>';
  h+='<div class="bar"><div class="fill" style="width:'+p+'%"></div></div>';

  // 组标题（每组第一题显示）
  if(curQ===0){
    h+='<div class="fade-in"><div class="gt">'+g.title+'</div>';
    if(g.desc)h+='<div class="gd">'+g.desc+'</div>';
    h+='</div>';
  }

  h+='<div class="fade-in"><div class="qt">'+q.text+'</div>';
  h+='<div class="opts">';
  for(var i=0;i<q.options.length;i++){
    var o=q.options[i],sel=ans[q.key]===o?" sel":"";
    h+='<button class="opt'+sel+'" onclick="selOpt(\''+q.key+'\',\''+o.replace(/'/g,"\\'")+'\')">'+o+'</button>';
  }
  h+='</div></div>';

  // 下一题/提交按钮
  var btnText=isLastQ?"查看诊断结果":"下一题";
  h+='<button class="btn bp" '+(answered?'':'disabled')+' onclick="goNext()">'+btnText+'</button>';

  // 上一题
  if(!(isFirstGroup&&isFirstQ)){
    h+='<button class="btn bb" onclick="goPrev()">上一题</button>';
  }
  h+='</div>';

  document.getElementById("app").innerHTML=h;
  document.body.style.background="#0a0e1a";
}

function selOpt(key,val){
  ans[key]=val;
  render();
  // 选了之后自动跳下一题（300ms延迟，体验更好）
  setTimeout(function(){
    if(ans[key]===val)goNext();
  },300);
}

function goNext(){
  var g=GROUPS[curG],q=g.questions[curQ];
  if(!ans[q.key])return;
  if(curQ<g.questions.length-1){
    curQ++;
    render();
  }else if(curG<GROUPS.length-1){
    curG++;curQ=0;
    render();
  }else{
    submit();
  }
}

function goPrev(){
  if(curQ>0){curQ--;render();}
  else if(curG>0){curG--;curQ=GROUPS[curG].questions.length-1;render();}
}

function submit(){
  var btn=document.querySelector(".bp");
  if(btn){btn.disabled=true;btn.textContent="正在分析...";}
  var x=new XMLHttpRequest();
  x.open("POST","/api/diagnose");
  x.setRequestHeader("Content-Type","application/json");
  x.onload=function(){
    if(x.status===200){
      var d=JSON.parse(x.responseText);
      disco=d.discoveries||[];stats=d.stats||{};dId=d.diagnosis_id||"";tm=d.team_members||[];
      showResult();
    }else{alert("提交失败，请重试");if(btn){btn.disabled=false;btn.textContent="查看诊断结果";}}
  };
  x.onerror=function(){alert("网络错误");if(btn){btn.disabled=false;btn.textContent="查看诊断结果";}};
  x.send(JSON.stringify({answers:ans,contact:{},inviter_id:inv,team_id:tid,source:src}));
}

function showResult(){
  var myTid=tid||dId;
  var invUrl=location.origin+"/?src=好友分享&inv="+dId+"&team="+myTid;

  var h='<div class="container">';
  h+='<div class="rh fade-in"><div class="re">🔍</div><div class="rt">诊断完成</div><div class="rs">我们在你的回答中发现了一些问题</div></div>';

  // 发现
  if(disco.length>0){
    for(var i=0;i<disco.length;i++){
      var d=disco[i];
      h+='<div class="dc fade-in"><div class="dn">● '+d.name+'</div><div class="dt">'+d.full+'</div></div>';
    }
  }else{
    h+='<div class="dc fade-in"><div class="dn">● 风险状况良好</div><div class="dt">你的回答显示风险管理状况较好。</div></div>';
  }

  // 排名
  if(stats.your_rank){
    h+='<div class="rc fade-in"><div class="rl">你的风险感知偏差度在已诊断企业中排名</div>';
    h+='<div class="rv">'+stats.your_rank+'</div>';
    h+='<div class="rd">已有 '+stats.total_tested+' 家企业完成诊断</div></div>';
  }

  // 分享
  h+='<div class="vs fade-in"><div class="vt">📢 你的同行呢？</div>';
  h+='<div class="vd">把这个诊断分享给你的朋友或同行，<br>看看谁对行业的风险看得最清楚。</div>';
  h+='<button class="vb" onclick="share(\''+invUrl+'\')">↗ 分享给朋友</button></div>';

  // 组队对标
  h+='<div class="ts fade-in"><div class="tt">🤝 组队对标</div>';
  h+='<div class="tdd">把下面的链接发给朋友，<br>2人以上完成诊断后解锁团队对标报告</div>';
  h+='<div class="tl">'+invUrl+'</div>';
  h+='<button class="tc" onclick="cpLink(\''+invUrl+'\')">复制链接</button>';
  if(tm.length>=2){
    h+='<div class="tst" style="display:block">';
    var dims=[["q3","套保策略"],["q5","是否吃过亏"],["q7","运输周期"],["q8","物流意外频率"],["q9","客户集中度"],["q11","策略更新频率"]];
    for(var j=0;j<dims.length;j++){
      var dk=dims[j][0],dl=dims[j][1];
      var vs=[];for(var k=0;k<tm.length;k++)if(tm[k][dk])vs.push(tm[k][dk]);
      var u=[...new Set(vs)];
      h+='<div class="tsr"><span class="tsl">'+dl+'</span><span class="tsv" style="color:'+(u.length>1?'#f59e0b':'#22c55e')+'">'+(u.length>1?'分歧':'一致')+'</span></div>';
    }
    h+='</div>';
  }
  h+='</div>';

  // 公众号引导
  h+='<div class="wg fade-in">';
  h+='<div class="wgt">🔒 获取完整报告</div>';
  h+='<div class="wgd">完整报告包含行业对标排名、<br>针对性改进建议、以及风险缺口量化分析</div>';
  h+='<div style="margin-bottom:24px">';
  h+='<div style="font-size:14px;color:#f1f5f9;font-weight:600;margin-bottom:4px">❶ 扫码关注公众号，报告自动发送</div>';
  h+='<div style="font-size:12px;color:#64748b;margin-bottom:14px">最快最方便的方式</div>';
  h+='<div style="background:#fff;border-radius:12px;padding:24px;text-align:center">';
  h+='<div style="font-size:13px;color:#333;font-weight:600;margin-bottom:12px">微信扫码关注</div>';
  h+='<div id="qrcode" style="width:180px;height:180px;margin:0 auto 12px;background:#f5f5f5;border-radius:8px;display:flex;align-items:center;justify-content:center;border:1px solid #eee">';
  h+='<img src="/assets/qrcode.jpg" alt="关注见微风险" style="width:180px;height:180px;border-radius:8px" onerror="this.style.display=\'none\';this.parentNode.innerHTML=\'<span style=\\\'color:#999;font-size:13px\\\'>二维码加载中</span>\'">';
  h+='</div>';
  h+='<div style="font-size:20px;color:#1a1a2e;font-weight:800;letter-spacing:1px;margin-bottom:6px">见微风险</div>';
  h+='<div style="font-size:12px;color:#999">长按识别 → 关注 → 报告自动推送</div>';
  h+='</div></div>';

  h+='<div style="display:flex;align-items:center;margin-bottom:20px">';
  h+='<div style="flex:1;height:1px;background:#1e293b"></div>';
  h+='<div style="padding:0 12px;font-size:12px;color:#475569">或</div>';
  h+='<div style="flex:1;height:1px;background:#1e293b"></div></div>';

  h+='<div style="margin-bottom:8px">';
  h+='<div style="font-size:14px;color:#f1f5f9;font-weight:600;margin-bottom:4px">❷ 留下联系方式，我们发给你</div>';
  h+='<div style="font-size:12px;color:#64748b;margin-bottom:14px">公众号上线前，我们人工发送</div>';
  h+='<input class="ci" id="inp_name" placeholder="姓名/称呼" oninput="checkInput()">';
  h+='<input class="ci" id="inp_wx" placeholder="微信号（我们加你发报告）" oninput="checkInput()">';
  h+='<button class="btn bp" id="bU" disabled onclick="submitContact()" style="margin-top:4px">提交</button>';
  h+='<div class="wgh">微信号仅用于发送报告</div>';
  h+='<div class="ty" id="ty">✅ 已提交，我们会尽快通过微信发送完整报告给你</div>';
  h+='</div></div>';

  h+='<div class="powered">C-ROSP · 大宗商品风险运营平台</div></div>';

  document.getElementById("app").innerHTML=h;
  document.body.style.background="#0a0e1a";
}

function share(u){
  var t="我刚做了一个大宗商品风险诊断，发现了一些问题。你也测下？"+u;
  if(navigator.clipboard){navigator.clipboard.writeText(t);alert("已复制，发给你的朋友吧！");}
  else{prompt("复制发给朋友：",t);}
}
function cpLink(u){
  if(navigator.clipboard){navigator.clipboard.writeText(u);alert("链接已复制！");}
  else{prompt("复制链接：",u);}
}
function checkInput(){
  var n=document.getElementById("inp_name").value.trim();
  var w=document.getElementById("inp_wx").value.trim();
  document.getElementById("bU").disabled=!(n.length>0&&w.length>0);
}
function submitContact(){
  var n=document.getElementById("inp_name").value.trim();
  var w=document.getElementById("inp_wx").value.trim();
  if(!n||!w)return;
  var b=document.getElementById("bU");b.disabled=true;b.textContent="提交中...";
  var x=new XMLHttpRequest();
  x.open("POST","/api/diagnose");
  x.setRequestHeader("Content-Type","application/json");
  x.onload=function(){b.style.display="none";document.getElementById("ty").style.display="block";};
  x.onerror=function(){b.disabled=false;b.textContent="提交";alert("提交失败，请重试");};
  x.send(JSON.stringify({answers:ans,contact:{nickname:n,company:"",contact:"微信:"+w},inviter_id:inv,team_id:tid||dId,source:src}));
}

// 启动
render();
</script>
</body>
</html>
"""
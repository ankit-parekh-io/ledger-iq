from pathlib import Path
import json
data=json.loads(Path('live.json').read_text())
assert data['mode']=='Live Meko'
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>LedgerIQ • River household</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1350px;padding:24px 5%;font:17px/1.45 system-ui;background:#f3f0e9;color:#172937}
header,nav,.row{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px}
header{border-bottom:1px solid #c5cacf;padding-bottom:17px;font-size:24px}small{font:600 14px monospace;letter-spacing:.6px}
h1,h2{font-family:Georgia,serif;font-weight:normal;letter-spacing:-1px}h1{font-size:clamp(33px,4vw,54px);line-height:1.13;margin:24px 0 12px}h2{font-size:31px;margin:6px 0}
p{margin:7px 0 12px}button{font:inherit;cursor:pointer;background:#fffdf9;color:inherit;border:1px solid #c4cace;border-radius:10px;padding:10px 16px}
nav{margin:20px 0}nav button{flex:1;min-width:190px;text-align:left}button[aria-pressed=true]{background:#223e57;color:white}button:hover{outline:2px solid #497c9c}
main{display:grid;grid-template-columns:1.07fr 1fr;gap:18px}article,aside{border-radius:17px;padding:22px 26px;background:white}
aside{background:#163349;color:#fff}aside small,aside strong{color:#abecdc}#explain{font-size:20px;margin:13px 0}
#balances{border-top:1px solid #60798b;padding:13px 0}#balances div{margin:8px 0}
#lineitems div{margin:6px 0}#free{border-top:1px solid #c4cacf;padding-top:9px;font-weight:bold}input{width:100%;accent-color:#16766d;margin:15px 0}
#reset{font-size:14px;padding:6px 12px}#memory{font-size:15px;color:#c8d9e2}
footer{padding:14px 0;font-size:15px}summary{font-weight:650;cursor:pointer}#scenario{color:#9f4024}details{margin-bottom:10px}
@media(max-width:720px){main{grid-template-columns:1fr}nav button{min-width:130px;font-size:14px;padding:9px}aside,article{padding:18px}}
</style>
<header><b>◩ LedgerIQ</b><small>RIVER HOUSEHOLD &nbsp; / &nbsp; FOUR LIVE MEKO SESSIONS</small></header>
<h1>One household, four changing budgets</h1>
<p>Monthly amounts in INR · Cautious risk preference · Reserve target ₹70,000 · Study fund goal</p>
<nav id="nav" aria-label="Planning sessions"></nav>
<main><article><div class="row"><small>MONTHLY CASH FLOW</small><small id="scenario"></small></div>
<div id="lineitems"></div><div class="row" id="free"></div><br>
<label for="expense">What if the one-time cost changed?</label>
<input id="expense" type="range" min="0" max="150000" step="1000">
<div class="row"><strong id="amount"></strong><button id="reset">Restore recorded cost</button></div>
</article>
<aside aria-live="polite"><small id="source"></small><h2 id="title"></h2><p id="explain"></p><div id="balances"></div><div id="memory"></div></aside></main>
<footer><details><summary>Inspect the recorded decision trace</summary><ol id="trace"></ol></details>
Synthetic data for education only. Not financial advice. Scenario changes stay in this browser and never alter future sessions.</footer>
<script id="payload" type="application/json">DATA</script><script>
const data=JSON.parse(document.getElementById('payload').textContent),el=id=>document.getElementById(id),fmt=n=>(n<0?'−':'')+'₹'+Math.abs(n).toLocaleString('en-IN');
let selected=0;
function line(label,value){return '<div class="row"><span>'+label+'</span><strong>'+value+'</strong></div>'}
function draw(){
const r=data.rows[selected],b=r.before,x=r.after,cost=+el('expense').value;
const free=x.income-x.essentials-cost-r.due,d=Math.max(-b.reserve,Math.min(free,Math.max(0,b.target-b.reserve))),gap=Math.max(0,d-free),left=Math.max(0,free-d),extra=Math.min(b.debt-r.due,Math.floor(left/2)),study=left-extra;
el('scenario').textContent=cost===r.event.once?'RECORDED':'WHAT IF';
el('lineitems').innerHTML=line('Take-home income',fmt(x.income))+line('Living costs',fmt(-x.essentials))+line('Minimum debt payment',fmt(-r.due))+line('One-time cost',fmt(-cost));
el('free').innerHTML='<span>Before reserve transfers</span><span>'+fmt(free)+'</span>';
el('amount').textContent=fmt(cost);el('source').textContent='MEKO  /  '+r.source.toUpperCase()+'  /  MATCH #'+r.rank;
el('title').textContent=gap?'Uncovered gap of '+fmt(gap):d<0?'Draw '+fmt(-d)+' from reserves':study?'Resume study savings':d>0?'Build the reserve':'No surplus this month';
el('explain').textContent=gap?'The reserve is exhausted. Planned payments need review.':d<0?'The shortfall pauses new study savings and extra debt payments.':(d?'Reserve contribution '+fmt(d)+'. ':'')+'Extra debt payment '+fmt(extra)+' and study contribution '+fmt(study)+'.';
el('balances').innerHTML=line('Reserve',fmt(b.reserve)+' → '+fmt(b.reserve+d))+line('Outstanding debt',fmt(b.debt)+' → '+(gap?'Review':fmt(b.debt-r.due-extra)))+line('Study fund',fmt(b.fund)+' → '+fmt(b.fund+study));
el('memory').textContent='Retrieved decision · '+r.previous;
el('trace').replaceChildren(...r.trace.map(t=>{const li=document.createElement('li');li.textContent=t;return li}))
}
function pick(i){selected=i;[...el('nav').children].forEach((b,j)=>b.setAttribute('aria-pressed',i===j));el('expense').value=data.rows[i].event.once;draw()}
data.rows.forEach((r,i)=>{let b=document.createElement('button');b.textContent='0'+(i+1)+'  /  '+r.event.name;b.onclick=()=>pick(i);el('nav').append(b)})
el('expense').oninput=draw;el('reset').onclick=()=>pick(selected);pick(0)
</script></html>"""
Path('LedgerIQ.html').write_text(page.replace('>DATA<','>'+json.dumps(data).replace('<',r'\u003c')+'<'))

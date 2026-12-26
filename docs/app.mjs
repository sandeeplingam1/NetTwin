import {topology,linkKey,route,impact} from "./model.mjs";
const $=id=>document.getElementById(id);
const canvas=$("graph"),ctx=canvas.getContext("2d");
const failedNodes=new Set(), failedLinks=new Set();
const positions={"access":[.18,.5],"core-a":[.5,.24],"core-b":[.5,.76],"service":[.82,.5]};
const names={"access":"Access","core-a":"Core A","core-b":"Core B","service":"Service"};
const before=route(topology,"access","service");
const allChecks=[];
function checkbox(parent,label,value,set){
  const row=document.createElement("label"),input=document.createElement("input");
  input.type="checkbox";row.append(input,document.createTextNode(label));parent.append(row);
  input.addEventListener("change",()=>{if(input.checked)set.add(value);else set.delete(value);render()});
  allChecks.push({input,value,set});
}
for(const node of topology.nodes)checkbox($("nodes"),names[node],node,failedNodes);
for(const {a,b} of topology.links)checkbox($("links"),names[a]+" ↔ "+names[b],linkKey(a,b),failedLinks);
function reset(preset="baseline"){
  failedNodes.clear();failedLinks.clear();
  if(preset==="core"||preset==="both")failedNodes.add("core-a");
  if(preset==="both")failedNodes.add("core-b");
  for(const {input,value,set} of allChecks)input.checked=set.has(value);
  render();
}
for(const btn of document.querySelectorAll("[data-preset]"))btn.addEventListener("click",()=>reset(btn.dataset.preset));
$("reset").addEventListener("click",()=>reset());
function render(){
  const after=route(topology,"access","service",failedNodes,failedLinks);
  $("status").textContent=after?"Reachable":"Disconnected";
  $("status").dataset.down=String(!after);
  $("impact").textContent=impact(before,after);
  $("baseline-cost").textContent=before.cost;
  $("baseline-path").textContent=before.path.map(n=>names[n]).join(" → ");
  $("scenario-cost").textContent=after?after.cost:"—";
  $("scenario-path").textContent=after?after.path.map(n=>names[n]).join(" → "):"No surviving service path";
  $("active-count").textContent=(topology.nodes.length-failedNodes.size)+" / "+topology.nodes.length+" nodes available";
  draw(after);
}
function draw(after){
  const w=canvas.clientWidth,h=canvas.clientHeight,dpr=window.devicePixelRatio||1;
  canvas.width=w*dpr;canvas.height=h*dpr;ctx.scale(dpr,dpr);
  const xy=node=>positions[node].map((v,i)=>v*(i===0?w:h));
  const selected=new Set((after?.path??[]).slice(1).map((n,i)=>linkKey(after.path[i],n)));
  ctx.lineCap="round";ctx.font="12px system-ui";ctx.textAlign="center";
  for(const {a,b,cost} of topology.links){
    const [x,y]=xy(a),[u,v]=xy(b),key=linkKey(a,b),down=failedNodes.has(a)||failedNodes.has(b)||failedLinks.has(key);
    ctx.strokeStyle=down?"#fa8a8d":selected.has(key)?"#61e6c7":"#69818c";
    ctx.lineWidth=selected.has(key)?4:2;
    ctx.setLineDash(down?[6,6]:[]);ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke();ctx.setLineDash([]);
    ctx.fillStyle="#101b23";ctx.fillRect((x+u)/2-10,(y+v)/2-11,20,19);
    ctx.fillStyle="#b5c6ce";ctx.fillText(cost,(x+u)/2,(y+v)/2+3);
  }
  for(const n of topology.nodes){
    const [x,y]=xy(n),down=failedNodes.has(n),active=after?.path.includes(n);
    ctx.fillStyle="#16212b";ctx.strokeStyle=down?"#fa8a8d":active?"#61e6c7":"#69818c";ctx.lineWidth=3;
    ctx.beginPath();ctx.arc(x,y,21,0,Math.PI*2);ctx.fill();ctx.stroke();
    ctx.fillStyle=down?"#fa8a8d":active?"#61e6c7":"#69818c";ctx.beginPath();ctx.arc(x,y,5,0,Math.PI*2);ctx.fill();
    ctx.fillStyle="#e6eff3";ctx.font="bold 12px system-ui";ctx.fillText(names[n],x,y+38);
  }
}
new ResizeObserver(render).observe(canvas);render();

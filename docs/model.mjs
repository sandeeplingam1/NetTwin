export const topology = {
  nodes: ["access","core-a","core-b","service"],
  links: [
    {a:"access",b:"core-a",cost:1},
    {a:"core-a",b:"service",cost:1},
    {a:"access",b:"core-b",cost:1},
    {a:"core-b",b:"service",cost:2}
  ]
};
export const linkKey = (a,b) => [a,b].sort().join(",");
export function route(t, source, destination, failedNodes=new Set(), failedLinks=new Set()) {
  if (!t.nodes.includes(source) || !t.nodes.includes(destination) || failedNodes.has(source) || failedNodes.has(destination)) return null;
  const adj = new Map(t.nodes.filter(n=>!failedNodes.has(n)).map(n=>[n,[]]));
  for(const {a,b,cost} of t.links){
    if(!adj.has(a)||!adj.has(b)||failedLinks.has(linkKey(a,b)))continue;
    adj.get(a).push([b,cost]); adj.get(b).push([a,cost]);
  }
  const queue=[{node:source,path:[source],cost:0}], visited=new Set();
  while(queue.length){
    queue.sort((a,b)=>a.cost-b.cost||(a.path.join(",")<b.path.join(",")?-1:a.path.join(",")>b.path.join(",")?1:0));
    const current=queue.shift();
    if(visited.has(current.node))continue;
    if(current.node===destination)return {path:current.path,cost:current.cost};
    visited.add(current.node);
    for(const [node,cost] of adj.get(current.node)){
      if(!visited.has(node))queue.push({node,path:[...current.path,node],cost:current.cost+cost});
    }
  }
  return null;
}
export function impact(before,after){
  if(!before)return "Baseline unreachable";
  if(!after)return "Disconnected";
  if(after.cost>before.cost)return "Higher path cost";
  if(before.path.join(",")!==after.path.join(","))return "Rerouted at equal cost";
  return "Unchanged";
}

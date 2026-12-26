import test from "node:test";
import assert from "node:assert/strict";
import {topology,route,impact,linkKey} from "../docs/model.mjs";

test("baseline selects lower-cost core A",()=>{
  assert.deepEqual(route(topology,"access","service"),{path:["access","core-a","service"],cost:2});
});
test("core A failure reroutes through core B",()=>{
  const r=route(topology,"access","service",new Set(["core-a"]));
  assert.equal(r.cost,3);
  assert.equal(impact(route(topology,"access","service"),r),"Higher path cost");
});
test("dual core failure disconnects service",()=>{
  assert.equal(route(topology,"access","service",new Set(["core-a","core-b"])),null);
});
test("link failure removes correct undirected link",()=>{
  const r=route(topology,"access","service",new Set(),new Set([linkKey("core-a","access")]));
  assert.deepEqual(r.path,["access","core-b","service"]);
});
test("failed endpoint yields no route",()=>{
  assert.equal(route(topology,"access","service",new Set(["service"])),null);
});

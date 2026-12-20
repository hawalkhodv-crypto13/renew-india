const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const c=require('../dist/calculations.js');let context={window:{}};vm.runInNewContext(fs.readFileSync(__dirname+'/../dist/road-rules.js','utf8'),context);const rules=context.window.roadRules;
const base={price:1200000,insurance:7000,type:'car',override:null,asOf:'2026-10-14'};
let r=c.road(base,rules.bengaluru);assert.equal(r.tax,106560);assert.equal(r.tcs,12000);assert.equal(r.subtotal,1325560);
for(const [price,tax]of [[1000000,55500],[1000001,88800],[2500000,222000],[2500001,277500]])assert.equal(c.road({...base,price},rules.bengaluru).tax,tax);
assert.equal(c.road({...base,price:1000000},rules.mumbai).tcs,0);assert.equal(c.road({...base,price:1000001},rules.mumbai).tcs,10000);
assert.equal(c.road({...base,price:3000000},rules.delhi).tax,0);assert.equal(c.road({...base,price:3000001},rules.delhi).tax,null);
assert.equal(c.road(base,rules.ahmedabad).tax,null);assert.equal(c.road(base,rules.ahmedabad).incomplete,true);
assert.equal(c.road({...base,override:50000},rules.ahmedabad).tax,50000);
assert.equal(c.road({...base,type:'scooter'},rules.bengaluru).tax,0);
assert.equal(c.road({...base,type:'three-wheeler'},rules.mumbai).incomplete,true);
assert.equal(c.road({...base,insurance:0},rules.mumbai).incomplete,true);
assert.equal(c.road({...base,asOf:'2027-01-01'},rules.hyderabad).tax,null);
for (const [now,tax] of [['2026-12-31T18:29:59Z',0],['2026-12-31T18:30:00Z',null]]) {
 const frozen={Date:class extends Date {constructor(){super(now);}},module:{exports:{}}};
 vm.runInNewContext(fs.readFileSync(__dirname+'/../dist/calculations.js','utf8'),frozen);
 const road=frozen.module.exports.road, noDate={...base,asOf:undefined};
 assert.equal(road(noDate,rules.hyderabad).tax,tax);
 assert.equal(road(noDate,rules.hyderabad).incomplete,tax===null);
 assert.equal(road({...noDate,override:12345},rules.hyderabad).tax,12345);
 assert.equal(road(noDate,rules.bengaluru).tax,106560);
 assert.equal(road(base,rules.hyderabad).tax,0);
}
const s={kw:2,sun:5,performance:80,self:50,units:240,tariff:8,exportRate:0,maintenance:1300,cost:130000,eligible:false,special:false,roof:200};
r=c.solar(s);assert.equal(r.generation,2920);assert.equal(r.direct,1460);assert.equal(r.exported,1460);assert.equal(r.netSaving,10380);assert.equal(r.subsidy,0);
assert.equal(c.solar({...s,eligible:true}).subsidy,60000);assert.equal(c.solar({...s,kw:3,eligible:true}).subsidy,78000);assert.equal(c.solar({...s,kw:5,eligible:true}).subsidy,78000);assert.equal(c.solar({...s,kw:3,eligible:true,special:true}).subsidy,85800);assert.equal(c.solar({...s,kw:1.5,eligible:true}).subsidy,45000);
r=c.solar({...s,self:100,units:10});assert.equal(r.direct,120);assert.equal(r.generation,r.direct+r.exported);assert.equal(c.solar({...s,tariff:0,maintenance:0}).payback,null);assert.equal(c.solar({...s,sun:6}).generation/365,9.6);
r=c.ev({km:1000,eff:15,petrol:100,cons:15,loss:10,tariff:8});assert(Math.abs(r.electricity-1320)<1e-8);assert(Math.abs(r.annual-64160)<1e-8);assert.equal(c.ev({km:0,eff:15,petrol:100,cons:15,loss:10,tariff:8}).annual,0);
console.log('PASS: tax slabs, TCS boundary, unknown/expired policies, overrides, commercial/insurance caveats, solar balance/caps/subsidies/payback, and EV energy costs.');

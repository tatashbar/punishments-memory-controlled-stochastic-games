// Exact checks for the fully public shared-punishment witness.
// Route rates at G are l1,l2,q, where q means the enforcer Stops.
const A = require('node:assert/strict');
const add = (u,v)=>u.map((x,i)=>x+v[i]);
const sub = (u,v)=>u.map((x,i)=>x-v[i]);
const zero = [0n,0n,0n,0n];
const one = [1n,0n,0n,0n], l1=[0n,1n,0n,0n], l2=[0n,0n,1n,0n], q=[0n,0n,0n,1n];
const g1=add(l1,q),g2=add(l2,q);
A.deepEqual(sub(add(g1,g2),one),q.map((x,i)=>x+[ -1n,1n,1n,1n ][i]));
// Because l1+l2+q=1, sum of the two attack floors is exactly 1+q.
A.deepEqual(sub(add(g1,g2),add(add(l1,l2),q)),q);
// At the equal-routing witness, probabilities in halves.
const evalRow=(u,l1,l2,q)=>2n*u[0]+l1*u[1]+l2*u[2]+q*u[3];
A.equal(evalRow(g1,1n,1n,0n),1n);
A.equal(evalRow(g2,1n,1n,0n),1n);
A.equal(evalRow(g1,0n,2n,0n),0n);
A.equal(evalRow(g2,2n,0n,0n),0n);
A.deepEqual(zero,[0n,0n,0n,0n]);
console.log('Shared-routing coefficient identities and exact witnesses passed.');

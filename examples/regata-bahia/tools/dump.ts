import { Y, B, boatAt } from "../src/r/race";
const o: any = { Y: [], B: [] };
for (let t = 100; t <= 1000; t += 2) { o.Y.push(boatAt(Y, t)); o.B.push(boatAt(B, t)); }
console.log(JSON.stringify(o));

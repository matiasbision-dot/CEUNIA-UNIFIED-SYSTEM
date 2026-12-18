import { strict as assert } from "node:assert";
import { STANDARDS, normalizeIntent, resolveStandard } from "../standards.js";

assert.equal(normalizeIntent("COMBÓ CUÁTRO"), "combo cuatro");
assert.equal(resolveStandard("pizza").standard.id, "food.pizza.standard");
assert.equal(resolveStandard("pizza de mozzarella").standard.id, "food.pizza.standard");
const combo = resolveStandard("combo cuatro");
assert.equal(combo.standard.id, "mcdonalds.combo.4.ar");
assert.deepEqual(combo.standard.details.slice(0, 3), [
  "Big Mac: 1", "Coca-Cola: grande, 1", "Papas fritas: medianas, 1"
]);
assert.equal(resolveStandard("combo 4").standard.id, "mcdonalds.combo.4.ar");
assert.equal(resolveStandard("McDonald's").kind, "needs_one_detail");
assert.equal(resolveStandard("algo distinto").kind, "unmapped");
assert.equal(STANDARDS.length, 2);
console.log("ONECLICK semantic-default tests passed.");

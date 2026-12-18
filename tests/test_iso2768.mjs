import test from "node:test";
import assert from "node:assert/strict";
import { linearTolerance, radiusTolerance, checkMeasurement, estimateCncJobHours } from "../iso2768.mjs";

test("linearTolerance returns DIN ISO 2768-1 m values", () => {
  const res = linearTolerance(85, "m");
  assert.equal(res.toleranceMm, 0.3);
  assert.equal(res.minMm, 84.7);
  assert.equal(res.maxMm, 85.3);
});

test("checkMeasurement validates tolerance bounds", () => {
  assert.equal(checkMeasurement(85, 85.25, "m").ok, true);
  assert.equal(checkMeasurement(85, 85.4, "m").ok, false);
});

test("radiusTolerance and estimateCncJobHours work", () => {
  assert.equal(radiusTolerance(4, "c").toleranceMm, 1.0);
  const job = estimateCncJobHours({ setupMinutes: 45, cycleMinutes: 6.5, quantity: 40 });
  assert.equal(job.rawHours, 5.08);
  assert.equal(job.plannedHours, 5.98);
});

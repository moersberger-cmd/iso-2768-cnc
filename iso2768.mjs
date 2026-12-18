export const LINEAR_TOLERANCES_MM = [
  [0.5, 3.0, { f: 0.05, m: 0.1, c: 0.2, v: null }],
  [3.0, 6.0, { f: 0.05, m: 0.1, c: 0.3, v: 0.5 }],
  [6.0, 30.0, { f: 0.1, m: 0.2, c: 0.5, v: 1.0 }],
  [30.0, 120.0, { f: 0.15, m: 0.3, c: 0.8, v: 1.5 }],
  [120.0, 400.0, { f: 0.2, m: 0.5, c: 1.2, v: 2.5 }],
  [400.0, 1000.0, { f: 0.3, m: 0.8, c: 2.0, v: 4.0 }],
  [1000.0, 2000.0, { f: 0.5, m: 1.2, c: 3.0, v: 6.0 }],
  [2000.0, 4000.0, { f: null, m: 2.0, c: 4.0, v: 8.0 }],
];

export const RADIUS_CHAMFER_TOLERANCES_MM = [
  [0.5, 3.0, { f: 0.2, m: 0.2, c: 0.4, v: 0.4 }],
  [3.0, 6.0, { f: 0.5, m: 0.5, c: 1.0, v: 1.0 }],
  [6.0, Infinity, { f: 1.0, m: 1.0, c: 2.0, v: 2.0 }],
];

function normalizeClass(tolClass) {
  const cls = String(tolClass || "m").trim().toLowerCase();
  if (!["f", "m", "c", "v"].includes(cls)) {
    throw new RangeError(`Unsupported ISO 2768-1 class '${tolClass}'. Expected f, m, c or v.`);
  }
  return cls;
}

const round4 = (n) => Math.round(n * 10000) / 10000;
const round2 = (n) => Math.round(n * 100) / 100;

export function linearTolerance(nominalMm, tolClass = "m") {
  const cls = normalizeClass(tolClass);
  if (nominalMm < 0.5 || nominalMm > 4000) {
    throw new RangeError("Nominal linear dimension must be between 0.5 mm and 4000 mm.");
  }
  for (let i = 0; i < LINEAR_TOLERANCES_MM.length; i++) {
    const [lo, hi, table] = LINEAR_TOLERANCES_MM[i];
    const inBand = i === 0 ? nominalMm >= lo && nominalMm <= hi : nominalMm > lo && nominalMm <= hi;
    if (inBand) {
      const tol = table[cls];
      return {
        nominalMm,
        class: cls,
        toleranceMm: tol,
        minMm: tol !== null ? round4(nominalMm - tol) : null,
        maxMm: tol !== null ? round4(nominalMm + tol) : null,
        norm: "DIN ISO 2768-1",
      };
    }
  }
  throw new RangeError("Nominal dimension out of range.");
}

export function radiusTolerance(nominalMm, tolClass = "m") {
  const cls = normalizeClass(tolClass);
  if (nominalMm < 0.5) {
    throw new RangeError("Nominal radius/chamfer dimension must be >= 0.5 mm.");
  }
  for (let i = 0; i < RADIUS_CHAMFER_TOLERANCES_MM.length; i++) {
    const [lo, hi, table] = RADIUS_CHAMFER_TOLERANCES_MM[i];
    const inBand = i === 0 ? nominalMm >= lo && nominalMm <= hi : nominalMm > lo && nominalMm <= hi;
    if (inBand) {
      const tol = table[cls];
      return {
        nominalMm,
        class: cls,
        toleranceMm: tol,
        minMm: round4(nominalMm - tol),
        maxMm: round4(nominalMm + tol),
        norm: "DIN ISO 2768-1",
      };
    }
  }
  throw new RangeError("Nominal radius/chamfer out of range.");
}

export function checkMeasurement(nominalMm, measuredMm, tolClass = "m") {
  const spec = linearTolerance(nominalMm, tolClass);
  const dev = measuredMm - nominalMm;
  if (spec.toleranceMm === null) {
    return { ...spec, measuredMm, deviationMm: round4(dev), ok: null };
  }
  return {
    ...spec,
    measuredMm,
    deviationMm: round4(dev),
    ok: Math.abs(dev) <= spec.toleranceMm + 1e-9,
  };
}

export function estimateCncJobHours({ setupMinutes, cycleMinutes, quantity, efficiency = 0.85 }) {
  if (setupMinutes < 0 || cycleMinutes < 0 || quantity <= 0) {
    throw new RangeError("setupMinutes/cycleMinutes must be >= 0 and quantity > 0.");
  }
  if (efficiency < 0.1 || efficiency > 1.0) {
    throw new RangeError("efficiency must be between 0.1 and 1.0.");
  }
  const rawMinutes = setupMinutes + cycleMinutes * quantity;
  const plannedMinutes = rawMinutes / efficiency;
  return {
    rawHours: round2(rawMinutes / 60),
    plannedHours: round2(plannedMinutes / 60),
    setupHours: round2(setupMinutes / 60),
    runHours: round2((cycleMinutes * quantity) / 60),
  };
}

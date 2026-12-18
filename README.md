# iso-2768-cnc

Abhängigkeitsfreies Hilfsmodul (Python & JavaScript/ESM) für **DIN ISO 2768-1 Allgemeintoleranzen** (Längenmaße, Radien & Fasen in den Klassen `f`, `m`, `c`, `v`), Maßprüfung sowie CNC-Loszeit- und Maschinenbelegungs-Schätzung.

Werkstattplanung, Wochen-Plantafel und Liefertermin-Prüfung für kleine CNC- und Metallwerkstätten: [FertigungsHeld](https://fertigungsheld.moersbergerit.de/).

## Installation

```bash
npm install iso-2768-cnc
# oder
pip install iso-2768-cnc
```

## Python-Beispiel

```python
from iso2768 import linear_tolerance, check_measurement, estimate_cnc_job_hours

print(linear_tolerance(85.0, "m"))
# {'nominal_mm': 85.0, 'class': 'm', 'tolerance_mm': 0.3, 'min_mm': 84.7, 'max_mm': 85.3, 'norm': 'DIN ISO 2768-1'}

print(check_measurement(85.0, 85.25, "m"))
# {'nominal_mm': 85.0, ..., 'measured_mm': 85.25, 'deviation_mm': 0.25, 'ok': True}

print(estimate_cnc_job_hours(setup_minutes=45, cycle_minutes=6.5, quantity=40))
# {'raw_hours': 5.08, 'planned_hours': 5.98, 'setup_hours': 0.75, 'run_hours': 4.33}
```

## JavaScript-Beispiel (ESM)

```js
import { linearTolerance, checkMeasurement, estimateCncJobHours } from "iso-2768-cnc";

console.log(linearTolerance(85, "m"));
console.log(checkMeasurement(85, 85.25, "m"));
console.log(estimateCncJobHours({ setupMinutes: 45, cycleMinutes: 6.5, quantity: 40 }));
```

## Verwandte Projekte

- [FertigungsHeld](https://fertigungsheld.moersbergerit.de/) – Kapazitätsplanung & Liefertermin-Prüfung für CNC- und Metallwerkstätten
- [moersberger-open-data](https://github.com/moersberger-cmd/moersberger-open-data) – Offene Referenz-CSVs (inkl. `iso-2768-1-allgemeintoleranzen-cnc.csv`)

## Lizenz

MIT – siehe [`LICENSE`](LICENSE). Maßgeblich für die Fertigung bleiben die offizielle Norm DIN ISO 2768-1 sowie die jeweilige Fertigungszeichnung.

// Checks cuncapu.mjs against the Python reference: node parity.mjs [fixture.json]   (exit 0 = no difference)
import ort from "onnxruntime-node";
import { readFileSync } from "node:fs";
import { Restorer } from "./cuncapu.mjs";

const root = new URL("../../", import.meta.url);
const fx = JSON.parse(readFileSync(process.argv[2] ?? new URL("examples/fixture.json", root), "utf-8"));
const session = await ort.InferenceSession.create(readFileSync(new URL(fx.model, root)), { intraOpNumThreads: 1 });
const restorer = new Restorer(ort, session, JSON.parse(readFileSync(new URL("models/vocab.json", root), "utf-8")));
let fail = 0;
for (const c of fx.restore) {
  const got = await restorer.restore(c.text, { mode: c.mode, capitalizeFirst: c.capitalize_first,
    ensureFinalPeriod: c.ensure_final_period, joinLines: c.join_lines });
  if (got !== c.restored) { fail++; console.error("restore mismatch:", JSON.stringify([c.text, c.restored, got])); }
}
console.log(`node parity: ${fx.restore.length} restore cases, ${fail} failures`);
process.exit(fail ? 1 : 0);

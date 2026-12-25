// node example.mjs <cuncapu.wasm> [text]
import { readFile } from 'node:fs/promises';
import { load } from './cuncapu.mjs';

const models = new URL('../../models/', import.meta.url);
const restore = await load(await readFile(process.argv[2]), await readFile(new URL('cun-capu.onnx', models)), await readFile(new URL('vocab.json', models)));
console.log(restore(process.argv[3] ?? 'hà nội là thủ đô của việt nam bạn đã đến đó chưa'));

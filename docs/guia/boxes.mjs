// Reads and writes shots.js, the box of every marked element by capture:
// SHOTS for the Spanish captures, SHOTS_EN for the English ones.
import { readFileSync, writeFileSync } from 'node:fs';

export function readBoxes(file) {
  const window = {};
  new Function('window', readFileSync(file, 'utf8'))(window);
  return { SHOTS: window.SHOTS ?? {}, SHOTS_EN: window.SHOTS_EN ?? {} };
}

export function writeBoxes(file, boxes) {
  const block = ([name, shots]) => `window.${name} = {\n${Object.entries(shots).map(([id, marks]) => ` ${JSON.stringify(id)}: ${JSON.stringify(marks)}`).join(',\n')}\n};\n`;
  writeFileSync(file, Object.entries(boxes).map(block).join(''));
}

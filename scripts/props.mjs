import { egg } from './sculpt.mjs';
export function props(def) { def('ball', { tris: 900 }, () => egg('#f4f1e8', [0, 0, 0], [.11, .11, .11])); def('cup', { tris: 900 }, () => egg('#e8b445', [0, .22, 0], [.12, .22, .12], { m: 'gold' })); }

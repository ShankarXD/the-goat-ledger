// Where the joints of the sculpted athlete are (metres, 1.8 m tall, arms 45 degrees out). Used by the sculptor and by the poser.
const r = Math.SQRT1_2;
export const J = g => { const w = g === 'f' ? .158 : .18, SH = [w, 1.434, -.014], EL = [w + .285 * r, 1.434 - .285 * r, -.014], WR = [w + .533 * r, 1.434 - .533 * r, -.014]; return { SH, EL, WR, LU: .285, LF: .248, HP: [.09, .925, -.002], KN: [.1, .505, .006], AN: [.104, .085, -.014], TJ: [.112, .024, .112], PV: [0, .965, -.012], SP: [0, 1.07, -.02], CH: [0, 1.225, -.025], CL: [.028, 1.436, -.006], NK: [0, 1.5, -.03], HD: [0, 1.605, -.012] }; };
export const A0 = [r, -r, 0];

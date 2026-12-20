import { createHash } from 'node:crypto';
import { timingTier } from './policy.mjs';
import { confirmsLoss, endgame } from './draw.mjs';

// Eligible decision rates in September's sample (#465), conditional on the
// previous own turn also being at least seven points down. See docs/records.
const rates = [
  { mid: [454 / 8953, 292 / 13269], end: [112 / 1526, 204 / 6635] }, // Bullet
  { mid: [1062 / 13078, 724 / 18318], end: [461 / 3911, 832 / 17649] }, // Blitz
  { mid: [406 / 5031, 371 / 9884], end: [202 / 1622, 343 / 8739] }, // Rapid
];

export function canConsider(game) {
  return game.botToMove && !game.automatic && !game.arena && game.ply >= 20 &&
    game.clock?.initial >= 60 && game.state.wtime >= 10000 && game.state.btime >= 10000 &&
    !game.state.wdraw && !game.state.bdraw && !game.state.wtakeback && !game.state.btakeback;
}

export function resignationRate(clock, fen, continuing) {
  const tier = timingTier({ baseSeconds: clock.initial, incrementSeconds: clock.increment });
  return rates[tier][endgame(fen) ? 'end' : 'mid'][continuing ? 1 : 0];
}

// Repeat polls and restarts get the same decision. Never consume a Maia move or timing draw.
export async function resignationFen(game, seed, candidate, check = confirmsLoss) {
  if (!candidate || !canConsider(game)) return;
  const { fen, continuing } = candidate;
  if (fen.split(' ')[1] !== (game.botColor === 'white' ? 'w' : 'b')) return;
  const u = createHash('sha256').update('resign-v1:' + seed + ':' + game.ply)
    .digest().readUIntBE(0, 6) / 2 ** 48;
  if (u < resignationRate(game.clock, fen, continuing) && await check(fen)) return fen;
}

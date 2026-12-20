import { test } from 'node:test';
import assert from 'node:assert/strict';
import { confirmsLoss, reviewOffer } from '../draw.mjs';
import { canConsider, resignationRate, resignationFen } from '../resignation.mjs';

const end = '7k/8/8/8/8/8/8/KQ6 b - - 0 13';
const mid = 'r1bq1rk1/ppp2ppp/2n2n2/4p3/8/2P2N2/PP1P1PPP/R3K2R w KQ - 0 11';
const game = { ply: 25, botColor: 'black', botToMove: true, clock: { initial: 900, increment: 10 },
  state: { wtime: 10000, btime: 10000 } };

test('sampled rates use actual speed, stage and previous own decision', () => {
  const rate = (initial, increment, fen, prior) => resignationRate({ initial, increment }, fen, prior);
  assert.equal(rate(60, 1, mid, false), 454 / 8953);
  assert.equal(rate(120, 1, end, true), 204 / 6635);
  assert.equal(rate(180, 0, mid, true), 724 / 18318);
  assert.equal(rate(300, 3, end, false), 461 / 3911);
  assert.equal(rate(240, 6, mid, false), 406 / 5031);
  assert.equal(rate(900, 10, end, true), 343 / 8739);
});

test('ordinary live human seats only, both clocks safe and offers clear', () => {
  assert.equal(canConsider({ ...game, ply: 20 }), true);
  for (const change of [{ ply: 19 }, { botToMove: false }, { automatic: true }, { arena: true }, { clock: null },
    ...[{ wtime: 9999 }, { btime: 9999 }, { wdraw: true }, { bdraw: true }, { wtakeback: true }, { btakeback: true }]
      .map(s => ({ state: { ...game.state, ...s } }))])
    assert.ok(!canConsider({ ...game, ...change }));
});

test('the same turn can never reroll and only a sampled candidate can use Stockfish', async () => {
  let calls = 0;
  const confirm = async fen => { calls++; assert.equal(fen, end); return true; };
  const candidate = { fen: end, continuing: false };
  assert.equal(await resignationFen(game, 'seed', undefined, confirm), undefined);
  assert.equal(await resignationFen(game, 'seed', { fen: mid }, confirm), undefined);
  assert.equal(calls, 0);
  let yes = 0;
  for (let i = 0; i < 2000; i++) {
    const seed = i.toString(16).padStart(32, '0');
    const choice = await resignationFen(game, seed, candidate, confirm);
    assert.equal(await resignationFen(game, seed, candidate, confirm), choice);
    if (choice) {
      assert.equal(choice, end);
      assert.equal(await resignationFen(game, seed, candidate, async () => false), undefined);
      yes++;
    }
  }
  assert.equal(calls, yes * 2);
  assert.ok(yes > 200 && yes < 300);
});

test('score is from Maia’s turn, rejects compensation, incomplete searches and unavailable workers', async () => {
  for (const fen of [mid, end]) {
    for (const [score, expected] of [[{ cp: -599 }, false], [{ cp: -600 }, true], [{ cp: 1000 }, false],
      [{ mate: -3 }, true], [{ mate: 3 }, false], [{ cp: 0 }, false], [null, false]])
      assert.equal(await confirmsLoss(fen, async () => score), expected);
    assert.equal(await confirmsLoss(fen, async () => { throw Error('offline'); }), false);
  }
  let release;
  const pending = reviewOffer(end, () => new Promise(resolve => { release = resolve; }));
  assert.equal(await confirmsLoss(end, async () => ({ mate: -1 })), false);
  release(null);
  await pending;
  assert.equal(await confirmsLoss(end + '\nquit', async () => ({ mate: -1 })), false);
});

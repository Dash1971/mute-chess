import assert from 'node:assert/strict';
import { test } from 'node:test';
import { accepts, DrawScores, endgame, reviewOffer } from '../draw.mjs';

const fen = '7k/8/8/8/8/8/8/KQ6 w - - 0 1';

test('Mobile Maia phase counts both armies and ignores kings and pawns', async () => {
  assert.equal(endgame('7q/8/8/8/8/8/Q7/K6k w - - 0 1'), true);
  assert.equal(endgame('7q/8/8/8/8/8/QN6/K6k w - - 0 1'), false);
  assert.equal(endgame('r5kr/ppp5/8/8/8/8/PPPPPPPP/RBB1K3 b - - 0 1'), true);
  assert.equal(endgame('r5kr/ppp5/8/8/8/8/PPPPPPPP/RBBNK3 b - - 0 1'), false);
  let calls = 0;
  for (const position of [undefined, fen + '\nquit', '6nq/8/8/8/8/8/QN6/K6k w - - 0 1'])
    assert.equal(await reviewOffer(position, () => { calls++; }), false);
  assert.equal(calls, 0);
});

test('on the human turn UCI scores are from the opponent of Maia for either colour', async () => {
  for (const color of ['w','b']) {
    const position = fen.replace(' w ', ' ' + color + ' ');
    for (const [score, yes] of [[{ cp: -30 }, true], [{ cp: -31 }, false], [{ cp: 250 }, true],
      [{ cp: 0 }, true], [{ mate: 2, cp: -999 }, true], [{ mate: -2, cp: 999 }, false],
      [{ mate: 0 }, false], [null, false]]) {
      assert.equal(await reviewOffer(position, async received => {
        assert.equal(received, position);
        return score;
      }), yes);
    }
  }
});

test('prefer the last complete exact MultiPV pair, with a single-line fallback', () => {
  const scores = new DrawScores();
  const add = (depth, rank, score) =>
    scores.add('info depth ' + depth + ' seldepth 6 multipv ' + rank + ' score ' + score + ' nodes 20 pv a1a2');
  add(2, 1, 'cp 100 lowerbound');
  assert.equal(accepts(scores.result()), false);
  add(3, 1, 'cp 30');
  assert.deepEqual(scores.result(), { cp: 30 });
  add(3, 2, 'cp -30');
  add(4, 1, 'cp -40');
  assert.deepEqual(scores.result(), { cp: 30 });
  add(5, 2, 'cp -20');
  add(5, 1, 'mate 3');
  assert.deepEqual(scores.result(), { mate: 3 });
});

test('an unavailable or busy evaluator declines without keeping a slot', async () => {
  assert.equal(await reviewOffer(fen, () => { throw Error('offline'); }), false);
  let done;
  const first = reviewOffer(fen, () => new Promise(resolve => { done = resolve; }));
  assert.equal(await reviewOffer(fen, () => ({ cp: 2 })), false);
  done({ cp: 10 });
  assert.equal(await first, true);
  assert.equal(await reviewOffer(fen, () => ({ cp: 2 })), true);
});

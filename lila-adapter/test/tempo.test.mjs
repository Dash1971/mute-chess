import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { loadRoster } from '../roster.mjs';
import { Tempo, delay } from '../tempo.mjs';
import { freeze, freezeForHuman, freezeArena, freezeAutomatic, arenaProduction, automaticProduction,
  effectivePolicy, versionFor, TIMING_VERSION, TEMPO_VERSION, NO_WAIT_VERSION } from '../policy.mjs';
import { admissionTiming, timingDraws, planTurn, needsTempo, remainingMs, waitForSubmission } from '../turn-timing.mjs';

const read = path => readFileSync(new URL(path, import.meta.url));
const table = new Tempo(JSON.parse(read('../tempo.json')));
const roster = JSON.parse(read('../roster.json'));
const bot = roster.find(b => b.personality.humanTiming);
const instant = roster.find(b => !b.personality.humanTiming);
const seed = 'b0'.repeat(16);
const game = { ply: 34, botColor: 'white', clock: { initial: 60, increment: 1, turnStartMs: 39000 },
  state: { wtime: 38750, btime: 1200 } };
const features = { material: 16, entropy: 2.24, legal: 28 };

test('matches the pinned sampler and all 1,608 shared reference vectors', () => {
  assert.equal(createHash('sha256').update(read('../tempo.mjs')).digest('hex'),
    'dbbcc19c0ecf4eb4c9d0d4cedbc7e78e3074efb9702be882f33eb6e005d0821a');
  const vectors = JSON.parse(read('./fixtures/tempo-v1.json'));
  assert.equal(vectors.length, 1608);
  for (const [input, expected, extra] of vectors) {
    const actual = table.target(input);
    assert.ok(Math.abs(actual - expected) < 1e-7);
    assert.ok(Math.abs(delay(actual, .095067) - extra) < 1e-7);
  }
});

test('admission selects Tempo, while prior frozen seats retain their identity and move seeds', () => {
  assert.equal(admissionTiming(), TEMPO_VERSION);
  assert.equal(admissionTiming('v4'), TIMING_VERSION);
  assert.throws(() => admissionTiming('unknown'));
  for (const make of [v => freeze(bot, v), v => freezeForHuman(bot, 1737, v),
    v => automaticProduction(freezeAutomatic(bot, v)), v => arenaProduction(freezeArena(bot, false, 1450, v))]) {
    const old = { ...make(admissionTiming('v4')), samplingSeed: seed };
    const next = { ...make(admissionTiming()), samplingSeed: seed };
    assert.notEqual(old.version, next.version);
    assert.equal(next.timingVersion, 'tempo-v1');
    for (const ply of [0, 1, 2, 34, 141])
      assert.deepEqual(effectivePolicy(next, ply, roster), effectivePolicy(old, ply, roster));
    assert.throws(() => effectivePolicy({ ...old, timingVersion: TEMPO_VERSION }, 2, roster));
    assert.ok(planTurn(game, old, undefined, 50).waitMs <= 38700 * .05 - 250);
  }
});

test('frozen draws survive recovery, vary by seat, turn and five-move block', () => {
  const a = timingDraws(seed, 2), b = timingDraws(seed, 10), c = timingDraws(seed, 12);
  assert.equal(a.game, c.game);
  assert.equal(a.block, b.block);
  assert.notEqual(b.block, c.block);
  assert.notEqual(a.u, b.u);
  assert.notEqual(a.game, timingDraws('ab'.repeat(16), 2).game);
  assert.equal(timingDraws(seed, 3).block, timingDraws(seed, 11).block);
  assert.notEqual(timingDraws(seed, 11).block, timingDraws(seed, 13).block);
  const policy = { ...freezeForHuman(bot, 1750, TEMPO_VERSION), samplingSeed: seed };
  const initial = planTurn(game, policy, features, 95);
  const retry = planTurn({ ...game, state: { wtime: 38550 } }, JSON.parse(JSON.stringify(policy)), features, 95);
  assert.equal(initial.targetMs, retry.targetMs);
  assert.equal(retry.waitMs, Math.max(0, initial.waitMs - 200));
  assert.equal(planTurn(game, policy, features, 900000).waitMs, 0);
});

test('9,500 Tempo bots use their persistent speed and 500 skip waits across every admission path', async () => {
  const bots = new Map((await loadRoster()).map(b => [b.id, b]));
  const noWait = new Set(JSON.parse(read('../tempo-no-wait.json')));
  assert.equal(bots.size, 10000);
  let timed = 0;
  for (const b of bots.values()) {
    const policy = freeze(b, admissionTiming());
    assert.equal(policy.humanTiming, !noWait.has(b.id));
    if (policy.humanTiming) timed++;
    assert.equal(policy.timingStyle, b.personality.timingStyle);
    effectivePolicy(policy, 3, bots);
  }
  assert.equal(timed, 9500);
  for (const id of ['wintermute', 'catalog-00445', 'catalog-00446', 'pixel-moth']) {
    const b = bots.get(id);
    const active = !noWait.has(id);
    const automatic = freezeAutomatic(b, TEMPO_VERSION);
    const arena = freezeArena(b, true, 1600, TEMPO_VERSION);
    assert.equal(automatic.addedHumanWait, active);
    assert.equal(arena.addedHumanWait, active);
    assert.throws(() => automaticProduction({ ...automatic, addedHumanWait: !active }));
    assert.throws(() => arenaProduction({ ...arena, addedHumanWait: !active }));
    for (const [seat, flags] of [
      [freeze(b, TEMPO_VERSION), {}], [freezeForHuman(b, 1840, TEMPO_VERSION), {}],
      [automaticProduction(automatic), { automatic: true }], [arenaProduction(arena), { arena: true }],
      [arenaProduction(freezeArena(b, false, undefined, TEMPO_VERSION)), { arena: true }],
    ]) {
      effectivePolicy(seat, 34, bots);
      assert.equal(seat.timingVersion, active ? TEMPO_VERSION : NO_WAIT_VERSION);
      assert.equal(needsTempo(game, seat), true, 'worker position features stay available for resignations');
      assert.throws(() => effectivePolicy({ ...seat, humanTiming: !active }, 34, bots));
      if (!active) for (const initial of [60, 300, 900]) {
        const turn = { ...game, ...flags, clock: { ...game.clock, initial } };
        assert.deepEqual(planTurn(turn, seat, undefined, 15), { targetMs: 0, waitMs: 0 });
      }
    }
  }
  const strongest = bots.get('wintermute');
  const now = freeze(strongest, TEMPO_VERSION);
  const before = { ...now, humanTiming: true, timingVersion: TEMPO_VERSION, version: versionFor(strongest, TEMPO_VERSION) };
  assert.notEqual(now.version, before.version);
  assert.deepEqual(effectivePolicy(before, 34, bots), effectivePolicy(now, 34, bots));
  assert.equal(needsTempo(game, before), true);
  assert.throws(() => effectivePolicy({ ...before, humanTiming: false }, 34, bots));
});

test('legacy timing and the five Tempo speed assignments remain independent', async () => {
  const bots = new Map((await loadRoster()).map(b => [b.id, b]));
  const old = freeze(instant, TIMING_VERSION);
  assert.equal(old.humanTiming, false);
  assert.equal(planTurn(game, old, undefined, 0).waitMs, 0);
  const direct = freeze(instant, TEMPO_VERSION);
  assert.throws(() => effectivePolicy({ ...direct, humanTiming: false }, 3, bots));
  for (const policy of [direct, freezeForHuman(instant, 1600, TEMPO_VERSION),
    automaticProduction(freezeAutomatic(instant, TEMPO_VERSION)),
    arenaProduction(freezeArena(instant, true, 1640, TEMPO_VERSION))]) {
    assert.equal(needsTempo(game, policy), true);
    assert.equal(policy.humanTiming, true);
    assert.ok(planTurn(game, { ...policy, samplingSeed: seed }, features, 0).targetMs > 0);
    for (const ply of [0, 1])
      assert.deepEqual(planTurn({ ...game, ply }, policy, undefined, 0), { targetMs: 0, waitMs: 0 });
  }
});

test('all five speeds use exact start clock and count polling, queue, inference and submission once', () => {
  const policy = { ...freeze(bot, TEMPO_VERSION), samplingSeed: seed };
  assert.equal(remainingMs({ ...game, botColor: 'black' }), 1200);
  let long = false;
  for (const style of ['very-fast','fast','normal','slow','very-slow'])
    for (const [base, inc] of [[60,0],[60,1],[120,1],[180,2],[300,3],[440,1],[600,5],[900,10],[117,8],[1800,20]])
      for (const legal of [1, 28]) {
        const left = base + inc, clock = { initial: base, increment: inc, turnStartMs: left * 1000 };
        const turn = { ...game, clock, state: { wtime: left * 1000 - 250 } };
        const input = { ...features, legal };
        const expected = table.target({ base, inc, left, ply: game.ply, style, ...input, ...timingDraws(seed, game.ply) });
        const { targetMs, waitMs } = planTurn(turn, { ...policy, timingStyle: style }, input, 95);
        assert.equal(targetMs, Math.round(expected * 1000));
        assert.ok(Math.abs(waitMs - Math.max(0, expected * 1000 - 395)) <= 1);
        long ||= waitMs > 9000;
      }
  assert.ok(long);
});

test('near expiry there is no v4 cap, reserve or credit for a future increment', async () => {
  const policy = { ...freeze(bot, TEMPO_VERSION), timingStyle: 'very-slow' };
  const low = { ...game, clock: { initial: 60, increment: 1, turnStartMs: 80 }, state: { wtime: 80 } };
  const { waitMs } = planTurn(low, { ...policy, samplingSeed: seed }, features, 1);
  assert.ok(waitMs > 80);
  const abort = new AbortController();
  assert.equal(await waitForSubmission(waitMs, performance.now() + 5, abort.signal), false);
  assert.equal(await waitForSubmission(0, performance.now() - 1, abort.signal), false);
  assert.equal(await waitForSubmission(0, Infinity, abort.signal), true);
  const sleeping = waitForSubmission(30000, Infinity, abort.signal);
  abort.abort();
  assert.equal(await sleeping, false);
});

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { freeze, freezeForHuman, freezeAutomatic, automaticProduction, automaticTargetTime,
  freezeArena, arenaProduction, arenaTargetTime, effectivePolicy, targetTime,
  targetTimeForPolicy, TIMING_VERSION } from '../policy.mjs';
import { freezeStudy, studyPolicy } from '../study-policy.mjs';
import { TIMING_STYLES } from '../personality.mjs';

const roster = JSON.parse(readFileSync(new URL('../roster.json', import.meta.url)));
const captured = JSON.parse(readFileSync(new URL('./fixtures/frozen-timing-v3.json', import.meta.url)));
const v2 = JSON.parse(readFileSync(new URL('./fixtures/frozen-v2-static-bishop.json', import.meta.url)));
const v4 = 'lognormal-lichess-controls-personality-v4';

function sample(fn, draws = [1, 0, .5]) {
  let index = 0;
  const result = fn(() => {
    assert.ok(index < draws.length, 'unexpected random draw');
    return draws[index++];
  });
  assert.equal(index, draws.length);
  return result;
}
const policy = timingStyle => ({ timingVersion: TIMING_VERSION, humanTiming: true, timingStyle });

// Independent fixed targets from Mobile Maia #290: the same unscaled sample is
// 1649 ms, bullet is 824 ms, and blitz is 1237 ms. No expected value calls the tier selector.
for (const [baseSeconds, incrementSeconds, expected] of [
  [60, 0, 824], [60, 1, 824], [60, 2, 824], [90, 0, 824], [120, 0, 824], [120, 1, 824],
  [179, 0, 824], [180, 0, 1237], [181, 0, 1237],
  [139, 1, 824], [140, 1, 1237], [141, 1, 1237],
  [120, 2, 1237], [180, 2, 1237], [300, 0, 1237], [300, 3, 1237], [420, 1, 1237],
  [479, 0, 1237], [480, 0, 1649], [481, 0, 1649],
  [439, 1, 1237], [440, 1, 1649], [441, 1, 1649],
  [420, 2, 1649], [450, 0, 1237], [450, 1, 1649],
  [600, 0, 1649], [600, 5, 1649], [900, 10, 1649], [1800, 20, 1649], [null, 0, 1649],
]) {
  test(`new timing follows Lichess ranges at ${baseSeconds}+${incrementSeconds}`, () => {
    const clock = { baseSeconds, incrementSeconds };
    assert.equal(sample(r => targetTime(clock, r)), expected);
    assert.equal(sample(r => targetTimeForPolicy(policy('normal'), clock, r)), expected);
    // Remaining time must not change the category.
    assert.equal(sample(r => targetTimeForPolicy(policy('normal'), { ...clock, remainingMs: 1000 }, r)), expected);
  });
}

test('scaling keeps rare-pause threshold, caps and millisecond rounding', () => {
  for (const [clock, low, noPause, pause, longest] of [
    [{ baseSeconds: 120, incrementSeconds: 1 }, 275, 2250, 3000, 3000],
    [{ baseSeconds: 300, incrementSeconds: 3 }, 413, 3375, 4500, 4500],
    [{ baseSeconds: 900, incrementSeconds: 10 }, 550, 4500, 6000, 9000],
  ]) {
    for (const [draws, expected] of [
      [[0, .5, .5], low], [[0, 0, .06], noPause],
      [[0, 0, .059999, 0], pause], [[0, 0, 0, .999999999], longest],
    ]) assert.equal(sample(r => targetTime(clock, r), draws), expected);
  }
});

test('all five personality styles use the same range for scaling and their final cap', () => {
  for (const [baseSeconds, incrementSeconds, cap] of [
    [60, 1, 3000], [120, 1, 3000], [120, 2, 4500], [300, 3, 4500], [440, 1, 9000],
  ]) for (const [style, multiplier] of Object.entries({ 'very-fast': .45, fast: .7, normal: 1, slow: 1.3, 'very-slow': 1.6 })) {
    assert.equal(sample(r => targetTimeForPolicy(policy(style), { baseSeconds, incrementSeconds }, r),
      [0, 0, 0, .999999999]), Math.min(cap, Math.round(cap * multiplier)), `${style} ${baseSeconds}+${incrementSeconds}`);
  }
});

test('timing off consumes no randomness for either personality policy generation', () => {
  for (const timingVersion of [v4, 'lognormal-mobile-controls-personality-v3']) {
    assert.equal(targetTimeForPolicy({ ...policy('normal'), timingVersion, humanTiming: false },
      { baseSeconds: 120, incrementSeconds: 1 }, () => { throw Error('Unexpected draw'); }), 0);
  }
});

test('new automatic and Arena wrappers apply ranges without changing a timing-off personality', () => {
  const bot = roster.find(b => !b.personality.humanTiming);
  const automatic = freezeAutomatic(bot), arena = freezeArena(bot, true, 1737);
  const before = JSON.stringify({ automatic, arena });
  for (const [clock, cap] of [
    [{ baseSeconds: 120, incrementSeconds: 1 }, 3000], [{ baseSeconds: 300, incrementSeconds: 3 }, 4500],
  ]) {
    const expected = Math.min(cap, Math.round(cap * TIMING_STYLES[bot.personality.timingStyle]));
    assert.equal(sample(r => automaticTargetTime(automatic, clock, r), [0, 0, 0, .999999999]), expected);
    assert.equal(sample(r => arenaTargetTime(arena, clock, r), [0, 0, 0, .999999999]), expected);
  }
  assert.equal(automaticProduction(automatic).humanTiming, false);
  assert.equal(arenaProduction(arena).humanTiming, false);
  assert.equal(JSON.stringify({ automatic, arena }), before);
});

test('captured v2/v3 games retain hashes, inference requests, delays and wrapper contents', () => {
  assert.equal(captured.policySha256, '51d9cc3cc0f5694815fc2601a771a9d1da54736f5724e6958e7aaff60d81f4d8');
  const before = JSON.stringify(captured);
  for (const [name, snapshot] of Object.entries(captured.snapshots)) {
    const actual = name === 'study' ? studyPolicy(snapshot, 'compat_418', 30, roster) :
      effectivePolicy(snapshot.production ?? snapshot, 30, roster);
    assert.deepEqual(actual, captured.effective[name], name);
  }
  for (const row of captured.timingCases) {
    const { clock, draws } = row;
    assert.equal(sample(r => targetTimeForPolicy(v2, clock, r), draws), row.v2);
    assert.equal(sample(r => targetTimeForPolicy(captured.snapshots.direct, clock, r), draws), row.direct);
    assert.equal(sample(r => targetTimeForPolicy(captured.snapshots.human, clock, r), draws), row.human);
    assert.equal(sample(r => automaticTargetTime(captured.snapshots.automatic, clock, r), draws), row.automatic);
    assert.equal(sample(r => arenaTargetTime(captured.snapshots.arena, clock, r), draws), row.arena);
  }
  assert.equal(JSON.stringify(captured), before);
});

test('only new policies change timing identity; all move-sampling inputs stay unchanged', () => {
  const bot = roster.find(b => b.id === captured.snapshots.direct.bot);
  const snapshots = { direct: freeze(bot), human: freezeForHuman(bot, 1737), automatic: freezeAutomatic(bot),
    arena: freezeArena(bot, true, 1737), study: freezeStudy(bot, 'compat_418') };
  for (const [name, snapshot] of Object.entries(snapshots)) {
    const production = snapshot.production ?? snapshot;
    const previous = captured.snapshots[name].production ?? captured.snapshots[name];
    assert.equal(production.timingVersion, v4);
    assert.notEqual(production.version, previous.version);
    production.samplingSeed = previous.samplingSeed;
    const { version, timingVersion, ...settings } = production;
    const { version: oldVersion, timingVersion: oldTiming, ...oldSettings } = previous;
    assert.deepEqual(settings, oldSettings, name);
    const actual = name === 'study' ? studyPolicy(snapshot, 'compat_418', 30, roster) : effectivePolicy(production, 30, roster);
    assert.deepEqual(actual, captured.effective[name], name);
  }
  for (const [clock, expected] of [
    [{ baseSeconds: 120, incrementSeconds: 1 }, 1071], [{ baseSeconds: 300, incrementSeconds: 3 }, 1608],
  ]) {
    assert.equal(sample(r => targetTimeForPolicy(snapshots.direct, clock, r)), expected);
    assert.equal(sample(r => targetTimeForPolicy(snapshots.human, clock, r)), expected);
    assert.equal(sample(r => automaticTargetTime(snapshots.automatic, clock, r)), expected);
    assert.equal(sample(r => arenaTargetTime(snapshots.arena, clock, r)), expected);
  }
  assert.equal(automaticProduction(snapshots.automatic).timingVersion, v4);
  assert.equal(arenaProduction(snapshots.arena).timingVersion, v4);
});

test('editing a frozen timing version without its matching hash is rejected', () => {
  for (const snapshot of [captured.snapshots.direct, captured.snapshots.human]) {
    assert.throws(() => effectivePolicy({ ...snapshot, timingVersion: v4 }, 30, roster), /unavailable/);
  }
  const fresh = freezeForHuman(roster.find(b => b.id === captured.snapshots.direct.bot), 1737);
  for (const timingVersion of ['lognormal-mobile-controls-personality-v3', 'unknown']) {
    assert.throws(() => effectivePolicy({ ...fresh, timingVersion }, 30, roster), /unavailable/);
  }
});

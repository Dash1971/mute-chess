import { setTimeout as sleep } from 'node:timers/promises';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { TEMPO_VERSION, NO_WAIT_VERSION, TIMING_VERSION, addedWait, targetTimeForPolicy } from './policy.mjs';
import { Tempo, delay } from './tempo.mjs';

// Open Human Timing a46bbb13553588ed773b95ad7753d95ec8152a51 (AGPL-3.0-only).
const bytes = readFileSync(new URL('./tempo.json', import.meta.url));
if (createHash('sha256').update(bytes).digest('hex') !==
    '2250790d32fd9541f84f3a650348181817a1d451822b7af27c4ae1e20091966f')
  throw Error('Tempo table mismatch');
const tempo = new Tempo(JSON.parse(bytes));

export function admissionTiming(setting = TEMPO_VERSION) {
  if (setting === 'v4') return TIMING_VERSION;
  if (setting === TEMPO_VERSION) return TEMPO_VERSION;
  throw Error('Invalid MAIA_TIMING');
}

// Each side has its own frozen seed. Domain separation keeps these draws
// reproducible without consuming or changing the move sampler's random stream.
export function timingDraws(seed, ply) {
  const draw = label => createHash('sha256').update('tempo-v1:' + seed + ':' + label)
    .digest().readUIntBE(0, 6) / 2 ** 48;
  return { game: draw('game'), block: draw('block:' + Math.floor((ply - 2) / 10)), u: draw('turn:' + ply) };
}

export function isTempo(policy) {
  return policy.timingVersion === TEMPO_VERSION || policy.timingVersion === NO_WAIT_VERSION;
}

// The worker also returns resignation candidates with its position features.
// Keep those available for both groups. Only planTurn decides whether to wait.
export function needsTempo(game, policy) {
  return isTempo(policy) && game.ply >= 2;
}

export function remainingMs(game) {
  return game.botColor === 'white' ? game.state.wtime : game.state.btime;
}

export function planTurn(game, policy, features, elapsedMs) {
  if (policy.timingVersion === NO_WAIT_VERSION) return { targetMs: 0, waitMs: 0 };
  const remaining = remainingMs(game);
  const base = game.clock?.initial, inc = game.clock?.increment ?? 0;
  if (policy.timingVersion !== TEMPO_VERSION) {
    const timed = game.arena || game.automatic ? { ...policy, humanTiming: true } : policy;
    const targetMs = targetTimeForPolicy(timed, { baseSeconds: base ?? null, incrementSeconds: inc });
    return { targetMs, waitMs: addedWait(targetMs, elapsedMs, (remaining ?? 60000) - elapsedMs) };
  }
  if (!needsTempo(game, policy)) return { targetMs: 0, waitMs: 0 };

  const start = game.clock.turnStartMs;
  const { legal, entropy, material } = features;
  const target = tempo.target({ base, inc, left: start / 1000, ply: game.ply,
    legal, entropy, material, style: policy.timingStyle, ...timingDraws(policy.samplingSeed, game.ply) });
  // The running clock already includes time before this poll (including retries).
  // elapsedMs covers queueing and inference since the poll. Allow 50 ms for submission.
  const spent = Math.max(0, start - remaining) + elapsedMs;
  const waitMs = Math.ceil(delay(target, spent / 1000) * 1000);
  return { targetMs: Math.round(target * 1000), waitMs };
}

// Don't keep an inference slot or submit a move after a canceled or expired turn.
// An elapsed deadline never awards an increment or declares a result here.
export async function waitForSubmission(waitMs, deadline, signal) {
  const left = deadline - performance.now();
  if (signal.aborted || left <= 0) return false;
  if (waitMs > 0) {
    try {
      await sleep(Math.min(waitMs, left), undefined, { signal });
    } catch (error) {
      if (signal.aborted) return false;
      throw error;
    }
  }
  return waitMs < left && !signal.aborted && performance.now() < deadline;
}

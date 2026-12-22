import { randomBytes, randomInt, createHash } from 'node:crypto';
import { MODEL_SHA256 } from './maia.mjs';
import { AdapterError } from './nostr-auth.mjs';
import { TIMING_STYLES, validatePersonality } from './personality.mjs';
import { tempoHumanTiming } from './roster.mjs';

export const LEGACY_TIMING_VERSION = 'lognormal-mobile-controls-clock-cap-v2';
export const PREVIOUS_TIMING_VERSION = 'lognormal-mobile-controls-personality-v3';
// Study snapshots and the rollback option still use the frozen v4 policy.
export const TEMPO_VERSION = 'tempo-v1';
// Distinct snapshot hash so old games with the same bot keep their original waits.
export const NO_WAIT_VERSION = 'tempo-v1-no-wait';
export const TIMING_VERSION = 'lognormal-lichess-controls-personality-v4';
export const HUMAN_OPPONENT_CONDITIONING = 'human-speed-rating-v1';
export const AUTOMATIC_POLICY_VERSION = 'public-bot-human-timing-v1';

// Legacy automatic and Arena games always added a wait. Tempo follows each seat.
const addsWait = production => production?.timingVersion !== NO_WAIT_VERSION;
export function freezeAutomatic(bot, timingVersion = TIMING_VERSION) {
  const production = { ...freeze(bot, timingVersion), rated: true };
  return { version: AUTOMATIC_POLICY_VERSION, addedHumanWait: addsWait(production), rated: true, production };
}
export function automaticProduction(policy) {
  if (policy?.version !== AUTOMATIC_POLICY_VERSION || policy.addedHumanWait !== addsWait(policy.production) || policy.rated !== true)
    throw new AdapterError(503, 'Automatic game policy unavailable');
  return policy.production;
}
export function automaticTargetTime(policy, clock, random) {
  const production = automaticProduction(policy);
  // Validation of this untouched snapshot happens through effectivePolicy.
  return targetTimeForPolicy({ ...production, humanTiming: true }, clock, random);
}

export const ARENA_POLICY_VERSION = 'arena-human-timing-v1';
export function freezeArena(bot, rated, opponentRating, timingVersion = TIMING_VERSION) {
  if (typeof rated !== 'boolean') throw new AdapterError(400, 'Invalid Arena mode');
  const production = opponentRating === undefined ? freeze(bot, timingVersion) : freezeForHuman(bot, opponentRating, timingVersion);
  return { version: ARENA_POLICY_VERSION, addedHumanWait: addsWait(production), rated,
    production: { ...production, rated } };
}
export function arenaProduction(policy) {
  if (policy?.version !== ARENA_POLICY_VERSION || policy.addedHumanWait !== addsWait(policy.production) ||
      typeof policy.rated !== 'boolean' || policy.production?.rated !== policy.rated)
    throw new AdapterError(503, 'Arena policy unavailable');
  return policy.production;
}
export function arenaTargetTime(policy, clock, random) {
  return targetTimeForPolicy({ ...arenaProduction(policy), humanTiming: true }, clock, random);
}

function humanVersionFor(bot, opponentElo, timingVersion = TIMING_VERSION) {
  return 'maia79-lila-v4-' + createHash('sha256').update(JSON.stringify({
    botVersion: versionFor(bot, timingVersion), conditioning: HUMAN_OPPONENT_CONDITIONING, opponentElo,
  })).digest('hex').slice(0, 16);
}

// The native admission service supplies the human's matching-speed rating.
// Anonymous players retain freeze(bot), matching the bot's self input.
// Never round native ratings.
export function freezeForHuman(bot, opponentRating, timingVersion = TIMING_VERSION) {
  if (!Number.isSafeInteger(opponentRating) || opponentRating <= 0)
    throw new AdapterError(400, 'A positive integer opponent rating is required');
  const opponentElo = Math.max(600, Math.min(2600, opponentRating));
  const frozen = freeze(bot, timingVersion);
  return { ...frozen, version: humanVersionFor(bot, opponentElo, frozen.timingVersion), opponentElo,
    opponentConditioning: HUMAN_OPPONENT_CONDITIONING,
    calibration: 'human-opponent-conditioning-unvalidated' };
}

function legacyVersionFor(bot) {
  const { personality, ...legacyBot } = bot;
  return 'maia79-lila-v2-' + createHash('sha256').update(JSON.stringify({ bot: legacyBot, model: MODEL_SHA256,
    sampler: 'softmax-categorical-numpy-pcg64-inclusive-nucleus-v1', timing: LEGACY_TIMING_VERSION })).digest('hex').slice(0, 16);
}
// The hash includes timing; retain the same schema and exact hashes for old games.
export function versionFor(bot, timingVersion = TIMING_VERSION) {
  if (!bot.personality) return legacyVersionFor(bot);
  validatePersonality(bot.personality);
  return 'maia79-lila-v3-' + createHash('sha256').update(JSON.stringify({ bot, model: MODEL_SHA256,
    sampler: 'softmax-categorical-numpy-pcg64-inclusive-nucleus-v1', timing: timingVersion })).digest('hex').slice(0, 16);
}
function humanTiming(personality, timingVersion) {
  if (timingVersion === NO_WAIT_VERSION) return false;
  return timingVersion === TEMPO_VERSION || personality.humanTiming;
}
export function freeze(bot, timingVersion = TIMING_VERSION) {
  const personality = bot.personality && validatePersonality(bot.personality);
  if (timingVersion === TEMPO_VERSION && !tempoHumanTiming(bot.id)) timingVersion = NO_WAIT_VERSION;
  return { version: versionFor(bot, timingVersion), bot: bot.id, name: bot.name, modelSha256: MODEL_SHA256,
    encoderRevision: 'CSSLab-1e13597c-numpy-history-v1', selfElo: bot.conditioning_self,
    opponentElo: bot.conditioning_opponent, history: personality ? personality.history : randomInt(2) === 1,
    historyMixture: personality ? 'fixed per bot' : '50/50 frozen per game', profile: bot.sampling_profile,
    openingFullMoves: bot.opening.full_moves ?? 0, temperature: bot.temperature_after_opening,
    topP: bot.top_p_after_opening, timingVersion: personality ? timingVersion : LEGACY_TIMING_VERSION,
    ...(personality ? { humanTiming: humanTiming(personality, timingVersion), timingStyle: personality.timingStyle } : {}),
    samplingSeed: randomBytes(16).toString('hex'), rated: false,
    calibration: bot.rating_assignment ? 'research-seeded-policy-reference-v1' :
      (bot.conditioning_self >= 2200 ? 'experimental-unvalidated' : 'unvalidated-provisional') };
}
export function effectivePolicy(policy, ply, roster) {
  const bot = roster instanceof Map ? roster.get(policy.bot) : roster.find(bot => bot.id === policy.bot);
  const legacy = bot && policy.version === legacyVersionFor(bot) && policy.timingVersion === LEGACY_TIMING_VERSION;
  const human = bot && policy.opponentConditioning === HUMAN_OPPONENT_CONDITIONING &&
    Number.isInteger(policy.opponentElo) && policy.opponentElo >= 600 && policy.opponentElo <= 2600 &&
    policy.version === humanVersionFor(bot, policy.opponentElo, policy.timingVersion);
  const personalityTiming = [TEMPO_VERSION, TIMING_VERSION, PREVIOUS_TIMING_VERSION].includes(policy.timingVersion) ||
    (policy.timingVersion === NO_WAIT_VERSION && !tempoHumanTiming(policy.bot));
  const current = bot?.personality && (policy.version === versionFor(bot, policy.timingVersion) || human) && personalityTiming &&
    policy.history === bot.personality.history && policy.humanTiming === humanTiming(bot.personality, policy.timingVersion) &&
    policy.timingStyle === bot.personality.timingStyle;
  const legacyHuman = human && !bot.personality && policy.timingVersion === LEGACY_TIMING_VERSION;
  if (!bot || (!legacy && !current && !legacyHuman) || policy.modelSha256 !== MODEL_SHA256 ||
      policy.selfElo !== bot.conditioning_self || (!human && policy.opponentElo !== bot.conditioning_opponent) ||
      typeof policy.history !== 'boolean' || !/^[a-f0-9]{32}$/.test(policy.samplingSeed))
    throw new AdapterError(503, 'Frozen policy is unavailable; game must be voided');
  const opening = ply < (bot.opening.full_moves ?? 0) * 2;
  return { selfElo: policy.selfElo, opponentElo: policy.opponentElo, history: policy.history,
    temperature: opening ? 1 : bot.temperature_after_opening, topP: opening ? 1 : bot.top_p_after_opening,
    seed: createHash('sha256').update(policy.samplingSeed + ':' + ply).digest('hex').slice(0, 16) };
}

export function targetTimeForPolicy(policy, clock, random) {
  if (policy.timingVersion === NO_WAIT_VERSION) return 0;
  if (policy.timingVersion === LEGACY_TIMING_VERSION) return sampleTargetTime(legacyTimingTier(clock), random);
  const previous = policy.timingVersion === PREVIOUS_TIMING_VERSION;
  if ((!previous && policy.timingVersion !== TIMING_VERSION) || typeof policy.humanTiming !== 'boolean' ||
      !Object.hasOwn(TIMING_STYLES, policy.timingStyle)) throw new AdapterError(503, 'Timing policy unavailable');
  if (!policy.humanTiming) return 0;
  const tier = previous ? legacyTimingTier(clock) : timingTier(clock);
  // Preserve v3's cap expression as well as its sampler, including partial clocks.
  let cap = TIMING_CAPS[tier];
  if (previous) cap = clock?.baseSeconds === 60 && !clock.incrementSeconds ? 3000 :
    ((clock?.baseSeconds === 120 && clock.incrementSeconds === 1) ||
      (clock?.baseSeconds === 180 && [0, 2].includes(clock.incrementSeconds))) ? 4500 : 9000;
  return Math.min(cap, Math.round(sampleTargetTime(tier, random) * TIMING_STYLES[policy.timingStyle]));
}

const TIMING_CAPS = [3000, 4500, 9000];
function timingTier({ baseSeconds = null, incrementSeconds = 0 } = {}) {
  // Lichess categories use the configured clock, never the remaining time.
  const estimated = baseSeconds === null ? null : baseSeconds + 40 * incrementSeconds;
  return estimated !== null && estimated < 180 ? 0 : estimated !== null && estimated < 480 ? 1 : 2;
}
function legacyTimingTier({ baseSeconds = null, incrementSeconds = 0 } = {}) {
  return baseSeconds === 60 && incrementSeconds === 0 ? 0 :
    ((baseSeconds === 120 && incrementSeconds === 1) ||
      (baseSeconds === 180 && (incrementSeconds === 0 || incrementSeconds === 2))) ? 1 : 2;
}

// Mobile Maia's unchanged distribution; v4 follows Preview #290's control ranges.
export function targetTime(clock, random) {
  return sampleTargetTime(timingTier(clock), random);
}
function sampleTargetTime(tier,
  random = () => randomInt(0x100000000) / 0x100000000) {
  const gaussian = Math.sqrt(-2 * Math.log(Math.max(random(), 0.000001))) * Math.cos(2 * Math.PI * random());
  let seconds = Math.min(4.5, Math.max(0.55, Math.exp(0.50 + gaussian * 0.44)));
  if (random() < 0.06) seconds += 1.5 + random() * 3;
  if (tier === 0) seconds = Math.min(seconds / 2, 3);
  else if (tier === 1) seconds = Math.min(seconds * 0.75, 4.5);
  return Math.round(seconds * 1000);
}
export function addedWait(targetMs, elapsedMs, remainingMs) {
  // Spend at most 5% of the remaining clock on artificial waiting, keeping 250ms.
  return Math.max(0, Math.min(targetMs - elapsedMs, remainingMs * 0.05 - 250));
}

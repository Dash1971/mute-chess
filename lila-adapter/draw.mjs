import { Worker } from 'node:worker_threads';

// Mobile Maia game_controller_commands.dart evaluates on the human's turn.
// UCI scores are relative to the side to move, so Maia is the opposite side
// regardless of colour. Keep this distinct from a White-relative review.
export function accepts(score) {
  if (score?.mate != null) return score.mate > 0;
  return Number.isFinite(score?.cp) && score.cp >= -30;
}

function validFen(fen) {
  if (typeof fen !== 'string' || fen.length > 128 ||
      !/^[prnbqkPRNBQK1-8/]+ [wb] (?:-|[KQkq]+) (?:-|[a-h][36]) \d+ \d+$/.test(fen)) return false;
  return true;
}

export function endgame(fen) {
  if (!validFen(fen)) return false;
  let phase = 0;
  for (const piece of fen.split(' ')[0].toLowerCase())
    phase += ({ q: 4, r: 2, b: 1, n: 1 })[piece] ?? 0;
  return phase <= 8;
}

// Retain the last complete MultiPV pair, falling back to an exact primary
// if there is only one legal reply or no pair completed before the cutoff.
export class DrawScores {
  depth = 0;
  pending = new Map();

  add(line) {
    const info = /^info depth (\d+) .*?multipv ([12]) score (cp|mate) (-?\d+) /.exec(line);
    if (!info || +info[1] < this.depth || +info[1] < 1) return;
    const [, depth, rank, type, value] = info;
    if (+depth !== this.depth || this.pending.has(rank)) this.pending.clear();
    this.depth = +depth;
    if (/bound\b/.test(line) || !/ pv [a-h][1-8][a-h][1-8][qrbn]?( |$)/.test(line)) {
      this.pending.clear();
      return;
    }
    const score = { [type]: +value };
    this.pending.set(rank, score);
    if (rank === '1') {
      this.primary = score;
      this.primaryDepth = +depth;
    }
    if (this.pending.size === 2) this.complete = this.pending.get('1');
  }

  result() { return this.complete ?? this.primary; }
}

async function search(fen, resign) {
  const worker = new Worker(new URL('./draw-worker.mjs', import.meta.url), { workerData: { fen, resign } });
  let timeout;
  try {
    return await new Promise(resolve => {
      timeout = setTimeout(() => resolve(null), resign ? 1200 : 3300);
      worker.once('message', resolve);
      worker.once('error', () => resolve(null));
      worker.once('exit', () => resolve(null));
    });
  } finally {
    clearTimeout(timeout);
    await worker.terminate();
  }
}

// Keep Stockfish off the adapter's polling thread. Bound memory and CPU to
// one search. Declining an unavailable evaluation must never void a game.
let busy = false;
export async function reviewOffer(fen, evaluate = search) {
  return endgame(fen) && review(fen, evaluate, false);
}

// On a resignation check Maia itself is on move. Require a completed
// search and a large disadvantage even with the best defence.
export async function confirmsLoss(fen, evaluate = search) {
  return validFen(fen) && review(fen, evaluate, true);
}

async function review(fen, evaluate, resign) {
  if (busy) return false;
  busy = true;
  try {
    const score = await evaluate(fen, resign);
    if (!resign) return accepts(score);
    return score?.mate != null ? score.mate < 0 : Number.isFinite(score?.cp) && score.cp <= -600;
  } catch {
    return false;
  } finally {
    busy = false;
  }
}

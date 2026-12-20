import { parentPort, workerData } from 'node:worker_threads';
import { existsSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { DrawScores } from './draw.mjs';

// Reuse the pinned local Stockfish 19 assets in the release or development tree.
const { fen, resign } = workerData;
const packaged = new URL('../lila/public/', import.meta.url);
const root = existsSync(packaged) ? packaged : new URL('../sources/lila/public/', import.meta.url);
// A rare check on a running clock should not load the full draw network.
const engineFile = resign ? 'sf_19_smallnet.js' : 'sf_19.js';
const { default: createStockfish } = await import(new URL('npm/stockfish-web/' + engineFile, root));
const engine = await createStockfish();
for (let i = 0; i < 2; i++) {
  const name = engine.getRecommendedNnue(i);
  if (!name) break;
  engine.setNnueBuffer(await readFile(new URL('lifat/nnue/' + name, root)), i);
}
const scores = new DrawScores();
engine.onError = () => parentPort.postMessage(null);
engine.listen = line => {
  if (line === 'readyok') {
    engine.uci('position fen ' + fen);
    engine.uci(resign ? 'go depth 14 movetime 400' : 'go depth 16 movetime 1500');
  } else if (line.startsWith('bestmove ')) {
    const primary = scores.primaryDepth >= 12 && scores.primaryDepth === scores.depth ? scores.primary : null;
    parentPort.postMessage(resign ? primary : scores.result() ?? null);
  } else scores.add(line);
};
engine.uci('setoption name Threads value 1');
engine.uci('setoption name Hash value ' + (resign ? 16 : 64));
if (!resign) engine.uci('setoption name MultiPV value 2');
engine.uci('ucinewgame');
engine.uci('isready');

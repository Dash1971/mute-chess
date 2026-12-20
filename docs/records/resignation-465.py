"""Resignation study #465. Run on a bounded Lichess PGN prefix, see the companion note."""
import collections
import hashlib
import io
import random
import re
import subprocess
import sys
from pathlib import Path

import chess.pgn

path = Path(sys.argv[1])
assert path.stat().st_size == 16777216
print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())
# The last zstd block and game are truncated by design.
data = subprocess.run(["zstd", "-dc", path], capture_output=True, check=False)
games = data.stdout.decode(errors="replace").split('[Event "')[1:-1]
totals = collections.Counter()
rates = collections.defaultdict(lambda: [0, 0])
rng = random.Random(465)
examples = collections.defaultdict(list)
for game in games:
    event = re.match(r'Rated (Bullet|Blitz|Rapid) game"', game)
    if not event or '[WhiteTitle "BOT"]' in game or '[BlackTitle "BOT"]' in game:
        continue
    headers = dict(re.findall(r'^\[(\w+) "([^"]*)"\]', game, re.M))
    clock = re.fullmatch(r"(\d+)\+(\d+)", headers["TimeControl"])
    if not clock or int(clock[1]) < 60 or headers["Termination"] not in ("Normal", "Time forfeit"):
        continue
    record = chess.pgn.read_game(io.StringIO('[Event "' + game))
    moves = [(node.move, node.clock()) for node in record.mainline()]
    if record.errors or not moves or any(t is None for _, t in moves):
        continue
    times = [int(clock[1])] * 2
    board = chess.Board()
    positions = []
    history = [False, False]
    for ply, (move, seconds) in enumerate(moves, 1):
        player = (ply - 1) % 2
        seconds = int(seconds)
        times[player] = seconds
        board.push(move)
        if ply < 20:
            continue
        side = ply % 2
        deficit = sum(value * (len(board.pieces(piece, not board.turn)) - len(board.pieces(piece, board.turn)))
                      for piece, value in enumerate((0, 1, 3, 3, 5, 9)) if piece)
        prior = history[side]
        history[side] = deficit >= 7
        if deficit < 7 or min(times) < 10 or board.is_game_over():
            continue
        phase = (4 * board.queens.bit_count() + 2 * board.rooks.bit_count()
                 + board.bishops.bit_count() + board.knights.bit_count())
        resign = (ply == len(moves) and headers["Termination"] == "Normal"
                  and headers["Result"] == ("0-1" if side == 0 else "1-0"))
        rating = int(headers["BlackElo" if side else "WhiteElo"])
        stage = "end" if phase <= 8 else "mid"
        positions.append((event[1], stage, prior, rating, resign))
        if len(sys.argv) > 2:
            key = (event[1], stage, prior)
            bucket = examples[key]
            bucket.append((rng.random(), board.fen()))
            if len(bucket) > 30:
                bucket.remove(max(bucket))
    totals["games"] += 1
    totals["eligible"] += bool(positions)
    totals["resigned"] += any(p[-1] for p in positions)
    totals["eligible " + event[1]] += bool(positions)
    for speed, phase, prior, rating, resigned in positions:
        for key in (speed + " " + phase, speed + " " + str(prior), phase + " " + str(prior),
                    speed + " " + phase + " " + str(prior), "rating " + str(rating >= 1600)):
            rates[key][0] += resigned
            rates[key][1] += 1
print(totals)
for k, (a, b) in sorted(rates.items()):
    print(k, a, b, round(100 * a / b, 2))
if len(sys.argv) > 2:
    with open(sys.argv[2], "w") as f:
        for key, bucket in sorted(examples.items()):
            for _, fen in sorted(bucket):
                print(*key, fen, file=f)

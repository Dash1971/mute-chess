import unittest
import chess
from maia_worker import resignation_candidate


class ResignationTest(unittest.TestCase):
    def test_continuing_deficit_both_colors(self):
        for mirror in (False, True):
            board = chess.Board('6k1/8/8/8/8/8/1q6/6K1 w - - 0 11')
            if mirror:
                board = board.mirror()
            for uci in (('g8f8', 'b7h1') if mirror else ('g1f1', 'b2h8')):
                board.push_uci(uci)
            self.assertEqual(resignation_candidate(board), {'fen': board.fen(), 'continuing': True})

    def test_capture_crossing_threshold_and_draw_protection(self):
        b = chess.Board('6k1/8/8/8/8/8/1q6/6KR w - - 0 11')
        b.push_uci('g1f1')
        b.push_uci('b2h8')
        self.assertIsNone(resignation_candidate(b))
        b = chess.Board('6k1/8/8/8/8/8/1q6/6KR w - - 0 11')
        b.push_uci('h1h2')
        b.push_uci('b2h2')
        self.assertEqual(resignation_candidate(b), {'fen': b.fen(), 'continuing': False})
        b.halfmove_clock = 99
        self.assertIsNone(resignation_candidate(b))
        self.assertIsNone(resignation_candidate(chess.Board('6k1/8/8/8/8/8/1q6/6K1 w - - 0 10')))

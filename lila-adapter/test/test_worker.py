import json,os,pathlib,unittest
import chess,numpy as np
from maia_worker import Engine,encode,tokenize,MOVE_INDEX,mirror
class WorkerTests(unittest.TestCase):
    def test_deterministic_temperature_and_top_p_zero_endpoints(self):
        class Session:
            def run(self, _, feed):
                logits=np.zeros((1,len(MOVE_INDEX)),np.float32)
                logits[0,MOVE_INDEX['e2e4']]=10
                return logits,np.zeros((1,1)),np.zeros((1,1))
        engine=Engine.__new__(Engine);engine.session=Session()
        for temp,p in ((0,1),(1,0),(0,0),(.3,0)):
            result=engine.predict({'moves':[],'history':False,'selfElo':1600,'opponentElo':1600,
                'temperature':temp,'topP':p,'seed':'001122'})
            self.assertEqual(result['move'],'e2e4')
        for temp,p in ((-1,.5),(.5,-1),(2,1.1)):
            with self.assertRaises(ValueError):
                engine.predict({'moves':[],'history':False,'selfElo':1600,'opponentElo':1600,
                    'temperature':temp,'topP':p})
    def test_tempo_uses_raw_legal_policy_without_changing_move_or_rerunning_inference(self):
        class Session:
            calls = 0
            def run(self, _, feed):
                self.calls += 1
                logits = np.zeros((1,len(MOVE_INDEX)),np.float32)
                logits[0,MOVE_INDEX["e2e4"]] = np.log(19)
                logits[0,MOVE_INDEX["a1a8"]] = 100  # illegal, excluded
                return logits, np.zeros(1), np.zeros(1)
        engine = Engine.__new__(Engine)
        engine.session = Session()
        req = dict(moves=[],history=True,selfElo=1600,opponentElo=1500,seed="deadbeef")
        for temp,top in [(0,1),(1,0),(.5,.8),(1,1)]:
            req.update(temperature=temp,topP=top)
            plain = engine.predict(req)
            timed = engine.predict(dict(req,tempo=True))
            self.assertEqual(plain['move'],timed['move'])
            self.assertNotIn('timing',plain)
            self.assertEqual(timed['timing']['legal'],20)
            self.assertEqual(timed['timing']['material'],24)
            self.assertAlmostEqual(timed['timing']['entropy'],np.log(2)+np.log(19)/2,places=6)
        self.assertEqual(engine.session.calls,8)
        after = engine.predict(dict(req, tempo=True, moves=['e2e4','d7d5','e4d5','d8d5','b1c3','d5d4','g1f3','d4c3']))
        self.assertEqual(after['timing']['material'],23)

    def test_history_and_black_orientation(self):
        b,x=encode(['e2e4','e7e5','g1f3'],True)
        self.assertEqual(x.shape,(1,64,97))
        np.testing.assert_array_equal(x[0,:,:12],tokenize(chess.Board()))
        np.testing.assert_array_equal(x[0,:,-13:-1],tokenize(b))
        self.assertEqual(float(x[0,:,-1].sum()),0)
        _,off=encode(['e2e4','e7e5','g1f3'],False)
        np.testing.assert_array_equal(off[0,:,:12],off[0,:,84:96])
        self.assertEqual(mirror('b2b1q'),'b7b8q')
        with self.assertRaises(ValueError):encode(['e2e5'])
    def test_reference_logits_and_promotion(self):
        engine=Engine(os.environ['MAIA_MODEL'])
        refs=json.loads((pathlib.Path(__file__).resolve().parent/'maia-reference.json').read_text())
        for case in refs:
            b=chess.Board(case['fen']);tokens=np.concatenate([tokenize(b)]*8+[np.zeros((64,1),np.float32)],axis=1)[None]
            out=engine.session.run(None,{'tokens':tokens,'self_elo':np.array([case['selfElo']],np.int64),'opponent_elo':np.array([case['opponentElo']],np.int64)})
            got={m.uci():float(out[0][0,MOVE_INDEX[m.uci() if b.turn else mirror(m.uci())]]) for m in b.legal_moves}
            self.assertEqual(max(got,key=got.get),case['topMove'])
            self.assertLess(max(abs(v-case['logits'][u]) for u,v in got.items()),.001)
        for history in (False,True):
            for temp,top_p in ((0,1),(1,1),(1,.95),(1,.8)):
                r=engine.predict({'moves':['e2e4'],'history':history,'selfElo':1600,'opponentElo':1600,'temperature':temp,'topP':top_p})
                b=chess.Board();b.push_uci('e2e4');self.assertIn(chess.Move.from_uci(r['move']),b.legal_moves)
if __name__=='__main__':unittest.main()

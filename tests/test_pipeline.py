"""Meaningful checks on exposure, relational integrity and published metrics."""
import json,sqlite3,sys,unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from statsbomb import nominal,player_rows
class TacticalTests(unittest.TestCase):
 def test_tactical_score_and_xg(self):
  t=pd.read_csv(ROOT/'data/processed/tactical_events.csv');s=t[t.type=='Shot'];summary=pd.read_csv(ROOT/'data/processed/tactical_summary.csv')
  self.assertTrue(t.event_id.is_unique);self.assertTrue(t.elapsed_minute.is_monotonic_increasing)
  self.assertTrue(s.xg.between(0,1).all())
  self.assertEqual(s[s.shot_outcome=='Goal'].groupby('team').size().to_dict(),{'Arsenal':2,'Leicester City':1})
  self.assertAlmostEqual(s.xg.sum(),summary.xg.sum())
if __name__=='__main__':unittest.main()

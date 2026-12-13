import copy
import json
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'scripts'))
from acquisition_analysis import analyse, ratio, change

ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'fixtures/acquisition-audit.json').read_text(encoding='utf-8'))

class AcquisitionAuditTests(unittest.TestCase):
    def test_observed_totals_reconcile_and_gap_is_not_zero_outcome(self):
        r=analyse(DATA)
        self.assertTrue(r['campaign_reconciliation']['passed'])
        self.assertTrue(all(v['passed'] for v in r['daily_reconciliation'].values()))
        self.assertEqual(r['trailing_days_without_records'],6)
        self.assertEqual({v['code'] for v in r['alerts']},{'ATTRIBUTION_GAP','NO_LINKED_RECORDS_WEEK'})
    def test_incomplete_data_cannot_become_forecast_cac_or_roas(self):
        r=analyse(DATA)
        self.assertEqual(r['paid_ml']['status'],'rejeitado_antes_do_treino')
        self.assertFalse(r['paid_ml']['trained'])
        for key in ('forecast','attributed_cac','attributed_roas'):self.assertIsNone(r[key])
        self.assertGreaterEqual(len(r['paid_ml']['reasons']),4)
    def test_duplicate_dates_are_rejected_not_counted_twice(self):
        d=copy.deepcopy(DATA);d['database_daily'].append(d['database_daily'][0])
        with self.assertRaises(ValueError):analyse(d)
    def test_individual_record_is_rejected_in_daily_input(self):
        d=copy.deepcopy(DATA);d['database_daily'][0]['phone']='synthetic'
        with self.assertRaises(ValueError):analyse(d)
    def test_nonadjacent_periods_rejected(self):
        d=copy.deepcopy(DATA);d['periods']['previous7']['start']='2026-11-14';d['periods']['previous7']['end']='2026-11-20'
        with self.assertRaises(ValueError):analyse(d)
    def test_nonfinite_and_negative_metrics_rejected(self):
        for v in (float('nan'),float('inf'),-1):
            d=copy.deepcopy(DATA);d['periods']['current28']['google_ads']['spend']=v
            with self.assertRaises(ValueError):analyse(d)
    def test_broken_reconciliation_is_visible_and_blocks_eligibility(self):
        d=copy.deepcopy(DATA);d['campaigns'][0]['spend']+=100
        r=analyse(d);self.assertFalse(r['campaign_reconciliation']['passed'])
        self.assertTrue(any('Reconciliação' in s for s in r['paid_ml']['reasons']))
    def test_zero_denominator_has_no_invented_growth(self):
        self.assertIsNone(ratio(1,0));self.assertIsNone(change(1,0))
        self.assertAlmostEqual(change(4880.16,4180.04),16.7491,places=3)

if __name__=='__main__':unittest.main(verbosity=2)

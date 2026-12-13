"""Verificações de cálculos e de ausência de vazamento temporal."""
from pathlib import Path
import sys, unittest, tempfile
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import ml_analysis as ml

class MLTests(unittest.TestCase):
    def test_metrics_and_clusters(self):
        a=np.array([0,0,1,1]); b=np.array([4,4,2,2])
        self.assertAlmostEqual(ml.adjusted_rand(a,b),1.0)
        self.assertAlmostEqual(ml.adjusted_rand(a,np.array([0,1,0,1])),-.5)
        x=np.array([[0.],[1.],[10.],[11.]])
        self.assertAlmostEqual(ml.silhouette(x,a), np.mean([1-1/10.5,1-1/9.5,1-1/9.5,1-1/10.5]))
        x=np.r_[np.zeros((8,2)),np.ones((8,2))*10]
        fit,model=ml.cluster(x,['a','b'],[2],5)
        self.assertEqual(model['k'],2)
        self.assertAlmostEqual(model['silhouette'],1)
    def test_future_values_cannot_change_first_block_predictions(self):
        panel=pd.DataFrame({'date':pd.date_range('2026-01-01',periods=56),'conversations':20+np.arange(56)%7})
        a,model=ml.forecast_backtest(panel,{})
        changed=panel.copy();changed.loc[28:34,'conversations']=999
        b,_=ml.forecast_backtest(changed,{})
        np.testing.assert_allclose(a.ridge.iloc[:7],b.ridge.iloc[:7])
        self.assertFalse(model['future_predictions_published'])
        self.assertTrue(all(r['train_end'] < r['date'] for r in a.to_dict('records')))
    def test_reject_personal_or_invalid_columns(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.csv';p.write_text('date,total,phone_number\n2026-01-01,1,123\n')
            with self.assertRaises(ValueError):ml.read_aggregate(p,['date','total'])
    def test_insufficient_data(self):
        data=pd.DataFrame({'date':pd.date_range('2026-01-01',periods=30),'conversations':10})
        frame,model=ml.forecast_backtest(data,{})
        self.assertEqual(len(frame),0);self.assertEqual(model['status'],'nao_elegivel')
    def test_forecast_gate_and_output(self):
        i=np.arange(98)
        data=pd.DataFrame({'date':pd.date_range('2026-01-01',periods=98),'conversations':10+2*i+3*(i%7)})
        _,model=ml.forecast_backtest(data,{'panel_completeness_verified':True})
        self.assertTrue(model['future_predictions_published'])
        self.assertEqual(len(model['future']),7)
        self.assertTrue(all(r['empirical_low'] <= r['prediction'] <= r['empirical_high'] for r in model['future']))

if __name__=='__main__': unittest.main()

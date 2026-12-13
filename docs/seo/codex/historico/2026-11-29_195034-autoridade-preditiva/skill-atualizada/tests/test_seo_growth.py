import unittest,sys,copy,json,tempfile,csv,io
from pathlib import Path
from datetime import date,timedelta
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import seo_growth as g
S=Path(__file__).resolve().parents[1]
class GrowthTests(unittest.TestCase):
 def setUp(self):self.registry=g.read(S/'assets/mapa-servicos-seo.json')
 def test_medical_terms_not_price(self):
  for text in ['valor de referência da vitamina d','TGO alto','hemograma normal']:
   c=g.classify(text,self.registry);self.assertEqual(c['topic'],'laboratorial');self.assertEqual(c['intent'],'informacional')
  self.assertEqual(g.classify('preço hemograma',self.registry)['intent'],'comercial')
 def test_blood_group_and_unsupported(self):
  for text in ['TGO','tgp exame','hemograma','exame sangue'] :self.assertEqual(g.classify(text,self.registry)['topic'],'laboratorial')
  self.assertEqual(g.classify('mamografia ultrassom caraguatatuba',self.registry)['topic'],'oferta_pendente')
  self.assertEqual(g.classify('raio-x ou tomografia',self.registry)['topic'],'ambiguo')
  self.assertEqual(g.classify('exame MAPA',self.registry)['topic'],'mapa')
  self.assertEqual(g.classify('mapa de caraguatatuba',self.registry)['topic'],'nao_classificado')
 def test_temporal_no_future_leakage(self):
  dates=[date(2026,1,1)+timedelta(days=i) for i in range(100)];y=np.array([30+i*.2+i%7 for i in range(100)])
  pred,_=g.fit_predict(y,dates,70);altered=y.copy();altered[70:]=1000000
  other,_=g.fit_predict(altered,dates,70);np.testing.assert_array_equal(pred,other)
 def test_sparse_series_rejected(self):
  rows=[{'keys':[(date(2026,1,1)+timedelta(days=i)).isoformat()],'clicks':i+1} for i in range(90) if i!=40]
  m,bt=g.forecast(rows,'clicks',{'as_of':'2026-04-01','data_state':'final','daily_complete_verified':True});self.assertEqual(m['status'],'nao_elegivel');self.assertEqual(m['future'],[])
 def test_unverified_and_no_past_forecast(self):
  rows=[{'keys':[(date(2026,1,1)+timedelta(days=i)).isoformat()],'clicks':40+i*4+(i%7)*2} for i in range(100)]
  m,_=g.forecast(rows,'clicks',{'as_of':'2026-04-11','data_state':'all','daily_complete_verified':False});self.assertFalse(m['future']);self.assertIn('Completude',str(m['publication_blockers']))
  m,_=g.forecast(rows,'clicks',{'as_of':'2026-04-11','data_state':'final','daily_complete_verified':True})
  self.assertTrue(all(r['date']>'2026-04-11' for r in m['future']))
 def test_duplicate_and_invalid_count(self):
  data={'ok':True,'siteUrl':'sc-domain:totalquality.med.br','dimensions':['query'],'startDate':'2026-01-01','endDate':'2026-01-28','rows':[{'keys':['hemograma'],'clicks':2,'impressions':1,'ctr':1}]};meta={'property':data['siteUrl'],'as_of':'2026-02-01'}
  with self.assertRaises(ValueError):g.validate_export(data,['query'],meta)
  data['rows'][0]['clicks']=1;data['rows']*=2
  with self.assertRaises(ValueError):g.validate_export(data,['query'],meta)
 def test_csv_formula_escaped(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'data.csv';g.write_csv(p,[{'query':'=LAB()','delta':-3}]);r=list(csv.DictReader(io.StringIO(p.read_text(encoding='utf-8-sig'))))[0];self.assertTrue(r['query'].startswith("'="));self.assertEqual(r['delta'],'-3')
 def test_absent_previous_stays_missing(self):
  meta={'property':'sc-domain:totalquality.med.br','as_of':'2026-03-01'}
  def payload(dim,start,end,rows):return {'ok':True,'siteUrl':meta['property'],'dimensions':[dim],'startDate':start,'endDate':end,'rows':rows,'hasMore':False}
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);g.save(p/'metadata.json',meta);g.save(p/'service-map.json',self.registry)
   g.save(p/'queries-current.json',payload('query','2026-01-29','2026-02-25',[{'keys':['hemograma'],'clicks':1,'impressions':30,'ctr':1/30,'position':5}]))
   g.save(p/'queries-previous.json',payload('query','2026-01-01','2026-01-28',[]));r,_=g.analyze(p);self.assertIsNone(r['opportunities'][0]['previous_impressions']);self.assertEqual(r['opportunities'][0]['observed_pages'],[])
if __name__=='__main__':unittest.main()

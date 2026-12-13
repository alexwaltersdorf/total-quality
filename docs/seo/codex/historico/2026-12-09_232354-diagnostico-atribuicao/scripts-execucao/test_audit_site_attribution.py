import unittest, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'scripts'))
from audit_site_attribution import inspect,read_public

class AuditTests(unittest.TestCase):
    def test_null_guard(self):
        c='function destino(){return null}function enviar(x){try{const u=destino();if(!u||!navigator.sendBeacon)return!1;return navigator.sendBeacon(u,x)}catch{return!1}}'
        self.assertEqual(inspect(c)['status'],'falha_confirmada_no_codigo')
    def test_renamed_and_spaces(self):
        c='function changed () { return null; } function envio(x){const end = changed(); if (!end || !navigator.sendBeacon) return false; return navigator.sendBeacon(end,x)}'
        self.assertEqual(len(inspect(c)['achados']),1)
    def test_no_positive_assumption(self):
        self.assertEqual(inspect('function destino(){return "https://example.org"}')['status'],'nao_verificado_estaticamente')
    def test_unrelated_null(self):
        self.assertEqual(inspect('function a(){return null}function b(){navigator.sendBeacon("/abc",{})}')['achados'],[])
    def test_neighbor_does_not_count(self):
        c='function n(){return null}function a(){const u=n();if(!u||true)return!1;}function b(){return navigator.sendBeacon(u,x)}'
        self.assertEqual(inspect(c)['achados'],[])
    def test_refuse_external_url(self):
        with self.assertRaises(ValueError):read_public('https://example.org/a.js')
    def test_refuse_credentials(self):
        with self.assertRaises(ValueError):read_public('https://user:[email removido]/a.js')

if __name__=='__main__':unittest.main()

"""Fixtures numéricas sintéticas; nunca importar estes valores como medições reais."""
import csv
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('seo_data', ROOT / 'scripts/seo_data.py')
seo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seo)

def sample(**overrides):
    row = dict(run_id='fixture',observacao_id='o1',config_id='synthetic-v1',coletado_em='2026-10-01T09:00:00-03:00',fuso_coleta='America/Sao_Paulo',data_referencia='2026-10-01',fuso_fonte='America/Sao_Paulo',motor='Google',ferramenta='fixture',fonte_tipo='exportacao_ranking',keyword_original='Teste',keyword_normalizada='teste',cluster_servico='laboratorio',pais='BR',cidade_efetiva='Caraguatatuba',coordenadas_efetivas='',metodo_localizacao='fixture',idioma='pt-BR',dispositivo='desktop',canal='organico',profundidade='20',criterio_posicao='primeira_url_dominio',alvo_id='example.test',empresa_id='TQ',unidade_id='',url='https://example.test/',place_id='',posicao='8',status='encontrado',presenca_serp='observada',evidencia_url='',evidencia_arquivo='fixture.csv',evidencia_resumo='Dado sintético de teste',notas='')
    row.update(overrides)
    return row

class Metrics(unittest.TestCase):
    def test_improvement(self):
        self.assertEqual(seo.rank_delta(sample(),sample(posicao='3'))['variacao'],5)
    def test_changed_location_not_comparable(self):
        self.assertIsNone(seo.rank_delta(sample(),sample(cidade_efetiva='São Paulo'))['variacao'])
    def test_error_not_loss(self):
        self.assertIsNone(seo.rank_delta(sample(),sample(status='erro_coleta',posicao='',presenca_serp='nao_medida'))['variacao'])
    def test_absence_not_position(self):
        absent=sample(status='nao_encontrado_ate_limite',posicao='',presenca_serp='nao_observada_na_profundidade')
        self.assertIsNone(seo.rank_delta(sample(),absent)['variacao'])
        with self.assertRaises(ValueError): seo.validate_row(dict(absent,posicao='21'))
    def test_absence_in_denominator(self):
        r=seo.top_rate([sample(),sample(keyword_original='Outro',status='nao_encontrado_ate_limite',posicao='',presenca_serp='nao_observada_na_profundidade')])
        self.assertEqual(r['taxa_media_clusters_pct'],50)
    def test_errors_excluded_show_coverage(self):
        r=seo.top_rate([sample(),sample(keyword_original='Outro',status='erro_coleta',posicao='',presenca_serp='nao_medida')])
        self.assertEqual(r['taxa_media_clusters_pct'],100)
        self.assertEqual(r['clusters']['laboratorio']['cobertura_pct'],50)
    def test_insufficient_depth(self):
        self.assertIsNone(seo.top_rate([sample(posicao='2',profundidade='3')])['taxa_media_clusters_pct'])
    def test_cluster_weight(self):
        rows=[sample(keyword_original=f'Laboratorio {i}') for i in range(4)]
        rows.append(sample(keyword_original='Holter',cluster_servico='holter',posicao='15'))
        self.assertEqual(seo.top_rate(rows)['taxa_media_clusters_pct'],50)
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): seo.top_rate([sample(),sample()])
    def test_mixed_config_rejected(self):
        with self.assertRaises(ValueError): seo.top_rate([sample(),sample(config_id='other')])
    def test_ctr(self):
        self.assertEqual(seo.ctr(5,100),5)
        self.assertIsNone(seo.ctr(0,0))
    def test_zero_previous(self):
        self.assertIsNone(seo.percent_change(0,5))
    def test_invalid_number(self):
        for value in (-1,float('nan'),float('inf'),True):
            with self.assertRaises(ValueError): seo.ctr(value,100)
    def test_no_rank_for_generic_search(self):
        with self.assertRaises(ValueError): seo.validate_row(sample(fonte_tipo='busca_web'))
    def test_gsc_average_not_rank(self):
        with self.assertRaises(ValueError): seo.validate_row(sample(fonte_tipo='gsc'))
    def test_local_requires_unit(self):
        with self.assertRaises(ValueError): seo.validate_row(sample(canal='maps'))
    def test_rank_requires_evidence(self):
        with self.assertRaises(ValueError): seo.validate_row(sample(evidencia_arquivo=''))
    def test_timestamp_requires_offset(self):
        with self.assertRaises(ValueError): seo.validate_row(sample(coletado_em='2026-10-01T09:00:00'))
    def test_empty_template_valid(self):
        self.assertEqual(seo.validate_file(ROOT/'assets/modelo-observacoes.csv'),0)

class Registry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.companies=json.loads((ROOT/'assets/concorrentes.json').read_text(encoding='utf-8'))['empresas']
        with (ROOT/'assets/palavras-chave.csv').open(encoding='utf-8',newline='') as f: cls.keywords=list(csv.DictReader(f))
    def state(self,cid,cluster):
        c=next(x for x in self.companies if x['empresa_id']==cid)
        return next(x for x in c['servicos'] if x['cluster_servico']==cluster)
    def test_ten_and_bellato_alias(self):
        self.assertEqual(len(self.companies),10)
        self.assertEqual(self.companies[0]['aliases'],['https://www.laboratoriobellato.com.br/'])
    def test_originals_exact(self):
        expected=['Laboratorio','Laboratório','Laboratorio Caraguatatuba','Laboratório Caraguatatuba','Tomografia Computadorizada','Raio-x','Ultrassom','Ultrassonografia','USG','Toxicológico','MAPA 24 horas','Holter','Espirometria','Eletroencefalograma','Eletrocardiograma']
        self.assertEqual([k['keyword_original'] for k in self.keywords if k['origem']=='original_alex'],expected)
        self.assertEqual(len([k for k in self.keywords if k['origem']=='extensao_proposta']),10)
    def test_multimagem_unit_source(self):
        s=self.state('C07','tomografia')
        self.assertEqual(s['estado_evidencia'],'oferta_local_publicada')
        self.assertIn('unidade-caraguatatuba',s['fonte_url'])
    def test_hoc_not_tc_or_general_us(self):
        for service in ('tomografia','ultrassonografia','mapa','holter','eletrocardiograma'):
            self.assertEqual(self.state('C10',service)['estado_evidencia'],'pendente')
    def test_uroproct_and_no_extrapolation(self):
        for service in ('mapa','holter','eletrocardiograma'):
            self.assertEqual(self.state('C09',service)['estado_evidencia'],'oferta_local_publicada')
        self.assertEqual(self.state('C09','tomografia')['estado_evidencia'],'pendente')
    def test_oswaldo_network(self):
        for service in ('eletroencefalograma','espirometria','eletrocardiograma'):
            self.assertEqual(self.state('C04',service)['estado_evidencia'],'oferta_rede_local_a_validar')
    def test_no_measured_rank(self):
        for company in self.companies:
            for service in company['servicos']:
                self.assertIsNone(service['posicao'])
                self.assertEqual(service['presenca_serp'],'nao_medida')

if __name__=='__main__': unittest.main()

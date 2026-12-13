"""Validação e cálculos locais; não coleta dados nem faz chamadas de rede."""
import argparse
import csv
import json
import math
from datetime import datetime
from pathlib import Path

STATES = {'encontrado', 'nao_encontrado_ate_limite', 'nao_medido', 'erro_coleta', 'bloqueado'}
CONTEXT = ('config_id', 'motor', 'ferramenta', 'fonte_tipo', 'pais', 'cidade_efetiva',
           'coordenadas_efetivas', 'metodo_localizacao', 'idioma', 'dispositivo',
           'canal', 'profundidade', 'criterio_posicao', 'alvo_id', 'empresa_id', 'unidade_id')

def positive_int(value, field):
    if isinstance(value, bool) or not str(value).isdigit() or int(value) < 1:
        raise ValueError(f'{field}: esperado inteiro positivo')
    return int(value)

def validate_row(row):
    required = ('run_id', 'observacao_id', 'config_id', 'coletado_em', 'fuso_coleta',
                'keyword_original', 'keyword_normalizada', 'cluster_servico',
                'canal', 'alvo_id', 'empresa_id', 'status', 'presenca_serp')
    missing = [f for f in required if not row.get(f)]
    if missing:
        raise ValueError('Campos obrigatórios vazios: ' + ', '.join(missing))
    stamp = datetime.fromisoformat(row['coletado_em'])
    if stamp.tzinfo is None:
        raise ValueError('coletado_em precisa de fuso/deslocamento')
    if row['canal'] not in {'organico', 'pacote_local', 'maps'}:
        raise ValueError('Canal de ranking inválido')
    status = row['status']
    if status not in STATES:
        raise ValueError('Status inválido')
    expected_presence = {'encontrado':'observada', 'nao_encontrado_ate_limite':'nao_observada_na_profundidade'}.get(status, 'nao_medida')
    if row['presenca_serp'] != expected_presence:
        raise ValueError('Presença SERP incompatível com o status')
    if status in {'encontrado', 'nao_encontrado_ate_limite'}:
        missing = [f for f in CONTEXT if f not in ('coordenadas_efetivas','unidade_id') and not row.get(f)]
        if missing or not row.get('data_referencia'):
            raise ValueError('Medição sem contexto/data de referência suficiente')
        if row['fonte_tipo'] not in {'exportacao_ranking', 'observacao_serp_documentada'}:
            raise ValueError('Fonte não habilitada para ranking pontual; GSC e busca genérica não servem')
        if not (row.get('evidencia_url') or row.get('evidencia_arquivo')) or not row.get('evidencia_resumo'):
            raise ValueError('Medição sem evidência documentada')
        for field in ('motor', 'ferramenta', 'metodo_localizacao', 'dispositivo', 'criterio_posicao'):
            if row.get(field) in {'nao_medido','desconhecido'}:
                raise ValueError(f'Medição sem {field} efetivo')
        depth = positive_int(row.get('profundidade'), 'profundidade')
        if row['canal'] in {'maps', 'pacote_local'} and not row.get('unidade_id'):
            raise ValueError('Canal local exige unidade identificada')
        if status == 'encontrado':
            pos = positive_int(row.get('posicao'), 'posicao')
            if pos > depth:
                raise ValueError('Posição excede profundidade')
            if not (row.get('url') or row.get('place_id')):
                raise ValueError('Resultado encontrado sem URL/ficha')
    if status != 'encontrado' and row.get('posicao') not in ('', None):
        raise ValueError('Posição só pode existir para encontrado')
    if status not in {'encontrado','nao_encontrado_ate_limite'} and row.get('profundidade') not in ('',None):
        positive_int(row['profundidade'], 'profundidade')
    return row

def comparable(previous, current):
    validate_row(previous)
    validate_row(current)
    return all(previous.get(f, '') == current.get(f, '') for f in CONTEXT + ('keyword_original',))

def rank_delta(previous, current):
    if not comparable(previous, current):
        return {'variacao': None, 'motivo': 'contextos_incompativeis'}
    if previous['status'] != 'encontrado' or current['status'] != 'encontrado':
        return {'variacao': None, 'motivo': f"{previous['status']} -> {current['status']}"}
    return {'variacao': int(previous['posicao']) - int(current['posicao']), 'motivo':'comparavel'}

def number(value):
    if isinstance(value, bool):
        raise ValueError('Valor booleano não é métrica')
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError('Métrica precisa ser finita e não negativa')
    return value

def ctr(clicks, impressions):
    clicks, impressions = number(clicks), number(impressions)
    if clicks > impressions:
        raise ValueError('Cliques maiores que impressões: conferir entrada')
    return clicks / impressions * 100 if impressions else None

def percent_change(previous, current):
    previous, current = number(previous), number(current)
    return (current - previous) / previous * 100 if previous else None

def top_rate(rows, n=10):
    """Uma execução/configuração/canal/entidade por chamada; retorna cobertura por cluster."""
    n = positive_int(n, 'top_n')
    rows = list(rows)
    for row in rows:
        validate_row(row)
    groups = {(r['run_id'], r['config_id'], r['canal'], r['alvo_id']) for r in rows}
    if len(groups) > 1:
        raise ValueError('Separar execução/configuração/canal/entidade antes de agregar')
    seen, clusters = set(), {}
    for row in rows:
        key = tuple(row.get(f, '') for f in CONTEXT + ('keyword_original',))
        if key in seen:
            raise ValueError('Observação duplicada no denominador')
        seen.add(key)
        bucket = clusters.setdefault(row['cluster_servico'], {'total':0, 'validas':0, 'top':0})
        bucket['total'] += 1
        if row['status'] not in {'encontrado','nao_encontrado_ate_limite'}:
            continue
        if int(row['profundidade']) < n:
            continue
        bucket['validas'] += 1
        bucket['top'] += int(row['status'] == 'encontrado' and int(row['posicao']) <= n)
    for bucket in clusters.values():
        bucket['taxa_pct'] = bucket['top'] / bucket['validas'] * 100 if bucket['validas'] else None
        bucket['cobertura_pct'] = bucket['validas'] / bucket['total'] * 100
    rates = [b['taxa_pct'] for b in clusters.values() if b['taxa_pct'] is not None]
    return {'top_n': n, 'clusters': clusters, 'taxa_media_clusters_pct': sum(rates)/len(rates) if rates else None,
            'clusters_com_medicao': len(rates), 'clusters_totais':len(clusters),
            'observacoes_validas':sum(b['validas'] for b in clusters.values()), 'observacoes_totais':len(rows)}

def validate_file(path):
    model = Path(__file__).resolve().parents[1] / 'assets/modelo-observacoes.csv'
    with model.open(encoding='utf-8-sig', newline='') as f:
        fields = next(csv.reader(f))
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields:
            raise ValueError('Cabeçalho diferente do modelo de observações')
        ids = set()
        count = 0
        for line, row in enumerate(reader, 2):
            try:
                if None in row or None in row.values():
                    raise ValueError('Número de colunas inconsistente')
                validate_row(row)
                key = row['run_id'], row['observacao_id']
                if key in ids:
                    raise ValueError('ID de observação duplicado')
                ids.add(key)
            except (ValueError, TypeError) as exc:
                raise ValueError(f'Linha {line}: {exc}') from exc
            count += 1
    return count

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['validate'])
    parser.add_argument('csv_file')
    args = parser.parse_args()
    try:
        count = validate_file(args.csv_file)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f'Erro: {exc}\n')
    print(json.dumps({'validado': True, 'observacoes': count}, ensure_ascii=False))

if __name__ == '__main__':
    main()

"""Auditoria descritiva de aquisição agregada. Não acessa contas nem redistribui verba."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from datetime import date, timedelta
from pathlib import Path

VERSION = '1.0.0'

def ratio(a, b):
    return a / b if b else None

def change(a, b):
    return (a / b - 1) * 100 if b else None

def nonnegative(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0

def validate(data):
    for name, period in data['periods'].items():
        start, end = date.fromisoformat(period['start']), date.fromisoformat(period['end'])
        expected = 28 if name.endswith('28') else 7
        if (end - start).days + 1 != expected:
            raise ValueError('Período não corresponde à duração declarada')
        for field in ('spend', 'clicks', 'impressions', 'reported_conversions'):
            if not nonnegative(period['google_ads'][field]):
                raise ValueError('Métrica inválida')
        db = period['database_google']
        for field in ('records', 'linked', 'distinct_contacts', 'scheduled_flag', 'with_click_id', 'sent_timestamp'):
            if not nonnegative(db[field]):
                raise ValueError('Contagem agregada inválida')
        if not (db['distinct_contacts'] <= db['linked'] <= db['records']):
            raise ValueError('Vínculos ou contatos excedem registros')
    for a,b in [('current28','previous28'),('current7','previous7')]:
        if date.fromisoformat(data['periods'][b]['end']) + timedelta(days=1) != date.fromisoformat(data['periods'][a]['start']):
            raise ValueError('Comparação não adjacente')
    dates = [r['date'] for r in data.get('database_daily', [])]
    if len(dates) != len(set(dates)):
        raise ValueError('Datas duplicadas: não somar coletas sobrepostas')
    for d in dates:
        date.fromisoformat(d)
    allowed_daily = {'date','records','linked','distinct_contacts','scheduled_flag'}
    for row in data.get('database_daily', []):
        if set(row) != allowed_daily:
            raise ValueError('Série deve conter somente campos agregados previstos')
        if any(not nonnegative(row[k]) for k in allowed_daily - {'date'}):
            raise ValueError('Métrica diária inválida')
        if not (row['distinct_contacts'] <= row['linked'] <= row['records']) or row['scheduled_flag'] > row['records']:
            raise ValueError('Hierarquia diária inválida')
    for row in data.get('campaigns', []):
        if not nonnegative(row['spend']):
            raise ValueError('Custo de campanha inválido')

def analyse(data):
    validate(data)
    result = {'version':VERSION, 'periods':{}, 'changes':{}, 'alerts':[], 'forecast':None,
              'attributed_cac':None, 'attributed_roas':None,
              'method':'Estatística descritiva e verificações de qualidade; não é um modelo treinado.'}
    for name,p in data['periods'].items():
        a,db=p['google_ads'],p['database_google']
        result['periods'][name]={
            'cpc':ratio(a['spend'],a['clicks']),
            'ctr_percent':100*ratio(a['clicks'],a['impressions']) if a['impressions'] else None,
            'cost_per_platform_conversion':ratio(a['spend'],a['reported_conversions']),
            'linked_record_percent':100*ratio(db['linked'],db['records']) if db['records'] else None,
            'attribution_note':'Uma conversão da plataforma não equivale a uma consulta confirmada; valores não são receita.'}
    for size in (28,7):
        a,b = data['periods'][f'current{size}'],data['periods'][f'previous{size}']
        result['changes'][str(size)]={field:change(a['google_ads'][field],b['google_ads'][field]) for field in ('spend','clicks','impressions','reported_conversions')}
    end = date.fromisoformat(data['periods']['current28']['end'])
    observed=[date.fromisoformat(r['date']) for r in data.get('database_daily',[]) if date.fromisoformat(r['date']) <= end]
    gap=(end-max(observed)).days if observed else None
    result['last_database_date']=max(observed).isoformat() if observed else None
    result['trailing_days_without_records']=gap
    if gap is not None and gap >= 3 and data['periods']['current7']['google_ads']['spend']>0:
        result['alerts'].append({'code':'ATTRIBUTION_GAP','days':gap,'certainty':'lacuna observada; causa não estabelecida'})
    if data['periods']['current7']['database_google']['records'] and not data['periods']['current7']['database_google']['linked']:
        result['alerts'].append({'code':'NO_LINKED_RECORDS_WEEK','certainty':'observado no banco; não prova ausência de contatos'})
    campaign_spend=sum(r['spend'] for r in data['campaigns'])
    delta=round(campaign_spend-data['periods']['current28']['google_ads']['spend'],2)
    result['campaign_reconciliation']={'sum':round(campaign_spend,2),'difference':delta,'tolerance':0.02,'passed':abs(delta)<=0.02}
    daily=data.get('database_daily',[])
    result['daily_reconciliation']={}
    for label,p in data['periods'].items():
        scoped=[r for r in daily if p['start'] <= r['date'] <= p['end']]
        sums={k:sum(r[k] for r in scoped) for k in ('records','linked','scheduled_flag')}
        result['daily_reconciliation'][label]={'sums':sums,'passed':all(sums[k]==p['database_google'][k] for k in sums),
            'distinct_contacts':'Não somar distintos diários; usar COUNT(DISTINCT) no período.'}
    reasons=[]
    if not result['campaign_reconciliation']['passed'] or not all(r['passed'] for r in result['daily_reconciliation'].values()):
        reasons.append('Reconciliação entre totais, campanhas ou série diária falhou.')
    if len(observed)<84:
        reasons.append(f'Apenas {len(observed)} dias com registros; mínimo 84 dias íntegros e não sobrepostos.')
    if not data.get('ingestion_verified',False):
        reasons.append('Ingestão e ausência válida de registros não verificadas.')
    if not data.get('daily_spend_complete',False):
        reasons.append('Custos diários comparáveis não coletados.')
    if observed and len(set(observed)) != (max(observed)-min(observed)).days+1:
        reasons.append('Série não contínua; dias sem linha não podem virar zeros automaticamente.')
    if not data.get('confirmed_outcomes_validated',False):
        reasons.append('Resultado de agendamento confirmado e atribuição ainda não reconciliados.')
    result['paid_ml']={'status':'rejeitado_antes_do_treino' if reasons else 'elegivel_para_validacao_temporal','reasons':reasons,'trained':False,
                       'silhouette':None,'stability':None,'temporal_mae':None,'projection':None,
                       'policy':'Não reutilizar as métricas do modelo GSC como desempenho do modelo de mídia paga.'}
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    raw=args.input.read_bytes()
    output=analyse(json.loads(raw.decode('utf-8-sig')))
    output['input_sha256']=hashlib.sha256(raw).hexdigest()
    output['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(args.output),'alerts':len(output['alerts']),'paid_ml':output['paid_ml']['status']},ensure_ascii=False))

if __name__=='__main__':
    main()

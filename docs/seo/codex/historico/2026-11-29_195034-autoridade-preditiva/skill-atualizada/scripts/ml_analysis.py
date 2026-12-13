"""ML local sobre dados agregados. Nunca lê credenciais ou registros de pacientes.

Uso: python ml_analysis.py --inputs PASTA --output PASTA_NOVA
Dependências: numpy, scipy, pandas. Sem rede ou pickle; modelos auditáveis em JSON.
"""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlsplit
import argparse, hashlib, json, sys
import numpy as np
import pandas as pd
import scipy
from scipy.cluster.vq import kmeans2, ClusterError
from scipy.spatial.distance import cdist

VERSION = '1.1.0'
SEEDS = list(range(42, 52))

def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')

def read_aggregate(path, columns):
    frame = pd.read_csv(path, encoding='utf-8-sig')
    if set(frame.columns) != set(columns):
        raise ValueError(f'{path.name}: esquema inesperado; aceitar apenas colunas agregadas aprovadas')
    if frame.isna().any().any():
        raise ValueError(f'{path.name}: ausências devem ser resolvidas ou registradas antes da modelagem')
    nums = [c for c in columns if c not in ('date', 'page')]
    frame[nums] = frame[nums].apply(pd.to_numeric, errors='raise')
    if not np.isfinite(frame[nums].to_numpy()).all() or (frame[nums] < 0).any().any():
        raise ValueError(f'{path.name}: contagem inválida')
    if (frame[nums] != np.floor(frame[nums])).any().any():
        raise ValueError(f'{path.name}: contagens devem ser inteiras')
    if 'date' in frame:
        frame['date'] = pd.to_datetime(frame.date, format='%Y-%m-%d', errors='raise')
        if frame.date.duplicated().any():
            raise ValueError(f'{path.name}: mais de uma linha por dia')
        frame = frame.sort_values('date').reset_index(drop=True)
    if 'page' in frame and (frame.page.duplicated().any() or frame.page.str.contains(r'[?#]').any()):
        raise ValueError('Usar páginas normalizadas, únicas, sem parâmetros ou identificadores')
    return frame

def silhouette(x, labels):
    distance = cdist(x, x)
    groups = np.unique(labels)
    scores = []
    for i, g in enumerate(labels):
        own = np.where(labels == g)[0]
        if len(own) < 2:
            scores.append(0.0)
            continue
        a = distance[i, own].sum() / (len(own) - 1)
        b = min(distance[i, labels == h].mean() for h in groups if h != g)
        scores.append((b-a) / max(a, b) if max(a, b) else 0.0)
    return float(np.mean(scores))

def adjusted_rand(a, b):
    _, ai = np.unique(a, return_inverse=True)
    _, bi = np.unique(b, return_inverse=True)
    table = np.zeros((ai.max()+1, bi.max()+1), dtype=int)
    np.add.at(table, (ai, bi), 1)
    choose2 = lambda v: np.sum(v*(v-1)/2)
    total = len(a)*(len(a)-1)/2
    rows, cols = choose2(table.sum(axis=1)), choose2(table.sum(axis=0))
    expected = rows*cols/total
    denom = (rows+cols)/2-expected
    return float((choose2(table)-expected)/denom) if denom else 1.0

def cluster(raw, names, candidates, min_size):
    if not np.isfinite(raw).all():
        raise ValueError('Features com valores ausentes/infinito')
    mean, scale = raw.mean(axis=0), raw.std(axis=0)
    scale[scale == 0] = 1
    x = (raw-mean)/scale
    fits, audit = [], []
    for k in candidates:
        trials = []
        for seed in SEEDS:
            try:
                centers, labels = kmeans2(x, k, iter=100, minit='++', rng=seed, missing='raise')
            except ClusterError:
                continue
            sizes = np.bincount(labels, minlength=k)
            if sizes.min() < min_size:
                continue
            inertia = float(np.square(x-centers[labels]).sum())
            trials.append((inertia, seed, centers, labels))
        if not trials:
            audit.append({'k': k, 'status': 'rejeitado_grupo_pequeno_ou_vazio'})
            continue
        best = min(trials, key=lambda v: v[0])
        score = silhouette(x, best[3])
        stability = float(np.mean([adjusted_rand(best[3], t[3]) for t in trials]))
        audit.append({'k': k, 'silhouette': score, 'ari_seeds_mean': stability, 'valid_seeds': len(trials)})
        fits.append((score, k, best, stability))
    if not fits:
        return None, {'status': 'nao_elegivel', 'candidates': audit}
    score, k, best, stability = max(fits, key=lambda v: (v[0], -v[1]))
    _, seed, centers, labels = best
    distance = np.linalg.norm(x-centers[labels], axis=1)
    model = {'status': 'exploratorio', 'algorithm': 'K-means++ / scipy.cluster.vq.kmeans2',
             'n': len(raw), 'k': k, 'features': names, 'mean': mean.tolist(), 'scale': scale.tolist(),
             'centers_standardized': centers.tolist(), 'seed': seed, 'iterations': 100,
             'silhouette': score, 'ari_seeds_mean': stability, 'candidates': audit,
             'limitation': 'Validação interna descritiva; não mede acurácia, causalidade nem desempenho futuro.'}
    return (labels, distance), model

def ridge_fit(x, y, alpha=1.0):
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    design = np.column_stack([np.ones(len(x)), (x-mean)/scale])
    penalty = np.eye(design.shape[1])*alpha
    penalty[0, 0] = 0
    coef = np.linalg.solve(design.T@design+penalty, design.T@y)
    return mean, scale, coef

def time_features(day, history, idx):
    return np.array([idx/7, *[float(day.weekday() == i) for i in range(6)],
                     history[-7], np.mean(history[-7:])], dtype=float)

def forecast_backtest(panel, metadata):
    consecutive = panel.date.diff().dropna().eq(pd.Timedelta(days=1)).all()
    if len(panel) < 56 or not consecutive:
        return pd.DataFrame(), {'status': 'nao_elegivel', 'reason': 'Requer ao menos 56 dias consecutivos para teste piloto.'}
    y = panel.conversations.to_numpy(dtype=float)
    dates = panel.date.tolist()
    rows, folds = [], []
    # Quatro blocos de sete dias. Cada horizonte inteiro usa só o passado disponível na origem.
    for start in range(len(y)-28, len(y), 7):
        x = np.array([time_features(dates[i], y[:i], i) for i in range(7, start)])
        mean, scale, coef = ridge_fit(x, y[7:start])
        history = list(y[:start])
        fold_rows = []
        for i in range(start, start+7):
            features = time_features(dates[i], history, i)
            prediction = max(0.0, float(np.r_[1, (features-mean)/scale]@coef))
            baseline_week = float(y[i-7])
            baseline_weekday = float(np.mean([y[j] for j in range(start) if dates[j].weekday() == dates[i].weekday()]))
            row = {'date': dates[i].strftime('%Y-%m-%d'), 'train_end': dates[start-1].strftime('%Y-%m-%d'),
                   'actual': y[i], 'ridge': prediction, 'last_week': baseline_week, 'weekday_mean': baseline_weekday}
            rows.append(row); fold_rows.append(row); history.append(prediction)
        fr = pd.DataFrame(fold_rows)
        folds.append({'train_end': fr.train_end.iloc[0], 'test_start': fr.date.iloc[0], 'test_end': fr.date.iloc[-1],
                      **{f'mae_{m}': float(np.mean(np.abs(fr.actual-fr[m]))) for m in ('ridge', 'last_week', 'weekday_mean')},
                      'train_n': start, 'test_n': 7})
    result = pd.DataFrame(rows)
    maes = {m: float(np.mean(np.abs(result.actual-result[m]))) for m in ('ridge','last_week','weekday_mean')}
    best_base = min(('last_week','weekday_mean'), key=lambda m: maes[m])
    improvement = 1-maes['ridge']/maes[best_base] if maes[best_base] > 0 else None
    wins = sum(f['mae_ridge'] < min(f['mae_last_week'], f['mae_weekday_mean']) for f in folds)
    reasons = []
    if len(y) < 84: reasons.append('Menos de 84 dias completos: regra conservadora desta rotina.')
    if not metadata.get('panel_completeness_verified', False): reasons.append('Completude da ingestão do painel não verificada.')
    if improvement is None or improvement < .10: reasons.append('Não melhora o MAE em pelo menos 10% contra a melhor referência.')
    if wins < 3: reasons.append('Não supera ambas as referências em pelo menos 3 dos 4 blocos.')
    future = []
    if not reasons:
        x = np.array([time_features(dates[i], y[:i], i) for i in range(7,len(y))])
        mean, scale, coef = ridge_fit(x,y[7:])
        history = list(y)
        error_band = float(np.quantile(np.abs(result.actual-result.ridge), .90))
        for i in range(len(y),len(y)+7):
            day = dates[-1]+pd.Timedelta(days=i-len(y)+1)
            pred = max(0.,float(np.r_[1,(time_features(day,history,i)-mean)/scale]@coef))
            future.append({'date':day.strftime('%Y-%m-%d'),'prediction':pred,'empirical_low':max(0.,pred-error_band),'empirical_high':pred+error_band})
            history.append(pred)
    model = {'status': 'piloto_sem_previsao_publicada' if reasons else 'projecao_experimental_elegivel',
             'algorithm': 'Regressão Ridge, solução fechada NumPy', 'alpha': 1.0, 'horizon_days': 7,
             'target': 'conversas iniciadas de todos os canais; não leads SEO', 'n': len(y),
             'features': ['semana_desde_inicio','dia_semana_0_a_5','lag_7','media_passados_7'],
             'mae': maes, 'best_baseline': best_base, 'relative_improvement': improvement,
             'fold_wins': wins, 'folds': folds, 'publication_blockers': reasons,
             'future_predictions_published': bool(future), 'future':future,
             'limitation': 'Agendamentos e etapas posteriores não são features. Dias vazios reportados pelo painel permanecem zero e exigem verificação de ingestão.'}
    return result, model

def gsc_numeric(frame):
    rename = {frame.columns[0]: 'entity'}
    for period, p in [('Últimos 28 dias', 'current'), ('28 dias anteriores', 'previous')]:
        for label, m in [('Cliques','clicks'), ('Impressões','impressions'), ('CTR','ctr'), ('Posição','position')]:
            rename[f'{period} {label}'] = f'{p}_{m}'
    data = frame.rename(columns=rename)
    for c in data.columns[1:]:
        data[c] = pd.to_numeric(data[c].astype(str).str.replace('%', '', regex=False), errors='raise')
    if data.entity.duplicated().any() or data.isna().any().any():
        raise ValueError('Exportação GSC duplicada ou incompleta')
    if not np.isfinite(data.iloc[:,1:].to_numpy()).all(): raise ValueError('GSC não finito')
    for period in ('current','previous'):
        if (data[f'{period}_clicks'] > data[f'{period}_impressions']).any(): raise ValueError('GSC cliques > impressões')
    return data

def run(inputs, output):
    if output.exists() and any(output.iterdir()):
        raise ValueError('Diretório de saída deve ser novo ou vazio; preservar histórico')
    output.mkdir(parents=True, exist_ok=True)
    meta = json.loads((inputs/'metadata.json').read_text(encoding='utf-8'))
    results = {'version': VERSION, 'generated_utc': datetime.now(timezone.utc).isoformat(),
               'libraries': {'python': sys.version.split()[0], 'numpy': np.__version__, 'scipy': scipy.__version__, 'pandas': pd.__version__},
               'models': {}, 'coverage': {}, 'quality': []}
    sheet = panel = None
    if (inputs/'sheet-daily.csv').exists():
        base_columns = ['date','total','google_organic','google_ads','direct','bing_organic','social','phone']
        extra_columns = ['referral','other_campaign','unknown']
        observed = list(pd.read_csv(inputs/'sheet-daily.csv',encoding='utf-8-sig',nrows=0).columns)
        if not set(base_columns).issubset(observed) or not set(observed).issubset(base_columns+extra_columns):
            raise ValueError('sheet-daily.csv: esquema inesperado; canais extras precisam ser explicitamente aprovados')
        sheet = read_aggregate(inputs/'sheet-daily.csv', base_columns+[c for c in extra_columns if c in observed])
        channels = ['google_organic','google_ads','direct','bing_organic','social']+[c for c in extra_columns if c in observed]
        if not sheet.total.eq(sheet[channels].sum(axis=1)).all():
            raise ValueError('Soma de canais diverge do total')
        if (sheet.phone > sheet.total).any(): raise ValueError('Telefone é subconjunto dos registros')
        results['coverage']['sheet'] = {'days_with_records': len(sheet), 'rows': int(sheet.total.sum()), 'filter_active': meta.get('sheet_filter_active'), 'visible_of': meta.get('sheet_displayed_count')}
    if (inputs/'panel-daily.csv').exists():
        panel = read_aggregate(inputs/'panel-daily.csv', ['date','conversations','replied','exam','date_discussed','scheduled','reported_empty'])
        totals = {c: int(panel[c].sum()) for c in ('conversations','replied','exam','date_discussed','scheduled')}
        if meta.get('panel_all_totals') and totals != meta['panel_all_totals']:
            raise ValueError('Série diária não reconcilia com o total exibido no painel')
        results['coverage']['panel'] = {'days': len(panel), 'totals': totals, 'reported_empty_days': panel.loc[panel.reported_empty.eq(1), 'date'].dt.strftime('%Y-%m-%d').tolist()}
        for _, r in panel.iterrows():
            if not (r.conversations >= r.replied >= r.exam >= r.date_discussed >= r.scheduled):
                results['quality'].append({'date': r.date.strftime('%Y-%m-%d'), 'issue': 'Etapas não monotônicas no painel; não presumir funil individual encadeado.'})
        bt, model = forecast_backtest(panel, meta)
        if len(bt): bt.to_csv(output/'backtest-volume.csv', index=False)
        results['models']['volume_ridge'] = model
    if sheet is not None and panel is not None:
        joined = sheet.merge(panel[['date','conversations']], on='date', how='inner', validate='one_to_one')
        features = ['google_organic','google_ads','conversations']
        if len(joined) >= 24:
            fitted, model = cluster(np.log1p(joined[features].to_numpy()), ['log1p_'+c for c in features], [2,3], 5)
            results['models']['joint_daily_kmeans'] = model
            if fitted:
                joined['cluster'] = fitted[0]+1; joined['distance'] = fitted[1]
                joined['weekend'] = (joined.date.dt.weekday >= 5).astype(int)
                joined.to_csv(output/'clusters-dias.csv', index=False, date_format='%Y-%m-%d')
                results['joint_profiles'] = joined.groupby('cluster').agg(days=('date','size'), organic_mean=('google_organic','mean'), ads_mean=('google_ads','mean'), conversations_mean=('conversations','mean'), weekend_fraction=('weekend','mean')).reset_index().to_dict('records')
        else: results['models']['joint_daily_kmeans'] = {'status': 'nao_elegivel', 'n':len(joined), 'reason':'Requer 24 dias observados em ambas as fontes.'}
    if (inputs/'gsc-queries.csv').exists():
        queries = gsc_numeric(pd.read_csv(inputs/'gsc-queries.csv', encoding='utf-8-sig'))
        selected = queries[queries.current_impressions >= 20].copy()
        results['coverage']['gsc_queries'] = {'export_rows': len(queries), 'eligible_rows':len(selected), 'clicks_visible_queries':int(queries.current_clicks.sum()), 'impressions_visible_queries':int(queries.current_impressions.sum())}
        if len(selected) >= 50:
            selected['delta_log_impressions'] = np.log1p(selected.current_impressions)-np.log1p(selected.previous_impressions)
            raw = np.column_stack([np.log1p(selected.current_impressions), np.log1p(selected.current_position), np.sqrt((selected.current_clicks+.5)/(selected.current_impressions+1)), selected.delta_log_impressions])
            fitted, model = cluster(raw, ['log1p_impressions','log1p_position','sqrt_smoothed_ctr','delta_log_impressions'], [2,3,4,5], max(5,int(len(selected)*.03)))
            results['models']['gsc_kmeans'] = model
            if fitted:
                selected['cluster'] = fitted[0]+1; selected['distance'] = fitted[1]
                selected.to_csv(output/'clusters-consultas.csv', index=False)
                profiles = []
                for label, group in selected.groupby('cluster'):
                    profiles.append({'cluster':int(label),'queries':len(group),'clicks':int(group.current_clicks.sum()),'impressions':int(group.current_impressions.sum()),'ctr':float(group.current_clicks.sum()/group.current_impressions.sum()),'median_position':float(group.current_position.median()),'median_delta_log_impressions':float(group.delta_log_impressions.median()),'examples':group.sort_values('current_impressions',ascending=False).entity.head(4).tolist()})
                results['gsc_profiles'] = profiles
    if (inputs/'gsc-pages.csv').exists() and (inputs/'sheet-pages.csv').exists():
        pages = gsc_numeric(pd.read_csv(inputs/'gsc-pages.csv', encoding='utf-8-sig'))
        pages['page'] = pages.entity.map(lambda s:urlsplit(s).path or '/')
        business = read_aggregate(inputs/'sheet-pages.csv', ['page','records','organic','ads','other'])
        merged = pages.merge(business, on='page', how='outer', validate='one_to_one')
        # Ausência no filtro não é zero de leads; manter NaN e registrar cobertura.
        merged['sheet_observed'] = merged.records.notna()
        merged.to_csv(output/'seo-aquisicao-por-pagina.csv', index=False)
    results['input_sha256'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs.iterdir() if p.is_file()}
    save_json(output/'resultados-modelos.json', results)
    print(json.dumps({'output':str(output), 'models':{k:v['status'] for k,v in results['models'].items()}, 'coverage':results['coverage'], 'quality':results['quality']}, ensure_ascii=False))
    return results

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.inputs, args.output)

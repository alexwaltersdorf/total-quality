-- Proposta de coleta. NÃO EXECUTADA nesta auditoria.
-- Executar na conexão operacional validada, por operador autorizado.
-- Primeiro conferir o esquema. Se divergir, adaptar antes da segunda parte.
BEGIN TRANSACTION READ ONLY;
SET LOCAL statement_timeout = '10s';
SELECT current_database() AS banco, current_schema() AS esquema,
       current_setting('TimeZone') AS fuso, now() AS lido_em;
SELECT table_name,column_name,data_type FROM information_schema.columns
WHERE table_schema='public' AND table_name IN
 ('ana_ads_clicks','ana_meta_cliques','ana_mensagens','ana_jornada_cache','ana_leads_planilha')
ORDER BY table_name,ordinal_position;
COMMIT;

-- Rodar SOMENTE após confirmar os nomes e tipos acima. Não exporta identificadores.
BEGIN TRANSACTION READ ONLY;
SET LOCAL statement_timeout = '10s';
SELECT now() AS lido_em, count(*) AS registros,
       min(clicked_at) AS primeiro_clique,max(clicked_at) AS ultimo_clique,
       count(*) FILTER (WHERE linked_at IS NOT NULL) AS registros_vinculados,
       count(*) FILTER (WHERE conversao_enviada_em IS NOT NULL) AS marcados_enviados
FROM public.ana_ads_clicks;
SELECT (clicked_at AT TIME ZONE 'America/Sao_Paulo')::date AS dia,
       count(*) AS registros,
       count(*) FILTER (WHERE linked_at IS NOT NULL) AS registros_vinculados
FROM public.ana_ads_clicks
WHERE clicked_at >= TIMESTAMPTZ '2026-11-20 00:00:00-03'
  AND clicked_at < TIMESTAMPTZ '2026-12-09 00:00:00-03'
GROUP BY 1 ORDER BY 1;
SELECT count(*) AS mensagens,max(created_at) AS ultima_mensagem
FROM public.ana_mensagens;
SELECT max(gerado_em) AS ultimo_cache FROM public.ana_jornada_cache;
COMMIT;
-- As lacunas não são zeros medidos e não representam pacientes perdidos.
-- reconciliar fonte, cobertura e regra de agendamento antes de CAC/ROAS ou ML.

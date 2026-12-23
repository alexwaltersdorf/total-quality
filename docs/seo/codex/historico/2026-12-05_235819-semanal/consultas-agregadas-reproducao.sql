-- Modelo de reprodução com as janelas atuais, equivalente às agregações observadas. Revalidar esquema e autorização; não é transcrição literal da consulta JSON usada na interface.
-- Total Quality — modelos SELECT agregados; revalidar esquema/tipos e datas antes de usar.
-- Não exportar valores individuais de phone, conteúdo, gclid, ctwa_clid ou event_id.
-- Abaixo: novembro/2026. Limites finais exclusivos, America/Sao_Paulo explícito.
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema='public' AND table_name IN
 ('ana_ads_clicks','ana_meta_cliques','ana_leads','ana_mensagens','ana_jornada_cache')
ORDER BY table_name, ordinal_position;

WITH p(periodo, inicio, fim) AS (VALUES
 ('current28', DATE '2026-11-08', DATE '2026-12-06'),
 ('previous28', DATE '2026-10-11', DATE '2026-11-08'),
 ('current7', DATE '2026-11-29', DATE '2026-12-06'),
 ('previous7', DATE '2026-11-22', DATE '2026-11-29'))
SELECT p.periodo, COUNT(a.id) AS registros,
 COUNT(a.id) FILTER (WHERE a.linked_at IS NOT NULL) AS vinculados,
 COUNT(DISTINCT NULLIF(a.phone::text,'')) FILTER (WHERE a.linked_at IS NOT NULL) AS contatos_distintos,
 COUNT(a.id) FILTER (WHERE NULLIF(BTRIM(a.agendado_em::text),'') IS NOT NULL) AS flag_agendamento,
 COUNT(a.id) FILTER (WHERE COALESCE(NULLIF(a.gclid,''),NULLIF(a.gbraid,''),NULLIF(a.wbraid,'')) IS NOT NULL) AS com_click_id,
 COUNT(a.id) FILTER (WHERE NULLIF(BTRIM(a.conversao_enviada_em::text),'') IS NOT NULL) AS com_timestamp_envio
FROM p LEFT JOIN public.ana_ads_clicks a ON
 (a.clicked_at AT TIME ZONE 'America/Sao_Paulo') >= p.inicio AND
 (a.clicked_at AT TIME ZONE 'America/Sao_Paulo') < p.fim
GROUP BY p.periodo ORDER BY p.periodo;

SELECT (clicked_at AT TIME ZONE 'America/Sao_Paulo')::date AS dia,
 COUNT(*) AS registros, COUNT(*) FILTER (WHERE linked_at IS NOT NULL) AS vinculados,
 COUNT(DISTINCT NULLIF(phone::text,'')) FILTER (WHERE linked_at IS NOT NULL) AS contatos_distintos,
 COUNT(*) FILTER (WHERE NULLIF(BTRIM(agendado_em::text),'') IS NOT NULL) AS flag_agendamento
FROM public.ana_ads_clicks
WHERE clicked_at >= TIMESTAMPTZ '2026-10-11 00:00:00-03'
 AND clicked_at < TIMESTAMPTZ '2026-12-06 00:00:00-03'
GROUP BY 1 ORDER BY 1;

-- Coorte por criação; resultados alcançados até a consulta, não necessariamente no período.
WITH p(periodo, inicio, fim) AS (VALUES
 ('current28', DATE '2026-11-08', DATE '2026-12-06'),
 ('previous28', DATE '2026-10-11', DATE '2026-11-08'),
 ('current7', DATE '2026-11-29', DATE '2026-12-06'),
 ('previous7', DATE '2026-11-22', DATE '2026-11-29'))
SELECT p.periodo, COUNT(a.created_at) AS registros_coorte,
 COUNT(a.created_at) FILTER (WHERE NULLIF(BTRIM(a.agendado_em::text),'') IS NOT NULL) AS com_agendado_em,
 COUNT(a.created_at) FILTER (WHERE NULLIF(BTRIM(a.status_manual::text),'') IS NOT NULL) AS com_status_manual,
 COUNT(a.created_at) FILTER (WHERE NULLIF(BTRIM(a.status_ia::text),'') IS NOT NULL) AS com_status_ia
FROM p LEFT JOIN public.ana_leads a ON
 (a.created_at AT TIME ZONE 'America/Sao_Paulo') >= p.inicio AND
 (a.created_at AT TIME ZONE 'America/Sao_Paulo') < p.fim
GROUP BY p.periodo ORDER BY p.periodo;

SELECT COUNT(*) AS registros, MIN(clicked_at) AS primeiro, MAX(clicked_at) AS ultimo FROM public.ana_ads_clicks;
SELECT COUNT(*) AS registros, MIN(clicked_at) AS primeiro, MAX(clicked_at) AS ultimo FROM public.ana_meta_cliques;
SELECT COUNT(*) AS mensagens, MAX(created_at) AS ultima_mensagem FROM public.ana_mensagens;
SELECT MAX(gerado_em) AS cache_mais_recente FROM public.ana_jornada_cache;
-- Modelos documentais equivalentes às contagens da auditoria. Não constituem exportação de registros.

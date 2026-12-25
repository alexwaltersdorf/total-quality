-- ANA-10 — auditoria do canal 0800 (Meta Cloud API + Chatwoot). SOMENTE LEITURA.
-- Rodar no Studio do Supabase da VPS (o banco novo). Fuso: America/Sao_Paulo.

-- 1) O espelho está vivo? Última mensagem gravada por origem e há quantos minutos.
SELECT dados->>'origem' AS origem,
       max(created_at) AS ultima,
       round(extract(epoch FROM (now() - max(created_at))) / 60) AS minutos_atras,
       count(*) AS total
FROM ana_mensagens
WHERE dados->>'canal' = 'meta_cloud_chatwoot'
GROUP BY 1 ORDER BY 2 DESC;

-- 2) Volume por dia e canal (Evolution antigo x 0800 novo). Dia sem linha do canal novo = buraco.
SELECT (created_at AT TIME ZONE 'America/Sao_Paulo')::date AS dia,
       COALESCE(dados->>'canal', 'evolution_antigo') AS canal,
       count(*) FILTER (WHERE role = 'user')      AS do_paciente,
       count(*) FILTER (WHERE role = 'assistant') AS da_clinica
FROM ana_mensagens
WHERE created_at > now() - interval '30 days'
GROUP BY 1, 2 ORDER BY 1 DESC, 2;

-- 3) Envios que a Meta recusou ou não entregou (status/erro vêm do message_updated do Chatwoot).
SELECT created_at, right(phone, 4) AS final_tel, dados->>'status' AS status, dados->>'erro' AS erro
FROM ana_mensagens
WHERE dados->>'canal' IN ('meta_cloud_chatwoot', 'meta_direct_send')
  AND (dados->>'erro' IS NOT NULL OR dados->>'status' = 'failed')
ORDER BY created_at DESC LIMIT 50;

-- 4) Mensagens do paciente que ficaram sem texto (bug do Chatwoot 4.19.1: evento vazio antes do completo).
--    Se a lista crescer, o conteúdo está se perdendo no Chatwoot, e não no espelho.
SELECT created_at, right(phone, 4) AS final_tel, tipo, dados->'cw'->>'conversa' AS conversa_chatwoot
FROM ana_mensagens
WHERE dados->>'canal' = 'meta_cloud_chatwoot' AND role = 'user'
  AND COALESCE(conteudo, '') = '' AND created_at < now() - interval '10 minutes'
ORDER BY created_at DESC LIMIT 50;

-- 5) Quem responde: Ana, equipe pelo painel do Chatwoot, equipe pelo celular (eco da coexistência), modelo aprovado.
SELECT dados->>'origem' AS origem, count(*) AS msgs, min(created_at) AS desde
FROM ana_mensagens
WHERE dados->>'canal' = 'meta_cloud_chatwoot' AND role = 'assistant'
GROUP BY 1 ORDER BY 2 DESC;

-- 6) Envio direto pela Graph API (piloto do comunicado do novo número) — o que saiu e com que status.
SELECT created_at, right(phone, 4) AS final_tel, dados->>'status' AS status, dados->>'origem' AS origem
FROM ana_mensagens WHERE dados->>'canal' = 'meta_direct_send' ORDER BY created_at DESC LIMIT 50;

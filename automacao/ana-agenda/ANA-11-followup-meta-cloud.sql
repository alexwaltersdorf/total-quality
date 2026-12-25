-- =====================================================================
-- ANA-11 — Follow-up pela API oficial da Meta (WhatsApp Cloud API, 0800)
--
-- Por que existe: o número antigo (Evolution, não oficial) foi bloqueado
-- duas vezes. Na API oficial, mensagem que a CLÍNICA inicia fora da janela
-- de 24h só pode ser TEMPLATE APROVADO pela Meta, para quem deu OPT-IN, e o
-- número tem nota de qualidade e limite de mensagens. Quem ignora isso é
-- limitado e banido de novo. Este arquivo põe essas regras DENTRO do banco,
-- como a guarda de agosto (guarda-antibloqueio.sql) fez com o ritmo:
-- nenhum ajuste de workflow consegue burlá-las.
--
-- É ADITIVO e IDEMPOTENTE. Nada é religado: a chave geral
-- followup_envios_suspensos continua 'true'. Aplicado no banco NOVO
-- (Postgres account 2) em 22/12/2026.
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Configuração do canal oficial
-- ---------------------------------------------------------------------
-- Atenção: meta_waba_id (1351302956326402) NÃO é alterado. A view
-- ana_meta_fila_conversoes o usa na API de Conversões (META-02) e os
-- cliques antigos pertencem a ele. O WABA do 0800 entra em chave própria.
INSERT INTO ana_config (chave, valor) VALUES
  ('meta_canal',               'cloud_api_0800'),
  ('meta_numero_exibicao',     '0800 155 0000'),
  ('meta_phone_number_id',     '1500290783169387'),
  ('meta_waba_id_cloud_0800',  '1476198004599090'),
  ('meta_followup_modo',       'template'),   -- follow-up só por template aprovado
  ('meta_qualidade_numero',    'UNKNOWN'),    -- GREEN | YELLOW | RED | UNKNOWN (atualizado pela sincronização)
  ('meta_limite_mensagens_dia','250'),        -- degrau inicial de pacientes novos/24h; sobe sozinho com o uso
  ('followup_optin_minimo',    'explicito'),  -- explicito | iniciou_conversa
  ('followup_pausa_erros_24h', '2')           -- erros de qualidade em 24h que travam o follow-up
ON CONFLICT (chave) DO NOTHING;

-- ---------------------------------------------------------------------
-- 2. OPT-IN: quem aceitou receber mensagem da clínica por WhatsApp
-- ---------------------------------------------------------------------
-- nivel 'explicito'        = a pessoa disse sim (resposta no WhatsApp, caixa no
--                            formulário, balcão). É o que a Meta exige.
-- nivel 'iniciou_conversa' = só escreveu primeiro. Abre a janela de 24h, mas
--                            NÃO é aceite para mensagem proativa; fica
--                            registrado para ser convertido em pedido de aceite.
CREATE TABLE IF NOT EXISTS ana_optin (
  phone            text PRIMARY KEY,
  status           text NOT NULL DEFAULT 'ativo' CHECK (status IN ('ativo', 'revogado')),
  nivel            text NOT NULL CHECK (nivel IN ('explicito', 'iniciou_conversa')),
  origem           text NOT NULL,            -- whatsapp_aceite | formulario_site | balcao | paciente_iniciou_conversa
  evidencia_msg_id text,                     -- message_id de ana_mensagens (referência, sem texto)
  registrado_em    timestamptz NOT NULL DEFAULT now(),
  revogado_em      timestamptz,
  revogado_motivo  text
);
CREATE INDEX IF NOT EXISTS ana_optin_status_idx ON ana_optin (status, nivel);

-- Retroativo, só o que é verdade: quem já escreveu para a clínica tem
-- nivel 'iniciou_conversa'; quem pediu para parar entra revogado.
INSERT INTO ana_optin (phone, status, nivel, origem, registrado_em, revogado_em, revogado_motivo)
SELECT l.phone,
       CASE WHEN coalesce(l.opt_out, false) THEN 'revogado' ELSE 'ativo' END,
       'iniciou_conversa',
       'paciente_iniciou_conversa',
       coalesce(l.last_patient_msg_at, l.created_at, now()),
       CASE WHEN coalesce(l.opt_out, false) THEN now() END,
       CASE WHEN coalesce(l.opt_out, false) THEN 'opt_out já registrado em ana_leads' END
  FROM ana_leads l
 WHERE l.last_patient_msg_at IS NOT NULL OR coalesce(l.opt_out, false)
ON CONFLICT (phone) DO NOTHING;

-- Pedido de parar (ana_leads.opt_out = true) revoga o opt-in na hora.
CREATE OR REPLACE FUNCTION ana_optin_sync_optout() RETURNS trigger
LANGUAGE plpgsql AS $fn$
BEGIN
  IF coalesce(NEW.opt_out, false) AND NOT coalesce(OLD.opt_out, false) THEN
    INSERT INTO ana_optin (phone, status, nivel, origem, revogado_em, revogado_motivo)
    VALUES (NEW.phone, 'revogado', 'iniciou_conversa', 'paciente_iniciou_conversa', now(), 'pediu para parar')
    ON CONFLICT (phone) DO UPDATE
      SET status = 'revogado', revogado_em = now(), revogado_motivo = 'pediu para parar';
  END IF;
  RETURN NEW;
END;
$fn$;

DROP TRIGGER IF EXISTS ana_optin_optout_trg ON ana_leads;
CREATE TRIGGER ana_optin_optout_trg
  AFTER UPDATE OF opt_out ON ana_leads
  FOR EACH ROW EXECUTE FUNCTION ana_optin_sync_optout();

-- Registro de aceite (chamado quando a pessoa responde "sim", marca a caixa
-- do formulário, ou a recepção anota no balcão). Nunca rebaixa um explícito.
CREATE OR REPLACE FUNCTION ana_optin_registrar(
  p_phone text, p_origem text, p_evidencia_msg_id text DEFAULT NULL)
RETURNS void LANGUAGE sql AS $fn$
  INSERT INTO ana_optin (phone, status, nivel, origem, evidencia_msg_id)
  VALUES (p_phone, 'ativo', 'explicito', p_origem, p_evidencia_msg_id)
  ON CONFLICT (phone) DO UPDATE
    SET status = 'ativo', nivel = 'explicito', origem = EXCLUDED.origem,
        evidencia_msg_id = EXCLUDED.evidencia_msg_id,
        registrado_em = now(), revogado_em = NULL, revogado_motivo = NULL;
$fn$;

-- ---------------------------------------------------------------------
-- 3. Registro de TEMPLATES (o que foi criado, enviado e aprovado na Meta)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS meta_templates (
  nome             text NOT NULL,                      -- minúsculas e _, como a Meta exige
  idioma           text NOT NULL DEFAULT 'pt_BR',
  categoria        text NOT NULL CHECK (categoria IN ('MARKETING', 'UTILITY')),
  finalidade       text NOT NULL,                      -- followup_d1 ... retomada_confirmacao ...
  passo            int,                                -- followup_step que usa este template (1..5)
  componentes      jsonb NOT NULL,                     -- "components" EXATOS do POST /message_templates
  status           text NOT NULL DEFAULT 'rascunho'
                   CHECK (status IN ('rascunho','enviado','aprovado','rejeitado','pausado','desativado')),
  meta_template_id text,
  qualidade        text,                               -- HIGH | MEDIUM | LOW (nota do template)
  motivo_rejeicao  text,
  enviado_em       timestamptz,
  aprovado_em      timestamptz,
  atualizado_em    timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (nome, idioma)
);
CREATE UNIQUE INDEX IF NOT EXISTS meta_templates_passo_ativo_uk
  ON meta_templates (passo) WHERE passo IS NOT NULL AND status IN ('enviado', 'aprovado');

-- ---------------------------------------------------------------------
-- 4. Registro de ENVIOS por template e resultado de entrega
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS meta_envios (
  id            bigserial PRIMARY KEY,
  phone         text NOT NULL,
  template_nome text NOT NULL,
  idioma        text NOT NULL DEFAULT 'pt_BR',
  passo         int,
  wamid         text,
  status        text NOT NULL DEFAULT 'solicitado'
                CHECK (status IN ('solicitado','accepted','sent','delivered','read','failed')),
  erro_codigo   int,
  erro_texto    text,
  solicitado_em timestamptz NOT NULL DEFAULT now(),
  atualizado_em timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS meta_envios_wamid_uk ON meta_envios (wamid) WHERE wamid IS NOT NULL;
CREATE INDEX IF NOT EXISTS meta_envios_phone_idx ON meta_envios (phone, solicitado_em DESC);
CREATE INDEX IF NOT EXISTS meta_envios_erro_idx  ON meta_envios (solicitado_em DESC) WHERE status = 'failed';

-- Atualiza um envio quando a Meta responde (resposta síncrona do POST ou status
-- de entrega). Erros de qualidade pesam no freio automático (seção 5).
CREATE OR REPLACE FUNCTION meta_registrar_status(
  p_id bigint, p_wamid text, p_status text, p_codigo int DEFAULT NULL, p_texto text DEFAULT NULL)
RETURNS void LANGUAGE sql AS $fn$
  UPDATE meta_envios
     SET wamid         = coalesce(p_wamid, wamid),
         status        = p_status,
         erro_codigo   = p_codigo,
         erro_texto    = left(p_texto, 300),
         atualizado_em = now()
   WHERE id = p_id;
$fn$;

-- ---------------------------------------------------------------------
-- 5. FREIO AUTOMÁTICO: o banco para sozinho se a Meta sinalizar problema
-- ---------------------------------------------------------------------
-- Códigos que indicam desgaste de qualidade do número (não confundir com
-- 131026, "número sem WhatsApp", que é só endereço ruim):
--   131048 limite por spam · 131049 mensagem retida para proteger o engajamento
--   130429 vazão excedida  · 131056 par empresa-usuário em excesso
--   131047 fora da janela de 24h (sinal de que template deveria ter sido usado)
CREATE OR REPLACE FUNCTION ana_followup_freio(p_agora timestamptz DEFAULT now())
RETURNS text LANGUAGE sql STABLE AS $fn$
  SELECT CASE
    WHEN coalesce((SELECT valor FROM ana_config WHERE chave = 'meta_qualidade_numero'), 'UNKNOWN') <> 'GREEN'
      THEN 'qualidade do número não está GREEN'
    WHEN (SELECT count(*) FROM meta_envios
           WHERE status = 'failed'
             AND erro_codigo IN (131048, 131049, 130429, 131056, 131047)
             AND solicitado_em > p_agora - interval '24 hours')
         >= coalesce((SELECT valor FROM ana_config WHERE chave = 'followup_pausa_erros_24h')::int, 2)
      THEN 'erros de qualidade da Meta nas últimas 24h'
    ELSE NULL
  END;
$fn$;

-- Falha de qualidade grave suspende a régua geral (religar é decisão humana).
CREATE OR REPLACE FUNCTION ana_followup_freio_aplicar(p_agora timestamptz DEFAULT now())
RETURNS text LANGUAGE plpgsql AS $fn$
DECLARE v_motivo text := ana_followup_freio(p_agora);
BEGIN
  IF v_motivo IS NOT NULL THEN
    UPDATE ana_config SET valor = 'true' WHERE chave = 'followup_envios_suspensos' AND valor <> 'true';
  END IF;
  RETURN v_motivo;
END;
$fn$;

-- ---------------------------------------------------------------------
-- 6. ana_claim_followups v2: a guarda de agosto + as regras da API oficial
-- ---------------------------------------------------------------------
-- Mantém TUDO da versão anterior (uma mensagem por chamada, horário comercial,
-- teto/dia e /hora, intervalo sorteado, 1 por paciente por dia, para após 2
-- sem resposta). Acrescenta, para sair mensagem:
--   a) opt-in ativo e no nível mínimo configurado;
--   b) template APROVADO pela Meta para o passo (ou para a retomada);
--   c) freio de qualidade/erros livre;
--   d) teto do dia limitado a 20% do degrau de mensagens da Meta.
-- Devolve template_nome: o ANA-02 não monta mais texto livre.
DROP FUNCTION IF EXISTS ana_claim_followups(int, timestamptz);

CREATE FUNCTION ana_claim_followups(p_limite int DEFAULT 1, p_agora timestamptz DEFAULT now())
RETURNS TABLE (phone text, nome text, proxima_acao text, followup_step int,
               resumo_interno text, template_nome text)
LANGUAGE plpgsql AS $fn$
DECLARE
  v_agora    timestamptz := p_agora;
  v_sp       timestamp   := v_agora AT TIME ZONE 'America/Sao_Paulo';
  v_hora     numeric     := extract(hour FROM v_sp) + extract(minute FROM v_sp) / 60.0;
  v_dow      int         := extract(isodow FROM v_sp);
  v_hoje     date        := v_sp::date;
  v_ini      numeric     := 8.0;
  v_fim      numeric     := 17.5;
  v_atraso   numeric;
  v_teto     int;
  v_teto_h   int;
  v_limite_m int;
  v_usado    int;
  v_restante int;
  v_na_hora  int;
  v_ultimo   timestamptz;
  v_min_rest numeric;
  v_gap      numeric;
  v_nivel    int;
BEGIN
  -- 0. chave geral de suspensão
  IF coalesce((SELECT valor FROM ana_config WHERE chave = 'followup_envios_suspensos'), 'true') = 'true'
    THEN RETURN;
  END IF;

  -- 0b. canal oficial: freio de qualidade / erros (suspende a chave geral)
  IF ana_followup_freio_aplicar(v_agora) IS NOT NULL THEN RETURN; END IF;

  -- 1. janela seg–sex, com início variável de 0 a 45 min
  v_atraso := (abs(hashtext(v_hoje::text)) % 46) / 60.0;
  IF v_dow > 5 OR v_hora < v_ini + v_atraso OR v_hora >= v_fim THEN RETURN; END IF;

  -- 2. teto do dia: o menor entre o teto configurado e 20% do degrau da Meta
  v_limite_m := floor(coalesce((SELECT valor FROM ana_config WHERE chave = 'meta_limite_mensagens_dia')::int, 250) * 0.2);
  SELECT least(coalesce((SELECT valor FROM ana_config WHERE chave = 'followup_teto_diario')::int, 0), v_limite_m)
    INTO v_teto;
  SELECT count(*) INTO v_usado FROM ana_envios_log
   WHERE tipo = 'follow_up'
     AND (enviado_em AT TIME ZONE 'America/Sao_Paulo')::date = v_hoje;
  v_restante := v_teto - v_usado;
  IF v_restante < 1 THEN RETURN; END IF;

  -- 3. teto da hora corrida
  SELECT coalesce((SELECT valor FROM ana_config WHERE chave = 'followup_teto_hora')::int, 4) INTO v_teto_h;
  SELECT count(*) INTO v_na_hora FROM ana_envios_log
   WHERE tipo = 'follow_up' AND enviado_em > v_agora - interval '1 hour';
  IF v_na_hora >= v_teto_h THEN RETURN; END IF;

  -- 4. intervalo desde a última mensagem proativa (follow-up OU lembrete)
  SELECT max(enviado_em) INTO v_ultimo FROM ana_envios_log
   WHERE tipo IN ('follow_up', 'lembrete_vespera')
     AND (enviado_em AT TIME ZONE 'America/Sao_Paulo')::date = v_hoje;
  IF v_ultimo IS NOT NULL THEN
    v_min_rest := greatest(1, (v_fim - v_hora) * 60);
    v_gap := greatest(8, least(60, (v_min_rest / v_restante) * (0.6 + random() * 0.8)));
    IF v_agora < v_ultimo + make_interval(mins => v_gap::int) THEN RETURN; END IF;
  END IF;

  -- nível mínimo de opt-in exigido (explicito = 2, iniciou_conversa = 1)
  v_nivel := CASE coalesce((SELECT valor FROM ana_config WHERE chave = 'followup_optin_minimo'), 'explicito')
               WHEN 'iniciou_conversa' THEN 1 ELSE 2 END;

  -- 5. libera SEMPRE uma única mensagem por chamada
  RETURN QUERY
  WITH elegiveis AS (
    SELECT l.phone AS ph, t.nome AS tpl, t.idioma AS idi
    FROM ana_leads l
    JOIN meta_templates t
      ON t.status = 'aprovado'
     AND t.finalidade = CASE WHEN l.proxima_acao = 'follow_up_retomada' THEN 'retomada_confirmacao'
                             ELSE 'followup_d' || (CASE coalesce(l.followup_step, 0) + 1
                                                     WHEN 1 THEN '1' WHEN 2 THEN '3' WHEN 3 THEN '7'
                                                     WHEN 4 THEN '14' WHEN 5 THEN '30' END) END
    WHERE l.followup_due_at IS NOT NULL
      AND l.followup_due_at <= v_agora
      AND coalesce(l.opt_out, false)  = false
      AND coalesce(l.escalado, false) = false
      AND l.proxima_acao LIKE 'follow\_up%'
      AND coalesce(l.agendamento->>'status', 'nenhum') NOT IN ('confirmado', 'proposto')
      AND l.last_patient_msg_at IS NOT NULL
      AND coalesce(l.followup_step, 0) < 5
      AND EXISTS (                                       -- OPT-IN ativo e suficiente
        SELECT 1 FROM ana_optin o
         WHERE o.phone = l.phone AND o.status = 'ativo'
           AND (CASE o.nivel WHEN 'explicito' THEN 2 ELSE 1 END) >= v_nivel)
      AND NOT EXISTS (
        SELECT 1 FROM ana_envios_log e
         WHERE e.phone = l.phone
           AND (e.enviado_em AT TIME ZONE 'America/Sao_Paulo')::date = v_hoje)
      AND (SELECT count(*) FROM ana_envios_log e
            WHERE e.phone = l.phone AND e.tipo = 'follow_up'
              AND e.enviado_em > coalesce(l.last_patient_msg_at, '-infinity'::timestamptz)) < 2
    ORDER BY l.followup_due_at
    LIMIT 1
  ),
  reservados AS (
    UPDATE ana_leads l
       SET followup_due_at = NULL,
           followup_step   = coalesce(l.followup_step, 0) + 1,
           updated_at      = now()
      FROM elegiveis e WHERE l.phone = e.ph
    RETURNING l.phone, l.nome, l.proxima_acao, l.followup_step, l.resumo_interno, e.tpl, e.idi
  ),
  registrado AS (
    INSERT INTO ana_envios_log (phone, tipo, enviado_em)
    SELECT r.phone, 'follow_up', v_agora FROM reservados r
    RETURNING ana_envios_log.phone
  ),
  meta_reg AS (
    INSERT INTO meta_envios (phone, template_nome, idioma, passo)
    SELECT r.phone, r.tpl, r.idi, r.followup_step FROM reservados r
    RETURNING meta_envios.phone
  )
  SELECT r.phone, r.nome, r.proxima_acao, r.followup_step, r.resumo_interno, r.tpl
    FROM reservados r
   WHERE (SELECT count(*) FROM registrado) >= 0 AND (SELECT count(*) FROM meta_reg) >= 0;
END;
$fn$;

-- ---------------------------------------------------------------------
-- Para RELIGAR (só nesta ordem, e só com tudo verde):
--   1) Templates aprovados na Meta (meta_templates.status = 'aprovado') — o
--      workflow de sincronização preenche isto.
--   2) Nota do número GREEN (meta_qualidade_numero), também pela sincronização.
--   3) Opt-in explícito dos destinatários (ana_optin_registrar).
--   4) UPDATE ana_config SET valor='false' WHERE chave='followup_envios_suspensos';
--   O teto segue em 20/dia; só sobe de 10 em 10 após uma semana com taxa de
--   resposta acima de ~30% e nota GREEN.
-- Para SUSPENDER a qualquer momento:
--   UPDATE ana_config SET valor='true' WHERE chave='followup_envios_suspensos';
-- ---------------------------------------------------------------------

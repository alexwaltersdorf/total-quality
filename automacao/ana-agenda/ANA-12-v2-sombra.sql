-- ANA-12 — Ana atendendo pelo Chatwoot (v2), MODO SOMBRA.
-- Cria só duas tabelas novas, isoladas. Não altera nenhuma tabela, função ou configuração existente.
-- Idempotente: pode rodar de novo.
--
--   ana_v2_midia_texto  texto extraído de imagem / PDF / áudio do paciente (o arquivo em si nunca é guardado — LGPD)
--   ana_v2_decisoes     o que a Ana RESPONDERIA, e por quê. Em modo sombra nada é enviado ao paciente.
--
-- Ambas guardam conteúdo de conversa (dado sensível de saúde): RLS ligado, sem política = só o papel
-- do servidor (n8n/postgres) lê e escreve.

CREATE TABLE IF NOT EXISTS ana_v2_midia_texto (
  message_id text PRIMARY KEY,                  -- 'cw-<conta>-<id da mensagem no Chatwoot>'
  phone      text NOT NULL,
  tipo       text,                              -- imagem | pdf | audio
  texto      text NOT NULL,                     -- já no formato que a IA lê
  criado_em  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ana_v2_midia_texto_phone_idx ON ana_v2_midia_texto (phone, criado_em DESC);

CREATE TABLE IF NOT EXISTS ana_v2_decisoes (
  id             bigserial PRIMARY KEY,
  input_id       text NOT NULL UNIQUE,          -- mensagem do paciente que disparou a resposta
  phone          text NOT NULL,
  conta_id       bigint,
  conversa_id    bigint,
  conv_status    text,                          -- status da conversa no Chatwoot (pending / open / ...)
  modo           text NOT NULL DEFAULT 'sombra',
  pode_responder boolean,
  motivo         text,                          -- por que pode / não pode responder
  resposta       text,                          -- texto que seria enviado
  dados          jsonb,                         -- bloco ###DADOS### já validado (lead, escalada, follow-up)
  escalar        boolean,
  orcamento      boolean,                       -- a resposta traz orçamento montado por código
  erro           text,
  origem_anuncio jsonb,                         -- ctwa_clid / referral, se o Chatwoot repassou
  execucao       text,
  criado_em      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ana_v2_decisoes_phone_idx ON ana_v2_decisoes (phone, criado_em DESC);

ALTER TABLE ana_v2_midia_texto ENABLE ROW LEVEL SECURITY;
ALTER TABLE ana_v2_decisoes    ENABLE ROW LEVEL SECURITY;

COMMENT ON TABLE ana_v2_decisoes IS 'ANA-12 modo sombra: respostas que a Ana enviaria pelo Chatwoot. Nada aqui foi enviado ao paciente.';

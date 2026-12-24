-- Central de laudos — Total Quality
-- Rodar uma vez no Supabase da VPS (SQL editor do Studio), como postgres.
-- Idempotente: pode rodar de novo sem estragar nada.
--
-- O que cria:
--   laudos           um laudo (PDF) por linha, ligado a CPF + nascimento + data do exame
--   laudos_codigos   códigos de 6 dígitos enviados pelo WhatsApp e a sessão que eles abrem
--   laudos_eventos   trilha de auditoria (quem pediu código, quem baixou, quem enviou)
--   bucket 'laudos'  Storage privado, só PDF, até 15 MB
--   ana_config       laudos_pepper (gerado aqui), laudos_recepcao_senha, laudos_otp_webhook,
--                    laudos_otp_chave (os três últimos o Alex preenche — ver README.md)
--
-- Dado sensível de saúde (LGPD, art. 11): nenhuma tabela é legível pelo anon nem pelo
-- authenticated. Só a Edge Function 'laudos', com a service role, lê e escreve.
-- O CPF nunca é gravado em claro: só o HMAC-SHA256 com o pepper e uma máscara
-- (***.456.789-**) para a recepção reconhecer a linha.

create table if not exists public.laudos (
  id           uuid primary key default gen_random_uuid(),
  cpf_hash     text not null,
  cpf_mascara  text not null,
  paciente     text,                       -- nome, opcional, só para a recepção achar a linha
  nascimento   date not null,
  data_exame   date not null,
  exame        text not null,
  parceiro     text not null check (parceiro in
                 ('alvaro','evacenter','quore','neomed','sodre','total_quality','outro')),
  telefone     text not null,              -- 55 + DDD + número, só dígitos; destino do código
  arquivo      text,                       -- caminho no bucket 'laudos'
  tamanho      integer,
  status       text not null default 'pendente'
                 check (status in ('pendente','disponivel','removido')),
  enviado_em   timestamptz not null default now(),
  liberado_em  timestamptz,
  removido_em  timestamptz
);
create index if not exists laudos_busca_idx
  on public.laudos (cpf_hash, nascimento, data_exame) where status = 'disponivel';
create index if not exists laudos_recentes_idx on public.laudos (enviado_em desc);

create table if not exists public.laudos_codigos (
  id               uuid primary key default gen_random_uuid(),
  cpf_hash         text not null,
  nascimento       date not null,
  data_exame       date not null,
  codigo_hash      text not null,
  ip_hash          text,
  criado_em        timestamptz not null default now(),
  expira_em        timestamptz not null,
  tentativas       integer not null default 0,
  usado_em         timestamptz,
  sessao_hash      text,
  sessao_expira_em timestamptz
);
create index if not exists laudos_codigos_cpf_idx on public.laudos_codigos (cpf_hash, criado_em desc);
create index if not exists laudos_codigos_ip_idx  on public.laudos_codigos (ip_hash, criado_em desc);
create index if not exists laudos_codigos_sessao_idx on public.laudos_codigos (sessao_hash);

create table if not exists public.laudos_eventos (
  id         bigserial primary key,
  laudo_id   uuid references public.laudos(id),
  codigo_id  uuid references public.laudos_codigos(id),
  evento     text not null check (evento in
               ('enviado','removido','codigo_pedido','codigo_sem_laudo','codigo_ok',
                'codigo_errado','codigo_bloqueado','baixou','limite')),
  ip_hash    text,
  criado_em  timestamptz not null default now()
);
create index if not exists laudos_eventos_laudo_idx on public.laudos_eventos (laudo_id);

alter table public.laudos          enable row level security;
alter table public.laudos_codigos  enable row level security;
alter table public.laudos_eventos  enable row level security;
revoke all on public.laudos, public.laudos_codigos, public.laudos_eventos from anon, authenticated;
revoke all on sequence public.laudos_eventos_id_seq from anon, authenticated;

-- Storage privado: sem policy para anon/authenticated, só a service role acessa.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('laudos', 'laudos', false, 15728640, array['application/pdf'])
on conflict (id) do update
  set public = false, file_size_limit = 15728640, allowed_mime_types = array['application/pdf'];

-- Pepper do HMAC: gerado uma vez. NUNCA trocar depois de haver laudo gravado —
-- os hashes de CPF antigos deixariam de bater e os laudos sumiriam da busca.
insert into public.ana_config (chave, valor)
values ('laudos_pepper', replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', ''))
on conflict (chave) do nothing;

-- Vazios de propósito: o Alex preenche (README.md, "Implantação").
--   laudos_recepcao_senha  hash PBKDF2 da senha da recepção (mesmo formato de historico_senha)
--   laudos_otp_webhook     URL do webhook do n8n que manda o código pelo WhatsApp 0800
--   laudos_otp_chave       segredo que a função manda no cabeçalho x-chave para o n8n
insert into public.ana_config (chave, valor) values
  ('laudos_recepcao_senha', ''),
  ('laudos_otp_webhook', ''),
  ('laudos_otp_chave', '')
on conflict (chave) do nothing;

-- Retenção: o laudo original fica no sistema do parceiro; a cópia aqui é só para
-- entrega. Apaga o arquivo e marca a linha como removida depois de N dias.
create or replace function public.laudos_expurgar(dias integer default 180)
returns integer language plpgsql security definer set search_path = public as $$
declare n integer;
begin
  delete from storage.objects o
   using public.laudos l
   where o.bucket_id = 'laudos' and o.name = l.arquivo
     and l.status <> 'removido' and l.enviado_em < now() - make_interval(days => dias);
  update public.laudos set status = 'removido', removido_em = now()
   where status <> 'removido' and enviado_em < now() - make_interval(days => dias);
  get diagnostics n = row_count;
  delete from public.laudos_codigos where criado_em < now() - interval '30 days';
  return n;
end $$;
revoke all on function public.laudos_expurgar(integer) from anon, authenticated, public;

-- Para ligar a retenção automática (pg_cron já é usado pela Jornada):
-- select cron.schedule('laudos-expurgo', '17 6 * * *', $$select public.laudos_expurgar(180)$$);

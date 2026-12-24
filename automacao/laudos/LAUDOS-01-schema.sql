-- Central de laudos — Total Quality
-- Rodar uma vez no Supabase da VPS (SQL editor do Studio), como postgres.
-- Idempotente: pode rodar de novo sem estragar nada.
--
-- Entrada do paciente: CPF + data de nascimento + Senha NET do protocolo do Atria
-- (Avantix), a mesma impressa na via do paciente junto com a Ordem de serviço.
--
-- O que cria:
--   laudos           um laudo (PDF) por linha, ligado a CPF + nascimento + Senha NET
--   laudos_sessoes   acesso aberto depois de CPF, nascimento e senha conferidos (15 min)
--   laudos_eventos   trilha de auditoria e contagem de tentativas (limite por CPF e IP)
--   bucket 'laudos'  Storage privado, só PDF, até 15 MB
--   ana_config       laudos_pepper (gerado aqui) e laudos_recepcao_senha (o Alex preenche)
--
-- Dado sensível de saúde (LGPD, art. 11): nenhuma tabela é legível pelo anon nem pelo
-- authenticated. Só a Edge Function 'laudos', com a service role, lê e escreve.
-- CPF e Senha NET nunca são gravados em claro: só o HMAC-SHA256 com o pepper. O CPF
-- tem também uma máscara (***.456.789-**) para a recepção reconhecer a linha.

create table if not exists public.laudos (
  id           uuid primary key default gen_random_uuid(),
  cpf_hash     text not null,
  cpf_mascara  text not null,
  senha_hash   text not null,              -- HMAC da Senha NET do protocolo
  os           text not null,              -- Ordem de serviço do Atria (sem dado de saúde)
  paciente     text,                       -- nome, opcional, só para a recepção achar a linha
  nascimento   date not null,
  data_exame   date not null,
  exame        text not null,
  parceiro     text not null check (parceiro in
                 ('alvaro','evacenter','quore','neomed','sodre','total_quality','outro')),
  telefone     text,                       -- opcional: 55 + DDD + número, só dígitos
  arquivo      text,                       -- caminho no bucket 'laudos'
  tamanho      integer,
  status       text not null default 'pendente'
                 check (status in ('pendente','disponivel','removido')),
  enviado_em   timestamptz not null default now(),
  liberado_em  timestamptz,
  removido_em  timestamptz
);
create index if not exists laudos_busca_idx
  on public.laudos (cpf_hash, nascimento, senha_hash) where status = 'disponivel';
create index if not exists laudos_recentes_idx on public.laudos (enviado_em desc);
create index if not exists laudos_os_idx on public.laudos (os);

create table if not exists public.laudos_sessoes (
  id           uuid primary key default gen_random_uuid(),
  cpf_hash     text not null,
  nascimento   date not null,
  senha_hash   text not null,
  sessao_hash  text not null unique,
  ip_hash      text,
  criado_em    timestamptz not null default now(),
  expira_em    timestamptz not null
);

create table if not exists public.laudos_eventos (
  id         bigserial primary key,
  laudo_id   uuid references public.laudos(id),
  sessao_id  uuid references public.laudos_sessoes(id),
  cpf_hash   text,
  evento     text not null check (evento in
               ('enviado','removido','login_ok','login_falhou','limite','baixou')),
  ip_hash    text,
  criado_em  timestamptz not null default now()
);
create index if not exists laudos_eventos_laudo_idx on public.laudos_eventos (laudo_id);
create index if not exists laudos_eventos_cpf_idx on public.laudos_eventos (cpf_hash, criado_em desc);
create index if not exists laudos_eventos_ip_idx  on public.laudos_eventos (ip_hash, criado_em desc);

alter table public.laudos          enable row level security;
alter table public.laudos_sessoes  enable row level security;
alter table public.laudos_eventos  enable row level security;
revoke all on public.laudos, public.laudos_sessoes, public.laudos_eventos from anon, authenticated;
revoke all on sequence public.laudos_eventos_id_seq from anon, authenticated;

-- Storage privado: sem policy para anon/authenticated, só a service role acessa.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('laudos', 'laudos', false, 15728640, array['application/pdf'])
on conflict (id) do update
  set public = false, file_size_limit = 15728640, allowed_mime_types = array['application/pdf'];

-- Pepper do HMAC: gerado uma vez. NUNCA trocar depois de haver laudo gravado —
-- os hashes de CPF e senha antigos deixariam de bater e os laudos sumiriam da busca.
insert into public.ana_config (chave, valor)
values ('laudos_pepper', replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', ''))
on conflict (chave) do nothing;

-- Vazio de propósito: o Alex preenche com o hash PBKDF2 da senha da recepção
-- (mesmo formato de historico_senha — README.md, "Implantação").
insert into public.ana_config (chave, valor) values ('laudos_recepcao_senha', '')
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
  delete from public.laudos_sessoes where criado_em < now() - interval '30 days';
  return n;
end $$;
revoke all on function public.laudos_expurgar(integer) from anon, authenticated, public;

-- Para ligar a retenção automática (pg_cron já é usado pela Jornada):
-- select cron.schedule('laudos-expurgo', '17 6 * * *', $$select public.laudos_expurgar(180)$$);

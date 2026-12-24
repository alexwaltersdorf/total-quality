# Central de laudos — Total Quality

O paciente baixa o laudo no site da clínica, em **totalquality.med.br/resultados**, sem
precisar entrar no portal de cada parceiro (Álvaro, Evacenter, Quore, Neomed, Sodré).
A entrada usa o que o paciente já recebe no atendimento: o **protocolo do Atria** (Avantix),
com a **Ordem de serviço** e a **Senha NET**.

## Como funciona

```
Recepção ── /painel/laudos-recepcao.html ──(senha da recepção, PDF, O.S., Senha NET)──▶ Edge Function 'laudos'
                                                                                          ├─▶ Storage privado 'laudos'
                                                                                          └─▶ tabela laudos
Paciente ── /resultados ──(CPF + nascimento + Senha NET)──▶ 'laudos' ──▶ lista do protocolo e PDF
```

1. **A recepção sobe o PDF** baixado do portal do parceiro, com CPF, nascimento, Ordem de
   serviço, Senha NET, data do exame, exame e parceiro (WhatsApp opcional). Vários laudos
   do mesmo protocolo: a tela mantém os dados do paciente e pede só exame e PDF.
2. **O paciente informa CPF, nascimento e a Senha NET** do protocolo. Se os três baterem com
   um laudo liberado, vê a lista daquele protocolo e baixa o PDF. O acesso vale 15 minutos.
3. **Resposta igual** para CPF sem laudo, senha errada e laudo ainda não liberado.

## Segurança e LGPD (laudo é dado sensível, art. 11)

| Regra | Onde |
|---|---|
| CPF e Senha NET nunca em claro: HMAC-SHA256 com pepper (`ana_config.laudos_pepper`); CPF também em máscara `***.456.789-**` | `edge-laudos.ts`, `LAUDOS-01-schema.sql` |
| Tabelas e bucket sem acesso de `anon`/`authenticated` (RLS ligado, sem policy) | `LAUDOS-01-schema.sql` |
| Mesma resposta para "não confere", sem dizer qual campo errou | `entrar()` |
| 5 tentativas erradas por CPF e 20 por IP a cada hora; depois, bloqueio até a hora virar (mesmo com a senha certa) | `entrar()` |
| Acesso de 15 min preso ao protocolo (CPF + nascimento + senha) | `laudos_sessoes`, `baixar()` |
| PDF passa pela função (nunca URL pública), `content-disposition: attachment`, `no-store` | `baixar()` |
| Caminho do arquivo sem CPF, nome ou O.S. (`AAAA-MM/<uuid>.pdf`); só `%PDF` até 15 MB | `recEnviar()` |
| CORS só para `totalquality.med.br`; dado só no corpo do POST, nunca em URL | função e `client/src/lib/laudos.ts` |
| Senha da recepção em PBKDF2 (formato de `historico_senha`), guardada só na memória da aba | tela da recepção |
| Cópia apagada após 180 dias (`laudos_expurgar`), trilha em `laudos_eventos` | `LAUDOS-01-schema.sql` |
| Travas automáticas no build | `server/central-laudos.test.ts` |

**Ponto a confirmar com a Avantix:** no protocolo de teste, os 4 últimos dígitos da Senha NET
coincidiam com o dia e o mês de nascimento. Se a senha for calculada a partir de dados do
paciente, ela protege pouco (quem sabe o nascimento acerta metade). Pedir à Avantix que a
Senha NET seja aleatória, ou trocar a entrada para um código gerado pela própria central.

## Implantação (uma vez)

1. **Banco:** rodar `LAUDOS-01-schema.sql` no SQL editor do Supabase da VPS.
2. **Função:** publicar `edge-laudos.ts` como Edge Function **`laudos`**, com
   `verify_jwt` **desligado** (como `jornada` e `historico`).
3. **Senha da recepção:** gerar o hash e gravar —
   ```python
   import secrets, hashlib, base64
   senha = '-'.join(''.join(secrets.choice('abcdefghijkmnopqrstuvwxyz23456789')
                            for _ in range(5)) for _ in range(4))
   sal, it = secrets.token_bytes(16), 200_000
   h = hashlib.pbkdf2_hmac('sha256', senha.encode(), sal, it, dklen=32)
   b64 = lambda b: base64.b64encode(b).decode()
   print(senha, f'pbkdf2${it}${b64(sal)}${b64(h)}', sep='\n')
   ```
   ```sql
   UPDATE ana_config SET valor = '<o hash>' WHERE chave = 'laudos_recepcao_senha';
   ```
4. **Teste ponta a ponta:** subir um PDF de teste com o seu protocolo em
   `/painel/laudos-recepcao.html`, abrir `/resultados` e baixar com CPF, nascimento e Senha NET.
5. **Liberar no site** (um PR): apagar `noindex: true` da rota `/resultados` em
   `server/_core/routes-metadata.ts` e trocar `RESULTADOS_URL` em
   `client/src/components/Navbar.tsx` para `"/resultados"`.
6. **Opcional:** ligar a retenção automática —
   `select cron.schedule('laudos-expurgo', '17 6 * * *', $$select public.laudos_expurgar(180)$$);`

Até o passo 5, `/resultados` existe mas fica fora do Google e do menu.

## Automatizar a Senha NET (sem a recepção digitar)

A Senha NET nasce no Atria. Para a central recebê-la sozinha, em ordem de preferência:

1. **Integração oficial da Avantix:** API, webservice ou exportação diária (CSV/planilha)
   com, por atendimento: Ordem de serviço, CPF, nascimento, Senha NET, exames e data
   prevista. Um fluxo do n8n lê e grava numa tabela de protocolos; a recepção passa a
   escolher a O.S. e só sobe o PDF.
2. **Banco do Atria só para leitura** (se o Atria for instalado num servidor da clínica):
   um usuário de banco sem permissão de escrita e uma consulta agendada que envia as mesmas
   colunas para a central.
3. **Laudo externo anexado no próprio Atria:** perguntar se o Atria/UniPACS aceita anexar o
   PDF de outro parceiro na O.S. Se aceitar, o portal da Avantix vira a central e nenhuma
   senha precisa sair do Atria.

Não usar robô que entra no Atria com usuário e senha da clínica: guarda uma senha que vê
todos os pacientes, pode violar o contrato com a Avantix e quebra a cada mudança de tela.

## Operação

- **Trocar a senha da recepção:** repetir o passo 3.
- **Paciente diz que não consegue entrar:** conferir na lista da recepção se o laudo está
  "Liberado" e se a O.S. é a do protocolo dele. Laudo com dado errado: remover e subir de novo.
- **Paciente perdeu o protocolo:** a recepção reimprime no Atria.
- **Nunca trocar `laudos_pepper`** depois de haver laudo gravado: os laudos somem da busca.
- **Auditoria:** `select evento, count(*) from laudos_eventos where criado_em > now() - interval '7 days' group by 1;`

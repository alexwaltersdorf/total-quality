# Central de laudos — Total Quality

O paciente baixa o laudo no site da clínica, em **totalquality.med.br/resultados**, sem
precisar entrar no portal de cada parceiro (Álvaro, Evacenter, Quore, Neomed, Sodré).

## Como funciona

```
Recepção ── /painel/laudos-recepcao.html ──(senha, PDF)──▶ Edge Function 'laudos' ──▶ Storage privado 'laudos'
                                                                     │                    + tabela laudos
Paciente ── /resultados ──(CPF + nascimento + data do exame)──▶ 'laudos' ──▶ n8n ──▶ WhatsApp 0800 (código)
         ◀──────────────────────(código de 6 dígitos)──────────▶ 'laudos' ──▶ lista e PDF
```

1. **A recepção sobe o PDF** baixado do portal do parceiro, com CPF, nascimento, data do
   exame, WhatsApp do paciente, exame e parceiro. O laudo fica liberado na hora.
2. **O paciente informa CPF, nascimento e data do exame.** A resposta é sempre a mesma,
   com ou sem laudo: a página nunca confirma que alguém fez exame.
3. **Se houver laudo, o código vai para o WhatsApp do cadastro** (modelo de autenticação
   da Meta, pelo 0800). Vale 10 minutos e aceita 5 tentativas.
4. **Com o código, o paciente vê os laudos daquela data e baixa o PDF.** O acesso vale
   15 minutos; cada download fica registrado.

Depois, cada parceiro pode ser automatizado (API ou PDF por e-mail) gravando na mesma
tabela — a página do paciente não muda.

## Segurança e LGPD (laudo é dado sensível, art. 11)

| Regra | Onde |
|---|---|
| CPF nunca em claro: HMAC-SHA256 com pepper (`ana_config.laudos_pepper`) e máscara `***.456.789-**` | `edge-laudos.ts`, `LAUDOS-01-schema.sql` |
| Tabelas e bucket sem acesso de `anon`/`authenticated` (RLS ligado, sem policy) | `LAUDOS-01-schema.sql` |
| Mesma resposta com ou sem laudo; envio do código em segundo plano para o tempo não denunciar | `solicitar()` |
| Limites: 3 pedidos de código por CPF/hora, 10 por IP/hora, 5 tentativas por código | `edge-laudos.ts` |
| PDF passa pela função (nunca URL pública), `content-disposition: attachment`, `no-store` | `baixar()` |
| Caminho do arquivo sem CPF nem nome (`AAAA-MM/<uuid>.pdf`); só `%PDF` até 15 MB | `recEnviar()` |
| CORS só para `totalquality.med.br`; dado só no corpo do POST, nunca em URL | função e `client/src/lib/laudos.ts` |
| Senha da recepção em PBKDF2 (formato de `historico_senha`), guardada só na memória da aba | tela da recepção |
| Cópia apagada após 180 dias (`laudos_expurgar`), trilha em `laudos_eventos` | `LAUDOS-01-schema.sql` |
| Travas automáticas no build | `server/central-laudos.test.ts` |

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
4. **Modelo do WhatsApp:** cadastrar `LAUDOS-02-modelo-meta.json` (categoria
   Autenticação) na conta do 0800 e esperar a aprovação.
5. **n8n:** importar `LAUDOS-03-n8n-codigo-whatsapp.json`, trocar
   `TROCAR_PELO_PHONE_NUMBER_ID_DO_0800` e `TROCAR_PELO_VALOR_DE_laudos_otp_chave`,
   escolher a credencial Header Auth da Meta (a do ANA-11) e ativar. Depois:
   ```sql
   UPDATE ana_config SET valor = '<URL de produção do webhook>' WHERE chave = 'laudos_otp_webhook';
   UPDATE ana_config SET valor = '<o mesmo segredo do passo 5>' WHERE chave = 'laudos_otp_chave';
   ```
   (gerar o segredo com `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`)
6. **Teste ponta a ponta:** subir um PDF de teste com o seu CPF e WhatsApp em
   `/painel/laudos-recepcao.html`, abrir `/resultados`, receber o código e baixar.
7. **Liberar no site** (um PR): apagar `noindex: true` da rota `/resultados` em
   `server/_core/routes-metadata.ts` e trocar `RESULTADOS_URL` em
   `client/src/components/Navbar.tsx` para `"/resultados"`.
8. **Opcional:** ligar a retenção automática —
   `select cron.schedule('laudos-expurgo', '17 6 * * *', $$select public.laudos_expurgar(180)$$);`

Até o passo 7, `/resultados` existe mas fica fora do Google e do menu.

## Operação

- **Trocar a senha da recepção:** repetir o passo 3.
- **Paciente diz que não recebeu o código:** conferir na lista da recepção se o laudo está
  "Liberado", a data do exame e o WhatsApp (mostrado mascarado). Laudo com dado errado:
  remover e subir de novo.
- **Nunca trocar `laudos_pepper`** depois de haver laudo gravado: os laudos somem da busca.
- **Auditoria:** `select evento, count(*) from laudos_eventos where criado_em > now() - interval '7 days' group by 1;`

## Próximas etapas (por parceiro)

Automatizar a chegada do PDF, sem a recepção: pedir a cada parceiro integração oficial
(API/webservice) ou envio automático do PDF por e-mail ao liberar. Nunca automatizar o
login nos portais com a senha da clínica (segurança, contrato e quebra fácil).

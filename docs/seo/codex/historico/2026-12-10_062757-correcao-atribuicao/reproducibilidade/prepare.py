from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json, subprocess

ROOT = Path(r'[caminho local]
REPO = ROOT/'work/tq-attribution-fix-20261210'
RUN = ROOT/'outputs/seo-total-quality/historico'/ (datetime.now(ZoneInfo('America/Sao_Paulo')).strftime('%Y-%m-%d_%H%M%S')+'-correcao-atribuicao')
RUN.mkdir(parents=True, exist_ok=False)
(ROOT/'work/attribution-20261210/run.txt').write_text(str(RUN),encoding='utf-8')
(RUN/'testes').mkdir()
data = {
 'lido_em':'2026-12-10T09:24:23.675746+00:00','banco':'postgres','fuso':'UTC',
 'origem':'Supabase Studio autenticado; SELECT agregado pela interface; resultado hexadecimal decodificado',
 'ads':{'registros':172,'vinculados':105,'marcados_enviados':0,'primeiro':'2026-10-30T13:05:20+00:00','ultimo':'2026-11-23T01:59:51+00:00'},
 'diario':[{'dia':'2026-11-20','registros':4},{'dia':'2026-11-21','registros':9},{'dia':'2026-11-22','registros':3}],
 'janela_diario':{'inicio_inclusivo':'2026-11-20T00:00:00-03:00','fim_exclusivo':'2026-12-10T00:00:00-03:00'},
 'dias_completos_sem_registro':17,'mensagens_total':64651,'mensagens_ultima':'2026-12-10T09:06:55.515508+00:00','cache_gerado_em':'2026-12-10T03:03:00.038555+00:00',
 'trigger':{'nome':'trg_ana_ads_vincula_codigo','funcao':'ana_ads_vincula_codigo','tgenabled':'O','evento':'AFTER INSERT ON public.ana_mensagens FOR EACH ROW','regex':'TQ-([A-HJ-NP-Z2-9]{5})','condicao':"new.role = 'user' and new.conteudo is not null",'vinculo':'codigo correspondente e phone is null'},
 'interpretacao':'Vinculados sao registros, nao pacientes unicos. Zero marcados_enviados nao comprova ausencia global de conversoes no Google. Sem coleta atual das contas de anuncios nesta etapa.'
}
(RUN/'supabase-agregado.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(RUN/'trigger-atribuicao.sql').write_text("""-- Corpo da funcao consultado em 10/12/2026; evidencia estatica, nao executar.
declare v_cod text;
begin
  if new.role = 'user' and new.conteudo is not null then
    v_cod := substring(upper(new.conteudo) from 'TQ-([A-HJ-NP-Z2-9]{5})');
    if v_cod is not null then
      update public.ana_ads_clicks
         set phone = new.phone, linked_at = now(), linked_message_id = new.id
       where codigo = 'TQ-' || v_cod and phone is null;
    end if;
  end if;
  return new;
end
""",encoding='utf-8')

p=REPO/'docs/gclid-e-conversoes-offline.md'
s=p.read_text(encoding='utf-8')
s=s.replace('## O problema medido', '> Revisao de engenharia: 10/12/2026. Mudanca preparada localmente, ainda nao publicada.\n> Metricas de setembro abaixo sao historicas. Nao usar como leitura atual da conta.\n\n## O problema medido em setembro (historico)')
a=s.index('### Uma variável liga e desliga tudo')
b=s.index('## O `utm_term` que grudava',a)
s=s[:a]+'''### Configuracao explicita de build

O build exige `VITE_ADS_CLICK_TRACKING_MODE=enabled|paused`:

- `enabled`: exige `VITE_ADS_CLICK_WEBHOOK_URL` HTTPS valido, caminho
  `/webhook/ads-whatsapp-click`, sem credenciais, query ou fragmento.
- `paused`: exige `ADS_CLICK_TRACKING_PAUSE_REASON` nao vazio; nao envia beacon.
- Ausencia ou erro de configuracao interrompe o build, em vez de publicar uma
  captura silenciosamente desativada. A CI usa pausa explicita somente para testes.

O workflow de deploy compila no **runner do GitHub**. As tres variaveis devem ser
configuradas em Repository variables e mapeadas no passo Build. Se a Hostinger
tambem recompilar o fonte, repetir a configuracao naquele ambiente. Mudar apenas
o ambiente do processo servidor depois do build nao altera o JavaScript servido.

`VITE_*` fica publico no bundle: URL de webhook nao e credencial. Nunca inserir
tokens ou segredos nesse endereco. Autenticacao/validacao/limites no receptor
continuam uma responsabilidade propria; esta mudanca nao os implementa.

Em runtime, a captura exige tambem consentimento de marketing, lido pela mesma
funcao usada pelo banner existente. Sem consentimento, sem configuracao valida
ou com falha no beacon, a mensagem e a abertura do WhatsApp sao preservadas.
`sendBeacon=true` significa **aceite na fila do navegador**, nao entrega ou
persistencia. Reconciliar pelo banco, sem chamar um clique de agendamento.

Em 10/12/2026, leitura estatica do Supabase confirmou o trigger ativo
`trg_ana_ads_vincula_codigo` em `ana_mensagens`, que usa
`substring(upper(new.conteudo) from 'TQ-([A-HJ-NP-Z2-9]{5})')` em mensagens `user`.
Portanto `[TQ-XXXXX]` e compativel. A funcao liga somente registros cujo `phone`
ainda e nulo. Isto valida o formato, mas nao prova entrega ponta a ponta nem
resolve a eventual chegada da mensagem antes do registro do clique.

''' + s[b:]
a=s.index('## O gclid não entra no lead')
s=s[:a]+'''## Separacao dos identificadores

`getAdClickIds()` continua separado de `getUTMForAPI()`. Desde 29/10/2026,
`lead.create` aceita os identificadores pelo caminho proprio
`getLeadClickIdsForAPI`. Nao generalizar a antiga restricao HTTP 400 a todos os
payloads atuais. Esta mudanca nao altera o contrato do lead nem a planilha.

## Procedimento de ativacao e aceite

1. Revisar o patch e confirmar o ambiente/receptor de destino. Nenhuma variavel
   de producao foi alterada por esta preparacao. O push na main dispara deploy:
   configurar as variaveis antes do merge autorizado. Para manter a pausa, usar
   `paused` com justificativa; para ativar, `enabled` e URL validada.
2. Executar testes e build com a mesma configuracao no runner e em qualquer
   build independente da Hostinger. Segredos nao pertencem a `VITE_*`.
3. Em ambiente de homologacao, usar somente dados sinteticos: aceite de
   consentimento, clique, uma linha gravada e uma mensagem com codigo vinculado;
   repeticao do mesmo codigo nao deve duplicar. Testar tambem consentimento
   negado, recusa da fila e indisponibilidade do receptor. Sem disparar conversao
   real nem mensagem a paciente. Este teste integrado ainda esta pendente.
4. Apos publicacao autorizada, inspecionar o artefato servido e reconciliar
   registros agregados por 7 dias. So uma verificacao HTTP 200 nao comprova a
   captura. Manter fallback do WhatsApp e possibilidade de pausa justificada.
5. Tratar ADS-02 e conversoes offline como outra etapa: revalidar acao, credencial,
   consentimento, deduplicacao, evidencia de agendamento e limites aplicaveis.
   Nao criar/ativar automaticamente nem transformar clique em conversao primaria.
6. Modelos de Machine Learning pagos permanecem inelegiveis enquanto o historico
   tiver lacuna e atribuicao sem reconciliacao. Nao preencher dias perdidos com
   previsoes nem atribuir automaticamente a origem paga ou organica.

## Evidencias e limites da revisao de 10/12/2026

Leitura agregada: 172 registros, 105 vinculados, 0 marcados como enviados, ultimo
clique em 22/11/2026 22:59:51 (America/Sao_Paulo). Sao 17 dias completos ate 09/12
sem registros. Mensagens continuam ate 10/12. Registros nao sao pessoas unicas;
marcador zero nao prova ausencia global de conversoes aceitas no Google.

O fonte atual e o workflow explicam a dependencia da variavel de build. Nao foi
inspecionado o conjunto de variaveis privadas do runner/Hostinger nem provada a
identidade fisica entre a conexao Postgres account 2 do n8n e o banco do Studio.
A compatibilidade do regex foi verificada; o teste integrado e a publicacao
permanecem pendentes. Dados historicos nao permitem quantificar vendas perdidas.

Referencias: [Vite: env e modo](https://vite.dev/guide/env-and-mode),
[MDN: sendBeacon](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/sendBeacon).
'''
p.write_text(s,encoding='utf-8')
print(RUN)

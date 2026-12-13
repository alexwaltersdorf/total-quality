# Time de dados e IA: Total Quality

Pedido do Alex em 13/12/2026: um time que estruture a análise de **Google Ads, Meta Ads e SEO (site, Maps e
busca)** para tornar a Total Quality referência em medicina diagnóstica no Litoral Norte. O fluxo segue o
organograma do curso "Dados, IA e Negócio" (pós em Data Science e IA, Anhanguera/UNIPDS):

> sistemas de origem → engenheiro de dados → analytics engineer → analista e analista de BI → cientista de dados
> → engenheiro de ML e engenheiro de IA → decisão automatizada em produção → drift → retreino → cientista

Os papéis são exercidos por **agentes** (Claude, GPT Codex e rotinas agendadas), com o Alex como dono do negócio
e da decisão final. Cada papel tem entregas com critério de aceite, e nenhuma entrega vai para produção sem o
Alex.

## Por que esta estrutura vai além da de uma grande empresa

Grandes empresas costumam ter cada papel num time diferente, com SEO, mídia paga e BI separados. Aqui o desenho
corrige cinco falhas comuns:

1. **Um registro de decisão com hipótese pré-registrada.** Toda mudança, de lance, de anúncio, de perfil do
   Google ou do site, nasce como linha de `historico.csv` com hipótese, métrica, critério de sucesso e janela,
   **antes** de ser aplicada. O veredito sai do número, não da opinião. Já funciona no Ads (H001–H023) e no SEO
   local (S001–S006).
2. **Pago, orgânico e Maps na mesma conta.** As frentes não competem por crédito: a pergunta é quanto exame a
   mais cada real ou cada mudança trouxe, contando a busca paga, a orgânica e o Maps juntos. Isso evita, por
   exemplo, pagar clique em "total quality caraguatatuba" que já viria pelo orgânico.
3. **Um contrato de dados testado a cada atualização.** As tabelas têm schema e regras checadas
   automaticamente. O caso do ID somado pelo Windsor (AW-14387808424 = 46 × 312778444) não se repete, porque
   vira teste.
4. **Conformidade como guarda-corpo de máquina.** CFM 2.336/2023, LGPD e "serviço não prestado" são testes que
   bloqueiam: no site eles já existem (`server/seo-content.test.ts`), e passam a valer também para anúncios,
   posts e artigos antes de publicar.
5. **Autonomia graduada pelo custo do erro**, como no curso: o agente age sozinho só onde o erro é barato e
   reversível; no meio, propõe; no resto, o Alex decide (ver "Níveis de autonomia").

## Métrica norte e guarda-corpos

**Métrica norte: exames agendados vindos dos canais digitais, por semana.** É tangível, como o curso pede, e
vem da planilha de leads, onde a coluna "agendou" cruza com o canal de origem, lida só de forma agregada. Ela
se traduz em dinheiro de forma conservadora, pelo valor por tipo de exame de `leadValues.ts`.

**Guarda-corpos** (não podem piorar enquanto a métrica norte sobe):

| Guarda-corpo | Limite | Fonte |
|---|---|---|
| Custo por exame agendado (Ads) | Não sobe mais de 20% em 28 dias | Ads + planilha |
| Gasto de pesquisa | ≤ R$ 156/dia (decisão de 05/10/2026) | Ads |
| Nota no Google | ≥ 4,6 | Perfil (Local Falcon) |
| Conformidade | Zero peça pública com promessa, superlativo, serviço não prestado ou sigla CRM | Testes e skill de compliance |
| LGPD | Zero dado de paciente fora da planilha | Revisão de PR |

**Índice de referência regional:** o placar do objetivo, revisto todo mês.
- **Mapa:** SoLV médio das 50 palavras do Local Falcon, grade fixa. Linha de base em 06/12/2026: 26,9%.
- **Busca:** posição e cliques orgânicos dos grupos de exame no Search Console.
- **IA:** presença nas respostas de IA (Google AI Mode e Gemini) nos scans "aimode" do Local Falcon.
- **Reputação:** nota e volume de avaliações contra os 5 concorrentes que lideram cada grupo (Sabin, Duclin,
  Biotox, Mult Imagem, Segtrab).

## Arquitetura de dados (camadas)

```
ORIGEM          Google Ads (920-715-3288) · Meta Ads · Search Console · Local Falcon (Maps e IA)
                · GA4 · planilha de leads (agregado) · perfil do Google
   │  ingestão: Windsor.ai (limite de 3 fontes!), Local Falcon, Sheets, exportações
   ▼
BRONZE          cópia fiel do que a fonte entregou, com data de extração (nunca editada)
   │  limpeza: tipos, nulos, grafias ("IG/Instagram"), deduplicação (Windsor repete linhas)
   ▼
PRATA           tabelas limpas por fonte: ads_campanha_dia, ads_termo_busca, gsc_consulta_dia,
   │            gsc_pagina_dia, maps_palavra_rodada, leads_semana_canal (agregado)
   │  modelo de dados: chaves comuns (data, grupo de exame, canal, campanha)
   ▼
OURO            fatos e métricas de negócio: fato_semana_grupo_exame (gasto, cliques, leads,
                agendamentos, posição orgânica, SoLV), métricas com definição única
   ▼
CONSUMO         painéis (Evolução SEO local, Monitor de palavras-chave), relatórios, modelos
```

**Onde mora hoje e para onde vai:**
- hoje, as camadas vivem como CSV versionado no repositório `SEO---Total-Quality` (`monitoramento/dados/`,
  `ads-otimizacao/dados/`, `seo-otimizacao/dados/`);
- o próximo passo é DuckDB com dbt (`dbt-duckdb`) sobre esses arquivos: SQL versionado, testes de schema e
  documentação gerada, sem servidor e sem custo;
- Spark e Airflow, citados no curso, não se justificam no volume da clínica (milhares de linhas por dia). A
  orquestração continua sendo as rotinas agendadas do Claude.

## Os papéis

### 1. Engenheiro de dados (ingestão)
**Quem:** rotinas agendadas do Claude (monitor de segunda, agente do Ads de sexta) e Codex para scripts.

**Entrega:** a fonte chega à camada bronze todo dia ou toda semana, com data de extração.

**Já existe:** Search Console diário desde 24/07/2025, Ads diário desde 15/09/2026, scans do Maps desde
ago/2026.

**Falta:**
- [ ] Meta Ads diário por campanha (o Windsor já lê a conta 427203942321758);
- [ ] leads e agendamentos por semana e canal, agregados da planilha v2 (sem nome nem telefone);
- [ ] termos de busca do Ads guardados semana a semana. Hoje só se leem 14 dias, e o histórico se perde.

**Critério de aceite:** carga sem duplicata, com alerta se a fonte vier vazia ou bloqueada (como o "Uh-oh!" do
Windsor), e o plano de fontes do Windsor documentado: no máximo 3, hoje Meta, Ads e Search Console.

### 2. Analytics engineer (modelo de dados)
**Quem:** Codex, que modela, e Claude, que revisa.

**Entrega:** camadas prata e ouro em SQL (dbt), com:
- **taxonomia única de grupos de exame**, partindo de `monitoramento/taxonomia.json` e servindo a busca, os
  anúncios, o Maps e os leads;
- **dicionário de métricas**, com uma definição por métrica (CPA, custo por agendamento, SoLV, ARP, posição
  ponderada por impressão, CTR), escrita uma vez e usada em todo painel;
- **testes de contrato:** chave única, nulos proibidos, faixas válidas (posição de 1 a 100, SoLV de 0 a 100),
  ID nunca somado.

**Critério de aceite:** o mesmo número aparece igual no painel do Ads, no painel de SEO e no relatório.

### 3a. Analista de dados (diagnóstico do passado)
**Quem:** Claude.

**Entrega:**
- diagnóstico com hipóteses, como a análise das 50 palavras do Local Falcon e as auditorias de Ads;
- frameworks do curso aplicados ao marketing:
  - funil impressão → clique → lead → conversa → agendamento, por canal (o gargalo é a maior queda);
  - coorte de leads por mês e canal;
  - Pareto de gasto por termo de busca.

**Regra do curso:** definir a pergunta antes de abrir o dado. A conclusão é hipótese até haver teste.

### 3b. Analista de BI (acompanhamento)
**Quem:** Claude, nos painéis.

**Entrega:**
- painel "Evolução do SEO local";
- monitor de palavras-chave;
- **painel executivo semanal** (a fazer): métrica norte, guarda-corpos e índice de referência regional numa
  tela, com a variação e a mudança registrada que explica cada salto.

**Regra:** cada número mostra de onde veio, e nenhum painel tem só query: cada painel responde a uma pergunta
de decisão.

### 4. Cientista de dados (prevê o futuro)
**Quem:** Claude e Codex, a partir do Módulo 4 do curso (estatística e A/B).

O curso manda preferir o modelo mais simples que resolve. Na ordem de valor para a clínica:
1. **Teste de incrementalidade em vez de opinião:**
   - pausa planejada de campanha por 2 semanas (geo ou tempo), medindo agendamentos totais e orgânicos,
     começando pelos termos de marca;
   - antes e depois com controle sintético para mudanças de SEO, usando como controle grupos de exame não
     tocados.
2. **Previsão de demanda por grupo de exame** (série temporal semanal com sazonalidade, feriados e verão do
   litoral), para dimensionar orçamento e equipe.
3. **Modelo de mix de mídia (MMM) leve:** quanto cada canal (Ads, Meta, orgânico, Maps) explica os
   agendamentos, com o resultado mostrado como intervalo.
4. **Priorização de palavras-chave:** ranqueia oportunidades por volume, distância até o top 3, valor do exame
   e custo de agir.

**Cuidados:**
- vazamento de dados (nenhuma variável causada pelo alvo);
- denominador certo;
- a ação muda o desfecho (o "paradoxo do monitoramento");
- **nada de pontuar paciente individual:** o dado é de saúde, e a modelagem é sempre agregada.

### 5. Engenheiro de ML (produção e monitoramento)
**Quem:** Codex no código e Claude nas rotinas.

**Entrega:** o modelo roda sozinho na rotina, com:
- registro de versão (código, dados e métrica);
- monitor de drift, como a mudança de distribuição dos termos de busca ou a queda de precisão da previsão;
- retreino quando o erro passa do limite.

Os avaliadores de `ads-otimizacao/avaliar.py` e `seo-otimizacao/avaliar.py` já são a primeira versão
disso, no caso de mudanças.

**Critério de aceite:** toda previsão é guardada e depois comparada com o real.

### 5'. Engenheiro de IA (agentes, RAG e guarda-corpos)
**Quem:** Claude.

**Entrega:**
- agentes com escopo fechado: agente do Ads, check-in diário, monitor de SEO, revisor de compliance;
- base de conhecimento com recuperação (RAG): o `CLAUDE.md` do repo de SEO, os registros e as auditorias;
- **guarda-corpos:**
  - travas no README de cada agente (o que pode, o que nunca pode);
  - nunca gastar crédito nem orçamento sem o Alex;
  - nunca publicar sem compliance;
  - nunca mesclar.

O curso pede copiloto e não agente solto: a IA faz o volume quando o risco é baixo.

## Níveis de autonomia (custo do erro × volume)

| Nível | O agente faz | Exemplos |
|---|---|---|
| **Automático** | Age e registra | Negativar termo fora do raio, de concorrente ou de serviço não prestado; ajustar CPA em ±20% com 5 ou mais conversões; atualizar painéis; avaliar vereditos |
| **Assistido** | Prepara, testa e pede o "sim" | PR no site; texto de perfil, post ou artigo; mudança de serviço no perfil; negativas em lote |
| **Humano** | Só recomenda, com números | Orçamento; pausar ou criar campanha; nome de médico; categorias do perfil; gastar crédito do Local Falcon; preço; serviço novo |

## Ritmo

| Quando | O quê | Quem |
|---|---|---|
| Diário, 18h | Check-in: PRs, redirecionamentos, Airticles | Rotina do Claude |
| Segunda | Coleta do Search Console, monitor e varredura de produção | Rotina do Claude |
| Sexta | Agente do Ads: coleta, vereditos, negativas dentro das travas | Rotina do Claude |
| A cada 4 semanas | Rodada do Local Falcon (50 palavras, 3×3, 2 km); vereditos do SEO local | Alex autoriza créditos; Claude avalia |
| Mensal | Índice de referência regional e relatório executivo | Claude |
| Trimestral | Teste de incrementalidade e revisão do MMM e da previsão | Claude + Codex, com o Alex |

## Roteiro

**Fase 1 (dez/2026 – jan/2027): fundação.**
- Meta Ads e leads agregados na camada bronze.
- Termos de busca históricos.
- Taxonomia única.
- Dicionário de métricas.
- Painel executivo semanal com a métrica norte.

**Fase 2 (fev – mar/2027): modelo de dados e testes.**
- dbt sobre DuckDB, com prata, ouro e testes de contrato.
- Primeiro teste de incrementalidade: os termos de marca no Ads.

**Fase 3 (abr – jun/2027): previsão e mix.**
- Previsão de demanda por grupo de exame.
- MMM leve.
- Priorização de palavras.

**Fase 4 (contínuo): produção.**
- Previsões guardadas e comparadas com o real.
- Drift monitorado.
- Retreino.
- Agentes com novas travas conforme o histórico mostrar o que é seguro automatizar.

## Pendências do Alex

- [ ] Autorizar a leitura agregada da planilha v2 (agendamentos por semana e canal) para a métrica norte.
- [ ] Confirmar a métrica norte: exames **agendados** ou **realizados**? O realizado é melhor, se a recepção
  registrar.
- [ ] Repetir a campanha do Local Falcon a cada 4 semanas (cerca de 450 créditos por rodada).
- [ ] Decidir quando fazer o primeiro teste de pausa (marca no Ads).

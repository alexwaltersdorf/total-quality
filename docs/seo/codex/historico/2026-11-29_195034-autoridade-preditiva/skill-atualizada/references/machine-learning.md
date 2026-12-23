# Machine Learning no SEO da Total Quality

Aplicar nas revisões semanais e análises avançadas solicitadas. O motor local é `scripts/ml_analysis.py`; o relatório continua obrigatoriamente HTML. Esta extensão não autoriza editar fontes, tracking, site ou prontuários.

Desde 29/11/2026, também seguir [crescimento-semantico-preditivo.md](crescimento-semantico-preditivo.md) e executar `scripts/seo_growth.py`: pesquisa atribuída de Koray, mapa de serviços/intenção, pares consulta×página, previsão temporal de cliques/impressões GSC e registro de experimentos. Não confundir agrupamento de desempenho, classificação editorial por regras e previsão treinada.

## Fontes e definições

Consultar `assets/fontes-ml.json` para os dois endereços indicados por Alex. Usar conectores disponíveis ou navegador autorizado. Nunca persistir senha na skill, automação, código, relatório ou linha de comando. Se a sessão expirar, registrar a indisponibilidade e continuar com fontes acessíveis; não apresentar dados antigos como recoletados.

- **Google Sheets, Total_Quality_Leads, aba Leads:** confirmar cabeçalhos, limites e filtros em cada leitura. Na primeira coleta havia 264/334 linhas visíveis. Não remover filtro compartilhado. Selecionar faixas limitadas; preservar apenas dia, canal e caminho da página/origem de interface, agregados antes de salvar. Se a seleção expandir, excluir imediatamente campos alheios. Não salvar exportação integral. Cabeçalhos originais incluem nome, telefone, email, endereço e termos livres: não reter esses campos. O nome “Leads” não comprova contato recebido: origens observadas são CTAs, incluindo telefone e WhatsApp. Validar instrumentação e deduplicação antes de tratar registros como pessoas únicas ou conversões reais.
- **Painel Jornada do Paciente:** ler somente indicadores agregados e datas no DOM visível. Os seletores de período `de` e `ate` e blocos `cxFunil`, `heroi`, `rodape` existiam na primeira coleta: redescobrir se mudarem. Pode percorrer dias pelo filtro, verificar datas/contagens e restaurar período original. Não clicar em recalcular servidor nem usar endpoints privados para contornar interface. Não ler/exportar pacientes ou mensagens. Reconciliar a série diária com o total do mesmo período exibido na interface.
- O painel conta conversas iniciadas no período, classificadas pelo estágio atingido até a leitura. “Agendou” vem da Agenda do Google, conforme definição do painel. Coortes recentes amadurecem: comparar conversão só com janela de maturação igual. Bloqueios e fila são posição atual, independentes do filtro. “Sem conversas” é zero reportado, não prova de integridade da ingestão.
- **GSC:** usar exportações verificadas; registrar datas de coleta e referência. Consultas visíveis podem não reconciliar com totais da propriedade. Posição média não é ranking local fixo. **GA4:** contexto de aquisição/eventos, nunca prova de agendamento.

Juntar fontes apenas por dia e caminho de página. Sem chave/instrumentação validadas, não atribuir agendamentos ao SEO nem dividir conversas por cliques de outra base como taxa de conversão. Não treinar perfis individuais ou segmentar pacientes por condição clínica. Trabalhar exclusivamente com contagens agregadas.

## Entradas do motor

Criar `dados-agregados/` no novo diretório da execução. Datas ISO, contagens inteiras não negativas, cabeçalhos exatos:

- `metadata.json`: datas, filtros, origem, definições, acessos indisponíveis, `panel_completeness_verified` (false até validar ingestão), `panel_all_totals` se disponível na interface. Nunca copiar datas da coleta inicial como atuais.
- `sheet-daily.csv`: date,total,google_organic,google_ads,direct,bing_organic,social,phone. Uma linha por dia observado; phone é subconjunto. Versão 1.1.0 admite também as colunas explicitamente verificadas `referral`, `other_campaign` e `unknown`, individualmente opcionais, sempre reconciliadas no total. Não preencher dias ausentes com zero nem converter canal desconhecido em direto/orgânico. Outros canais exigem extensão explícita do esquema.
- `panel-daily.csv`: date,conversations,replied,exam,date_discussed,scheduled,reported_empty. Uma linha por dia; reported_empty=1 apenas quando a interface informou ausência de conversas.
- `sheet-pages.csv`: page,records,organic,ads,other. Período idêntico ao GSC; organic agrega Google+Bing; ads é Google Ads. Caminhos sem parâmetros ou identificadores. Ausência no filtro não vira zero de leads.
- `gsc-queries.csv` e `gsc-pages.csv`: exportações comparativas de 28 dias do Search Console, formato português observado na primeira coleta (Últimos 28 dias/28 dias anteriores; Cliques, Impressões, CTR, Posição).

Fontes são opcionais: se inacessíveis, omitir seus CSVs, registrar a razão e executar demais módulos. Esquemas inesperados/dados inválidos falham explicitamente: corrigir somente transformações verificáveis ou entregar HTML com limitação. Nunca preencher resultados fictícios.

Executar em pasta de saída nova ou vazia:

```text
python scripts/ml_analysis.py --inputs CAMINHO/dados-agregados --output CAMINHO/modelos
python -m unittest discover -s tests -p test_ml_analysis.py
```

Dependências testadas: Python 3.12.10, NumPy 2.4.4, SciPy 1.18.0 e pandas 2.3.3; versões em `scripts/requirements-ml.txt`. Motor sem rede, instalação automática ou pickle.

## Métodos e interpretação

1. **Agrupamento diário conjunto:** K-means++ sobre log1p de registros Google Orgânico, Google Ads e conversas do painel, padronizados. Mínimo operacional de 24 dias observados em ambas as fontes; k=2 ou 3, grupos ≥5 dias, dez sementes/100 iterações. Menor erro de cada k, depois maior silhouette. Exibir tamanho, médias, fins de semana, silhouette e estabilidade ARI entre sementes válidas. Números de clusters não são identidades permanentes: comparar perfis entre semanas.
2. **Agrupamento SEO:** consultas ≥20 impressões atuais; mínimo 50 elegíveis. Features: log1p impressões, log1p posição média, raiz do CTR suavizado (cliques+0,5)/(impressões+1) e diferença de log1p impressões entre períodos. k=2..5, grupo mínimo max(5,3% da amostra). É agrupamento de desempenho, não compreensão semântica automática. Revisar exemplos antes de concluir intenção/oportunidade. Ausência na exportação anterior não prova inexistência de demanda anterior.
3. **Dias atípicos:** distância ao centro ordena inspeção; não é limiar estatístico ou anomalia confirmada. Considerar sazonalidade, filtros e captura como alternativas. Dias vazios e etapas não monotônicas são verificações determinísticas de qualidade, distintas do ML.
4. **Teste temporal:** Ridge alpha=1, dia da semana, tendência, lag7 e média dos7 dias passados. ≥56 dias consecutivos para piloto; quatro blocos de teste de7 dias, origem móvel e horizonte recursivo sem valores futuros. Comparar MAE com semana anterior e média histórica do mesmo dia da semana. Ajustar transformações somente no treino. Agendamento/estágios posteriores não são features.
5. **Projeção futura:** requer ≥84 dias consecutivos, ingestão validada, redução de MAE ≥10% contra melhor referência e vitória contra ambas em ≥3/4 blocos. São critérios conservadores desta rotina, não garantias estatísticas. Se elegível, gera sete dias e faixa empírica de erro do backtest, sem alegar cobertura probabilística calibrada. Se não, publicar no HTML o teste rejeitado e motivos, sem projeções futuras.

JSON registra versões, parâmetros, cobertura, centros, sementes, métricas e hashes. CSVs: clusters, backtest e associação por página. Ao ampliar histórico, não somar janelas sobrepostas nem duplicar dias: usar data da fonte e manter snapshots anteriores como versões, não observações independentes.

## Relatório HTML semanal

Resumo acionável; períodos/cobertura; modelos realmente executados e sua validação; padrões sem causalidade; oportunidades por página; até cinco ações, evidência e responsável sugerido; limites de atribuição/maturação; links para dados e resultados. Ausente significa não observado. HTML autocontido e responsivo, sem scripts externos, credenciais ou pacientes. SVG incorporado permitido. Usar template da skill e `render_report.py`; atualizar índice/ultima-coleta e pacote. Relatório ML complementar remete à auditoria original sem declarar recoleta técnica completa.

## Referências

- [K-means++ SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.vq.kmeans2.html)
- [Silhouette](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.silhouette_score.html)
- [Ridge](https://scikit-learn.org/stable/modules/linear_model.html#ridge-regression-and-classification)
- [Validação temporal](https://scikit-learn.org/stable/modules/cross_validation.html#time-series-split)
- [Vazamento de dados](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage)

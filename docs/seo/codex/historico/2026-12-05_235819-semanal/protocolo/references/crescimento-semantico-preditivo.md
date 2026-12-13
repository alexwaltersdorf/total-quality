# Crescimento SEO semântico e preditivo

Base incorporada em 29/11/2026 a pedido de Alex. Aplicar junto à auditoria semanal e ao protocolo de Machine Learning. Objetivo: melhorar visibilidade qualificada e clareza para solicitar exames/consultas que a Total Quality efetivamente oferece em Caraguatatuba. Não prometer ser o site mais visto, posição 1 ou aumento de receita.

## Pesquisa e grau de evidência

Fontes consultadas em 29/11/2026. Conservar URLs e data; revalidar documentos oficiais se a orientação mudar.

- **K1 — vídeo original:** [Topical Authority in 2027 and How Google Ranks Websites Now](https://www.youtube.com/watch?v=JjRqqRKjdkA), canal Koray Tuğberk GÜBÜR, publicado em 17/11/2026. Página e transcrição automática em inglês acessadas. Referências abaixo usam a transcrição; a descrição tem capítulos com tempos diferentes. Não tratar legendas automáticas como citação literal confiável.
- **K2 — artigo do autor:** [The Importance of Quality Thresholds and Predictive Ranking](https://www.oncrawl.com/technical-seo/importance-quality-thresholds-predictive-ranking/), 07/07/2022. Relato de caso e explicação proposta pelo autor; não valida causalidade nem transferência dos resultados para a clínica.
- **G1 — Google:** [Creating helpful, reliable, people-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content). Utilidade, confiança, autoria e revisão especializada são fundamentos editoriais; saúde exige cuidado especial. E-E-A-T não é um escore calculável desta rotina.
- **G2 — Google:** [AI features and your website](https://developers.google.com/search/docs/appearance/ai-features). Mantém requisitos e boas práticas de SEO; não exige um esquema especial para IA. Cumprir requisitos não garante indexação ou exibição.
- **G3 — Google:** [Guidance on generative AI content](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content) e [Spam policies](https://developers.google.com/search/docs/essentials/spam-policies). Automação sem valor pode caracterizar abuso de conteúdo em escala. Não aplicar compra/manipulação de links, avaliações fabricadas, doorway pages ou spam social.
- **G4 — Google:** [Link best practices](https://developers.google.com/search/docs/crawling-indexing/links-crawlable). Usar links rastreáveis e âncoras descritivas e contextualizadas.

Síntese limitada de K1: aos 2:05–5:26, Koray apresenta sua interpretação de avaliação econômica de documentos pelo buscador; aos 6:28–8:03 discute apresentação visual; aos 29:16–31:28 relaciona cobertura, histórico e granularidade da informação; aos 34:47–38:19 distingue núcleo comercial, conteúdo de apoio e contexto da fonte. Sua fórmula conceitual não é fórmula pública de ranking do Google. A implementação abaixo é uma adaptação operacional da clínica, não um algoritmo do autor ou do Google.

Não transformar menções a patentes, vazamentos, janelas de core updates, “primeiras frases”, limites de bytes ou satisfação de cliques em regras confirmadas de produção. Não existe número mágico de palavras, frequência garantida de publicação, divisão universal de parágrafos ou limiar de autoridade aqui. Layout deve ajudar o leitor; não vender “chunking” como truque comprovado.

## Três camadas que não devem ser confundidas

1. **SEO semântico editorial:** organizar entidades, serviços, intenções e relações entre páginas. A classificação inicial usa regras auditáveis, admite ambiguidade e exige revisão humana. Não é ML treinado.
2. **Modelos do buscador:** interpretações externas sobre seleção e classificação de documentos. Não temos acesso ao modelo do Google. “Predictive information retrieval” não significa que podemos antecipar posições da clínica.
3. **Previsão local de desempenho:** testar cliques e impressões diários da própria propriedade no Search Console, independentemente do modelo de conversas do painel. Só publicar projeções que passem os critérios de validação. Não medir tamanho total do mercado com impressões do próprio site.

## Mapa de oferta, temas e clareza

Ler `assets/mapa-servicos-seo.json`. Os 17 grupos são ponto de partida, não cadastro clínico definitivo. Revalidar oferta e URL, disponibilidade, público atendido, responsável, convênios, preparo e prazos. Informação desconhecida fica pendente. Mamografia com redirecionamento para ultrassom não autoriza anunciar mamografia. Não inferir ecocardiograma da existência de cardiologista.

Separar:
- núcleo comercial: serviço + localização, com forma concreta de solicitar atendimento;
- apoio informacional: dúvidas relacionadas ao serviço, respondidas com evidência e revisão médica;
- contexto institucional: quem presta o serviço, endereço, profissionais e meios de contato verificados.

Manter home, laboratório, exames de sangue e artigos com papéis distintos. Registrar uma relação `serviço → atributo → informação verificada → fonte → data → responsável`. Exemplo de atributo: modalidade de atendimento. Não inventar seu valor para completar a tabela.

Para cada grupo, revisar o conteúdo já existente antes de criar URLs. Uma dúvida pode caber em uma frase, seção ou página: decidir pela intenção distinta, profundidade útil, capacidade de manter informação e evidência de procura. Consultas sugeridas são hipóteses sem volume medido. Não criar páginas para cada variação ortográfica, bairro ou sigla automaticamente.

Aplicar a diretriz “O cliente quer clareza para dar o próximo passo”: o início da página deve esclarecer o serviço e local; corpo com informações operacionais verificadas, limites e autoria; ação de contato compreensível. Medir a transição artigo → serviço → contato sem confundir clique com atendimento recebido. Links existentes devem ser avaliados quanto à pertinência e usabilidade, não recomendados novamente por ausência presumida.

Exames de sangue, incluindo Hemograma, TGO e TGP, sempre em **Laboratorial** nas visões gerenciais. Conservar consulta e exame individual como detalhe; não colapsar métricas de grafias distintas na tabela de 25 consultas monitoradas.

## Entradas e execução determinística

Criar `crescimento-inputs/` em cada coleta e `crescimento/` novo/vazio. O motor não acessa rede ou dados individuais.

Arquivos:
- `metadata.json`: `as_of` ISO (data da execução no fuso São Paulo), `property`, `search_type: web`, `gsc_timezone: America/Los_Angeles`, `data_state: final`, `daily_complete_verified` somente se validado, `known_break_in_series` quando houver, fontes/períodos/filtros. `context_report` opcional, por exemplo `../relatorio-semanal.html`.
- `service-map.json`: cópia revisada do cadastro de serviços.
- `gsc-daily.json`: resposta do Search Console com `ok`, `siteUrl`, `startDate`, `endDate`, `dimensions:[date]`, `rows` com `keys:[AAAA-MM-DD],clicks,impressions,ctr,position`, `hasMore`. Preferir 6–16 meses completos quando disponíveis; a pesquisa por dimensão date usa zero créditos no conector verificado, revalidar se mudar. Manter somente uma versão por dia; não concatenar janelas sobrepostas.
- `queries-current.json` e `queries-previous.json`: mesma estrutura com dimensão `query`, períodos consecutivos equivalentes de 28 dias; preservar todas as grafias, paginação e ausências. Não converter ausência na exportação anterior em zero.
- `query-pages.json`: dimensão `[query,page]`, mesmo período atual; paginar até `hasMore=false` ou declarar truncamento. Usar para vínculos reais. Não combinar marginais de consultas e páginas como se fossem pares observados. Totais por par não equivalem ao total da propriedade.
- `pages-current.json` / `pages-previous.json`: dimensão `page`, opcionais; conservar fragmentos/canonical e unidades de agregação. Nunca somar impressões por página e apresentá-las como impressões únicas da propriedade.
- `content-audit.json`: opcional, lista com `path,url,status,observed_at,method,headings,links` e evidências públicas. Reler páginas prioritárias quando desatualizadas.

Arquivos de desempenho são opcionais: ausência omite o módulo e registra limite. Não inventar zeros, rankings ou resultados. Esquemas/datas inválidos interrompem esse motor; registrar HTML com o erro e seguir as demais análises.

```text
python scripts/seo_growth.py --inputs COLETA/crescimento-inputs --output COLETA/crescimento
python -m unittest discover -s tests -p test_seo_growth.py
```

O resultado inclui HTML completo, JSON com parâmetros/versões/hashes, CSVs de famílias, oportunidades e validação temporal. Integrar os achados ao HTML semanal e ao ZIP. CSV tem proteção contra fórmulas; JSON preserva os valores originais. A rotina anterior `ml_analysis.py` continua responsável pelos agrupamentos e previsão de conversas.

## Interpretação e critérios preditivos

Ridge alpha=1, tendência, dia da semana, lag7 e média dos sete dias passados; transformações ajustadas só no treino, recursão sem observar o horizonte. Teste piloto com 56 dias consecutivos; quatro blocos de sete dias, origem móvel. MAE comparado a repetir a semana anterior e média histórica do mesmo dia da semana. Parâmetros fixos antes do teste: não ajustá-los até obter aprovação no mesmo holdout.

Publicação experimental exige 84 dias completos, fonte final e íntegra, redução de MAE ≥10% contra a melhor referência e vitória sobre ambas em ≥3/4 blocos. Sem aprovação, registrar rejeição. Faixa de erro empírica não equivale a intervalo probabilístico calibrado. O horizonte começa após o último dia observado; omitir datas já transcorridas, explicando a defasagem. Não produzir previsão anual com seis meses, nem previsão por exame sem série própria elegível. Se duas projeções aprovadas implicarem cliques maiores que impressões, rejeitá-las para revisão.

Na triagem editorial, separar marca, local, comercial, informacional e a revisar; “valor de referência” é informacional. Consultas de múltiplos serviços ficam ambíguas. Não interpretar CTR baixo sem considerar intenção, dispositivo, país, posição, composição de consultas e apresentação na SERP. Nenhuma curva universal de CTR gera receita ou incremento garantido.

Coexistência consulta×URLs é um sinal para inspeção, não diagnóstico de canibalização. Só recomendar consolidação após observar concorrência de mesma intenção, perda combinada e evolução por URL. Sem série por consulta/URL e recortes comparáveis, registrar inconclusivo.

## Aprendizado contínuo por experimentos

Manter `outputs/seo-total-quality/experimentos-seo.json` e copiar seu estado para cada coleta. Campos por experimento: id, serviço, URLs, hipótese, evidência/baseline, mudança proposta, responsável, métrica primária, guardrails, data de publicação real ou null, janela de observação, controle quando viável, resultado e decisão.

Estados: `proposto → aprovado → publicado → em_observacao → manter/ajustar/reverter/inconclusivo`. Não avançar sem evidência; publicação não faz parte da autorização semanal. Uma hipótese nova não é uma melhoria já realizada.

Pré-especificar uma alteração principal, baseline de 28 dias e avaliação de 28 dias completos após estabilização/rastreamento; usar sete dias como alerta, não prova de sucesso. Escolher controles comparáveis quando viável, registrar sazonalidade, atualizações confirmadas do Google, mudanças técnicas, mix de consultas e campanhas. Sem controle, tratar antes/depois como associação. Tráfego insuficiente → ampliar janela, manter inconclusivo. Não selecionar somente experimentos vencedores nem trocar métrica depois do resultado.

Métricas: cliques não relacionados à marca com intenção local quando observáveis; desempenho da página/consulta com recortes iguais; contato recebido e agendamento apenas com instrumentação e deduplicação verificadas. Guardrails: qualidade médica, erros técnicos, perda de páginas estáveis, piora de experiência e de atendimento. Reduzir incerteza pode ser a conclusão correta, mesmo sem aumento imediato.

Toda semana: atualizar fontes/ofertas → medir → executar os dois motores → revisar mapa, exemplos e alertas → comparar experimentos elegíveis → escolher até cinco ações junto aos demais achados → atualizar plano sem reiniciar seus 90 dias → HTML, índice, ponteiros e ZIP. A métrica de aprendizado é a qualidade das decisões documentadas, não o volume de textos publicados.

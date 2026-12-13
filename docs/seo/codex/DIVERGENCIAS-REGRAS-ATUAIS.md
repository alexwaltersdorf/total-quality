# Divergências e referências históricas

Esta nota aplica a orientação do [prompt de trabalho do Codex, commit `4c04b8c`](https://github.com/alexwaltersdorf/total-quality/blob/4c04b8c03239a7696610485800061eaf69e11d6f/docs/seo/PROMPT-CODEX.md): preservar os registros, marcar divergências e não reutilizar conteúdo antigo sem validar as decisões atuais de Alex.

## Itens encontrados

| Arquivo | Evidência | Classificação e tratamento |
|---|---|---|
| `historico/2026-12-13_0013-semanal/relatorio-semanal.html` | A tabela histórica de páginas/consultas contém uma URL de artigo sobre mamografia. | **Referência histórica a serviço listado como indisponível.** O item aparece como URL/observação de pesquisa, não como aprovação da clínica para oferecer o exame. Preservado como evidência; não usar em campanhas ou páginas de serviço. |
| `historico/2026-12-13_0013-semanal/verificacao-site/home.html` | Captura da página inicial registra uma alegação quantitativa ampla sobre a variedade de exames e uma lista de serviços. | **Afirmação pública não validada para reutilização.** A captura prova apenas o que foi recebido naquela coleta; não comprova a oferta atual nem a base do número. Confirmar serviço por serviço e sustentar a alegação antes de qualquer nova publicação. |
| Snapshots públicos e relatórios anteriores em `historico/` | Registram o conteúdo e as URLs encontrados nas datas das coletas. | **Conteúdo datado, sujeito a divergência.** Validar oferta, identificação profissional, convênios, endereço, contatos e orientações de atendimento com as decisões vigentes antes de reutilizar publicamente. |

## Regras para revisão futura

- Não apagar nem corrigir silenciosamente dados históricos; registrar a divergência e a fonte da decisão atual.
- Distinguir termos de busca, URLs observadas, conteúdo de terceiros e propostas internas de afirmações aprovadas da clínica.
- Não anunciar ressonância, ecocardiograma, teste ergométrico, endoscopia, colonoscopia, mamografia ou pediatria enquanto a decisão atual os listar como indisponíveis.
- Validar afirmações, identificação profissional, convênios, contatos, preparo e prazos antes de publicação; qualquer texto público de saúde requer revisão responsável.
- Manter dados de leads e métricas de conversão em agregado, sem pacientes, telefones pessoais, mensagens ou tipo de exame identificável em arquivos, URLs, logs, commits ou eventos.

## Escopo da revisão desta cópia

A cópia foi varrida quanto a credenciais de acesso, e-mails, caminhos locais e esquemas típicos de exportação individual de pacientes; os primeiros itens foram removidos e não foi encontrado conjunto de linhas de pacientes ou conversas. A revisão de conteúdo não substitui uma auditoria clínica linha a linha de todos os snapshots, scripts e capturas. Por isso, referências antigas permanecem marcadas para validação antes de qualquer reutilização.

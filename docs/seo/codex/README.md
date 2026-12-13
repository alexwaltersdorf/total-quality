# Arquivo histórico de SEO do Codex

Esta pasta guarda uma cópia datada dos materiais produzidos nas análises de SEO da Total Quality. Os dados são retratos históricos; não formam um painel atualizado automaticamente. O índice está em [index.html](index.html), o plano de 90 dias em [plano-90-dias.html](plano-90-dias.html) e a coleta mais recente registrada em [ultima-coleta.json](ultima-coleta.json).

## Conteúdo e integridade

- Os relatórios HTML, observações, configurações, evidências e séries agregadas preservam a estrutura histórica da origem.
- Na cópia foram removidos links com chave de acesso ao painel interno, endereços de e-mail e caminhos absolutos da máquina local. A redação também foi aplicada aos arquivos ZIP de evidências.
- Cache Python compilado, diretórios `__pycache__`, arquivos temporários e logs ignorados pelo repositório não fazem parte da entrega versionada.
- A revisão de esquema não encontrou exportações de pacientes, telefones pessoais ou conversas. A coluna `phone` nas séries da planilha representa uma contagem agregada de canal.
- Os manifestos de hash que vieram nos snapshots descrevem a coleta original e podem não corresponder à cópia sanitizada. [MANIFESTO-COPIA-SANITIZADA.json](MANIFESTO-COPIA-SANITIZADA.json) registra SHA-256 dos arquivos desta entrega, exceto o próprio manifesto.
- Os snapshots mantêm as datas e os nomes de origem. Veja [DIVERGENCIAS-REGRAS-ATUAIS.md](DIVERGENCIAS-REGRAS-ATUAIS.md) antes de reutilizar qualquer achado em material público.

## Regras incorporadas do repositório

Esta cópia aplica as instruções do [prompt de trabalho do Codex](https://github.com/alexwaltersdorf/total-quality/blob/4c04b8c03239a7696610485800061eaf69e11d6f/docs/seo/PROMPT-CODEX.md):

- decisões clínicas e comerciais aprovadas por Alex são a fonte da verdade; histórico e capturas de páginas não as substituem;
- dados de leads permanecem agregados; não colocar informação identificável de pacientes ou dados de saúde em arquivos, URLs, logs, commits ou parâmetros de eventos; modelos não avaliam pacientes individuais;
- conteúdo médico público exige revisão clínica e conformidade com as regras de publicidade médica; não anunciar serviços indisponíveis nem transformar termos de busca em oferta;
- GTM é o único distribuidor de tags. Alterações de site, rastreamento, conteúdo público, campanhas ou orçamento precisam seguir os níveis de aprovação definidos no repositório;
- cada mudança de código deve ter branch `codex/`, testes de contrato adequados e PR em rascunho. A branch principal não deve ser mesclada por agentes;
- comparações devem usar janelas, definições e fontes equivalentes. Hipóteses observacionais não são prova causal;
- entregas de análise ficam em `docs/seo/codex/`. O registro geral `docs/seo/README.md` está sendo criado/alterado no PR #125; esta branch evita editar o mesmo arquivo em paralelo.

## Regra obrigatória: histórico no GitHub

Todo ajuste feito para este projeto deve ficar registrado no GitHub. Isso inclui código, documentação, configurações, prompts, skills, rotinas e relatórios ou análises agregadas. Uma entrega não está concluída enquanto suas alterações permanecerem apenas no chat, no computador local ou em uma conta externa.

- Agrupe ajustes relacionados em commits descritivos numa branch `codex/...` e envie um PR para revisão; não faça commit direto na branch principal nem deixe mudanças finais sem commit.
- Registre mudanças de SEO, conversão e campanhas no histórico da frente correspondente, com hipótese, métrica, linha de base, janela e critério de sucesso antes de aplicar a intervenção.
- Cada análise recorrente deve ser salva em pasta datada, com relatório HTML e anexos agregados; atualize o índice, o ponteiro da coleta mais recente e o registro geral de entregas.
- Se outro PR estiver alterando o arquivo do registro geral, documente a entrega no README desta pasta e complete o registro geral após a resolução da sobreposição, sem escrever na branch de outra pessoa.
- Para alterações feitas em contas externas, registre no repositório o escopo, a data, o resultado e evidência agregada. Nunca copie credenciais, dados identificáveis de pacientes ou conversas para o histórico.

## Revisão de divergências

Os documentos mantêm evidências e análises históricas sem reescrever os registros de origem. Menções encontradas em consultas, URLs capturadas, listas de palavras-chave e snapshots devem ser lidas conforme a classificação em [DIVERGENCIAS-REGRAS-ATUAIS.md](DIVERGENCIAS-REGRAS-ATUAIS.md); não são autorização para divulgar um serviço ou reutilizar uma afirmação antiga.

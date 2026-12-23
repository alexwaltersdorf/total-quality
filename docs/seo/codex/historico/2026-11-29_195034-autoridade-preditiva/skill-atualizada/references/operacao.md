# Operação e persistência

## 8. Ferramentas e restrição de custo

Adotar uma operação que prioriza recursos gratuitos, sem presumir conexão ou assinatura ativa.

Usar dados autorizados do Google Search Console para desempenho do próprio site, do Perfil da Empresa para informações e interações locais, e do sistema analítico disponível para conversões. Aceitar exportações quando não houver integração autorizada.

O Ubersuggest é uma opção inicial: a documentação consultada informa um projeto gratuito, 25 palavras-chave, uma localização, atualização semanal para computador e comparação com dois concorrentes. Revalidar os limites no momento da configuração.

A skill deve administrar os dez concorrentes, mas não prometer monitoramento automático dos dez em uma franquia que aceita apenas dois. Escolher a dupla fixa conforme a prioridade do projeto; acompanhar os demais com pesquisas ou exportações permitidas, identificando a cobertura e as datas. Mudanças de concorrentes, ferramenta ou parâmetros devem gerar anotação no histórico.

Não confundir teste temporário com plano gratuito permanente. Não criar contas adicionais para contornar limites. Não usar APIs pagas, consumir créditos, instalar extensões ou ativar assinaturas sem autorização específica.

Antes de qualquer integração, descobrir as capacidades efetivamente disponíveis. Não inventar nomes de ferramentas, endpoints, escopos OAuth ou permissões. Não solicitar senhas em texto aberto.

## 13. Fluxos operacionais e saídas

Implementar três fluxos: diagnóstico inicial; análise de um exame/palavra-chave; revisão periódica quando solicitada ou executada por infraestrutura autorizada.

O diagnóstico inicial deve carregar a base, verificar fontes, atualizar a matriz por exame, descobrir acessos, auditar as páginas relevantes, medir apenas o que for possível e registrar as lacunas.

A análise de um exame deve retornar exclusivamente os concorrentes pertinentes, distinguindo oferta local, oferta de rede, pendência e presença observada na busca.

A revisão periódica deve comparar coletas equivalentes, explicar alterações com o grau de certeza adequado, manter o histórico e atualizar o plano de ações. Calendário sugerido não significa monitoramento ativo. Só declarar uma automação configurada depois de sua criação e validação reais.

Todo relatório deve ser entregue como arquivo HTML em português, contendo resumo executivo; tabela por palavra-chave; evidências datadas; ações prioritárias; limitações e cobertura; alterações realizadas, propostas e dependentes de autorização. Esta preferência de Alex vale para todos os modos da skill. Resumo no chat acompanha o link para o HTML; Markdown não é o relatório final.

Modelo da tabela executiva:

Palavra-chave | Canal | Local/dispositivo | Posição ou status | Variação comparável | Concorrentes pertinentes | URL/ficha | Evidência/data | Ação

Não preencher colunas desconhecidas com números de exemplo. Usar `não disponível`, `não medido` ou `pendente de validação`, conforme o caso.

## Rotina semanal autorizada

Usar domingo às 00:00, America/Sao_Paulo. O agendador do Codex é a infraestrutura: arquivos desta skill não agendam trabalho sozinhos. Descobrir a ferramenta de automação existente e verificar a configuração retornada. Não criar outro agendamento se já existir este.

1. Ler a última execução e suas limitações. Descobrir conectores disponíveis; quando houver sessão de navegador autorizada, inspecionar apenas as propriedades/projetos da Total Quality. Confirmar domínio, conta/propriedade e período antes de ler/exportar. Não pedir senha, capturar credenciais, aprovar consentimentos ou trocar de plano. Sem acesso, registrar a dependência e continuar com fontes públicas.
2. Search Console: comparar os últimos 28 dias completos disponíveis com os 28 anteriores, pela data disponível na plataforma, deixando explícita a defasagem. Se existirem, comparar os últimos sete dias completos com os sete anteriores como sinal semanal e mesma janela do ano anterior como contexto. Não misturar dados preliminares com completos. Ler páginas, consultas, país e dispositivo; não tratar a posição média como ranking em Caraguatatuba.
3. Analytics: verificar os eventos existentes e sua definição. Separar sessão orgânica, clique no contato, contato efetivo, agendamento e exame. Reportar somente dados agregados, atribuição e limitações. Não abrir listas de pacientes.
4. Ubersuggest: revalidar o plano e usar o projeto e os dois concorrentes já configurados. Comparar snapshots da ferramenta com datas, local e dispositivo equivalentes. Não alterar palavras-chave ou concorrentes silenciosamente. Se for necessário propor uma dupla inicial, escolher com Alex segundo o mix prioritário; não arbitrar uma cobertura geral como se os exames competissem igualmente.
5. Auditar as 11 rotas de referência e a home com as ferramentas disponíveis. Quando houver recursos HTTP/renderização, coletar robots, sitemap, redirecionamentos, canonical e metadados; quando só houver leitor de texto, declarar esses itens não verificados. Não deduzir CMS a partir de layout. Comparar concorrentes pertinentes com páginas de serviço/unidade e evidências. Acompanhar pendências dos dez concorrentes, registrando quais foram revalidados em cada semana.
6. Atualizar ações P0–P3 com evidência; salvar antes de anunciar conclusão. Atualizar plano de 90 dias conforme os achados, sem prometer ranking. Propor no máximo cinco ações principais por relatório; não preencher a lista com ações sem evidência.
   Antes de priorizar, aplicar [crescimento-semantico-preditivo.md](crescimento-semantico-preditivo.md): revisar oferta e mapa de temas, executar previsão GSC com validação temporal, atualizar experimentos sem declarar propostas como implementadas. Integrar resultados ao mesmo relatório/ZIP e preservar o período do plano original.
7. Publicar neste chat o resumo semanal solicitado, apontando diretamente para o relatório HTML, mudanças e dependências. Avisar sobre bloqueio de fonte quando acontecer ou mudar; evitar pedidos repetidos da mesma credencial/acesso. Falha de uma fonte não cancela toda a auditoria.

## Diretório desta instalação

Na configuração inicial desta conversa, relatórios e estado ficam em `[caminho local] Exportações fornecidas podem ser colocadas em `entradas/`. Ao portar a skill, escolher um diretório gravável de trabalho e explicitar a alteração no agendamento.

Criar `historico/AAAA-MM-DD_HHMMSS/` com `configuracao.json`, `observacoes.csv`, `fontes.csv`, `acoes.csv` e **`relatorio.html`**, além das exportações agregadas autorizadas que foram efetivamente usadas. Se o nome existir, acrescentar um sufixo; nunca substituir uma execução. `fontes.csv` relaciona URLs, hora, método, resultado e limitações; apresentar essas fontes também no HTML. `acoes.csv` contém prioridade, página/exame, concorrente pertinente, evidência, resultado esperado, responsável sugerido, dependência, esforço, risco, critério de conclusão e estado. Não copiar dados pessoais recebidos por engano; pedir exportação agregada.

Histórico é separado da pasta instalada da skill. Só criar arquivos de exportação quando houver conteúdo real. Preparar configuração nova quando método/fonte/local/dispositivo/dupla de concorrentes mudarem, preservando a anterior. Aceitar exportação manual com origem e período documentados sem inventar formato de API.


Ler [acessos-verificados.md](acessos-verificados.md) ao escolher as propriedades e o projeto já identificados. As credenciais não fazem parte da skill.

## Geração dos relatórios HTML

Usar `assets/modelo-relatorio.html` como base visual: documento completo UTF-8, `lang="pt-BR"`, CSS incorporado, responsivo e adequado à impressão. Não depender de CDN, fontes externas, login ou conexão para ler o conteúdo principal. Manter tabelas legíveis, datas, fontes clicáveis e limitações junto aos indicadores. Anexos podem usar links relativos dentro da pasta da execução; manter essa estrutura no ZIP. Não substituir métricas ausentes por valores de exemplo.

O roteiro `assets/modelo-relatorio.md` pode orientar um rascunho interno. Para convertê-lo após preenchido, executar `python scripts/render_report.py CAMINHO_RASCUNHO.md CAMINHO_RELATORIO.html --subtitle "Período e referência da coleta"`. O conversor usa apenas a biblioteca padrão e suporta títulos, parágrafos, listas simples, tabelas, links, negrito e código. Para cartões opcionais, `--cards CAMINHO.json` aceita uma lista de objetos com `label`, `value`, `note` e `attention` (booleano), sempre com dados reais. Também é permitido gerar HTML diretamente a partir do modelo.

Conferir ausência de campos não preenchidos, números e tabelas, integridade dos links e aparência em tela larga e estreita. Atualizar o índice e `ultima-coleta.json` para apontar ao `.html`, incluindo o HTML no pacote de evidências. Ao converter relatório antigo, preservar a coleta original e identificar que apenas a apresentação mudou. O HTML é a entrega principal; arquivos de trabalho e anexos de dados têm suas extensões próprias.

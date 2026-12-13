# Total Quality SEO Local

Skill para auditoria técnica e local, concorrência por exame e revisão semanal de https://totalquality.med.br/ em Caraguatatuba.

## Instalação e uso

Copiar a pasta `total-quality-seo-local` completa para `$CODEX_HOME/skills/` ou, se não definido, `~/.codex/skills/`. No computador desta preparação: `[caminho local] Se a pasta já existir, revisar antes de substituir. Usar uma nova conversa/recarregar a lista de skills se não aparecer no seletor. A existência do pacote de entrega não comprova instalação: consultar o registro de configuração entregue separadamente.

Pedido: “Use $total-quality-seo-local para revisar o SEO da Total Quality”. A seleção automática também é permitida. Pedidos por exame carregam somente o contexto pertinente.

## Dependências e dados

Instruções e modelos HTML funcionam sem dependências externas. O validador SEO e o renderizador usam Python 3.10+ e biblioteca padrão. A extensão de Machine Learning usa Python, NumPy, SciPy e pandas, com versões testadas em `scripts/requirements-ml.txt`. O validador externo de frontmatter requer PyYAML. Não há API de coleta, extensão ou biblioteca paga incluída.

Alex declarou Search Console e/ou Analytics e Ubersuggest disponíveis. Conexões não são presumidas: descobrir ferramentas reais ou usar exportações agregadas autorizadas. Sem acesso, continuar auditoria pública. Contas, propriedade, filtros, período e parâmetros precisam corresponder ao domínio correto. Nunca solicitar senha em arquivo/chat.

## Arquivos e persistência

`assets/palavras-chave.csv`: 15 consultas originais e dez propostas. `assets/concorrentes.json`: dez empresas e estados por serviço. `assets/modelo-observacoes.csv`: esquema vazio, sem rankings. Referências detalham oferta, fonte, datas, cálculo e procedimentos. `tests/` contém cenários e testes executáveis.

Relatórios desta configuração: `[caminho local] Entradas agregadas: diretório `entradas/` do mesmo projeto de relatórios. Cada execução cria pasta nova; o pacote da skill não é usado como banco de histórico.

Formato solicitado por Alex: **HTML em todos os relatórios**, inclusive diagnóstico inicial, análise por exame e rotina semanal. O modelo está em `assets/modelo-relatorio.html`; `scripts/render_report.py` converte um rascunho Markdown simples em HTML com CSS incorporado, sem dependências externas. CSV e JSON permanecem como anexos de dados. O resumo no chat deve trazer o link direto ao HTML.

## Machine Learning

A extensão integra a planilha Total_Quality_Leads e o painel Jornada do Paciente, somente em forma agregada. `scripts/ml_analysis.py` executa agrupamentos K-means de consultas e dias, ordena padrões atípicos para inspeção e testa regressão Ridge contra referências temporais. O teste pode rejeitar a previsão; isso deve constar no HTML. Esquemas, filtros, fontes, maturação das coortes e critérios de projeção estão em `references/machine-learning.md`. Credenciais e registros individuais não são armazenados. As fontes originais permanecem inalteradas.

## Automação e limites

Horário solicitado: domingo 00:00, America/Sao_Paulo. A skill sozinha não é agendador. A criação e verificação usam a ferramenta de automação do Codex; o registro entregue informa o resultado real. A execução depende da disponibilidade do ambiente e dos acessos no momento da rodada; não há garantia de coleta contínua ou de ranking.

O plano gratuito do Ubersuggest verificado em 11/10/2026 admite 25 termos e dois concorrentes por projeto, uma localização e atualização semanal desktop. Revalidar os limites antes de configurar. A skill mantém dez empresas, mas não promete monitoramento automático de dez no plano gratuito. Maps e pacote local são fontes distintas do ranking orgânico.

Autorização da rotina: leitura, análise e gravação local. Não publica nem modifica site, Perfil da Empresa, contas, plano pago ou configurações de tracking. Não trata pacientes, coleta senhas nem envia mensagens a terceiros.

## Validação

Na pasta da skill: `python -m unittest discover -s tests -p "test_*.py" -v`. Para observações: `python scripts/seo_data.py validate CAMINHO.csv`. Erros retornam código não zero e uma explicação. Modelo CSV vazio é válido como esquema, mas não é evidência de coleta.

# Protocolo e dicionário de dados

## 9. Protocolo de medição

Separar obrigatoriamente: resultados orgânicos do site; pacote local de empresas exibido na pesquisa; resultados do Google Maps. Registrar anúncios e outros recursos da página separadamente.

Para cada observação, guardar: data/hora de coleta e fuso; data de referência do dado; motor de busca; ferramenta/fonte; consulta exata; cluster; país; cidade ou coordenadas efetivamente utilizadas; método de localização; idioma; dispositivo; canal; profundidade examinada; URL ou Place ID; empresa/unidade; posição; status; evidência.

Uma busca com “Caraguatatuba” no texto não equivale a uma busca feita a partir de Caraguatatuba. Uma coleta de computador não representa celular. Uma consulta em um ponto do Maps não representa toda a cidade.

Não usar a ordem de resultados de um buscador genérico ou de uma ferramenta de pesquisa na web como se fosse uma medição certificada de ranking no Google.

Quando não houver acesso a posições reais, continuar a auditoria pública e registrar `nao_medido`. Nunca simular posições, volumes, tráfego de concorrentes, backlinks ou pontuações.

Separar `encontrado`, `nao_encontrado_ate_limite`, `nao_medido`, `erro_coleta` e `bloqueado`. Uma ausência entre os primeiros 20 resultados não significa posição 21, 100 ou 101. Não transformar falhas de coleta em perda de posicionamento.

No Maps, identificar cada unidade por ficha própria quando disponível. Para medições geográficas, manter pontos e parâmetros estáveis, divulgar cobertura e verificar consumo/custo antes de executar uma grade.

A posição média do Search Console é uma métrica agregada do próprio site, não uma posição fixa em Caraguatatuba. Não apresentar o Search Console como ferramenta de ranking por bairro ou como fonte dos dados privados dos concorrentes.

## 10. Histórico, cálculos e comparações

Guardar as observações sem sobrescrever coletas anteriores. Manter um identificador de configuração para impedir comparações entre contextos incompatíveis.

Usar CTR = cliques / impressões × 100, apenas com impressões maiores que zero. Para duas posições comparáveis e encontradas, usar variação = posição anterior − posição atual; valor positivo indica melhora. Transições para ausência ou erro devem ser relatadas como estados, sem números artificiais.

Calcular presença no Top 3 ou Top 10 apenas com coletas válidas e profundidade suficiente. Incluir as ausências válidas no denominador e excluir erros e não medições, mostrando a cobertura. Não apresentar essa taxa interna como métrica oficial de participação de mercado.

Comparar preferencialmente 28 dias completos com os 28 anteriores e, quando houver dados adequados, o mesmo período do ano anterior. Preservar o fuso e a convenção de datas de cada fonte; não converter datas agregadas de plataforma como se fossem horários de eventos.

Não somar impressões e chamar o resultado de pessoas únicas ou volume total de buscas. Não calcular crescimento percentual com base anterior zero nem fazer média ingênua de percentuais ou posições agregadas.

Distinguir: impressão; clique; visita; clique no contato; contato recebido; agendamento confirmado; exame realizado. Não atribuir todos os contatos ao SEO sem informação de origem.

## Arquivos e campos

Usar CSV UTF-8 com cabeçalho, vírgula separadora e aspas segundo o padrão CSV. Posições, profundidade e valores numéricos desconhecidos ficam vazios, não recebem zero. Fuso de coleta é America/Sao_Paulo; dados agregados conservam o calendário da origem.

`run_id` identifica a execução; `observacao_id` identifica uma linha; `config_id` identifica a configuração comparável. A configuração inclui fonte, tipo de ranking, profundidade, consulta, local efetivo, método, idioma, dispositivo, canal, parâmetros da grade e critério de posição. Registrar esses detalhes no JSON de configuração. Um ID igual não dispensa conferência dos campos.

Campos do modelo de observações:

- Identidade: run_id, observacao_id, config_id, empresa_id, unidade_id, url, place_id, alvo_id. `alvo_id` é a entidade rastreada estável (domínio no orgânico; unidade/ficha nos canais locais), permitindo detectar troca de URL de destino sem trocar a entidade comparada.
- Temporalidade: coletado_em (ISO 8601 com deslocamento), fuso_coleta, data_referencia (data/período da fonte, não inferir), fuso_fonte.
- Consulta: keyword_original, keyword_normalizada, cluster_servico. Manter termos consolidados pela plataforma documentados em notas; não duplicar uma medição em consultas diferentes.
- Contexto: motor, ferramenta, fonte_tipo, pais, cidade_efetiva, coordenadas_efetivas, metodo_localizacao, idioma, dispositivo, canal, profundidade, criterio_posicao. Local desejado vai na configuração; local efetivamente usado vai na observação. Se não houve medição, usar `nao_medido` no contexto e profundidade vazia.
- Resultado: posicao, status (`encontrado`, `nao_encontrado_ate_limite`, `nao_medido`, `erro_coleta`, `bloqueado`), presenca_serp (`observada`, `nao_observada_na_profundidade`, `nao_medida`). Somente encontrado aceita posição, inteira e positiva. Ausência exige profundidade e evidência; erro não é ausência.
- Evidência: evidencia_url, evidencia_arquivo, evidencia_resumo, notas. Uma medição encontrada ou ausência válida exige evidência de coleta; URL-alvo isolada não demonstra posição. Exportações preservadas são preferíveis.

Não colocar posição média do GSC no campo de ranking pontual. Guardar exportação bruta agregada em arquivo separado, com propriedade, filtros, dimensões e período. Fazer a mesma separação para GA4 e Perfil da Empresa. Registrar totais originais e limites de exportação; tabelas de consultas podem não somar o total do GSC.

## Comparabilidade e cálculos implementados

`scripts/seo_data.py` valida observações, calcula CTR e variação de posição, verifica contexto e calcula Top N por cluster. Não é um coletor nem conector. `rank_delta` somente retorna número para duas observações encontradas e comparáveis; estados diferentes ficam sem variação numérica. `top_rate` exige uma execução, configuração, canal e entidade; rejeita duplicação da mesma consulta/local/dispositivo. Erros e não medidos não entram no denominador; ausências válidas com profundidade suficiente entram. A taxa executiva é a média das taxas válidas dos clusters, acompanhada de cobertura por cluster, evitando peso excessivo de variantes.

Cliques/impressões podem ser somados quando as partições forem compatíveis e não sobrepostas; CTR agregado deve ser recalculado. Não calcular média simples de posições médias do GSC nem de CTRs. Base anterior zero: informar alteração absoluta e percentual indisponível. Séries incompatíveis iniciam nova linha de base.

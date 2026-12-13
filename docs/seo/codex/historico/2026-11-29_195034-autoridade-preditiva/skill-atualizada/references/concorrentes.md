# Concorrência por serviço

Base fornecida em 11/10/2026; distinguir informação herdada de consulta nova. Todas as posições iniciais são não medidas.

## 3. Regra fundamental de concorrência

Construir uma matriz muitos-para-muitos: cada exame pode ter vários concorrentes e cada concorrente pode disputar apenas parte do portfólio.

Separar quatro dimensões: empresa, unidade física, serviço e presença na busca. O domínio institucional não é suficiente para comprovar a disponibilidade de um exame em determinada unidade. Um concorrente comercial não está necessariamente aparecendo na busca, e um site encontrado na busca não necessariamente oferece o exame localmente.

Utilizar os seguintes estados de evidência:

- `oferta_local_publicada`: fonte da própria empresa relaciona o serviço à unidade ou à operação local identificada.
- `oferta_publicada_local_a_validar`: serviço anunciado, mas vínculo com a unidade atual ainda precisa de confirmação.
- `oferta_rede_local_a_validar`: oferta publicada pela rede ou operação associada, sem comprovação de atendimento local.
- `declarado_por_alex`: informação fornecida pelo responsável, mantendo essa origem explícita.
- `pendente`: evidência insuficiente sobre o serviço ou a localização.

Manter separadamente `presenca_serp`: observada, não observada na profundidade consultada ou não medida. Não substituir um estado pelo outro.

“Não confirmado” nunca significa “não realiza”. “Nenhum concorrente confirmado na pesquisa” nunca significa “a Total Quality é a única empresa que realiza o exame”.

## 4. Cadastro inicial obrigatório de concorrentes

Preservar as dez empresas abaixo. Os dois endereços do Bellato representam uma única empresa. Não fundir automaticamente outras empresas apenas por endereço, grupo, parceria ou semelhança de nome.

| ID | Empresa e domínio | Enquadramento inicial e ressalvas |
|---|---|---|
| C01 | Laboratório Bellato — https://laboratoriobellato.com.br/ ; alias informado: https://www.laboratoriobellato.com.br/ | Análises clínicas com unidades publicadas em Caraguatatuba. Toxicológico específico ainda pendente. |
| C02 | Sabin — https://loja.sabin.com.br/ ; institucional: https://sabin.com.br/ | Laboratório com página de Caraguatatuba. Usar a unidade local, não o catálogo nacional, para confirmar serviços. Toxicológico e imagem locais ainda pendentes. |
| C03 | Humanize — https://humanizelab.com.br/ | Análises clínicas; unidade de Caraguatatuba publicada no site. Não presumir outros exames apenas por serem laboratoriais. |
| C04 | Laboratório Oswaldo Cruz — https://oswaldocruz.com.br/ | Análises clínicas e unidades em Caraguatatuba. A operação de medicina ocupacional vinculada anuncia ECG, EEG e espirometria; atendimento desses exames em Caraguatatuba permanece a validar. Toxicologia ocupacional não comprova automaticamente toxicológico de larga janela para CNH. |
| C05 | Laboratório Pampanelli — https://www.laboratoriopampanelli.com.br/ | Laboratório de Caraguatatuba com anúncio explícito de exame toxicológico. |
| C06 | Duclin — https://duclin.com.br/ | Análises clínicas com unidades publicadas em Caraguatatuba. Toxicológico específico ainda pendente. |
| C07 | Mult Imagem — https://www.multimagem.med.br/ | A página da unidade Caraguatatuba anuncia tomografia computadorizada, raio-X e ultrassonografia convencional e Doppler. |
| C08 | Roveri Radiologia — https://www.roveriradiologia.com.br/ | O site anuncia raio-X digital e ultrassonografia. Concorrência local informada por Alex; revalidar a ficha da unidade. Tomografia não confirmada no conteúdo oficial consultado. |
| C09 | Uroproct — https://uroproct.com.br/ | Operação identificada em Caraguatatuba; anuncia exames laboratoriais, ultrassonografia, MAPA, Holter e eletrocardiograma. |
| C10 | HOC — Hospital de Olhos e Clínicas — https://hoclinicas.com.br/ | Presença em Caraguatatuba e serviços oftalmológicos e de especialidades. A lista consultada contém OCT e ultrassonografia oftalmológica. Manter os exames gerais da campanha como pendentes quando não houver comprovação específica. |

O endereço https://medicinaoswaldocruz.com.br/ é uma fonte associada ao C04, vinculada pelo próprio site institucional. Não criar automaticamente um décimo primeiro concorrente nem presumir que todos os serviços associados são prestados no laboratório local.

Não cadastrar HOC como concorrente confirmado de tomografia computadorizada por anunciar OCT. Não equiparar ultrassonografia oftalmológica à ultrassonografia geral. A existência de cardiologista também não comprova MAPA, Holter ou ECG.

Manter HOC e todos os demais concorrentes no cadastro, mesmo quando não houver enquadramento confirmado em determinado exame. Se aparecerem na busca, registrar a presença digital e a possível diferença de intenção.

## 5. Matriz inicial por palavra-chave

Preservar literalmente as 15 palavras-chave fornecidas por Alex. Os IDs abaixo se referem ao cadastro anterior. A matriz descreve a oferta publicada; as posições continuam não medidas.

| Palavra-chave | Concorrentes com oferta pertinente publicada | Pendências relevantes |
|---|---|---|
| Laboratorio | C01, C02, C03, C04, C05, C06, C09 | Verificar a intenção local e quais empresas efetivamente aparecem. |
| Laboratório | C01, C02, C03, C04, C05, C06, C09 | Manter a grafia exata no histórico. |
| Laboratorio Caraguatatuba | C01, C02, C03, C04, C05, C06, C09 | Comparar páginas e unidades locais. |
| Laboratório Caraguatatuba | C01, C02, C03, C04, C05, C06, C09 | Comparar páginas e unidades locais. |
| Tomografia Computadorizada | C07 | C08: confirmar oferta específica; não atribuir o exame ao HOC com base em OCT. |
| Raio-x | C07, C08* | C08: revalidar unidade local; separar radiologia médica e odontológica. |
| Ultrassom | C07, C08*, C09 | C08: revalidar unidade; HOC não está confirmado para ultrassom geral. |
| Ultrassonografia | C07, C08*, C09 | Distinguir exame geral, Doppler e modalidades específicas. |
| USG | C07, C08*, C09 | Agrupar semanticamente com ultrassonografia, sem apagar a consulta original. |
| Toxicológico | C05 | Verificar C01, C02, C03, C04, C06 e C09 para o exame e a unidade exatos; não presumir oferta. |
| MAPA 24 horas | C09 | Confirmar modalidade/duração; C10 é candidato pendente, não confirmado. |
| Holter | C09 | Confirmar modalidade/duração; C10 é candidato pendente, não confirmado. |
| Espirometria | Nenhum local confirmado nesta base | C04 anuncia o serviço na operação ocupacional/rede; confirmar Caraguatatuba e pesquisar outros prestadores. |
| Eletroencefalograma | Nenhum local confirmado nesta base | C04 anuncia o serviço na operação ocupacional/rede; confirmar Caraguatatuba e pesquisar outros prestadores. |
| Eletrocardiograma | C09 | C04: oferta ocupacional/rede, local a validar. C10: exame específico pendente. |

* C08 tem oferta publicada no site, mas a ficha local deve ser revalidada; não converter essa ressalva em confirmação automática.

Os candidatos pendentes são uma fila de investigação, não uma alegação de que oferecem o serviço. Descobrir concorrentes adicionais é permitido mediante evidência; adicioná-los em seção própria, com identificação e fonte, sem apagar o cadastro de Alex.

## 6. Variações locais e agrupamento de intenção

Cadastrar como extensão proposta as dez consultas abaixo, totalizando 25 com as 15 originais:

Tomografia Computadorizada Caraguatatuba
Raio-x Caraguatatuba
Ultrassom Caraguatatuba
Ultrassonografia Caraguatatuba
Toxicológico Caraguatatuba
MAPA 24 horas Caraguatatuba
Holter Caraguatatuba
Espirometria Caraguatatuba
Eletroencefalograma Caraguatatuba
Eletrocardiograma Caraguatatuba

Essas variações herdam os concorrentes do respectivo exame, mas recebem medições próprias. São propostas de monitoramento, não uma classificação por volume de busca comprovado.

Separar `keyword_original`, `keyword_normalizada` e `cluster_servico`. Preservar acentos e grafias originais na coleta. A normalização serve para análise semântica; não autoriza apagar termos solicitados ou inventar medições quando a ferramenta os consolida.

Usar clusters para evitar que quatro grafias de laboratório tenham peso arbitrariamente maior no diagnóstico executivo. Não criar páginas diferentes apenas para “Laboratorio” e “Laboratório”, nem três páginas equivalentes para “Ultrassom”, “Ultrassonografia” e “USG”.

## Revalidações na preparação — 11/10/2026

- C07: página da unidade Caraguatatuba aberta; a lista relaciona TC, raio-X e ultrassonografia convencional/Doppler à unidade. Estado: `oferta_local_publicada`.
- C09: página de exames aberta; ECG, MAPA, Holter, ultrassonografia e exames laboratoriais aparecem na operação com endereço em Caraguatatuba. Duração exata de MAPA/Holter permanece a validar. Estado por serviço: `oferta_local_publicada`.
- C10: a tentativa de abrir a lista de exames retornou falha de leitura 502. Isso é `erro_coleta`, não prova indisponibilidade do site ou ausência de exames. Manter o cadastro e as ressalvas herdadas; não promover nenhuma oferta geral a confirmada.
- Demais empresas: cadastro herdado do documento; consultar as fontes pertinentes antes de decisões. Não apresentar como revalidadas nesta preparação.

## Cadastro estruturado e evolução

O arquivo [concorrentes.json](../assets/concorrentes.json) contém empresas, fontes, unidades ainda por identificar e estados por serviço. Registros `pendente` significam ausência de evidência suficiente nesta base, nunca que o serviço não existe. Copiar uma versão para cada execução e registrar mudanças com evidência; não apagar o cadastro original de Alex. Novas empresas entram em seção separada e IDs novos. Unidades reais múltiplas exigem registros separados após identificação; não inventar Place IDs.

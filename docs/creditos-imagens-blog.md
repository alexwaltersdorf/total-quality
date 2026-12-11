# Créditos das imagens do blog

A Resolução CFM nº 2.336/2023 pede que peça publicitária que use banco de
imagens **cite a origem**. Este arquivo é esse registro.

Regra para artigo novo: a imagem entra em `client/public/images/blog/<slug>.webp`
e **a linha correspondente entra nesta tabela**. Há um guard-rail em
`server/seo-content.test.ts` que quebra o build se um artigo ficar sem imagem
própria ou se duas imagens se repetirem.

Foto no meio do texto (desde 07/12/2026): bloco sozinho no `content` do
artigo, `![texto alternativo](/images/blog/<slug>-<assunto>.webp)`, arquivo de
1024×640 como as capas. Também precisa de linha nesta tabela, com o nome do
arquivo, e não pode repetir foto de outro artigo — o mesmo guard-rail confere.

## Fotos da própria clínica

Preferidas sempre que servirem ao assunto: são a Total Quality de verdade, e
isso vale mais para SEO local e para E-E-A-T do que qualquer banco de imagens.

| Artigo | Arquivo | O que mostra |
|---|---|---|
| `como-escolher-laboratorio-analises-clinicas` | `laboratorio-1024.webp` | bancada de laboratório |
| `diferenca-ultrassom-comum-doppler` | `cardiologia-1024.webp` | ultrassom com Doppler colorido |

> O nome `cardiologia-*.webp` engana: a foto é de **ultrassom com Doppler**, não
> de cardiologia. Foi por causa desse nome que ela foi parar, em set/2026, nos
> artigos de eletrocardiograma, MAPA e Holter.

## Banco de imagens — Unsplash

Licença Unsplash: uso comercial livre, sem necessidade de permissão. O
identificador é o da URL em `images.unsplash.com`, que permite rastrear a foto
original.

| Artigo | Identificador | O que mostra |
|---|---|---|
| `exames-de-sangue-guia-completo` | `photo-1606206591513-adbfbdd7a177` | estante com tubos de coleta de tampas coloridas |
| `hemograma-completo-o-que-avalia` | `photo-1758656803198-eeea35110219` | hemácias e leucócitos ao microscópio |
| `alimentacao-e-exames-laboratoriais` | `photo-1767972159709-52936afffdbf` | despertador sobre prato vazio com talheres |
| `vitamina-d-importancia-saude` | `photo-1664956618021-73c47736845e` | cápsulas de suplemento saindo do frasco |
| `exame-de-urina-eas-como-coletar` | `photo-1612278247769-af223a6e7d7f` | mãos enluvadas com estante de amostras |
| `exame-toxicologico-cnh` | `photo-1777907156647-4f5a2949d528` | rodovia com caminhão |
| `saude-do-coracao-prevencao` | `photo-1700832082200-af7deeb63d9b` | estetoscópio e manômetro de pressão |
| `mamografia-ultrassom-mamas-diferencas` | `photo-1579154341140-5aa3a445d43b` | paciente posicionada no mamógrafo |
| `tomografia-computadorizada-como-funciona` | `photo-1666214282459-c7dff167ecc0` | sala de tomografia com o gantry aberto |
| `diferenca-raio-x-tomografia` | `photo-1616012480717-fd9867059ca0` | radiografia de tórax |
| `resultado-de-exames-online-seguranca` | `photo-1654588831193-0285dab84d5a` | cadeado sobre teclado |
| `check-up-medico-quais-exames-fazer` | `photo-1758691461990-03b49d969495` | médico escrevendo em prancheta |
| `eletrocardiograma-o-que-e-como-e-feito` | `photo-1724395261682-c8b152dc5b9b` | traçado de eletrocardiograma em papel |
| `mapa-ou-holter-diferenca` | `photo-1631815584191-0ed1723f0ead` | aferição de pressão arterial no braço |
| `aso-exames-ocupacionais` | `photo-1700727448686-b314cb5f9948` | linha de produção com trabalhadores |
| `hipoglicemia-sintomas-e-exames` | `photo-1683727186226-910f31a9da45` | glicosímetro, tira e gota de sangue na ponta do dedo |
| `hemoglobina-glicada-exame` | `photo-1663354863356-18a03be40a53` | estante com tubos de coleta de tampas azul, verde, vermelha e roxa |
| `beta-hcg-exame-de-gravidez` | `photo-1760074032551-fef8992ca72d` | profissionais de jaleco examinando tubo com amostra de sangue |
| `exame-tsh-t4-livre-tireoide` | `photo-1631557675464-77cf8f0d9426` | mão enluvada segurando tubo de sangue ao lado de homogeneizador |
| `urocultura-exame-de-urina` | `photo-1760861715390-d85bd4eb617e` | colônias de bactérias crescendo em placa de cultura |
| `curva-glicemica-teste-tolerancia-glicose` | `photo-1655210913810-33acfa96d1e6` | estante com tubos de coleta ao lado de centrífuga e analisador |
| `glicemia-de-jejum-exame` | `photo-1579154341184-22069e4614d2` | tubos de coleta de tampas coloridas em estante amarela |
| `coleta-domiciliar-exames-caraguatatuba` | `photo-1778864874378-c3aa56a744c5` | coleta de sangue no braço, com garrote, por profissional de luvas |
| `exames-laboratoriais-tipos-e-preparo` | `photo-1748263582756-082fe4adaa5b` | microtubos enfileirados em estante de laboratório |
| `papanicolau-exame-preventivo` | `photo-1614308460927-5024ba2e1dcb` | objetivas de microscópio sobre a platina |
| `ultrassom-transvaginal-preparo` | `photo-1691933880096-4046bc9e2fa0` | mãos enluvadas no painel de um aparelho de ultrassom |
| `exame-de-colesterol-lipidograma` | `photo-1638271522560-a247d127deb8` | ilustração de células do sangue em suspensão |
| `lipoproteina-a-apolipoproteina-b` | `photo-1748278739348-d9886621530f` | mão abrindo uma centrífuga de laboratório |
| `siglas-exames-laboratoriais` | `photo-1697192156499-d85cfe1452c0` | mão enluvada colocando tubos de coleta etiquetados numa estante |
| `ultrassom-abdome-total-preparo` | `photo-1691933880037-ce9d151ab922` | mãos enluvadas no painel de um aparelho de ultrassom, com o transdutor (recortada sem a marca do aparelho) |
| `tomografia-com-contraste` | `photo-1718395316662-2da03810ba9d` | anel do tomógrafo visto por dentro, com a mesa de exame |
| `check-up-cardiologico-prevencao-infarto` | `photo-1708418395773-708fd2b67adf` | diafragma de estetoscópio entre pequenos corações de vidro vermelho |
| `exame-toxicologico-clt-motorista` | `photo-1766785368863-f2188a8c8b32` | caminhões baú numa rodovia de serra, de traseira |
| `exames-diagnostico-infarto` | `photo-1682706841281-f723c5bfcd83` | traçados coloridos em tela de monitor cardíaco |
| `exames-diagnostico-avc` | `photo-1691935052741-c8ce0a1ef543` | médico de jaleco diante de aparelho de ultrassom |
| `exames-diagnostico-hipertensao` | `photo-1615486511484-92e172cc4fe0` | medidor digital de pressão com braçadeira no braço |
| `exames-diagnostico-diabetes` | `photo-1576169210859-6796c4b93c32` | mãos enluvadas com seringa e estojo de glicosímetro |
| `aplicativo-total-quality-health-cashback` | `photo-1483478550801-ceba5fe50e8e` | mão segurando celular com a tela iluminada, fundo de luzes desfocadas (sem marca nem rosto) |
| `saude-metabolica-microbiota-intestinal` | `photo-1512621776951-a57141f2eefd` | capa: tigela com grão-de-bico, abacate, batata-doce, tomate-cereja, repolho roxo, alface e brotos (07/12/2026, no lugar da foto da recepção) |
| `saude-metabolica-microbiota-intestinal` (no corpo) | `photo-1581868164904-77b124b80242` | pote de vidro com leite fermentando, coberto por pano, como no kefir caseiro (arquivo `saude-metabolica-microbiota-intestinal-kefir.webp`, na seção de fibras, prebióticos e probióticos) |
| `saude-metabolica-microbiota-intestinal` (no corpo) | `photo-1466637574441-749b8f19452f` | tábua de corte com abacate, tomates-cereja, cogumelos, ovos, espinafre e cebolinha, sem pessoas (arquivo `saude-metabolica-microbiota-intestinal-preparo.webp`, na seção de como aumentar as fibras) |

## Imagens geradas por IA — Airticles

Vieram com os artigos que a Airticles escreveu e que entraram no /blog como rascunho (fluxo de 27/10/2026), incluindo os 2 migrados do blog.totalquality.med.br.
Foram geradas pela Airticles e baixadas para o domínio próprio. As pessoas da cena **não existem** e o
consultório não é a Total Quality, por isso o `alt` não afirma que a cena aconteceu na clínica. Na revisão
médica, o Alex pode trocar por foto própria ou de banco.

| Artigo | Arquivo de origem (api.airticles.ai/uploads/) | O que mostra |
|---|---|---|
| `exame-tipo-sanguineo` | `606c276e-1a20-4422-84f1-5ee1605b0fa4.webp` | mãos com luvas pingando amostras de sangue numa lâmina de tipagem, com tubos ao lado |
| `exame-ferritina` | `f8dddcf6-720a-48d6-8099-009848aef458.webp` | mão com luva segurando tubo de coleta com sangue, analisador ao fundo |
| `espirometria-preparo` | `ee771e60-5b9f-4662-aa3c-f5829ea84d02.webp` | homem soprando no bocal do espirômetro, profissional ao lado e curvas no monitor |
| `ultrassom-de-tireoide` | `1de94013-1303-4ef4-a6bf-928d0742b692.webp` | transdutor apoiado no pescoço de paciente deitada, com o monitor ao fundo |
| `tirzepatida-exames-e-falsificacao` | `83542217-d4a0-4a90-b028-f53d555a961d.webp` | médico mostrando folhas de resultado a um paciente no consultório |

## O que foi descartado, e por quê

Não é purismo: cada uma destas foi baixada, aberta e recusada por um motivo
concreto. Fica registrado para ninguém repetir a escolha.

| Candidata | Motivo da recusa |
|---|---|
| Laranja e limão com cápsulas (vitamina D) | citrus é vitamina **C**; a associação está errada num artigo de saúde |
| Motorista de caminhão sorrindo na cabine | pessoa identificável associada a um artigo sobre exame toxicológico |
| Cadeado em luz neon vermelha e verde | estética de invasão de sistema, não de sigilo de dado de paciente |
| Médica conversando com paciente | jaleco com crachá legível de **outra instituição** (National Cancer Institute) |
| Ilustração de Holter do NIH | rótulos em inglês ("Electrodes attached to chest") num site em português |
| Técnico em uniforme camuflado na tomografia | uniforme militar destoa de clínica privada |
| Celular com app de mensagem e planilha | marca de produto visível e nada a ver com resultado de exame |
| Cartela Pantone sobre provas de impressão | assunto completamente alheio |
| Kit de glicosímetro sobre fundo branco | o visor marca `5.6 mmol/L`; o Brasil usa **mg/dL**, e num artigo que fixa o limite em 70 mg/dL o número vira contradição aparente |
| Mãos idosas medindo glicemia à mesa | boa, mas estreita o público do artigo para a terceira idade sem necessidade |
| Prato de comida ao lado de glicosímetro | o prato repete o enquadramento já usado em `alimentacao-e-exames-laboratoriais` |

## Limite conhecido

Estas são fotos de banco de imagens: **ilustram o assunto, não retratam a Total
Quality**. Por isso nenhum `alt` delas afirma que a cena aconteceu na clínica.

Seis assuntos ficariam melhores com foto própria — eletrocardiograma, MAPA e
Holter, mamografia, raio-x, coleta de sangue e bioimpedância. Quando essas
fotos existirem, é trocar o arquivo em `client/public/images/blog/` e atualizar
a linha desta tabela.

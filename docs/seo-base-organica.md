# Base de conhecimento do tráfego orgânico — rotina semanal

Documento-mestre da rotina semanal de conteúdo e SEO (criado em 04/12/2026).
A rotina agendada lê este arquivo **toda semana antes de agir** e acrescenta uma
linha ao registro no fim. Regras do repositório (`CLAUDE.md`, `SEO_STANDARDS.md`,
guard-rails em `server/*.test.ts`) prevalecem sobre qualquer coisa aqui.

## 1. Diagnóstico de partida (Search Console, 3 meses até 04/12/2026)

Pesquisa na Web, 119 URLs com impressão. Links de seção (`#ancora`) somados na URL-base.

| Página | Cliques | Impressões | CTR | Posição |
|---|---|---|---|---|
| `/` (home) | 486 | 27.552 | 1,8% | 4,5 |
| `/blog/siglas-exames-laboratoriais` | 332 | 50.600 | 0,7% | 4,4 |
| `/blog/hemograma-completo-o-que-avalia` | 123 | 73.302 | 0,2% | 7,9 |
| `/blog/exames-de-sangue-guia-completo` | 114 | 55.146 | 0,2% | 7,0 |
| `/blog/exame-de-urina-eas-como-coletar` | 92 | 120.269 (+~90 mil em #seções) | 0,1% | 6,3 |
| `/blog/eletrocardiograma-o-que-e-como-e-feito` | 70 | 119.415 | 0,1% | 8,4 |
| `/exames/ultrassonografia` | 67 | 3.619 | 1,9% | 6,9 |
| `/exames/exame-toxicologico` | 31 | 1.193 | 2,6% | 5,1 |
| `/especialidades/endocrinologista` | 24 | 1.198 | 2,0% | 5,9 |
| `/laboratorio-caraguatatuba` | 24 | 4.092 | 0,6% | 8,4 |
| `/exames/espirometria` | 16 | 260 | 6,2% | 4,5 |
| `/bioimpedancia` | 16 | 799 | 2,0% | 8,4 |
| `/exames/holter` | 15 | 379 | 4,0% | 5,7 |

Leitura:

- **Volume vem do blog informativo, de alcance nacional** ("eas", "ecg", "exames de
  sangue"). Isso dá autoridade, mas só vira paciente quando o artigo leva à página do
  exame (`examPages` + `ExamCTA`).
- **Conversão vem das páginas de exame com intenção local** (CTR de 2% a 6%):
  espirometria, holter, toxicológico, MAPA, endocrinologista, bioimpedância.
- **Consultas que mais convertem por clique:** "tabela de siglas de exames
  laboratoriais" (CTR 10%), "siglas de exames laboratoriais de sangue" (posição 1,3),
  "endocrinologista em caraguatatuba" (8,5%), "ultrassom caraguatatuba" (4,9%).
- **"ressonância … caraguatatuba" aparece com CTR de 8–16%, mas a clínica NÃO faz
  ressonância** (guard-rail `NAO_OFERECIDOS`). Nunca criar conteúdo; negativar no Ads.

## 2. Formatos que funcionam — replicar

1. **Tabela de consulta / glossário** (modelo: `siglas-exames-laboratoriais`).
   Melhor posição média do site (4,4) e o maior número de cliques do blog. A pessoa
   procura o significado de uma sigla e encontra em uma tabela. Estrutura: definição
   em 1–2 frases, tabela "sigla → nome → o que avalia → jejum?", seções por grupo e
   perguntas frequentes em `<details>`.
2. **Guia "o que é, o que avalia, como se preparar"** (modelo: `hemograma-completo`,
   `exames-de-sangue-guia-completo`, `exame-de-urina-eas-como-coletar`). Cada seção
   começa com uma pergunta real de busca no H2 ("Exame de urina EAS precisa de jejum?").
   O Google exibe essas seções como link de seção (sinal de que a estrutura está certa).
3. **Comparativo "X ou Y"** (modelo: `diferenca-raio-x-tomografia`,
   `mapa-ou-holter-diferenca`). Tem boas impressões, mas CTR baixo — o problema está
   no título e na descrição, não no formato.
4. **Página de exame local** (`/exames/<slug>`): é o destino de conversão. Busca com
   "Caraguatatuba" pertence a ela, nunca ao artigo (`SEO_STANDARDS.md` regra 24).

## 3. Fila de trabalho priorizada

A rotina pega itens **de cima para baixo**, respeitando os limites da seção 5.
Marcar `[x]` e a data quando o PR for aberto; o registro (seção 7) diz se foi mergeado.

### 3.1 Publicar rascunhos já escritos (prioridade máxima)

Há 24 artigos com `draft: true` e `reviewStatus: "revisao_medica_pendente"`. Publicar
exige revisão médica (regra 23). A rotina **não aprova nada**: prepara um PR
"Publicar: <slug>" por artigo, com a checagem da seção 6 e o link do rascunho
(`https://totalquality.med.br/blog/<slug>`, que abre com noindex). **O merge do Alex
é a aprovação médica.** Ordem sugerida, pela demanda vista no Search Console:

- [ ] `exame-tsh-t4-livre-tireoide`
- [ ] `exame-de-colesterol-lipidograma`
- [ ] `hemoglobina-glicada-exame`
- [ ] `glicemia-de-jejum-exame`
- [ ] `urocultura-exame-de-urina` (consulta "eas e urocultura" já aparece como seção do EAS)
- [ ] `exame-ferritina`
- [ ] `espirometria-preparo` (página `/exames/espirometria` tem o melhor CTR do site)
- [ ] `exames-laboratoriais-tipos-e-preparo`
- [ ] `exame-tipo-sanguineo`
- [ ] `beta-hcg-exame-de-gravidez`
- [ ] `ultrassom-abdome-total-preparo`
- [ ] `ultrassom-transvaginal-preparo`
- [ ] `tomografia-com-contraste`
- [ ] `curva-glicemica-teste-tolerancia-glicose`
- [ ] `coleta-domiciliar-exames-caraguatatuba` (checar regra 24: busca local pertence à página de serviço)
- [ ] demais rascunhos do `index.json`, na ordem em que aparecerem.

### 3.2 Otimizar o que já tem impressão e não tem clique

Mexer em `metaTitle`, `metaDescription`/`excerpt` e acrescentar perguntas frequentes.
Nunca mudar a mesma página duas vezes em menos de 28 dias.

- [ ] `/exames/hemograma` — 31.525 impressões e **0% de CTR**: está canibalizada pelo
  artigo `hemograma-completo-o-que-avalia`. Diferenciar intenção: página = "Hemograma em
  Caraguatatuba: preparo, prazo e onde fazer"; artigo = "o que avalia / como ler".
  Conferir os links cruzados entre os dois.
- [ ] `mapa-ou-holter-diferenca` — 9.679 impressões, 3 cliques, posição 9,4.
- [ ] `hipoglicemia-sintomas-e-exames` — 11.681 impressões, CTR 0,1%, posição 8,0.
- [ ] `vitamina-d-importancia-saude` — 10.970 impressões, CTR 0,1%, posição 8,9.
- [ ] `exame-toxicologico-cnh` — 10.870 impressões, CTR 0,1%, posição 8,4.
- [ ] `diferenca-raio-x-tomografia` — 10.829 impressões, CTR 0,2%, posição 7,3.
- [ ] `diferenca-ultrassom-comum-doppler` — 10.088 impressões, CTR 0,1%, posição 7,3.
- [ ] `eletrocardiograma-o-que-e-como-e-feito` — 119 mil impressões, posição 8,4.
- [ ] Páginas locais fracas: `/laboratorio-caraguatatuba` (8,4), `/convenios` (12,3),
  `/checkup` (12,2) — reforçar conteúdo útil e links internos a partir dos artigos fortes.

### 3.3 Corrigir duplicidade de domínio

- [ ] `blog.totalquality.med.br` (Airticles) repete temas do `/blog` do site principal
  (hemograma: posição 43 no subdomínio; hipoglicemia; tirzepatida). Conferir com o PR
  #109 (auditoria da migração do blog) antes de mexer; o objetivo é um único endereço
  por tema, com 301 ou canonical para o `/blog` do site.
- [ ] URLs com `www.` ainda aparecem no relatório — confirmar 301 para a versão sem `www`.

### 3.4 Artigos novos (só quando houver menos de 5 rascunhos aguardando revisão)

Nascem rascunho (regra 23). Seguem os formatos da seção 2 e precisam de página de
exame existente para `examPages`. Ideias com demanda vista no Search Console:

- [ ] Siglas do hemograma (VCM, HCM, CHCM, RDW, plaquetas) — formato tabela; `examPages: ["/exames/hemograma"]`.
- [ ] Exame de fezes (parasitológico): como coletar — formato guia.
- [ ] Eletroencefalograma: preparo e como é feito — `/exames/eletroencefalograma`.
- [ ] Sexagem fetal: a partir de quando fazer — `/exames/sexagem-fetal`.
- [ ] Raio-x: precisa de preparo? — `/exames/raio-x`.
- [ ] Holter 24 horas: como é o dia com o aparelho — `/exames/holter`.
- [ ] Siglas de exames de urina e fezes (EAS, EPF, urocultura) — formato tabela.
- [ ] TGO e TGP / função do fígado; creatinina e ureia / função renal — formato guia.

## 4. Regras que a rotina nunca quebra

- **Serviço não prestado não aparece:** ressonância magnética, ecocardiograma, ecodoppler
  (guard-rail `NAO_OFERECIDOS`).
- **CFM 2.336/2023:** sem superlativo, comparação com concorrente, promessa de resultado,
  preço promocional, antes e depois ou depoimento. Imagem de banco cita a origem em
  `docs/creditos-imagens-blog.md`. Identificação: "Revisado por Dr. Alex Waltersdorf - 267.339"
  (só os números, sem a sigla do conselho).
- **Blog (CLAUDE.md, item 12):** contato só pelo `ExamCTA`; nenhum link de WhatsApp, `tel:`,
  `wa.me` ou mapa no corpo; nada de script/iframe; todo artigo tem `examType`, e o
  publicado tem `examPages`.
- **LGPD:** nada de dado pessoal ou exame em URL, evento ou parâmetro.
- **Conteúdo clínico** só com fonte primária (SBPC/ML, sociedades médicas, Ministério da
  Saúde, bulas/ANVISA, PubMed). Não inventar preparo, prazo, preço ou oferta da clínica: o
  que depende da clínica fica como pendência no PR para o Alex confirmar.
- **Telefone/WhatsApp oficial:** fixo (12) 3887-3535, só via `whatsappUrl()`.
- A clínica **não atende sábado nem domingo**; horário 7h30–18h.
- **Um PR por semana para otimizações e rascunhos novos** + um PR por rascunho a publicar.
  Nunca mergear: merge na `main` é deploy. Nunca afrouxar teste.

## 5. Limites por semana

- Até **3 PRs "Publicar: <slug>"** novos (não abrir mais se já houver 3 abertos sem merge).
- Até **4 otimizações** de título/descrição/FAQ.
- No máximo **1 artigo novo em rascunho**, e só se a seção 3.4 permitir.
- Se a coleta do Search Console falhou ou está com mais de 10 dias, **não mexer em título
  com base em dado velho**: fazer só a fila 3.1 e registrar a lacuna.

## 6. Checklist de cada PR

1. `pnpm install --frozen-lockfile` (se ainda não instalado), `pnpm test`, `pnpm check`
   (o teto herdado do CI é de 13 erros de tipo — não aumentar) e `pnpm build`.
2. Para publicar rascunho: `draft: false`, `reviewStatus: "aprovado"`, `lastReviewed` e
   `dateModified` com a data do PR, sem `{{PRAZO}}` pendente, `examPages` preenchido,
   imagem própria em `client/public/images/blog/<slug>.webp` com crédito registrado.
3. Releitura de compliance (seção 4) do texto inteiro, não só do trecho alterado.
4. Corpo do PR: o que mudou, por quê (número do Search Console que motivou), o que o
   Alex precisa revisar/confirmar, e o link do rascunho quando houver.

## 7. Registro semanal

Uma linha por execução: data · coleta GSC (data do `ultimo.md`) · PRs abertos · observação.

| Data | Coleta GSC | PRs | Observação |
|---|---|---|---|
| 04/12/2026 | manual (Chrome, 3 meses) | — | Base criada; aguarda segredo `GSC_SERVICE_ACCOUNT_JSON` para a coleta automática |

import {
  Droplets, Heart, Scan, Radio, Activity, Timer, Wind, Zap, Brain, FlaskConical,
  Shield, Clock, CheckCircle, Stethoscope, Target, TrendingUp, Users, BarChart3,
  FileText, AlertTriangle, Thermometer, Eye, Bone, Scale
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { CONVENIOS_TEXTO } from "@shared/const";

export interface ExamFAQ {
  q: string;
  a: string;
}

export interface ExamPrep {
  icon: LucideIcon;
  text: string;
}

export interface ExamData {
  slug: string;
  /**
   * Nome da pagina em caixa normal ("Hemograma Completo"). O H1 e
   * `${title} em Caraguatatuba` (examH1). A caixa alta do layout vem SO do CSS
   * (.heading-display) — texto maiusculo no dado fazia o Google e o leitor de
   * tela lerem "HEMOGRAMA COMPLETO" (SEO nov/2026, Fase 1).
   */
  title: string;
  shortTitle: string;
  subtitle: string;
  description: string;
  /** Fonte unica do <title> e da description: o servidor (routes-metadata.ts) le daqui. */
  metaTitle: string;
  metaDescription: string;
  heroDescription: string;
  whatIs: string;
  howItWorks: string;
  indications: string[];
  preparations: ExamPrep[];
  faqs: ExamFAQ[];
  /**
   * Mensagem antiga do WhatsApp. Desde a Fase 2 de SEO (nov/2026) a pagina usa
   * "Olá, vim pelo site e quero informações sobre [exame]" (AssuntoPagina);
   * este campo nao e mais lido pelo template.
   */
  whatsappMessage: string;
  heroImage?: string;
  videoUrl?: string;
  backgroundImage?: string;
  category: "laboratorio" | "imagem" | "cardiologia" | "neurologia" | "outros" | "consulta" | "ocupacional";
  keywords: string[];
}

export const examesData: ExamData[] = [
  {
    slug: "exames-de-sangue",
    title: "Exames de Sangue",
    shortTitle: "Exames de Sangue",
    subtitle: "Laboratório de Análises Clínicas",
    description: "Mais de 3.000 tipos de exames laboratoriais.",
    metaTitle: "Exames de Sangue em Caraguatatuba | Total Quality",
    metaDescription: "Exames de sangue em Caraguatatuba na Total Quality. Coleta por ordem de chegada, sem agendamento. Consulte preparo, prazos, convênios e orçamento pelo WhatsApp.",
    heroDescription: "Realizamos mais de 3.000 tipos de exames de sangue e análises clínicas com equipamentos automatizados e equipe especializada. Hemograma, glicemia, colesterol, hormônios, marcadores tumorais, sorologias e muito mais.",
    whatIs: "Os exames de sangue são análises laboratoriais realizadas a partir de uma amostra de sangue coletada por punção venosa. São fundamentais para avaliar o funcionamento dos órgãos, detectar doenças, monitorar tratamentos e realizar check-ups preventivos. Na Total Quality, as amostras são processadas em equipamentos automatizados, e o laudo traz os valores de referência do método usado.",
    howItWorks: "A coleta é realizada por profissionais treinados. Confirme com a equipe o preparo, o prazo de cada exame e quais análises são processadas na unidade ou encaminhadas a laboratório de apoio. Os resultados ficam disponíveis online.",
    indications: [
      "Check-up preventivo anual",
      "Acompanhamento de doenças crônicas (diabetes, colesterol alto, tireoide)",
      "Investigação de sintomas como fadiga, tontura, perda de peso",
      "Monitoramento de tratamentos medicamentosos",
      "Avaliação pré-operatória",
      "Controle de gravidez (pré-natal)",
      "Detecção de infecções e doenças autoimunes",
    ],
    preparations: [
      { icon: Clock, text: "O preparo depende do pedido: confirme o jejum de cada exame antes da coleta" },
      { icon: Droplets, text: "Beba água normalmente durante o período de jejum" },
      { icon: AlertTriangle, text: "Informe os medicamentos em uso ao laboratório" },
      { icon: FileText, text: "Traga o pedido médico e documento com foto" },
    ],
    faqs: [
      { q: "Preciso estar em jejum para todos os exames de sangue?", a: "Não. O hemograma isolado geralmente não exige jejum. A glicemia de jejum tem preparo específico, e o perfil lipídico pode ser coletado sem jejum em muitas situações. Siga a orientação do pedido e confirme com a equipe o preparo do conjunto de exames; não prolongue o jejum por conta própria." },
      { q: "Quanto tempo demora para sair o resultado?", a: "A maioria dos exames tem resultado em curto prazo. Alguns exames específicos podem levar até 7 dias úteis. Os resultados ficam disponíveis online." },
      { q: "Posso tomar água durante o jejum?", a: "Sim! A ingestão de água é permitida e até recomendada durante o período de jejum. Evite apenas sucos, café e outras bebidas." },
      { q: "Quais exames de sangue vocês realizam?", a: "Realizamos mais de 3.000 tipos, incluindo hemograma, glicemia, colesterol, triglicerídeos, TSH, T4 livre, PSA, vitamina D, ácido úrico, ureia, creatinina, TGO, TGP, hormônios, marcadores tumorais e muito mais." },
      { q: "Preciso agendar horário para fazer exame de sangue?", a: "Não. A coleta é feita sem agendamento, por ordem de chegada: basta comparecer com o pedido médico e documento com foto, de segunda a sexta, das 7h30 às 18h. Se preferir, chame no WhatsApp (12) 99774-3535 para tirar dúvidas e já receber as orientações de preparo." },
      { q: "Quanto custa um exame de sangue?", a: "O valor varia conforme o exame solicitado. Envie o seu pedido médico pelo WhatsApp (12) 99774-3535 e retornamos com o orçamento. Atendemos particular com pagamento em dinheiro, cartão, débito ou PIX." },
      { q: "Meu convênio cobre exames de sangue?", a: `Atendemos ${CONVENIOS_TEXTO}. Fora desses três, o atendimento é particular, com tabela própria. Tire dúvidas pelo WhatsApp (12) 99774-3535.` },
      { q: "Vocês fazem coleta domiciliar?", a: "Sim. Realizamos coleta domiciliar de exames laboratoriais em Caraguatatuba. Agende pelo WhatsApp (12) 99774-3535 para confirmar disponibilidade, horários e valores." },
    ],
    whatsappMessage: "Olá! Gostaria de consultar preparo e orçamento de exames de sangue.",
    category: "laboratorio",
    keywords: ["exames de sangue", "hemograma", "glicemia", "colesterol", "hormônios", "vitamina D", "PSA", "laboratório", "análises clínicas", "Caraguatatuba"],
  },
  {
    slug: "tomografia-computadorizada",
    title: "Tomografia Computadorizada",
    shortTitle: "Tomografia",
    subtitle: "Diagnóstico por Imagem",
    description: "Imagens detalhadas do corpo com tecnologia de tomografia multislice.",
    metaTitle: "Tomografia Computadorizada em Caraguatatuba | Total Quality",
    metaDescription: "Tomografia computadorizada em Caraguatatuba - SP na Total Quality. Tomógrafo multislice para crânio, tórax, abdômen e coluna, com e sem contraste. Agende.",
    heroDescription: "A tomografia computadorizada produz imagens em cortes de ossos, órgãos, vasos e tecidos. Na Total Quality, o exame é feito em tomógrafo multislice, com hora marcada.",
    whatIs: "A Tomografia Computadorizada (TC) é um exame de diagnóstico por imagem que utiliza raios-X e processamento computadorizado para produzir imagens detalhadas em cortes transversais do corpo. Permite visualizar ossos, órgãos internos, vasos sanguíneos e tecidos moles com grande precisão.",
    howItWorks: "O paciente deita em uma mesa que desliza para dentro do aparelho em formato de anel. O tubo de raios-X gira ao redor do corpo, capturando múltiplas imagens que são processadas por computador para criar imagens tridimensionais detalhadas. O exame dura entre 10 e 30 minutos.",
    indications: [
      "Investigação de dores de cabeça persistentes",
      "Avaliação de traumas e fraturas",
      "Diagnóstico de doenças pulmonares",
      "Investigação de dores abdominais",
      "Avaliação de coluna vertebral",
      "Estadiamento de tumores",
      "Planejamento cirúrgico",
    ],
    preparations: [
      { icon: Clock, text: "Jejum de 4 horas para exames com contraste" },
      { icon: CheckCircle, text: "Contraste na veia (EV) ou bebido (VO), conforme o pedido médico" },
      { icon: AlertTriangle, text: "Informe alergias, especialmente a iodo ou contraste" },
      { icon: FileText, text: "Traga exames anteriores para comparação" },
      { icon: Shield, text: "Informe se está grávida ou com suspeita de gravidez" },
    ],
    faqs: [
      { q: "A tomografia dói?", a: "Não. O exame é completamente indolor. Você ficará deitado na mesa enquanto o aparelho captura as imagens. Pode sentir um leve aquecimento se for usado contraste." },
      { q: "Quanto tempo dura o exame?", a: "O exame em si dura entre 10 e 30 minutos, dependendo da região examinada e da necessidade de contraste." },
      { q: "Preciso de contraste?", a: "Depende da indicação médica. O contraste é usado para melhorar a visualização de vasos sanguíneos e certos órgãos. Seu médico indicará se é necessário." },
      { q: "Posso fazer tomografia com prótese metálica?", a: "Sim. A tomografia pode ser realizada em pacientes com próteses metálicas, marcapassos e implantes." },
      // Migradas de /blog/tomografia-caraguatatuba antes do 301 (22/10/2026).
      { q: "Quem tem problema nos rins pode fazer tomografia com contraste?", a: "Avise antes do exame. O contraste é eliminado pelos rins, e o médico avalia se o exame com contraste é adequado no seu caso. Informe também alergias, especialmente a iodo ou a contraste, e os medicamentos em uso." },
      { q: "Gestante pode fazer tomografia?", a: "A tomografia usa raios-X e, na gestação, costuma ser evitada, salvo quando o médico avalia que o benefício supera o risco. Informe a gravidez ou a suspeita de gravidez antes do exame." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar uma tomografia computadorizada.",
    heroImage: "/images/tomografia-1440.webp",
    category: "imagem",
    keywords: ["tomografia computadorizada", "TC", "tomografia de crânio", "tomografia de tórax", "diagnóstico por imagem", "Caraguatatuba"],
  },
  {
    slug: "raio-x",
    title: "Raio-X",
    shortTitle: "Raio-X",
    subtitle: "Diagnóstico por Imagem",
    description: "Radiografia digital de tórax, coluna, membros e seios da face.",
    metaTitle: "Raio-X em Caraguatatuba | Clínica Total Quality",
    metaDescription: "Raio-X digital em Caraguatatuba na Total Quality. Faça exame de tórax, coluna, membros e seios da face com alta resolução. Agende o seu atendimento online.",
    heroDescription: "O Raio-X é um dos exames de imagem mais utilizados na medicina, essencial para diagnóstico de fraturas, doenças pulmonares e diversas condições. Na Total Quality, utilizamos equipamento digital para imagens de alta resolução.",
    whatIs: "O Raio-X (radiografia) é um exame de diagnóstico por imagem que utiliza radiação ionizante em doses baixas para produzir imagens do interior do corpo. É especialmente eficaz para visualizar ossos, pulmões e certas condições dos tecidos moles. A tecnologia digital permite imagens de alta qualidade com menor exposição à radiação.",
    howItWorks: "O paciente é posicionado entre o emissor de raios-X e o detector digital. A radiação atravessa o corpo e é captada pelo detector, gerando uma imagem digital instantânea. O exame é rápido, durando apenas alguns segundos por incidência.",
    indications: [
      "Suspeita de fraturas e lesões ósseas",
      "Avaliação de doenças pulmonares (pneumonia, derrame pleural)",
      "Dores na coluna vertebral",
      "Sinusite e problemas nos seios da face",
      "Avaliação pré-operatória (Raio-X de tórax)",
      "Acompanhamento ortopédico",
      "Investigação de dores articulares",
    ],
    preparations: [
      { icon: CheckCircle, text: "Geralmente não necessita preparo especial" },
      { icon: Shield, text: "Informe se está grávida ou com suspeita de gravidez" },
      { icon: FileText, text: "Traga o pedido médico e documento com foto" },
      { icon: AlertTriangle, text: "Remova objetos metálicos da região a ser examinada" },
    ],
    faqs: [
      { q: "O raio-X usa radiação?", a: "Sim. O raio-X usa radiação ionizante em dose baixa, que varia conforme a região e o protocolo. Quando o exame é clinicamente necessário, a equipe usa protocolos voltados à imagem adequada com a exposição necessária. Informe sempre a gravidez ou a suspeita de gravidez." },
      { q: "Preciso de algum preparo?", a: "Na maioria dos casos, não é necessário preparo especial. Apenas remova objetos metálicos (joias, piercings) da região a ser examinada." },
      { q: "Quanto tempo demora?", a: "O exame é muito rápido, levando apenas alguns minutos. Cada incidência leva poucos segundos." },
      { q: "Gestantes podem fazer Raio-X?", a: "Raio-X em gestantes deve ser evitado, especialmente no primeiro trimestre. Em casos de urgência, pode ser realizado com proteção abdominal adequada, sempre sob orientação médica." },
      // Fase 3 (15/11/2026): do artigo publicado diferenca-raio-x-tomografia.
      { q: "Qual a diferença entre raio-X e tomografia?", a: "Os dois usam raios-X. O raio-X produz imagens planas e costuma ser a avaliação inicial; a tomografia reúne imagens de vários ângulos e forma cortes com mais detalhe. A escolha depende da pergunta clínica e é feita pelo médico que pede o exame." },
      { q: "Precisa marcar horário para o raio-X?", a: "Sim. O raio-X é feito com hora marcada pelo WhatsApp (12) 99774-3535, de segunda a sexta, das 7h30 às 18h. Leve o pedido médico e um documento com foto." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar um exame de Raio-X.",
    category: "imagem",
    keywords: ["raio-x", "raio x", "radiografia", "raio-x digital", "raio-x de tórax", "raio-x de coluna", "diagnóstico por imagem", "Caraguatatuba"],
  },
  {
    slug: "ultrassonografia",
    title: "Ultrassonografia",
    shortTitle: "Ultrassonografia",
    subtitle: "Diagnóstico por Imagem",
    description: "Exame de imagem por ultrassom para avaliação de órgãos e tecidos.",
    metaTitle: "Ultrassonografia (Ultrassom) Caraguatatuba | Total Quality",
    metaDescription: "Ultrassom (ultrassonografia) em Caraguatatuba: abdome total, pélvico, obstétrico, tireoide, mamas e Doppler, com hora marcada. Preparo pelo WhatsApp.",
    heroDescription: "A ultrassonografia é um exame seguro e indolor que utiliza ondas sonoras para produzir imagens em tempo real dos órgãos internos. Na Total Quality, contamos com equipamentos digitais e médicos especialistas que assinam os laudos.",
    whatIs: "A Ultrassonografia (ecografia) é um exame de diagnóstico por imagem que utiliza ondas sonoras de alta frequência para criar imagens dos órgãos e estruturas internas do corpo. É um método seguro, indolor, não invasivo e que não utiliza radiação ionizante, sendo seguro inclusive para gestantes.",
    howItWorks: "Um transdutor (sonda) é colocado sobre a pele com gel condutor. O transdutor emite ondas sonoras que penetram no corpo e retornam ao encontrar diferentes tecidos, criando imagens em tempo real no monitor. O médico analisa as imagens durante o exame.",
    indications: [
      "Avaliação de órgãos abdominais (fígado, vesícula, rins, pâncreas)",
      "Acompanhamento de gravidez (ultrassom obstétrico)",
      "Avaliação de tireoide e nódulos",
      "Investigação de dores pélvicas",
      "Avaliação de mama",
      "Ultrassom de próstata",
      "Avaliação vascular (Doppler)",
    ],
    preparations: [
      { icon: Droplets, text: "Ultrassom pélvico: bexiga cheia (beber 4 copos de água 1h antes)" },
      { icon: Clock, text: "Ultrassom de abdome total: jejum de 6 a 8 horas e bexiga cheia" },
      { icon: CheckCircle, text: "Ultrassom de tireoide e mama: sem preparo especial" },
      { icon: FileText, text: "Traga exames anteriores para comparação" },
    ],
    faqs: [
      { q: "A ultrassonografia dói?", a: "Não. O exame é completamente indolor. Você sentirá apenas a pressão leve do transdutor sobre a pele com gel." },
      { q: "É seguro para gestantes?", a: "Sim! A ultrassonografia não utiliza radiação e é o principal exame para acompanhamento da gravidez, sendo totalmente seguro para mãe e bebê." },
      { q: "Preciso de preparo?", a: "Depende do tipo de ultrassom. Abdominal requer jejum de 6-8h. Pélvico requer bexiga cheia. Tireoide e mama não necessitam preparo." },
      { q: "Quanto tempo dura o exame?", a: "Em média, 20 a 30 minutos, dependendo da região examinada e da complexidade do caso." },
      { q: "Vocês fazem ultrassom transvaginal e de abdome total?", a: "Sim. O ultrassom transvaginal e o ultrassom de abdome total são feitos com hora marcada pelo WhatsApp (12) 99774-3535, mediante pedido médico. O preparo do abdome total é jejum de 6 a 8 horas e bexiga cheia; o do transvaginal é orientado no agendamento." },
      // Migradas de /blog/ultrassonografia-caraguatatuba antes do 301 (22/10/2026).
      { q: "Para que serve o ultrassom com Doppler?", a: "O Doppler avalia o fluxo de sangue em artérias e veias. É pedido, por exemplo, na investigação de varizes, de trombose venosa e de estreitamento das artérias carótidas. O médico define no pedido a região a ser examinada." },
      // Fase 3 (15/11/2026): do artigo publicado diferenca-ultrassom-comum-doppler.
      { q: "Todo ultrassom tem Doppler?", a: "Não. O Doppler é um recurso acrescentado quando o protocolo inclui a avaliação do fluxo de sangue. O pedido médico normalmente informa a região e se o exame deve incluir Doppler; na dúvida, envie uma foto legível do pedido para a equipe." },
      { q: "O que evitar antes do ultrassom abdominal?", a: "Além do jejum de 6 a 8 horas, evite nas 24 horas anteriores alimentos que formam gases, como feijão, refrigerante e leite. Os gases atrapalham a visualização dos órgãos." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar uma ultrassonografia.",
    category: "imagem",
    keywords: ["ultrassonografia", "ecografia", "ultrassom", "ultrassom abdominal", "ultrassom de abdome total", "ultrassom transvaginal", "ultrassom obstétrico", "diagnóstico por imagem", "Caraguatatuba"],
  },
  // Mamografia saiu em 31/10/2026: a clinica NAO realiza no momento ("No
  // momento nao realizamos Mamografia", decisao do Alex). A pagina vendia o
  // exame com "contamos com mamografo digital" e mensagem de agendamento.
  // /exames/mamografia faz 301 para /exames/ultrassonografia (que cobre o
  // ultrassom das mamas) em server/_core/legacy-redirects.ts. Nao reintroduzir
  // sem confirmacao — anunciar servico nao prestado viola as diretrizes do
  // Google e as normas do CFM, mesma regra do ecocardiograma (01/08/2026).
  {
    slug: "mapa",
    title: "MAPA 24h",
    shortTitle: "MAPA",
    subtitle: "Monitorização Ambulatorial da Pressão Arterial",
    description: "Monitoramento contínuo da pressão arterial por 24 horas.",
    metaTitle: "MAPA 24h em Caraguatatuba | Total Quality",
    metaDescription: "MAPA em Caraguatatuba - SP. Monitoramento de pressão arterial por 24 horas. Diagnóstico de hipertensão. Agende seu exame.",
    heroDescription: "O MAPA é um exame que monitora a pressão arterial continuamente durante 24 horas, registrando medições automáticas durante as atividades do dia a dia e durante o sono. É usado no diagnóstico e no acompanhamento da hipertensão arterial.",
    whatIs: "O MAPA (Monitorização Ambulatorial da Pressão Arterial) é um exame que registra a pressão arterial automaticamente a cada 15-20 minutos durante o dia e a cada 30 minutos durante a noite, ao longo de 24 horas. Permite avaliar o comportamento da pressão arterial em condições reais do cotidiano do paciente.",
    howItWorks: "Um aparelho portátil com manguito é instalado no braço do paciente. O equipamento realiza medições automáticas programadas ao longo de 24 horas. O paciente mantém suas atividades normais e registra em um diário os horários de sono, refeições e atividades. Após 24 horas, o aparelho é retirado e os dados são analisados por software especializado.",
    indications: [
      "Diagnóstico de hipertensão arterial",
      "Hipertensão do jaleco branco (pressão alta só no consultório)",
      "Hipertensão mascarada (pressão normal no consultório, alta fora)",
      "Avaliação da eficácia de medicamentos anti-hipertensivos",
      "Hipertensão resistente ao tratamento",
      "Avaliação da pressão durante o sono",
      "Acompanhamento de gestantes com pré-eclâmpsia",
    ],
    preparations: [
      { icon: CheckCircle, text: "Use roupas confortáveis com manga larga" },
      { icon: AlertTriangle, text: "Mantenha o braço relaxado durante as medições" },
      { icon: FileText, text: "Preencha o diário de atividades fornecido" },
      { icon: Clock, text: "Retorne após 24 horas para retirar o aparelho" },
    ],
    faqs: [
      { q: "Posso dormir com o aparelho?", a: "Sim. O aparelho é projetado para ser usado durante o sono. As medições noturnas são muito importantes para a avaliação. O manguito infla automaticamente, o que pode causar leve desconforto, mas a maioria dos pacientes se adapta." },
      { q: "Posso tomar banho com o aparelho?", a: "Não. O aparelho não pode ser molhado. Evite banho de chuveiro durante as 24 horas. Você pode fazer higiene parcial sem molhar o equipamento." },
      { q: "Preciso manter minhas atividades normais?", a: "Sim! O objetivo é avaliar a pressão durante suas atividades habituais. Mantenha sua rotina normal, incluindo trabalho e atividades do dia a dia." },
      { q: "O que é o diário de atividades?", a: "É um formulário onde você anota horários de sono, refeições, medicamentos, atividades físicas e sintomas. Essas informações ajudam o médico a correlacionar as medições com suas atividades." },
      // Fase 3 (15/11/2026): do artigo publicado mapa-ou-holter-diferenca.
      { q: "Qual a diferença entre MAPA e Holter?", a: "O MAPA registra a pressão arterial ao longo de 24 horas; o Holter registra a atividade elétrica e o ritmo do coração. Respondem a perguntas diferentes, e um não substitui o outro: quem escolhe é o médico, conforme o que está sendo investigado." },
      { q: "Posso fazer exercício durante o MAPA?", a: "Não. A diretriz brasileira orienta não praticar exercícios físicos durante o período do MAPA. Mantenha o trabalho e o restante da rotina normalmente." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar um exame MAPA (Monitorização da Pressão Arterial 24h).",
    category: "cardiologia",
    keywords: ["MAPA", "monitorização ambulatorial da pressão arterial", "pressão arterial 24h", "hipertensão", "cardiologia", "Caraguatatuba"],
  },
  {
    slug: "holter",
    title: "Holter 24h",
    shortTitle: "Holter",
    subtitle: "Monitorização Cardíaca 24 Horas",
    description: "Monitoramento contínuo do ritmo cardíaco por 24 horas.",
    metaTitle: "Holter 24h em Caraguatatuba | Total Quality",
    metaDescription: "Holter 24h em Caraguatatuba - SP: registro contínuo do ritmo do coração durante a rotina e o sono, para investigar arritmias. Tire dúvidas pelo WhatsApp.",
    heroDescription: "O Holter é um exame que registra continuamente a atividade elétrica do coração durante 24 horas, permitindo detectar arritmias e alterações que podem não aparecer em um eletrocardiograma convencional.",
    whatIs: "O Holter é um exame de monitorização eletrocardiográfica contínua por 24 horas. Um pequeno gravador portátil registra todos os batimentos cardíacos durante as atividades diárias e o sono, permitindo identificar arritmias, isquemias e outras alterações do ritmo cardíaco que podem ser intermitentes.",
    howItWorks: "Eletrodos adesivos são colocados no tórax do paciente e conectados a um pequeno gravador digital portátil. O aparelho registra continuamente o eletrocardiograma durante 24 horas. O paciente mantém suas atividades normais e registra sintomas em um diário. Após 24 horas, o aparelho é retirado e os dados são analisados.",
    indications: [
      "Palpitações ou sensação de batimentos irregulares",
      "Tonturas e desmaios (síncope)",
      "Dor no peito de origem a esclarecer",
      "Avaliação de arritmias cardíacas",
      "Controle de marcapasso",
      "Avaliação pós-infarto",
      "Monitoramento de medicamentos antiarrítmicos",
    ],
    preparations: [
      { icon: CheckCircle, text: "Use roupas confortáveis e folgadas" },
      { icon: Droplets, text: "Tome banho antes da instalação (não poderá durante o exame)" },
      { icon: FileText, text: "Preencha o diário de sintomas fornecido" },
      { icon: AlertTriangle, text: "Evite proximidade com ímãs e detectores de metal" },
    ],
    faqs: [
      { q: "Posso fazer exercícios com o Holter?", a: "Sim, mantenha suas atividades normais, incluindo exercícios leves. Evite apenas atividades que possam molhar ou deslocar os eletrodos." },
      { q: "O Holter é desconfortável?", a: "Os eletrodos podem causar leve coceira na pele, mas o aparelho é pequeno e leve, não interferindo significativamente nas atividades diárias." },
      { q: "Posso tomar banho?", a: "Não durante o exame. Tome banho antes da instalação. O aparelho e os eletrodos não podem ser molhados." },
      { q: "O que devo anotar no diário?", a: "Registre horários de sono, atividades físicas, refeições, medicamentos e principalmente qualquer sintoma como palpitação, tontura, dor no peito ou falta de ar." },
      // Fase 3 (15/11/2026): dos artigos publicados mapa-ou-holter-diferenca e eletrocardiograma-o-que-e-como-e-feito.
      { q: "MAPA e Holter podem ser feitos ao mesmo tempo?", a: "Em alguns casos, sim. Como monitoram coisas diferentes — a pressão arterial no MAPA e a atividade elétrica do coração no Holter —, o médico pode pedir os dois juntos quando a avaliação exigir." },
      { q: "Qual a diferença entre Holter e eletrocardiograma?", a: "O eletrocardiograma registra a atividade elétrica do coração por poucos minutos, em repouso. O Holter grava o ritmo de forma contínua por 24 horas, durante a rotina, e por isso pode captar alterações que aparecem e somem." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar um exame Holter 24h.",
    category: "cardiologia",
    keywords: ["holter", "holter 24h", "monitorização cardíaca", "arritmia", "eletrocardiograma contínuo", "cardiologia", "Caraguatatuba"],
  },
  {
    slug: "espirometria",
    title: "Espirometria",
    shortTitle: "Espirometria",
    subtitle: "Prova de Função Pulmonar",
    description: "Avaliação completa da capacidade respiratória e função pulmonar.",
    metaTitle: "Espirometria em Caraguatatuba | Teste de Função Pulmonar",
    metaDescription: "Espirometria em Caraguatatuba - SP. Teste de função pulmonar para diagnóstico de doenças respiratórias. Agende seu exame.",
    heroDescription: "A espirometria avalia a função pulmonar. Mede volumes e fluxos de ar nos pulmões, sendo essencial para diagnóstico e acompanhamento de doenças respiratórias como asma e DPOC.",
    whatIs: "A Espirometria (prova de função pulmonar) é um exame que mede a quantidade e a velocidade do ar que entra e sai dos pulmões. Avalia a capacidade pulmonar e detecta obstruções ou restrições nas vias aéreas. É fundamental para diagnóstico de asma, DPOC, fibrose pulmonar e outras doenças respiratórias.",
    howItWorks: "O paciente sopra com força máxima em um bocal conectado ao espirômetro. O aparelho mede o volume de ar expirado e a velocidade do fluxo. São realizadas várias manobras para garantir resultados confiáveis. O exame pode incluir teste com broncodilatador para avaliar a reversibilidade de obstruções.",
    indications: [
      "Diagnóstico de asma brônquica",
      "Diagnóstico e acompanhamento de DPOC",
      "Avaliação de falta de ar (dispneia)",
      "Avaliação pré-operatória de cirurgias torácicas",
      "Monitoramento de doenças pulmonares ocupacionais",
      "Avaliação de tabagistas",
      "Acompanhamento de tratamento respiratório",
    ],
    preparations: [
      { icon: AlertTriangle, text: "Não fumar por pelo menos 4 horas antes do exame" },
      { icon: Clock, text: "Evitar refeições pesadas 2 horas antes" },
      { icon: CheckCircle, text: "Use roupas confortáveis que não apertem o tórax" },
      { icon: Stethoscope, text: "Consulte seu médico sobre suspensão de broncodilatadores" },
    ],
    faqs: [
      { q: "A espirometria dói?", a: "Não. O exame é indolor, mas requer esforço respiratório máximo. Você precisará soprar com toda a força no aparelho, o que pode causar leve tontura temporária." },
      { q: "Quanto tempo dura?", a: "O exame dura aproximadamente 15 a 30 minutos, incluindo as repetições necessárias e o teste com broncodilatador, quando indicado." },
      { q: "O que é a espirometria com prova broncodilatadora?", a: "É a espirometria repetida alguns minutos depois da inalação de um broncodilatador, para ver se a obstrução das vias aéreas diminui. A prova broncodilatadora é feita quando o pedido médico indica." },
      { q: "Preciso suspender medicamentos?", a: "Depende do objetivo do exame. Seu médico orientará se deve suspender broncodilatadores antes do teste. Nunca suspenda medicamentos por conta própria." },
      { q: "Crianças podem fazer?", a: "Sim, geralmente a partir dos 6 anos de idade, quando a criança já consegue colaborar com as manobras respiratórias necessárias." },
      // Fase 3 (15/11/2026): do dado de medicina do trabalho e das indicacoes acima.
      { q: "A espirometria entra no exame admissional?", a: "Pode entrar. Ela é um dos exames complementares que o PCMSO da empresa pode prever para a função, e na Total Quality é feita no mesmo local do exame clínico ocupacional." },
      { q: "Fumante pode fazer espirometria?", a: "Sim: a avaliação de fumantes é uma das indicações do exame. Não fume nas 4 horas anteriores ao exame." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar uma espirometria (prova de função pulmonar).",
    category: "outros",
    keywords: ["espirometria", "prova de função pulmonar", "prova broncodilatadora", "asma", "DPOC", "capacidade respiratória", "Caraguatatuba"],
  },
  {
    slug: "eletrocardiograma",
    title: "Eletrocardiograma (ECG)",
    shortTitle: "Eletrocardiograma",
    subtitle: "ECG - Avaliação Cardíaca",
    description: "Registro da atividade elétrica do coração para diagnóstico cardíaco.",
    metaTitle: "Eletrocardiograma (ECG) em Caraguatatuba | Total Quality",
    metaDescription: "Eletrocardiograma (ECG) em Caraguatatuba - SP: exame rápido e indolor que registra a atividade elétrica do coração, em 5 a 10 minutos. Agende pelo WhatsApp.",
    heroDescription: "O Eletrocardiograma (ECG) é um exame rápido, indolor e fundamental para avaliação da saúde do coração. Registra a atividade elétrica cardíaca e permite diagnosticar arritmias, isquemias e outras condições cardíacas.",
    whatIs: "O Eletrocardiograma (ECG) é um exame que registra a atividade elétrica do coração através de eletrodos colocados na pele. Produz um traçado gráfico que mostra o ritmo cardíaco, a frequência dos batimentos e possíveis alterações na condução elétrica do coração. É um dos exames mais realizados na cardiologia.",
    howItWorks: "Eletrodos adesivos são colocados no tórax, braços e pernas do paciente. Esses eletrodos captam os sinais elétricos do coração e os transmitem ao aparelho, que produz um traçado em papel ou digital. O exame é rápido, durando apenas 5 a 10 minutos, e é completamente indolor.",
    indications: [
      "Dor no peito ou desconforto torácico",
      "Palpitações e arritmias",
      "Falta de ar (dispneia)",
      "Avaliação pré-operatória",
      "Check-up cardiológico",
      "Acompanhamento de hipertensão",
      "Avaliação para prática esportiva",
    ],
    preparations: [
      { icon: CheckCircle, text: "Não necessita jejum ou preparo especial" },
      { icon: AlertTriangle, text: "Evite aplicar cremes ou loções no tórax" },
      { icon: Clock, text: "Chegue 10 minutos antes para relaxar" },
      { icon: FileText, text: "Traga o pedido médico e ECGs anteriores" },
    ],
    faqs: [
      { q: "O eletrocardiograma dói?", a: "Não. O exame é completamente indolor. Os eletrodos apenas captam sinais elétricos, não emitem nenhum tipo de corrente ou choque." },
      { q: "Quanto tempo dura?", a: "O registro do traçado leva poucos minutos: o exame fica entre 5 e 10 minutos e, em geral, abaixo de 15. O tempo na clínica pode variar com o movimento da recepção." },
      { q: "Preciso de algum preparo?", a: "Não é necessário jejum. Apenas evite aplicar cremes no tórax e tente chegar relaxado ao exame." },
      { q: "Com que frequência devo fazer?", a: "Depende da indicação médica. Para check-up, geralmente é anual. Pacientes cardíacos podem necessitar com maior frequência." },
      // Fase 3 (15/11/2026): do artigo publicado eletrocardiograma-o-que-e-como-e-feito.
      { q: "O que significa ECG?", a: "ECG é a sigla de eletrocardiograma, o exame que registra a atividade elétrica do coração. EKG, sigla que vem do alemão, e ECG de repouso indicam o mesmo exame." },
      { q: "Precisa marcar horário para o eletrocardiograma?", a: "Sim. O eletrocardiograma é feito com hora marcada pelo WhatsApp (12) 99774-3535, de segunda a sexta, das 7h30 às 18h. Leve o pedido médico e um documento com foto." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar um eletrocardiograma.",
    category: "cardiologia",
    keywords: ["eletrocardiograma", "ECG", "exame do coração", "arritmia", "cardiologia", "Caraguatatuba"],
  },
  {
    slug: "eletroencefalograma",
    title: "Eletroencefalograma (EEG)",
    shortTitle: "Eletroencefalograma",
    subtitle: "EEG - Avaliação Neurológica",
    description: "Registro da atividade elétrica cerebral para diagnóstico neurológico.",
    metaTitle: "Eletroencefalograma (EEG) em Caraguatatuba | Total Quality",
    metaDescription: "Eletroencefalograma (EEG) em Caraguatatuba - SP: exame não invasivo que registra a atividade elétrica do cérebro. Veja o preparo e tire dúvidas pelo WhatsApp.",
    heroDescription: "O Eletroencefalograma (EEG) é um exame que registra a atividade elétrica do cérebro, sendo fundamental para diagnóstico de epilepsia, convulsões e outros distúrbios neurológicos. Na Total Quality, o exame é feito com equipamento digital.",
    whatIs: "O Eletroencefalograma (EEG) é um exame neurofisiológico que registra a atividade elétrica do cérebro através de eletrodos colocados no couro cabeludo. Produz um traçado que mostra padrões de ondas cerebrais, permitindo identificar alterações associadas a epilepsia, distúrbios do sono, encefalopatias e outras condições neurológicas.",
    howItWorks: "Eletrodos são posicionados no couro cabeludo com pasta condutora. O paciente permanece deitado ou sentado confortavelmente enquanto o aparelho registra a atividade elétrica cerebral. Durante o exame, podem ser realizadas estimulações como hiperventilação e fotoestimulação para provocar respostas cerebrais específicas.",
    indications: [
      "Diagnóstico e acompanhamento de epilepsia",
      "Investigação de convulsões",
      "Avaliação de perda de consciência",
      "Distúrbios do sono",
      "Avaliação de encefalopatias",
      "Investigação de alterações comportamentais",
      "Avaliação pré-cirúrgica de epilepsia",
    ],
    preparations: [
      { icon: Droplets, text: "Lave os cabelos na véspera sem usar condicionador ou gel" },
      { icon: Clock, text: "Durma menos que o habitual na noite anterior (privação parcial de sono)" },
      { icon: AlertTriangle, text: "Não suspenda medicamentos sem orientação médica" },
      { icon: FileText, text: "Traga exames anteriores e lista de medicamentos em uso" },
    ],
    faqs: [
      { q: "O eletroencefalograma dói?", a: "Não. O exame é completamente indolor. Os eletrodos apenas captam sinais elétricos do cérebro, não emitem nenhum tipo de corrente." },
      { q: "Quanto tempo dura?", a: "O exame dura entre 20 e 40 minutos. Em alguns casos, pode ser solicitado EEG prolongado de várias horas." },
      { q: "Por que preciso dormir menos?", a: "A privação parcial de sono pode facilitar o aparecimento de alterações no EEG que ajudam no diagnóstico, especialmente em casos de epilepsia." },
      { q: "Posso usar condicionador?", a: "Não. Produtos como condicionador, gel e creme criam uma camada que dificulta a captação dos sinais elétricos pelos eletrodos." },
      // Fase 3 (15/11/2026): do preparo acima.
      { q: "Devo parar meus remédios antes do EEG?", a: "Não suspenda nenhum remédio sem orientação médica. Leve a lista dos medicamentos em uso e os exames anteriores no dia do exame." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar um eletroencefalograma.",
    category: "neurologia",
    keywords: ["eletroencefalograma", "EEG", "epilepsia", "convulsão", "neurologia", "exame cerebral", "Caraguatatuba"],
  },
  {
    slug: "exame-toxicologico",
    title: "Exame Toxicológico",
    shortTitle: "Exame Toxicológico",
    subtitle: "Análise Toxicológica",
    description: "Exame toxicológico para detecção de substâncias com janela de 180 dias.",
    metaTitle: "Exame Toxicológico em Caraguatatuba | Total Quality",
    metaDescription: "Exame toxicológico em Caraguatatuba para CNH C, D e E e motorista profissional: coleta de cabelo ou pelo, laboratório credenciado. Dúvidas no WhatsApp.",
    heroDescription: "O exame toxicológico para CNH é obrigatório para o motorista profissional das categorias C, D e E, na obtenção e na renovação da habilitação, e pode ser pedido em processos admissionais e demissionais. Na Total Quality, a coleta é feita na unidade e a amostra segue para laboratório credenciado.",
    whatIs: "O Exame Toxicológico é uma análise laboratorial que detecta o uso de substâncias psicoativas (drogas) através de amostras de cabelo, pelo ou unha. Na Total Quality, o exame tem janela de detecção de 180 dias (a lei exige no mínimo 90), maior que a do exame de urina. É obrigatório por lei para motoristas profissionais das categorias C, D e E.",
    howItWorks: "Uma pequena amostra de cabelo (ou pelo corporal) é coletada e enviada ao laboratório credenciado. A análise identifica metabólitos de substâncias como maconha, cocaína, anfetaminas, metanfetaminas, opiáceos e outras drogas. O resultado é emitido em formato padronizado e aceito pelo DETRAN.",
    indications: [
      "Renovação ou obtenção de CNH categorias C, D e E",
      "Exame admissional para empresas de transporte",
      "Exame demissional de motoristas profissionais",
      "Exame periódico de motoristas profissionais",
      "Processos judiciais e trabalhistas",
      "Concursos públicos que exigem o exame",
      "Programas de prevenção corporativos",
    ],
    preparations: [
      { icon: CheckCircle, text: "Não é necessário jejum" },
      { icon: FileText, text: "Traga documento com foto (RG ou CNH)" },
      { icon: AlertTriangle, text: "Cabelo deve ter no mínimo 3cm de comprimento" },
      { icon: Shield, text: "Não raspe os cabelos ou pelos antes do exame" },
    ],
    faqs: [
      { q: "Qual a janela de detecção do exame?", a: "Na Total Quality, o exame tem janela de detecção de 180 dias: ele detecta o uso de substâncias nos últimos 180 dias. A lei exige janela mínima de 90 dias." },
      { q: "É obrigatório para qual categoria de CNH?", a: "É obrigatório para motoristas das categorias C, D e E, tanto para obtenção quanto para renovação da CNH, conforme Lei 13.103/2015." },
      { q: "E se eu tiver cabelo muito curto?", a: "Se o cabelo da cabeça for muito curto, pode ser coletado pelo de outras regiões do corpo (braço, perna, tórax). O importante é ter no mínimo 3cm." },
      { q: "Exames toxicológicos para CNH e para empresa são iguais?", a: "A coleta é a mesma: amostra de cabelo ou pelo. O que muda é a finalidade. O toxicológico da CNH segue o padrão exigido pelo DETRAN para o motorista profissional das categorias C, D e E; o admissional, demissional ou periódico segue o pedido da empresa. Informe a finalidade na coleta." },
      { q: "Quanto tempo demora o resultado?", a: "O resultado sai em 5 dias úteis. É emitido em formato padronizado aceito pelo DETRAN." },
      // Fase 3 (15/11/2026): do artigo publicado exame-toxicologico-cnh.
      { q: "Preciso parar de tomar medicamentos?", a: "Não. Não suspenda medicamentos sem orientação médica: informe o tratamento no momento da coleta e leve a receita ou o relatório médico quando pedido." },
      { q: "Como saber a data do próximo exame toxicológico?", a: "Consulte a área de exames toxicológicos na Carteira Digital de Trânsito ou no Portal de Serviços da Senatran, que mostram a coleta anterior e o prazo do próximo exame." },
    ],
    whatsappMessage: "Olá! Gostaria de agendar um exame toxicológico.",
    category: "outros",
    keywords: ["exame toxicológico", "exames toxicológicos", "toxicológico CNH", "toxicológico motorista profissional", "exame de drogas", "toxicológico admissional", "DETRAN", "Caraguatatuba"],
  },
{
    slug: "hemograma",
    title: "Hemograma Completo",
    shortTitle: "Hemograma",
    subtitle: "Análises Clínicas",
    description: "Glóbulos vermelhos, glóbulos brancos e plaquetas em uma coleta, sem agendamento.",
    // 20/11/2026 (GSC 21/10–17/11: 4.320 impressoes, 0 cliques, posicao 9,1;
    // "hemograma precisa de jejum" 919 impr. quase todas aqui): title e
    // description respondem jejum e resultado. Unicos em relacao ao artigo.
    metaTitle: "Hemograma Completo em Caraguatatuba: Jejum e Resultado",
    metaDescription: "Hemograma completo em Caraguatatuba: o exame isolado não precisa de jejum, a coleta é sem agendamento e o resultado sai em curto prazo, com acesso online.",
    heroDescription: "O hemograma completo é um exame de sangue que avalia glóbulos vermelhos, glóbulos brancos e plaquetas em uma única coleta. Na Total Quality, a coleta leva minutos e o resultado sai em curto prazo, disponível online.",
    whatIs: "O hemograma completo é uma análise quantitativa e qualitativa das células do sangue, dividida em três partes: o eritrograma (glóbulos vermelhos, hemoglobina e hematócrito, usados para investigar anemias), o leucograma (glóbulos brancos, que indicam infecções, inflamações e alterações imunológicas) e a contagem de plaquetas (relacionada à coagulação). É um exame de triagem fundamental em check-ups, no pré-operatório, no pré-natal e na investigação de sintomas como cansaço, febre prolongada e sangramentos.",
    howItWorks: "A coleta é feita por punção venosa no braço e leva poucos minutos. Não é necessário jejum para o hemograma isolado — apenas evite atividade física intensa imediatamente antes. A amostra é processada em analisador hematológico automatizado e revisada pela equipe do laboratório. O resultado fica disponível online em curto prazo; os valores de referência vêm impressos no laudo e devem sempre ser interpretados pelo seu médico, junto ao seu histórico clínico.",
    indications: [
      "Check-up de rotina e avaliação geral de saúde",
      "Investigação de anemia (cansaço, palidez, fraqueza)",
      "Suspeita de infecções e inflamações",
      "Acompanhamento de doenças crônicas e tratamentos",
      "Avaliação pré-operatória",
      "Pré-natal",
      "Investigação de sangramentos ou manchas roxas frequentes",
    ],
    preparations: [
      { icon: CheckCircle, text: "Não é necessário jejum para o hemograma isolado" },
      { icon: Clock, text: "Se houver outros exames no pedido, confirme o preparo do conjunto antes da coleta" },
      { icon: AlertTriangle, text: "Informe medicamentos em uso — alguns interferem no resultado" },
      { icon: FileText, text: "Traga o pedido médico e documento com foto" },
    ],
    faqs: [
      { q: "Hemograma precisa de jejum?", a: "Não. O hemograma isolado não exige jejum. Se houver glicemia de jejum ou outro exame com preparo específico, confirme a orientação do pedido completo com a equipe. O perfil lipídico não exige jejum em todas as situações." },
      // 20/11/2026: "hemograma precisa de jejum de quantas horas" (GSC). Sem numero
      // de horas: o fato do repositorio e que o hemograma isolado nao exige jejum.
      { q: "Hemograma precisa de jejum de quantas horas?", a: "Para o hemograma isolado, nenhuma: ele não exige jejum. As horas de jejum valem para outros exames que vierem no mesmo pedido, como a glicemia de jejum; nesse caso, siga o preparo desses exames e confirme pelo WhatsApp (12) 99774-3535." },
      { q: "O que o hemograma completo detecta?", a: "Ele avalia glóbulos vermelhos (anemias), glóbulos brancos (infecções, inflamações e alterações da imunidade) e plaquetas (coagulação). É um exame de triagem: alterações devem sempre ser interpretadas pelo médico junto ao quadro clínico." },
      { q: "Quanto tempo o hemograma fica pronto?", a: "Em curto prazo, com acesso online: na Total Quality, você consulta o resultado do hemograma sem precisar voltar ao laboratório." },
      { q: "Quanto custa um hemograma completo?", a: `Consulte o valor particular atualizado pelo WhatsApp (12) 99774-3535. Nos convênios atendidos (${CONVENIOS_TEXTO}), a equipe confirma a cobertura antes do exame.` },
      { q: "Preciso agendar para fazer o hemograma?", a: "Não é necessário agendamento: basta comparecer com o pedido médico e um documento com foto. A coleta funciona de segunda a sexta a partir das 7h30." },
      // Fase 3 (15/11/2026): do artigo publicado hemograma-completo-o-que-avalia (sem repetir o texto dele).
      { q: "Glicemia e colesterol fazem parte do hemograma?", a: "Não. Eles costumam vir no mesmo pedido, mas são exames separados, cada um com o seu preparo. O hemograma é um exame só, com três partes: série vermelha, série branca e plaquetas." },
      { q: "Vocês fazem coleta domiciliar de hemograma?", a: "Sim. A Total Quality faz coleta domiciliar de exames laboratoriais; a área atendida, o horário e o valor são confirmados pelo WhatsApp (12) 99774-3535." },
    ],
    whatsappMessage: "Olá! Gostaria de fazer um hemograma completo.",
    category: "laboratorio",
    keywords: ["hemograma", "hemograma completo", "hemograma precisa de jejum", "exame de sangue", "análises clínicas", "Caraguatatuba"],
  },
  {
    slug: "sexagem-fetal",
    title: "Sexagem Fetal",
    shortTitle: "Sexagem Fetal",
    subtitle: "Exame de Sangue na Gestação",
    description: "Exame de sangue da gestante que identifica o sexo do bebê a partir da 8ª semana de gestação.",
    metaTitle: "Sexagem Fetal em Caraguatatuba | Total Quality",
    metaDescription: "Sexagem fetal em Caraguatatuba: exame de sangue da gestante que identifica o sexo do bebê a partir da 8ª semana. Sem jejum. Dúvidas e valores pelo WhatsApp.",
    heroDescription: "A sexagem fetal é um exame de sangue feito na gestante que identifica o sexo do bebê a partir da 8ª semana de gestação. A coleta é feita no braço da gestante, leva poucos minutos e não exige jejum.",
    whatIs: "Durante a gravidez, fragmentos do DNA do bebê circulam no sangue da mãe. A sexagem fetal analisa esse DNA fetal livre em busca de sequências do cromossomo Y, que só existem no sexo masculino. Se o cromossomo Y é detectado, o resultado é masculino; se não é detectado, o resultado é feminino. O exame identifica apenas o sexo do bebê: não é um exame de diagnóstico de doenças e não substitui o pré-natal nem os exames de ultrassom pedidos pelo médico.",
    howItWorks: "É uma coleta de sangue comum, feita no braço da gestante, que leva poucos minutos. Não é preciso jejum, mas é importante informar a data da última menstruação ou a idade gestacional, porque a quantidade de DNA fetal no sangue aumenta com o avanço da gravidez. Por isso o exame é feito a partir da 8ª semana de gestação. A coleta pode ser feita sem agendamento, por ordem de chegada, ou com horário marcado pelo WhatsApp. O prazo do resultado é informado no atendimento, e o laudo fica disponível online.",
    indications: [
      "Gestantes a partir da 8ª semana que desejam saber o sexo do bebê",
      "Planejamento do enxoval e da chegada do bebê",
      "Quem quer saber o sexo antes de ele ser visível no ultrassom",
    ],
    preparations: [
      { icon: CheckCircle, text: "Não é necessário jejum" },
      { icon: Clock, text: "Faça o exame a partir da 8ª semana de gestação" },
      { icon: FileText, text: "Informe a data da última menstruação ou a idade gestacional" },
      { icon: AlertTriangle, text: "Informe se a gestação é de gêmeos ou se houve transfusão de sangue ou transplante" },
    ],
    faqs: [
      { q: "A partir de quantas semanas posso fazer a sexagem fetal?", a: "A partir da 8ª semana de gestação, contada pela data da última menstruação. Antes disso, a quantidade de DNA do bebê no sangue da mãe pode ser pequena demais para a análise." },
      { q: "Precisa de jejum?", a: "Não é necessário jejum. Traga um documento com foto e informe a idade gestacional. Se tiver dúvida sobre pedido médico, fale com a equipe pelo WhatsApp (12) 99774-3535." },
      { q: "Como é feita a coleta?", a: "É uma coleta de sangue comum, feita no braço da gestante, sem nenhum contato com o bebê. Leva poucos minutos." },
      { q: "E se for gravidez de gêmeos?", a: "Em gestação de gêmeos, o exame mostra se existe ao menos um bebê do sexo masculino, mas não diz o sexo de cada um. Se o cromossomo Y não for detectado, os bebês são do sexo feminino. Informe a gestação gemelar no atendimento." },
      { q: "A sexagem fetal substitui o ultrassom?", a: "Não. Ela identifica apenas o sexo do bebê. O acompanhamento da gestação continua com o pré-natal e os exames de ultrassom pedidos pelo seu médico." },
      { q: "Preciso agendar?", a: "Não é obrigatório. A coleta pode ser feita sem agendamento, por ordem de chegada, de segunda a sexta, das 7h30 às 18h, ou com horário marcado pelo WhatsApp (12) 99774-3535." },
      { q: "Quanto custa e em quanto tempo sai o resultado?", a: "Consulte o valor atualizado e o prazo do resultado pelo WhatsApp (12) 99774-3535. O laudo fica disponível online." },
      { q: "Onde fazer sexagem fetal em Caraguatatuba?", a: "Na Total Quality Medicina Diagnóstica, na Rua Padre Anchieta, 1010, no Centro de Caraguatatuba. Atendemos gestantes de Caraguatatuba, Ubatuba, São Sebastião e Ilhabela. Dúvidas pelo WhatsApp (12) 99774-3535." },
    ],
    whatsappMessage: "Olá! Gostaria de informações sobre o exame de sexagem fetal.",
    category: "laboratorio",
    keywords: ["sexagem fetal", "exame de sexagem fetal", "exame para saber o sexo do bebê", "DNA fetal", "exame de sangue gravidez", "Caraguatatuba"],
  },
  {
    slug: "exame-admissional",
    title: "Exame Admissional e ASO",
    shortTitle: "Exame Admissional",
    subtitle: "Medicina Ocupacional",
    description: "Admissional, periódico, demissional, mudança de função e ASO para empresas do Litoral Norte.",
    metaTitle: "Exame Admissional e ASO em Caraguatatuba | Total Quality",
    metaDescription: "Exame admissional, periódico, demissional e ASO em Caraguatatuba. Exames complementares no mesmo local, para empresas do Litoral Norte. Agende.",
    heroDescription: "A Total Quality realiza todos os exames de medicina ocupacional exigidos por lei — admissional, periódico, demissional, retorno ao trabalho e mudança de função — com emissão do ASO e exames complementares no mesmo local. Atendemos empresas de Caraguatatuba, Ubatuba, São Sebastião e Ilhabela.",
    whatIs: "Os exames ocupacionais são avaliações médicas obrigatórias previstas na CLT e nas Normas Regulamentadoras (NR-7/PCMSO). O exame admissional é realizado antes da contratação; o periódico acompanha a saúde do trabalhador ao longo do contrato; o demissional encerra o vínculo; e há ainda os exames de retorno ao trabalho e de mudança de riscos ocupacionais. Ao final de cada avaliação é emitido o ASO (Atestado de Saúde Ocupacional).",
    howItWorks: "A empresa ou o candidato agenda pelo WhatsApp ou telefone. A avaliação inclui exame clínico com médico do trabalho e, conforme o risco da função, exames complementares como audiometria, espirometria, acuidade visual, eletrocardiograma, raio-X e exames laboratoriais — todos realizados aqui mesmo, em uma única visita. Para motorista profissional, o exame toxicológico também pode entrar no admissional, com resultado à parte em 5 dias úteis. O ASO é emitido na hora e a documentação atende ao eSocial.",
    indications: [
      "Contratação de novos funcionários (admissional)",
      "Exames periódicos anuais ou conforme PCMSO",
      "Desligamento de colaboradores (demissional)",
      "Retorno ao trabalho após afastamento",
      "Mudança de função ou de riscos ocupacionais",
      "Empresas que precisam de ASO com agilidade para o eSocial",
    ],
    preparations: [
      { icon: FileText, text: "Traga documento com foto e a guia/encaminhamento da empresa" },
      { icon: Clock, text: "Chegue com 10 minutos de antecedência" },
      { icon: AlertTriangle, text: "Informe medicamentos em uso e histórico de saúde" },
      { icon: Users, text: "Empresas: fale com a gente para condições de atendimento contínuo" },
    ],
    faqs: [
      { q: "O que é avaliado no exame admissional?", a: "Exame clínico com médico do trabalho e, conforme a função e os riscos do cargo, exames complementares (audiometria, espirometria, acuidade visual, exames laboratoriais, raio-X). Ao final é emitido o ASO." },
      { q: "Quanto tempo demora o exame admissional?", a: "A avaliação clínica leva cerca de 20 a 30 minutos. Quando há exames complementares, tudo é feito no mesmo local e, na maioria dos casos, na mesma visita, com ASO emitido na hora." },
      // Fase 3 (15/11/2026): do artigo publicado aso-exames-ocupacionais e do dado acima.
      { q: "ASO e exame admissional são a mesma coisa?", a: "Não. O admissional é uma modalidade de exame ocupacional, a avaliação feita antes da contratação. O ASO é o documento emitido depois dela, com a conclusão de apto ou inapto para a função." },
      { q: "O exame toxicológico entra no admissional?", a: "Para motorista profissional, pode ser feito na mesma ida à clínica. O resultado sai à parte, em 5 dias úteis, e não é registrado no ASO." },
      { q: "O exame demissional é obrigatório? Quem paga?", a: "Sim, é obrigatório por lei nos casos previstos na NR-7, e o custo dos exames ocupacionais é sempre de responsabilidade da empresa, nunca do trabalhador." },
      { q: "Vocês atendem empresas com contrato contínuo?", a: "Sim. Atendemos empresas de Caraguatatuba e de todo o Litoral Norte com atendimento contínuo para a demanda de admissionais, periódicos e demissionais. Fale com a gente pelo WhatsApp (12) 99774-3535." },
    ],
    whatsappMessage: "Olá! Preciso agendar exames ocupacionais (admissional/periódico/demissional).",
    category: "outros",
    keywords: ["exame admissional", "ASO", "exame ocupacional", "exame demissional", "exame periódico", "medicina do trabalho", "Caraguatatuba"],
  },
];

/** H1 da pagina de exame/especialidade: o mesmo no servidor e no navegador. */
export function examH1(exam: Pick<ExamData, "title">): string {
  return `${exam.title} em Caraguatatuba`;
}

export function getExamBySlug(slug: string): ExamData | undefined {
  return examesData.find((e) => e.slug === slug);
}

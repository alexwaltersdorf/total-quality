import { lazy } from "react";
import { AppShell, type PageKey, type PageMap } from "./AppShell";

/*
 * SEO nov/2026, Fase 6 — divisao do JS por rota. A Home (com todas as secoes)
 * e a pagina 404 eram import estatico: todo visitante de exame, artigo ou
 * consulta baixava o codigo da home no bundle de entrada. Agora a Home e um
 * chunk proprio, que o main.tsx busca ANTES do primeiro render quando a rota e
 * "/" (sem tela vazia de Suspense na pagina mais visitada).
 */
const carregarHome = () => import("./pages/Home");
// Auditoria externa de 06/12/2026: o artigo do blog e o /cartao tambem chegam
// com pre-render (com a foto de capa do artigo); o chunk vem antes do
// createRoot para o React nao trocar esse HTML por uma tela vazia.
const carregarBlogPost = () => import("./pages/BlogPost");
const carregarCartao = () => import("./pages/CartaoPage");

// Rotas secundarias em lazy loading: cada pagina vira um chunk proprio,
// fora do bundle inicial que o paciente baixa na home. A arvore (rotas,
// providers, Suspense) vive em AppShell.tsx, compartilhada com o servidor
// (entry-server.tsx), que renderiza as mesmas paginas sem lazy.
export const lazyPages: PageMap = {
  Home: lazy(carregarHome),
  CheckUp: lazy(() => import("./pages/CheckUp")),
  Bioimpedancia: lazy(() => import("./pages/Bioimpedancia")),
  Blog: lazy(() => import("./pages/Blog")),
  BlogPost: lazy(carregarBlogPost),
  ExamesHub: lazy(() => import("./pages/ExamesHub")),
  ExamePage: lazy(() => import("./pages/ExamePage")),
  EspecialidadesHub: lazy(() => import("./pages/EspecialidadesHub")),
  LaboratorioCaraguatatuba: lazy(() => import("./pages/LaboratorioCaraguatatuba")),
  Sobre: lazy(() => import("./pages/Sobre")),
  Contato: lazy(() => import("./pages/Contato")),
  CallRedirect: lazy(() => import("./pages/CallRedirect")),
  ThankYouCall: lazy(() => import("./pages/ThankYouCall")),
  FormSubmissionSuccess: lazy(() => import("./pages/FormSubmissionSuccess")),
  CartaoPage: lazy(carregarCartao),
  Privacidade: lazy(() => import("./pages/Privacidade")),
  Resultados: lazy(() => import("./pages/Resultados")),
  Convenios: lazy(() => import("./pages/Convenios")),
  AutoSeoArticle: lazy(() => import("./pages/AutoSeoArticle")),
  NotFound: lazy(() => import("./pages/NotFound")),
};

/**
 * Mapa de paginas para o createRoot (rotas com pre-render escrito a mao: home,
 * artigo do blog, /cartao). O chunk da rota e baixado ANTES do primeiro render
 * e entra no mapa ja resolvido, sem React.lazy: com o lazy, mesmo com o chunk
 * pronto, o primeiro render suspendia, o <Suspense fallback={null}> era
 * gravado e o #root ficava vazio por um instante — o pre-render (e a foto LCP
 * dele) sumia antes de a pagina React aparecer (medido com MutationObserver
 * na auditoria de 06/12/2026). Assim a primeira gravacao ja e a pagina.
 */
export async function preloadRotaInicial(pathname: string): Promise<PageMap> {
  let chave: "Home" | "BlogPost" | "CartaoPage" | null = null;
  let carregar: (() => Promise<{ default: PageMap[PageKey] }>) | null = null;
  if (pathname === "/" || pathname === "") [chave, carregar] = ["Home", carregarHome];
  else if (/^\/blog\/[^/]+\/?$/.test(pathname)) [chave, carregar] = ["BlogPost", carregarBlogPost];
  else if (/^\/cartao\/?$/.test(pathname)) [chave, carregar] = ["CartaoPage", carregarCartao];
  if (!chave || !carregar) return lazyPages;
  try {
    const modulo = await carregar();
    return { ...lazyPages, [chave]: modulo.default };
  } catch {
    return lazyPages;
  }
}

/**
 * Pre-carrega o chunk da rota antes de hidratar o HTML do servidor
 * (main.tsx). Sem isso a hidratacao espera o chunk dentro do <Suspense> —
 * funciona, mas atrasa os botoes. So as rotas renderizadas no servidor.
 */
export function preloadSsrRoute(pathname: string): Promise<unknown> {
  if (/^\/(exames|especialidades)\/[^/]+\/?$/.test(pathname)) return import("./pages/ExamePage");
  if (/^\/exames\/?$/.test(pathname)) return import("./pages/ExamesHub");
  if (/^\/especialidades\/?$/.test(pathname)) return import("./pages/EspecialidadesHub");
  if (/^\/laboratorio-caraguatatuba\/?$/.test(pathname)) return import("./pages/LaboratorioCaraguatatuba");
  if (/^\/checkup\/?$/.test(pathname)) return import("./pages/CheckUp");
  if (/^\/bioimpedancia\/?$/.test(pathname)) return import("./pages/Bioimpedancia");
  if (/^\/sobre\/?$/.test(pathname)) return import("./pages/Sobre");
  if (/^\/contato\/?$/.test(pathname)) return import("./pages/Contato");
  return Promise.resolve();
}

export default function App({ pages = lazyPages }: { pages?: PageMap }) {
  return <AppShell pages={pages} />;
}

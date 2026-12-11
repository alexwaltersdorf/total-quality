/**
 * Handler para gerar sitemap.xml dinâmico
 * Retorna todas as rotas com <loc> e <lastmod>
 */

import { getAllRoutes } from "./routes-metadata";

export function generateSitemap(): string {
  const routes = getAllRoutes();

  // Ordenar por prioridade decrescente
  routes.sort((a, b) => (b.priority || 0.5) - (a.priority || 0.5));

  // Sem <changefreq> e <priority> desde 06/12/2026 (auditoria externa): o
  // Google ignora os dois; o que ele usa e o <lastmod>, quando confiavel. A
  // prioridade do dado continua so para ordenar as URLs.
  //
  // lastmod so quando ha data real de alteracao (artigos do blog). Antes toda
  // URL saia com a data do dia em que o sitemap era gerado — o Google aprende
  // a ignorar um lastmod que muda sem a pagina mudar.
  const urlEntries = routes
    .map((route) => {
      return `  <url>
    <loc>${escapeXml(route.canonical)}</loc>
${route.lastmod ? `    <lastmod>${route.lastmod}</lastmod>\n` : ""}  </url>`;
    })
    .join("\n");

  return `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urlEntries}
</urlset>`;
}

/**
 * Escapar caracteres especiais em XML
 */
function escapeXml(text: string): string {
  const map: Record<string, string> = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&apos;",
  };
  return text.replace(/[&<>"']/g, (char) => map[char]);
}

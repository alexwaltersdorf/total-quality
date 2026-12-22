import { describe, expect, it } from "vitest";
import { ARTIGOS_ATALHO_TOPO, paginasAtalhoTopo } from "../client/src/lib/blogMeta";
import { allBlogPosts } from "../client/src/lib/blogData";
import { getSeoContentForPath } from "./_core/seo-content";

/*
 * Atalho para a pagina do exame no topo dos 5 artigos mais lidos (decisao do
 * Alex, 22/12/2026). Cada um precisa de pelo menos uma pagina de exame valida,
 * e o atalho vai tambem no HTML do servidor (link interno visivel ao Google).
 */
describe("GUARD-RAIL: atalho do topo nos artigos mais lidos", () => {
  it("os 5 artigos existem, estao publicados e tem pagina de exame", () => {
    expect(ARTIGOS_ATALHO_TOPO).toHaveLength(5);
    for (const slug of ARTIGOS_ATALHO_TOPO) {
      const post = allBlogPosts.find((p) => p.slug === slug);
      expect(post, slug).toBeDefined();
      expect(post!.draft, slug).not.toBe(true);
      expect(paginasAtalhoTopo(slug, post!.examPages).length, slug).toBeGreaterThan(0);
    }
  });

  it("o atalho sai no HTML do servidor", () => {
    const html = getSeoContentForPath("/blog/hemograma-completo-o-que-avalia") ?? "";
    expect(html).toContain('class="atalho-topo"');
    expect(html).toContain('href="/exames/hemograma"');
  });

  it("artigo fora da lista nao ganha atalho", () => {
    expect(paginasAtalhoTopo("outro-artigo", ["/exames/hemograma"])).toEqual([]);
  });
});

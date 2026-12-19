import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { getSeoContentForPath, getSsrPage } from "./_core/seo-content";
import { getAllRoutes, getRouteMetadata, LCP_PRELOAD_HOME } from "./_core/routes-metadata";
import { generateSitemap } from "./_core/sitemap-handler";
import { FOTO_HERO_HOME, srcSetFoto } from "@/lib/fotoHeroHome";
import { HORARIO_ATENDIMENTO, linhasPreparo } from "@/lib/preparoExames";
import { PAGINAS_EXAMES } from "@/lib/paginas/exames";
import { examesData } from "@/lib/examesData";
import blogIndex from "../client/src/content/blog/index.json";

/*
 * Auditoria externa de SEO de 06/12/2026 — itens verificados e corrigidos:
 *   - foto LCP (topo da home e capa do artigo) no HTML do servidor;
 *   - /exames com introducao por categoria e tabela "Preparo e jejum" feita
 *     so com dado que ja existe (SSR + hidratacao: o mesmo HTML dos dois lados);
 *   - sitemap sem <changefreq>/<priority>.
 * O pre-render do /cartao tem as travas em seo-content.test.ts.
 */
const raiz = resolve(import.meta.dirname, "..");
const ler = (p: string) => readFileSync(resolve(raiz, p), "utf-8");
const imgs = (html: string) => html.match(/<img\b[^>]*>/g) ?? [];
const attr = (tag: string, nome: string) => tag.match(new RegExp(`\\s${nome}="([^"]*)"`))?.[1];

describe("Foto LCP da home no HTML do servidor", () => {
  const html = getSeoContentForPath("/")!;

  it("um <picture> com a mesma foto, srcset e sizes do React e do preload", () => {
    const tags = imgs(html);
    expect(tags).toHaveLength(1);
    const img = tags[0];
    expect(attr(img, "src")).toBe(`/images/${FOTO_HERO_HOME.slug}-1024.webp`);
    expect(attr(img, "alt")).toBe(FOTO_HERO_HOME.alt);
    expect(attr(img, "width")).toBe("1024");
    expect(attr(img, "height")).toBe("576");
    expect(attr(img, "fetchpriority")).toBe("high");
    expect(attr(img, "loading")).toBe("eager");
    expect(attr(img, "decoding")).not.toBe("async");
    const avif = srcSetFoto(FOTO_HERO_HOME.slug, FOTO_HERO_HOME.widths, "avif");
    expect(html).toContain(`<source type="image/avif" srcset="${avif}" sizes="${FOTO_HERO_HOME.sizes}" />`);
    expect(LCP_PRELOAD_HOME).toContain(`imagesrcset="${avif}"`);
    expect(LCP_PRELOAD_HOME).toContain(`imagesizes="${FOTO_HERO_HOME.sizes}"`);
  });

  it("o HeroSection usa a mesma fonte (lib/fotoHeroHome.ts)", () => {
    const hero = ler("client/src/components/HeroSection.tsx");
    expect(hero).toContain("{...FOTO_HERO_HOME}");
    expect(hero).not.toMatch(/slug="recepcao"/);
  });
});

describe("Capa do artigo no HTML do servidor", () => {
  const publicados = (blogIndex as Array<{ slug: string; image?: string; imageAlt?: string; title: string; draft?: boolean }>).filter(
    (p) => p.draft !== true
  );

  it.each(publicados.map((p) => p.slug))("%s: <img> com o src, o alt e as dimensoes do BlogPost.tsx", (slug) => {
    const post = publicados.find((p) => p.slug === slug)!;
    const capa = imgs(getSeoContentForPath(`/blog/${slug}`)!).filter((t) => t.includes('class="capa-artigo"'));
    expect(capa).toHaveLength(1);
    expect(attr(capa[0], "src")).toBe(post.image);
    expect(attr(capa[0], "alt")).toBeTruthy();
    expect(attr(capa[0], "width")).toBe("1024");
    expect(attr(capa[0], "height")).toBe("576");
    expect(attr(capa[0], "fetchpriority")).toBe("high");
    expect(capa[0]).not.toContain("decoding=");
    expect(capa[0]).not.toContain('loading="lazy"');
  });

  it("no React a capa e o LCP: prioridade alta e sem decoding async", () => {
    const pagina = ler("client/src/pages/BlogPost.tsx");
    const hero = pagina.slice(pagina.indexOf("{/* Hero Image"), pagina.indexOf("{/* Article Content */}"));
    expect(hero).toContain('fetchPriority="high"');
    expect(hero).not.toContain('decoding="async"');
  });
});

describe("/exames: introducoes e tabela Preparo e jejum (SSR + hidratacao)", () => {
  const page = getSsrPage("/exames")!;

  it("e renderizado pelo React no servidor e hidratado", () => {
    expect(page).toBeTruthy();
    expect(page.hydrate).toBe(true);
    expect(page.body.match(/<h1[\s>]/g)).toHaveLength(1);
    expect(page.jsonLd).toContain("CollectionPage");
    expect(page.jsonLd).toContain("BreadcrumbList");
  });

  it("a tabela traz uma linha por exame com jejum ou preparo verificado, com link para a pagina", () => {
    const linhas = linhasPreparo();
    expect(linhas.length).toBeGreaterThanOrEqual(10);
    expect(page.body).toContain("Preparo e jejum dos exames");
    for (const l of linhas) {
      const resumo = PAGINAS_EXAMES[l.slug].resumo;
      expect(l.jejum).toBe(resumo.jejum);
      expect(l.preparo).toBe(resumo.preparo);
      expect(examesData.some((e) => `/exames/${e.slug}` === l.href)).toBe(true);
      expect(page.body).toContain(`href="${l.href}"`);
    }
  });

  it("a legenda pode citar o horario uma vez: todo agendamento da tabela tem esse horario", () => {
    for (const l of linhasPreparo()) {
      const original = PAGINAS_EXAMES[l.slug].resumo.atendimento!;
      expect(original.toLowerCase()).toContain(HORARIO_ATENDIMENTO);
      expect(l.agendamento).not.toMatch(/7h30|0800 155 0000/);
    }
  });

  it("sem preco nem promessa de prazo", () => {
    const texto = page.body.replace(/<[^>]+>/g, " ");
    expect(texto).not.toMatch(/R\$|em até 24|24 horas úteis|coleta rápida/i);
  });
});

describe("Sitemap sem changefreq/priority (o Google ignora os dois)", () => {
  it("so <loc> e <lastmod>", () => {
    const xml = generateSitemap();
    expect(xml).not.toContain("<changefreq>");
    expect(xml).not.toContain("<priority>");
    expect(xml).toContain("<lastmod>");
  });
});

describe("Title e description de toda URL do sitemap (mesmos limites do scripts/auditoria-sitemap.mjs)", () => {
  // A auditoria de 06/12/2026 achou /contato com 168 caracteres (o WhatsApp
  // novo alongou o texto) e um artigo com title de 63. Trava no teste para nao
  // depender de rodar o script com o servidor no ar.
  it.each(getAllRoutes().map((r) => new URL(r.canonical).pathname))("%s: title ate 60, description de 120 a 160", (rota) => {
    const meta = getRouteMetadata(rota)!;
    expect(meta.title.length, meta.title).toBeLessThanOrEqual(60);
    expect(meta.description.length, meta.description).toBeGreaterThanOrEqual(120);
    expect(meta.description.length, meta.description).toBeLessThanOrEqual(160);
  });
});

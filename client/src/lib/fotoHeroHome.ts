/*
 * Foto do topo da home (recepcao real da clinica) — fonte unica para os tres
 * lugares que precisam dizer a mesma coisa (auditoria externa de 06/12/2026):
 *   - HeroSection.tsx (o <picture> que o React desenha);
 *   - server/_core/seo-content.ts (o mesmo <picture> no HTML do servidor, para
 *     o navegador pintar a foto antes do JavaScript);
 *   - server/_core/routes-metadata.ts (o <link rel="preload"> da home).
 * Se um mudar sozinho, o navegador baixa uma imagem e a pagina mostra outra.
 *
 * Puro: sem React, sem window. Importado pelo cliente e pelo servidor.
 */
export const FOTO_HERO_HOME = {
  slug: "recepcao",
  widths: [480, 768, 1024],
  sizes: "(max-width: 1024px) 100vw, 55vw",
  width: 1024,
  height: 576,
  alt: "Recepção da clínica Total Quality Medicina Diagnóstica em Caraguatatuba - SP",
} as const;

/** "/images/recepcao-480.avif 480w, ..." — mesmo formato do ResponsiveImage. */
export function srcSetFoto(slug: string, widths: readonly number[], ext: "avif" | "webp"): string {
  return widths.map((w) => `/images/${slug}-${w}.${ext} ${w}w`).join(", ");
}

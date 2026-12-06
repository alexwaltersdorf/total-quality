/*
 * Tabela "Preparo e jejum" do indice /exames (auditoria externa de
 * 06/12/2026). Nenhum texto novo: cada celula e o campo do "Resumo rapido" da
 * pagina do exame (lib/paginas/exames.ts — jejum, preparo e agendamento), o
 * mesmo dado que a pagina dele mostra. Linha so para exame com pagina e com
 * jejum ou preparo verificado; celula sem dado fica "—" (a orientacao
 * completa esta na pagina). Sem precos.
 *
 * Pura: usada pelo React (ExamesHub.tsx), que o servidor renderiza e o
 * navegador hidrata — o mesmo HTML dos dois lados.
 */
import { examesData, type ExamData } from "./examesData";
import { PAGINAS_EXAMES } from "./paginas/exames";

/** Horario que todo campo de agendamento repete; vai uma vez so, na legenda. */
export const HORARIO_ATENDIMENTO = "de segunda a sexta, das 7h30 às 18h";

export interface LinhaPreparo {
  slug: string;
  href: string;
  exame: string;
  jejum?: string;
  preparo?: string;
  agendamento?: string;
}

/** Agendamento sem o horario (vai na legenda) e sem o numero (o link do WhatsApp esta na pagina). */
export function agendamentoCurto(texto: string): string {
  return texto
    .replace(/^De segunda a sexta, das 7h30 às 18h; ([a-zà-ú])/, (_m, letra: string) => letra.toUpperCase())
    .replace(/,? de segunda a sexta, das 7h30 às 18h/, "")
    .replace(/ \(12\) 99774-3535/, "")
    .trim();
}

/** Ordem das categorias do indice. */
export const ORDEM_CATEGORIAS: ExamData["category"][] = ["laboratorio", "imagem", "cardiologia", "neurologia", "outros"];

export function linhasPreparo(): LinhaPreparo[] {
  return ORDEM_CATEGORIAS.flatMap((cat) =>
    examesData
      .filter((e) => e.category === cat)
      .flatMap((e) => {
        const resumo = PAGINAS_EXAMES[e.slug]?.resumo;
        if (!resumo || (!resumo.jejum && !resumo.preparo)) return [];
        return [
          {
            slug: e.slug,
            href: `/exames/${e.slug}`,
            exame: e.shortTitle,
            jejum: resumo.jejum,
            preparo: resumo.preparo,
            agendamento: resumo.atendimento ? agendamentoCurto(resumo.atendimento) : undefined,
          },
        ];
      })
  );
}

/*
 * Style: Optik Editorial — Hub de exames (silo de SEO)
 * Página-índice que organiza todos os exames por categoria e distribui
 * links internos para as páginas individuais — pilar do silo de
 * "exames laboratoriais / análises clínicas" (auditoria SEMrush jul/2026).
 */
import { ArrowUpRight } from "lucide-react";
import { Link } from "wouter";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import WhatsAppFAB from "@/components/WhatsAppFAB";
import { useCanonical, useMetaDescription } from "@/components/SEOHead";
import { examesData, type ExamData } from "@/lib/examesData";
import { especialidadesData, ESPECIALIDADES_BASE } from "@/lib/especialidadesData";
import { HORARIO_ATENDIMENTO, linhasPreparo } from "@/lib/preparoExames";

/*
 * Introducao curta por categoria (auditoria externa de 06/12/2026): so fato
 * que ja esta no "Resumo rapido" das paginas dos exames (lib/paginas/exames.ts).
 * Sai o "coleta rapida" e o "24 horas" (era duracao do Holter/MAPA, mas lia
 * como prazo).
 */
const CATEGORIES: Array<{ key: ExamData["category"]; label: string; blurb: string }> = [
  {
    key: "laboratorio",
    label: "Exames Laboratoriais",
    blurb: `Coleta sem agendamento, por ordem de chegada, ${HORARIO_ATENDIMENTO}, e resultados online em curto prazo para a maioria dos exames.`,
  },
  {
    key: "imagem",
    label: "Diagnóstico por Imagem",
    blurb: "Tomografia, ultrassonografia e raio-X com hora marcada pelo WhatsApp; o preparo depende do exame e da região estudada.",
  },
  {
    key: "cardiologia",
    label: "Cardiologia",
    blurb: "Eletrocardiograma, Holter e MAPA com hora marcada; nenhum dos três pede jejum.",
  },
  {
    key: "neurologia",
    label: "Neurologia",
    blurb: "Eletroencefalograma com agendamento pelo WhatsApp; o preparo começa na véspera, com a lavagem dos cabelos.",
  },
  {
    key: "outros",
    label: "Medicina Ocupacional e Outros",
    blurb: "Exame admissional e ASO para empresas, exame toxicológico e espirometria, com agendamento ou horário confirmado pelo WhatsApp.",
  },
];

/** "Preparo e jejum" — o mesmo resumo das paginas dos exames (lib/preparoExames.ts). */
function TabelaPreparo() {
  const linhas = linhasPreparo();
  return (
    <section id="preparo-e-jejum" className="mb-16">
      <h2 className="heading-display text-3xl text-text mb-2">Preparo e jejum dos exames</h2>
      <p className="text-text-light mb-8">
        O mesmo resumo que aparece na página de cada exame. Atendimento {HORARIO_ATENDIMENTO}. Onde aparece “—”, a
        orientação completa está na página do exame.
      </p>
      <div className="overflow-x-auto border border-border rounded-2xl">
        <table className="w-full min-w-[48rem] text-left text-sm">
          <thead className="bg-surface-light/50">
            <tr>
              <th scope="col" className="p-4 font-semibold text-text">Exame</th>
              <th scope="col" className="p-4 font-semibold text-text">Jejum</th>
              <th scope="col" className="p-4 font-semibold text-text">Preparo</th>
              <th scope="col" className="p-4 font-semibold text-text">Agendamento</th>
            </tr>
          </thead>
          <tbody>
            {linhas.map((l) => (
              <tr key={l.slug} className="border-t border-border align-top">
                <th scope="row" className="p-4 font-semibold">
                  <Link href={l.href} className="text-brand underline underline-offset-2">{l.exame}</Link>
                </th>
                <td className="p-4 text-text-light">{l.jejum ?? "—"}</td>
                <td className="p-4 text-text-light">{l.preparo ?? "—"}</td>
                <td className="p-4 text-text-light">{l.agendamento ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function ExamCard({ exam }: { exam: ExamData }) {
  return (
    <Link href={`/exames/${exam.slug}`} className="group block border border-border rounded-2xl p-6 hover:border-brand transition-colors duration-300">
      <span className="text-xs font-semibold uppercase tracking-[0.15em] text-brand">{exam.subtitle}</span>
      <h3 className="heading-display text-2xl text-text group-hover:text-brand transition-colors duration-300 mt-2 mb-3">
        {exam.shortTitle}
      </h3>
      <p className="text-text-light leading-relaxed text-sm">{exam.description}</p>
      <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.1em] text-brand mt-4 group-hover:gap-3 transition-all duration-300">
        Ver exame <ArrowUpRight className="w-4 h-4" />
      </div>
    </Link>
  );
}

export default function ExamesHub() {
  useCanonical("https://totalquality.med.br/exames");
  useMetaDescription(
    "Exames da Total Quality em Caraguatatuba: laboratoriais, hemograma, ultrassom, tomografia, raio-X, cardiológicos, ocupacionais e mais. Veja a lista completa."
  );

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <main className="pt-32 pb-24">
        <div className="max-w-7xl mx-auto px-6 lg:px-12">
          <header className="max-w-3xl mb-16">
            <span className="section-label mb-6 block">Nossos Exames</span>
            <h1 className="heading-display text-[clamp(2.5rem,6vw,4.5rem)] leading-[0.95] text-text mb-6">
              Exames Laboratoriais e de Imagem em Caraguatatuba
            </h1>
            <p className="text-text-light leading-relaxed text-lg">
              Mais de 3.000 tipos de exames em um só endereço, no Centro de Caraguatatuba:
              análises clínicas, diagnóstico por imagem, cardiologia e medicina ocupacional.
              Resultados online em curto prazo para a maioria dos exames laboratoriais.
            </p>
          </header>

          {CATEGORIES.map((cat) => {
            const exams = examesData.filter((e) => e.category === cat.key);
            if (exams.length === 0) return null;
            return (
              <section key={cat.key} className="mb-16">
                <h2 className="heading-display text-3xl text-text mb-2">{cat.label}</h2>
                <p className="text-text-light mb-8">{cat.blurb}</p>
                <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
                  {exams.map((exam) => (
                    <ExamCard key={exam.slug} exam={exam} />
                  ))}
                </div>
              </section>
            );
          })}

          <TabelaPreparo />

          <section className="mb-8">
            <h2 className="heading-display text-3xl text-text mb-8">Também na Total Quality</h2>
            <div className="grid sm:grid-cols-2 gap-6 max-w-2xl">
              <Link href="/bioimpedancia" className="group block border border-border rounded-2xl p-6 hover:border-brand transition-colors duration-300">
                <h3 className="heading-display text-2xl text-text group-hover:text-brand transition-colors duration-300 mb-3">Bioimpedância</h3>
                <p className="text-text-light text-sm">Análise completa de composição corporal com resultado na hora.</p>
              </Link>
              <Link href="/checkup" className="group block border border-border rounded-2xl p-6 hover:border-brand transition-colors duration-300">
                <h3 className="heading-display text-2xl text-text group-hover:text-brand transition-colors duration-300 mb-3">Check-up Preventivo</h3>
                <p className="text-text-light text-sm">Planos Básico, Select e Premium, com os exames feitos em um único dia.</p>
              </Link>
            </div>
          </section>

          {/* Especialidades (SEO nov/2026, Fase 3): consultas e medicina do trabalho. */}
          <section className="mt-16 mb-8">
            <h2 className="heading-display text-3xl text-text mb-2">Consultas e medicina do trabalho</h2>
            <p className="text-text-light mb-8">
              Consultas com especialistas, com hora marcada, no mesmo endereço dos exames.{" "}
              <Link href={ESPECIALIDADES_BASE} className="text-brand underline underline-offset-2">Ver todas as especialidades</Link>
            </p>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {especialidadesData.map((e) => (
                <Link key={e.slug} href={`${ESPECIALIDADES_BASE}/${e.slug}`} className="group block border border-border rounded-2xl p-6 hover:border-brand transition-colors duration-300">
                  <span className="text-xs font-semibold uppercase tracking-[0.15em] text-brand">{e.subtitle}</span>
                  <h3 className="heading-display text-2xl text-text group-hover:text-brand transition-colors duration-300 mt-2 mb-3">{e.shortTitle}</h3>
                  <p className="text-text-light leading-relaxed text-sm">{e.description}</p>
                </Link>
              ))}
            </div>
          </section>
        </div>
      </main>
      <Footer />
      <WhatsAppFAB />
    </div>
  );
}

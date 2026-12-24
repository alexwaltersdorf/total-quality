/*
 * Resultados de exames — central de laudos da Total Quality.
 *
 * O paciente informa CPF, data de nascimento e data do exame; a clínica manda
 * um código de 6 dígitos para o WhatsApp cadastrado no atendimento; com o
 * código, a página lista os laudos daquela data e baixa o PDF.
 * Arquitetura, segurança e implantação: automacao/laudos/README.md.
 *
 * LGPD: nada do que a pessoa digita vai para URL, dataLayer ou armazenamento
 * do navegador (client/src/lib/laudos.ts). A página não dispara evento de
 * rastreamento com dado do formulário.
 */
import { useState, type FormEvent } from "react";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { useCanonical, useMetaDescription } from "@/components/SEOHead";
import {
  baixarLaudo,
  cpfValido,
  formatarCpf,
  NOME_PARCEIRO,
  solicitarCodigo,
  verificarCodigo,
  type DadosPaciente,
  type LaudoResumo,
} from "@/lib/laudos";

const ROTULO = "block text-xs font-semibold uppercase tracking-[0.15em] text-text-muted mb-2";
const CAMPO =
  "w-full px-0 py-3 bg-transparent border-0 border-b border-black/15 text-text focus:outline-none focus:border-brand transition-colors placeholder:text-text-muted/50";

type Etapa = "dados" | "codigo" | "lista";

const dataBr = (iso: string) => iso.split("-").reverse().join("/");

export default function Resultados() {
  useCanonical("https://totalquality.med.br/resultados");
  useMetaDescription(
    "Consulte o resultado dos seus exames na Total Quality: informe CPF, data de nascimento e data do exame e receba um código pelo WhatsApp para baixar o laudo."
  );

  const [etapa, setEtapa] = useState<Etapa>("dados");
  const [dados, setDados] = useState<DadosPaciente>({ cpf: "", nascimento: "", data_exame: "" });
  const [codigo, setCodigo] = useState("");
  const [sessao, setSessao] = useState("");
  const [laudos, setLaudos] = useState<LaudoResumo[]>([]);
  const [aviso, setAviso] = useState("");
  const [erro, setErro] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const [baixando, setBaixando] = useState("");

  const hoje = new Date().toISOString().slice(0, 10);

  async function pedirCodigo(e: FormEvent) {
    e.preventDefault();
    setErro("");
    if (!cpfValido(dados.cpf)) return setErro("Confira o CPF: os números não formam um CPF válido.");
    if (!dados.nascimento || !dados.data_exame) return setErro("Preencha a data de nascimento e a data do exame.");
    setOcupado(true);
    const r = await solicitarCodigo(dados);
    setOcupado(false);
    if (!r.ok) {
      return setErro(
        r.erro === "limite"
          ? "Muitas tentativas em pouco tempo. Aguarde uma hora ou fale com a recepção."
          : "Não foi possível consultar agora. Tente de novo em alguns minutos."
      );
    }
    setAviso(r.dados.mensagem);
    setCodigo("");
    setEtapa("codigo");
  }

  async function conferirCodigo(e: FormEvent) {
    e.preventDefault();
    setErro("");
    if (codigo.replace(/\D/g, "").length !== 6) return setErro("O código tem 6 números.");
    setOcupado(true);
    const r = await verificarCodigo(dados, codigo);
    setOcupado(false);
    if (!r.ok) {
      if (r.erro === "codigo") {
        return setErro(
          typeof r.restam === "number" && r.restam > 0
            ? `Código incorreto. Restam ${r.restam} tentativa${r.restam === 1 ? "" : "s"}.`
            : "Código incorreto ou vencido. Peça um novo código."
        );
      }
      return setErro("Não foi possível conferir agora. Tente de novo em alguns minutos.");
    }
    setSessao(r.dados.sessao);
    setLaudos(r.dados.laudos);
    setEtapa("lista");
  }

  async function baixar(id: string) {
    setErro("");
    setBaixando(id);
    const r = await baixarLaudo(sessao, id);
    setBaixando("");
    if (r === "sessao") {
      recomecar();
      setErro("Por segurança, o acesso vale 15 minutos. Peça um novo código para baixar de novo.");
    } else if (r === "erro") {
      setErro("Não foi possível baixar o laudo agora. Tente de novo ou fale com a recepção.");
    }
  }

  function recomecar() {
    setEtapa("dados");
    setCodigo("");
    setSessao("");
    setLaudos([]);
    setAviso("");
  }

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <main className="pt-32 pb-24">
        <div className="max-w-2xl mx-auto px-6 lg:px-12">
          <h1 className="heading-display text-[clamp(2rem,5vw,3.5rem)] leading-[1.05] text-text mb-4">
            Resultados de exames
          </h1>
          <p className="text-text-light leading-relaxed mb-10">
            Informe o CPF, a data de nascimento e a data em que fez o exame. Se o laudo já estiver
            liberado, enviamos um código para o WhatsApp cadastrado no seu atendimento. Com o
            código, você baixa o laudo em PDF.
          </p>

          {erro && (
            <div role="alert" className="mb-6 rounded-xl border border-brand/30 bg-brand/5 px-4 py-3 text-sm text-text">
              {erro}
            </div>
          )}

          {etapa === "dados" && (
            <form onSubmit={pedirCodigo} className="space-y-6" autoComplete="off" noValidate>
              <div>
                <label htmlFor="cpf" className={ROTULO}>CPF do paciente *</label>
                <input
                  id="cpf"
                  inputMode="numeric"
                  autoComplete="off"
                  required
                  value={dados.cpf}
                  onChange={(e) => setDados({ ...dados, cpf: formatarCpf(e.target.value) })}
                  className={CAMPO}
                  placeholder="000.000.000-00"
                />
              </div>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="nascimento" className={ROTULO}>Data de nascimento *</label>
                  <input
                    id="nascimento"
                    type="date"
                    required
                    max={hoje}
                    value={dados.nascimento}
                    onChange={(e) => setDados({ ...dados, nascimento: e.target.value })}
                    className={CAMPO}
                  />
                </div>
                <div>
                  <label htmlFor="data_exame" className={ROTULO}>Data do exame *</label>
                  <input
                    id="data_exame"
                    type="date"
                    required
                    max={hoje}
                    value={dados.data_exame}
                    onChange={(e) => setDados({ ...dados, data_exame: e.target.value })}
                    className={CAMPO}
                  />
                </div>
              </div>
              <button type="submit" className="btn-pill" disabled={ocupado}>
                {ocupado ? "Consultando…" : "Receber código pelo WhatsApp"}
              </button>
            </form>
          )}

          {etapa === "codigo" && (
            <form onSubmit={conferirCodigo} className="space-y-6" autoComplete="off" noValidate>
              <p className="text-text-light leading-relaxed">{aviso}</p>
              <div>
                <label htmlFor="codigo" className={ROTULO}>Código de 6 números *</label>
                <input
                  id="codigo"
                  inputMode="numeric"
                  autoComplete="one-time-code"
                  maxLength={6}
                  required
                  value={codigo}
                  onChange={(e) => setCodigo(e.target.value.replace(/\D/g, "").slice(0, 6))}
                  className={`${CAMPO} tracking-[0.4em] text-2xl`}
                  placeholder="000000"
                />
              </div>
              <div className="flex flex-wrap gap-3">
                <button type="submit" className="btn-pill" disabled={ocupado}>
                  {ocupado ? "Conferindo…" : "Ver meus laudos"}
                </button>
                <button type="button" className="btn-pill-outline" onClick={recomecar}>
                  Corrigir dados ou pedir novo código
                </button>
              </div>
            </form>
          )}

          {etapa === "lista" && (
            <section aria-live="polite">
              {laudos.length ? (
                <>
                  <h2 className="heading-display text-2xl text-text mb-2">
                    Laudos do exame de {dataBr(dados.data_exame)}
                  </h2>
                  <p className="text-text-muted text-sm mb-6">
                    Por segurança, este acesso vale 15 minutos. O arquivo baixa no seu aparelho.
                  </p>
                  <ul className="divide-y divide-black/10 border-y border-black/10 mb-8">
                    {laudos.map((l) => (
                      <li key={l.id} className="flex flex-wrap items-center justify-between gap-4 py-4">
                        <div>
                          <div className="font-semibold text-text">{l.exame}</div>
                          <div className="text-sm text-text-muted">{NOME_PARCEIRO[l.parceiro] ?? "Exame"}</div>
                        </div>
                        <button
                          type="button"
                          className="btn-pill-outline"
                          disabled={baixando === l.id}
                          onClick={() => baixar(l.id)}
                        >
                          {baixando === l.id ? "Baixando…" : "Baixar PDF"}
                        </button>
                      </li>
                    ))}
                  </ul>
                </>
              ) : (
                <p className="text-text-light mb-8">Nenhum laudo liberado para essa data.</p>
              )}
              <button type="button" className="btn-pill-outline" onClick={recomecar}>
                Consultar outro exame
              </button>
            </section>
          )}

          <div className="mt-16 space-y-6 text-text-light leading-relaxed">
            <section>
              <h2 className="heading-display text-2xl text-text mb-3">Não recebeu o código?</h2>
              <ul className="list-disc pl-5 space-y-2">
                <li>Confira se a data do exame é a do dia da coleta ou do atendimento.</li>
                <li>Alguns laudos levam mais tempo para ficar prontos. A recepção informa o prazo de cada exame.</li>
                <li>
                  O código vai para o WhatsApp informado no atendimento. Se o número mudou, fale com a
                  recepção pelo telefone (12) 3887-3535 ou pelo WhatsApp 0800 155 0000.
                </li>
              </ul>
            </section>
            <section>
              <h2 className="heading-display text-2xl text-text mb-3">Seus dados</h2>
              <p>
                Laudo é dado de saúde, protegido pela LGPD. Por isso pedimos o código no WhatsApp
                cadastrado: só quem tem acesso a esse número consegue baixar o arquivo. Saiba mais na{" "}
                <a className="text-brand" href="/privacidade">Política de Privacidade</a>.
              </p>
            </section>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}

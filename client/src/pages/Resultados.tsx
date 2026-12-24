/*
 * Resultados de exames — central de laudos da Total Quality.
 *
 * O paciente informa CPF, data de nascimento e a Senha NET impressa no
 * protocolo de atendimento (Atria/Avantix); a página lista os laudos daquele
 * atendimento e baixa o PDF. Arquitetura, segurança e implantação:
 * automacao/laudos/README.md.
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
  entrar,
  formatarCpf,
  NOME_PARCEIRO,
  type DadosPaciente,
  type LaudoResumo,
} from "@/lib/laudos";

const ROTULO = "block text-xs font-semibold uppercase tracking-[0.15em] text-text-muted mb-2";
const CAMPO =
  "w-full px-0 py-3 bg-transparent border-0 border-b border-black/15 text-text focus:outline-none focus:border-brand transition-colors placeholder:text-text-muted/50";

const dataBr = (iso: string) => iso.split("-").reverse().join("/");

export default function Resultados() {
  useCanonical("https://totalquality.med.br/resultados");
  useMetaDescription(
    "Consulte o resultado dos seus exames na Total Quality: informe CPF, data de nascimento e a senha impressa no protocolo de atendimento para baixar o laudo."
  );

  const [dados, setDados] = useState<DadosPaciente>({ cpf: "", nascimento: "", senha: "" });
  const [sessao, setSessao] = useState("");
  const [laudos, setLaudos] = useState<LaudoResumo[]>([]);
  const [erro, setErro] = useState("");
  const [ocupado, setOcupado] = useState(false);
  const [baixando, setBaixando] = useState("");

  const hoje = new Date().toISOString().slice(0, 10);

  async function consultar(e: FormEvent) {
    e.preventDefault();
    setErro("");
    if (!cpfValido(dados.cpf)) return setErro("Confira o CPF: os números não formam um CPF válido.");
    if (!dados.nascimento) return setErro("Preencha a data de nascimento.");
    if (dados.senha.replace(/\D/g, "").length < 4) return setErro("Digite a senha impressa no protocolo.");
    setOcupado(true);
    const r = await entrar(dados);
    setOcupado(false);
    if (!r.ok) {
      return setErro(
        r.erro === "dados_nao_conferem"
          ? "Não encontramos laudo liberado com esses dados. Confira o CPF, a data de nascimento e a senha do protocolo. Se o exame ainda está no prazo, tente de novo depois da data prevista."
          : r.erro === "limite"
            ? "Muitas tentativas em pouco tempo. Aguarde uma hora ou fale com a recepção."
            : "Não foi possível consultar agora. Tente de novo em alguns minutos."
      );
    }
    setDados((d) => ({ ...d, senha: "" }));   // a senha não fica na tela depois de usada
    setSessao(r.dados.sessao);
    setLaudos(r.dados.laudos);
  }

  async function baixar(id: string) {
    setErro("");
    setBaixando(id);
    const r = await baixarLaudo(sessao, id);
    setBaixando("");
    if (r === "sessao") {
      sair();
      setErro("Por segurança, o acesso vale 15 minutos. Digite os dados de novo para baixar.");
    } else if (r === "erro") {
      setErro("Não foi possível baixar o laudo agora. Tente de novo ou fale com a recepção.");
    }
  }

  function sair() {
    setSessao("");
    setLaudos([]);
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
            Informe o CPF, a data de nascimento e a senha impressa no protocolo que você recebeu no
            atendimento. Os laudos liberados aparecem para baixar em PDF.
          </p>

          {erro && (
            <div role="alert" className="mb-6 rounded-xl border border-brand/30 bg-brand/5 px-4 py-3 text-sm text-text">
              {erro}
            </div>
          )}

          {!sessao ? (
            <form onSubmit={consultar} className="space-y-6" autoComplete="off" noValidate>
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
                  <label htmlFor="senha" className={ROTULO}>Senha do protocolo *</label>
                  <input
                    id="senha"
                    type="password"
                    inputMode="numeric"
                    autoComplete="off"
                    maxLength={12}
                    required
                    value={dados.senha}
                    onChange={(e) => setDados({ ...dados, senha: e.target.value.replace(/\D/g, "").slice(0, 12) })}
                    className={CAMPO}
                    placeholder="Senha NET"
                  />
                </div>
              </div>
              <button type="submit" className="btn-pill" disabled={ocupado}>
                {ocupado ? "Consultando…" : "Ver meus laudos"}
              </button>
            </form>
          ) : (
            <section aria-live="polite">
              <h2 className="heading-display text-2xl text-text mb-2">Seus laudos</h2>
              <p className="text-text-muted text-sm mb-6">
                Por segurança, este acesso vale 15 minutos. O arquivo baixa no seu aparelho.
              </p>
              <ul className="divide-y divide-black/10 border-y border-black/10 mb-8">
                {laudos.map((l) => (
                  <li key={l.id} className="flex flex-wrap items-center justify-between gap-4 py-4">
                    <div>
                      <div className="font-semibold text-text">{l.exame}</div>
                      <div className="text-sm text-text-muted">
                        {NOME_PARCEIRO[l.parceiro] ?? "Exame"} · exame de {dataBr(l.data_exame)}
                      </div>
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
              <button type="button" className="btn-pill-outline" onClick={sair}>
                Sair
              </button>
            </section>
          )}

          <div className="mt-16 space-y-6 text-text-light leading-relaxed">
            <section>
              <h2 className="heading-display text-2xl text-text mb-3">Onde está a senha?</h2>
              <ul className="list-disc pl-5 space-y-2">
                <li>Na via do paciente do protocolo de atendimento, no quadro “Senha NET”.</li>
                <li>Cada atendimento tem a sua senha. Para exames de outro dia, use a senha daquele protocolo.</li>
                <li>
                  Os resultados ficam disponíveis a partir das 18h da data prevista no protocolo. Alguns
                  laudos levam mais tempo para ficar prontos.
                </li>
                <li>
                  Perdeu o protocolo? Fale com a recepção pelo telefone (12) 3887-3535 ou pelo
                  WhatsApp 0800 155 0000.
                </li>
              </ul>
            </section>
            <section>
              <h2 className="heading-display text-2xl text-text mb-3">Seus dados</h2>
              <p>
                Laudo é dado de saúde, protegido pela LGPD. Por isso o acesso pede a senha do protocolo,
                entregue só a você no atendimento, e cada download fica registrado. Saiba mais na{" "}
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

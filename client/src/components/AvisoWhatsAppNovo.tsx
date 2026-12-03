/**
 * Aviso flutuante da troca do número de WhatsApp (pedido do Alex, 03/12/2026).
 *
 * O WhatsApp do fixo (12) 3887-3535 foi bloqueado pela plataforma; o novo é
 * (12) 99774-3535 (PR #112). O aviso aparece na página inicial, fica 7 segundos
 * e some sozinho (ou antes, no "x").
 *
 * - Só monta depois da hidratação (useEffect): o HTML do servidor não muda,
 *   então paridade SSR, LCP e SEO ficam iguais.
 * - position: fixed e sem fundo escuro: não empurra o layout (CLS 0) e não
 *   bloqueia cliques na página.
 * - Uma vez por sessão do navegador (sessionStorage), para não repetir a cada
 *   volta à home.
 * - Sai do ar sozinho depois de AVISO_WHATSAPP_ATE.
 * - Só texto, sem link: o contato continua passando pelo formulário de
 *   qualificação dos botões de WhatsApp, com os mesmos eventos.
 */
import { useEffect, useState } from "react";
import { MessageCircle, X } from "lucide-react";

export const AVISO_WHATSAPP_DURACAO_MS = 7000;
export const AVISO_WHATSAPP_ATE = "2027-01-31T23:59:59-03:00";
const CHAVE_SESSAO = "tq_aviso_whatsapp_novo";
const SAIDA_MS = 300;

export function avisoWhatsAppDeveAparecer(agora: Date = new Date()): boolean {
  if (agora.getTime() > new Date(AVISO_WHATSAPP_ATE).getTime()) return false;
  try {
    return sessionStorage.getItem(CHAVE_SESSAO) !== "1";
  } catch {
    return true;
  }
}

export default function AvisoWhatsAppNovo() {
  const [montado, setMontado] = useState(false);
  const [visivel, setVisivel] = useState(false);

  useEffect(() => {
    if (!avisoWhatsAppDeveAparecer()) return;
    try {
      sessionStorage.setItem(CHAVE_SESSAO, "1");
    } catch {
      /* navegação privada: mostra mesmo assim */
    }
    setMontado(true);
    const entrar = window.setTimeout(() => setVisivel(true), 50);
    const sair = window.setTimeout(() => setVisivel(false), AVISO_WHATSAPP_DURACAO_MS);
    return () => {
      window.clearTimeout(entrar);
      window.clearTimeout(sair);
    };
  }, []);

  useEffect(() => {
    if (!montado || visivel) return;
    const t = window.setTimeout(() => setMontado(false), SAIDA_MS);
    return () => window.clearTimeout(t);
  }, [montado, visivel]);

  if (!montado) return null;

  return (
    <div
      role="status"
      aria-live="polite"
      data-testid="aviso-whatsapp-novo"
      className={`fixed left-1/2 top-24 z-[60] w-[calc(100%-2rem)] max-w-md -translate-x-1/2 transition-all duration-300 ${
        visivel ? "opacity-100 translate-y-0" : "opacity-0 -translate-y-3 pointer-events-none"
      }`}
    >
      <div className="relative flex items-start gap-3 rounded-2xl border border-brand-100 bg-white p-5 pr-11 shadow-2xl">
        <span className="mt-0.5 flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-brand-50">
          <MessageCircle className="h-5 w-5 text-brand" aria-hidden="true" />
        </span>
        <div className="text-sm leading-relaxed text-gray-700">
          <p className="font-semibold text-gray-900">Novo número de WhatsApp</p>
          <p className="mt-1">
            Devido a problemas técnicos com a plataforma do WhatsApp, nosso número mudou para{" "}
            <strong className="whitespace-nowrap text-brand">(12) 99774-3535</strong>.
          </p>
          <p className="mt-1 text-xs text-gray-500">O telefone (12) 3887-3535 continua para ligações.</p>
        </div>
        <button
          type="button"
          onClick={() => setVisivel(false)}
          className="absolute right-3 top-3 rounded-full p-1.5 text-gray-400 transition-colors hover:bg-gray-100 hover:text-gray-700"
          aria-label="Fechar aviso"
        >
          <X className="h-4 w-4" aria-hidden="true" />
        </button>
      </div>
    </div>
  );
}

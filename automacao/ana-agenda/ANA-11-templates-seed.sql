-- ANA-11 — templates de follow-up (rascunho). Gerado de ANA-11-templates-meta.json.
-- Seguro repetir: só insere o que não existe; nunca sobrescreve status/aprovação.

INSERT INTO meta_templates (nome, idioma, categoria, finalidade, passo, componentes)
VALUES ('tq_followup_d1', 'pt_BR', 'MARKETING', 'followup_d1', 1, '[{"type": "BODY", "text": "Oi, {{1}}! Aqui é a Ana, assistente da Total Quality Medicina Diagnóstica. Passando para saber se ficou alguma dúvida sobre o orçamento de {{2}}. Se quiser seguir, é só responder por aqui que a nossa equipe confirma o melhor horário com você.", "example": {"body_text": [["Maria", "hemograma completo"]]}}, {"type": "FOOTER", "text": "Total Quality Medicina Diagnóstica — Registro 970616"}, {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Quero agendar"}, {"type": "QUICK_REPLY", "text": "Tenho uma dúvida"}, {"type": "QUICK_REPLY", "text": "Parar mensagens"}]}]'::jsonb)
ON CONFLICT (nome, idioma) DO NOTHING;

INSERT INTO meta_templates (nome, idioma, categoria, finalidade, passo, componentes)
VALUES ('tq_followup_d3', 'pt_BR', 'MARKETING', 'followup_d3', 2, '[{"type": "BODY", "text": "Oi, {{1}}! Lembrei de você por aqui. Atendemos na Av. Anchieta, 1010, Centro, em Caraguatatuba, com pagamento no PIX ou cartão. Quer que eu veja um horário para {{2}}? É só responder por aqui.", "example": {"body_text": [["Maria", "hemograma completo"]]}}, {"type": "FOOTER", "text": "Total Quality Medicina Diagnóstica — Registro 970616"}, {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Quero agendar"}, {"type": "QUICK_REPLY", "text": "Parar mensagens"}]}]'::jsonb)
ON CONFLICT (nome, idioma) DO NOTHING;

INSERT INTO meta_templates (nome, idioma, categoria, finalidade, passo, componentes)
VALUES ('tq_followup_d7', 'pt_BR', 'MARKETING', 'followup_d7', 3, '[{"type": "BODY", "text": "Oi, {{1}}. Sei que a rotina nem sempre deixa espaço para resolver essas coisas. Se algo te fez segurar o agendamento de {{2}}, como valor, horário ou preparo, me conta que eu vejo como te ajudar.", "example": {"body_text": [["Maria", "hemograma completo"]]}}, {"type": "FOOTER", "text": "Total Quality Medicina Diagnóstica — Registro 970616"}, {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Quero agendar"}, {"type": "QUICK_REPLY", "text": "Tenho uma dúvida"}, {"type": "QUICK_REPLY", "text": "Parar mensagens"}]}]'::jsonb)
ON CONFLICT (nome, idioma) DO NOTHING;

INSERT INTO meta_templates (nome, idioma, categoria, finalidade, passo, componentes)
VALUES ('tq_followup_d14', 'pt_BR', 'MARKETING', 'followup_d14', 4, '[{"type": "BODY", "text": "Oi, {{1}}! Um lembrete rápido: o pedido médico costuma ter prazo de validade, principalmente quando o exame é pelo convênio. Se você ainda pretende fazer {{2}}, me diga o melhor dia que eu encaminho para a nossa equipe.", "example": {"body_text": [["Maria", "hemograma completo"]]}}, {"type": "FOOTER", "text": "Total Quality Medicina Diagnóstica — Registro 970616"}, {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Quero agendar"}, {"type": "QUICK_REPLY", "text": "Parar mensagens"}]}]'::jsonb)
ON CONFLICT (nome, idioma) DO NOTHING;

INSERT INTO meta_templates (nome, idioma, categoria, finalidade, passo, componentes)
VALUES ('tq_followup_d30', 'pt_BR', 'MARKETING', 'followup_d30', 5, '[{"type": "BODY", "text": "Oi, {{1}}. Esta é a nossa última mensagem sobre {{2}}, para não incomodar. Você ainda quer agendar? Responda por um dos botões. Quando precisar, é só nos chamar por aqui.", "example": {"body_text": [["Maria", "hemograma completo"]]}}, {"type": "FOOTER", "text": "Total Quality Medicina Diagnóstica — Registro 970616"}, {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Ainda quero agendar"}, {"type": "QUICK_REPLY", "text": "Já resolvi, pode encerrar"}]}]'::jsonb)
ON CONFLICT (nome, idioma) DO NOTHING;

INSERT INTO meta_templates (nome, idioma, categoria, finalidade, passo, componentes)
VALUES ('tq_retomada_confirmacao', 'pt_BR', 'UTILITY', 'retomada_confirmacao', NULL, '[{"type": "BODY", "text": "Oi, {{1}}. A confirmação do horário de {{2}} ficou com a nossa equipe e não voltamos para você. Pedimos desculpas pela demora. Pode responder por aqui que damos sequência ainda hoje.", "example": {"body_text": [["Maria", "hemograma completo"]]}}, {"type": "FOOTER", "text": "Total Quality Medicina Diagnóstica — Registro 970616"}, {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Quero confirmar"}, {"type": "QUICK_REPLY", "text": "Parar mensagens"}]}]'::jsonb)
ON CONFLICT (nome, idioma) DO NOTHING;

INSERT INTO meta_templates (nome, idioma, categoria, finalidade, passo, componentes)
VALUES ('tq_lembrete_vespera', 'pt_BR', 'UTILITY', 'lembrete_vespera', NULL, '[{"type": "BODY", "text": "Oi, {{1}}. Lembrando do seu atendimento de {{2}} amanhã, às {{3}}, na Total Quality, Av. Anchieta, 1010, Centro. Se precisar remarcar, é só responder por aqui.", "example": {"body_text": [["Maria", "hemograma completo", "08h30"]]}}, {"type": "FOOTER", "text": "Total Quality Medicina Diagnóstica — Registro 970616"}, {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Confirmo"}, {"type": "QUICK_REPLY", "text": "Preciso remarcar"}]}]'::jsonb)
ON CONFLICT (nome, idioma) DO NOTHING;

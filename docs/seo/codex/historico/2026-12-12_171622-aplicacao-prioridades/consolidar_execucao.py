import hashlib
import json
import re
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "outputs" / "seo-total-quality"
RUN = OUT / "historico" / "2026-12-12_171622-aplicacao-prioridades"
TEMPLATE = Path(r"[caminho local]")
STAMP = "2026-12-12T17:20:56-03:00"
RUN_ID = RUN.name
PR_URL = "https://github.com/alexwaltersdorf/total-quality/pull/123"
CI_URL = "https://github.com/alexwaltersdorf/total-quality/actions/runs/49020373863"

actions = [
    {
        "id": "P1",
        "prioridade": 1,
        "acao": "Corrigir e homologar a captura do site",
        "estado": "correcao_em_pr_ci_aprovado_homologacao_pendente",
        "evidencia": "PR #123 em rascunho, commit 34740beacf320b79b68463ddb952e602e48702df; CI de testes, tipos e build concluído com sucesso.",
        "escopo": "Site, build Vite, consentimento e webhook ADS-01",
        "responsavel_sugerido": "Engenharia + mensuração",
        "criterio_conclusao": "Revisar o PR, definir URL real e modo de captura, homologar com payload sintético sem expor dados pessoais e validar persistência ponta a ponta antes de liberar produção.",
        "concluida": False,
    },
    {
        "id": "P2",
        "prioridade": 2,
        "acao": "Conciliar a origem do banco do n8n e do painel",
        "estado": "reconciliada_com_ressalva_validacao_studio_indisponivel",
        "evidencia": "ADS-01 e o painel referenciam a mesma credencial PostgreSQL no n8n; serviço de banco e domínio Supabase resolvem ao mesmo host; diagnóstico read-only encontrou 2 funções de jornada, 4 tabelas/views, cache gerado em 00:03 BRT, 2.792 linhas agregadas da planilha e cron ativo.",
        "escopo": "ana_ads_clicks, ana_mensagens e cache da jornada",
        "responsavel_sugerido": "Dados + n8n",
        "criterio_conclusao": "Confirmar a identidade de conexão no Studio quando a sessão estiver disponível e reconciliar por chaves e períodos, sem unir bases duplicadas nem identificar pacientes.",
        "concluida": False,
    },
    {
        "id": "P3",
        "prioridade": 3,
        "acao": "Medir aceitos, rejeitados, persistidos e falhas de ingestão",
        "estado": "causa_confirmada_instrumentacao_pendente",
        "evidencia": "O Code node descarta código inválido com continue; o INSERT ignora duplicatas com ON CONFLICT DO NOTHING; o ADS-01 não tem execuções salvas visíveis. O n8n mostra 327 falhas globais, não atribuíveis a este fluxo.",
        "escopo": "ADS-01 e agregados diários de ingestão",
        "responsavel_sugerido": "Automação + dados",
        "criterio_conclusao": "Desenhar tabela agregada por dia e resultado (aceito, rejeitado, duplicado, persistido, erro), sem payload, telefone ou mensagem; homologar em cópia inativa antes de ativar.",
        "concluida": False,
    },
    {
        "id": "P4",
        "prioridade": 4,
        "acao": "Reconciliar contato e agendamento antes de otimizar campanhas",
        "estado": "aguardando_restauracao_e_7_dias_completos",
        "evidencia": "A correção não foi mesclada nem implantada; o snapshot agregado anterior mostrou 172 registros e 105 vínculos por código até 23/11, mas não prova agendamentos nem receita. Não há sete dias comparáveis após restauração.",
        "escopo": "Google Ads, Meta Ads, GTM, WhatsApp e Supabase",
        "responsavel_sugerido": "Mídia + recepção + dados",
        "criterio_conclusao": "Após restauração homologada, registrar sete dias completos e reconciliar separadamente clique, contato recebido e agendamento confirmado; só então avaliar CAC/ROAS.",
        "concluida": False,
    },
    {
        "id": "P5",
        "prioridade": 5,
        "acao": "Manter a revalidação semanal integrada",
        "estado": "rotina_ativa_proxima_execucao_2026_12_13",
        "evidencia": "Automação verificada em 10/12 como ativa para domingos às 00:00, America/Sao_Paulo; próxima execução prevista em 13/12/2026.",
        "escopo": "SEO, aquisição, jornada e plano de 90 dias",
        "responsavel_sugerido": "Rotina semanal / Alex",
        "criterio_conclusao": "Comparar períodos equivalentes, reportar cobertura e limites, atualizar HTML/índice/plano e manter apenas métricas agregadas.",
        "concluida": True,
    },
]

evidence = {
    "run_id": RUN_ID,
    "data_referencia": "2026-12-12",
    "consolidado_em": STAMP,
    "fuso": "America/Sao_Paulo",
    "fontes": [
        {"fonte": "GitHub PR", "estado": "aberto_em_rascunho", "url": PR_URL, "commit": "34740beacf320b79b68463ddb952e602e48702df", "base": "main@c079cf3675bd3b68075b5d6c43e08dba21034956", "arquivos_alterados": 8},
        {"fonte": "GitHub Actions CI", "estado": "sucesso", "url": CI_URL, "run_id": 49020373863, "job": "Testes, tipos e build", "itens": ["Testes", "Tipos (limite dos 13 erros herdados)", "Build"]},
        {"fonte": "n8n ADS-01", "estado": "inspecionado_em_sessao_autorizada", "url": "https://n8n-edqm.srv1554023.hstgr.cloud/workflow/g8Fgxc7Kqt2SQgws", "observacao": "Validação descarta entradas inválidas; a aba de execuções não apresenta histórico salvo para este workflow."},
        {"fonte": "n8n painel e diagnóstico read-only", "estado": "agregado", "url": "https://n8n-edqm.srv1554023.hstgr.cloud/home/workflows", "observacao": "Credencial PostgreSQL compartilhada; 2 funções, 4 tabelas/views, cache atualizado e 2.792 linhas agregadas. Sem dados identificáveis."},
        {"fonte": "Automação semanal", "estado": "ativa_conforme_verificacao_2026_12_10", "proxima_execucao": "2026-12-13T00:00:00-03:00"},
    ],
    "limites": [
        "A interface do Supabase Studio não autenticou nesta execução; a identidade física foi corroborada por credencial, resolução do serviço e tabelas/cache, mas não confirmada por consulta de endereço do servidor nesta sessão.",
        "As 327 falhas são métrica geral da instância n8n e não foram atribuídas ao ADS-01.",
        "Nenhuma alteração foi publicada no site, tracking, anúncio, banco ou workflow ativo.",
        "Sem 7 dias completos após restauração validada, atribuição de agendamentos, CAC e ROAS permanecem não mensurados.",
        "Não foram coletados nem incluídos dados identificáveis de pacientes, números telefônicos ou conteúdo de mensagens.",
    ],
}

RUN.mkdir(parents=True, exist_ok=True)
(RUN / "acoes.json").write_text(json.dumps(actions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(RUN / "fontes-e-limites.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(RUN / "configuracao.json").write_text(json.dumps({"run_id": RUN_ID, "tipo": "aplicacao_prioridades_atribuicao", "data_referencia": "2026-12-12", "consolidado_em": STAMP, "fuso": "America/Sao_Paulo", "somente_dados_agregados": True, "site_ou_fluxo_publicado": False, "pr": PR_URL, "ci": CI_URL}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def table(rows):
    heads = "".join(f"<th scope=\"col\">{esc(h)}</th>" for h in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows[1:])
    return f"<div class=\"table-scroll\" tabindex=\"0\"><table><thead><tr>{heads}</tr></thead><tbody>{body}</tbody></table></div>"

status = [
    ["Prioridade", "Estado atual", "Evidência e próximo critério"],
    ["P1 · Correção de captura", "CI aprovado; PR em rascunho", f"<a href=\"{PR_URL}\">PR #123</a> · <a href=\"{CI_URL}\">CI concluído com sucesso</a>. Falta configurar endpoint real e homologar antes de produção."],
    ["P2 · Origem do banco", "Reconciliada com alta confiança", "ADS-01 e painel usam a mesma credencial Postgres; diagnóstico do n8n encontrou esquema/cache de jornada esperado. Studio não autenticou nesta sessão."],
    ["P3 · Observabilidade", "Causa confirmada; instrumentação pendente", "Código inválido é descartado; execução não salva histórico do ADS-01. Criar contadores agregados em cópia inativa e validar antes de ativar."],
    ["P4 · Desfechos", "Aguardando 7 dias após restauração", "Não há base comparável depois da correção. Não otimizar verba ou reportar CAC/ROAS antes de reconciliar contato e agendamento."],
    ["P5 · Revisão semanal", "Rotina ativa", "Domingos às 00:00 (America/Sao_Paulo); próxima execução prevista para 13/12/2026."],
]

body = f'''<section id="resumo"><h2>Resumo executivo</h2><p>O PR da correção de atribuição foi aberto em rascunho sobre a versão atual de <em>main</em>; o CI atual passou em testes, tipos e build. A origem do banco ficou reconciliada com alta confiança pela credencial compartilhada no n8n, pelo host de serviço correspondente e pelos objetos e dados agregados do diagnóstico.</p><p>As prioridades P3 e P4 ainda dependem de implementação validada e de tempo de coleta. O ADS-01 descarta códigos inválidos sem contador e não exibe histórico de execuções salvo. A correção não foi mesclada nem implantada, então ainda não começou a janela de sete dias de dados comparáveis.</p><p><strong>Resultado:</strong> P1 encaminhada e validada em CI; P2 reconciliada com ressalva de Studio; P5 ativa; P3 e P4 permanecem abertas por dependências verificáveis.</p></section>
<section id="prioridades"><h2>Estado das cinco prioridades</h2>{table(status)}</section>
<section id="p1"><h2>P1 · Correção e homologação da captura</h2><p>O PR #123 altera o modo explícito de tracking, a validação da URL de captura, o mapeamento de ambiente no deploy, a configuração pausada do CI e a verificação de consentimento. A execução do GitHub Actions passou em testes, na checagem de tipos (mantendo os 13 erros herdados documentados) e no build.</p><p>O PR continua em rascunho. O modo habilitado compilado anteriormente com destino sintético não serve para publicação. O critério restante é configurar o endpoint real no ambiente autorizado, testar o fluxo ponta a ponta com payload sintético e só então liberar a publicação.</p><p><a href="{PR_URL}">Ver PR #123</a> · <a href="{CI_URL}">Ver CI</a></p></section>
<section id="p2"><h2>P2 · Reconciliação da origem</h2><p>ADS-01 e o painel “Jornada” referenciam a mesma credencial PostgreSQL no n8n. O diagnóstico somente leitura retornou duas funções da jornada, quatro tabelas/views, cache gerado às 00:03 no fuso de São Paulo, 2.792 linhas agregadas da planilha e cron de atualização ativo. A resolução do domínio do serviço de banco coincidiu com a do Supabase Studio.</p><p>Isso sustenta que os fluxos usam o mesmo serviço de banco, sem indicar que tabelas ou séries devam ser somadas. A interface do Studio não autenticou nesta leitura; uma verificação direta de identidade do servidor fica pendente. Não foram lidas linhas de conversa nem identificadores de pacientes.</p></section>
<section id="p3"><h2>P3 · Instrumentação de ingestão</h2><p>O Code node “Normalizar e validar clique” usa <code>continue</code> para descartar códigos inválidos. O nó PostgreSQL insere em <code>ana_ads_clicks</code> e ignora conflito por código. Assim, entradas rejeitadas e duplicadas não viram métricas explícitas. A aba de execuções do ADS-01 não apresentou histórico salvo. O painel geral do n8n registrou 327 falhas de produção, mas esse total não pode ser atribuído ao ADS-01.</p><p>Próximo desenho: agregados diários de recebido, rejeitado, duplicado, persistido e erro; somente data, classe de resultado e contagens. Homologar em cópia inativa com entradas sintéticas; não armazenar payload, telefone nem conteúdo de mensagem. Nenhum contador foi ligado ao workflow ativo nesta execução.</p></section>
<section id="p4"><h2>P4 · Desfechos e otimização de mídia</h2><p>A leitura anterior do banco encontrou 172 registros de clique e 105 vínculos por código até 23/11, mas vínculo não equivale a agendamento e não comprova receita. Como a correção ainda não está em produção, não existe janela pós-restauração de sete dias completos.</p><p>Após publicação homologada, registrar separadamente clique no site, contato recebido, agendamento confirmado e realização do exame. Só depois de reconciliar as sete datas completas avaliar campanhas; valores de eventos não devem ser tratados como receita comprovada.</p></section>
<section id="p5"><h2>P5 · Rotina semanal</h2><p>A automação semanal consta ativa na verificação de 10/12/2026, com execução aos domingos à meia-noite no fuso America/Sao_Paulo. A próxima execução prevista é 13/12/2026. A revisão deve atualizar este conjunto de prioridades, o plano de 90 dias e os limites de fonte em relatório HTML.</p></section>
<section id="plano"><h2>Plano de 90 dias atualizado</h2><ul><li><strong>Dias 1–7:</strong> revisar PR, configurar destino real, homologar captura sem dados reais e projetar contadores agregados em fluxo inativo.</li><li><strong>Dias 8–30:</strong> iniciar a janela de sete dias após restauração; reconciliar cliques, contatos e agendamentos, preservar deduplicação.</li><li><strong>Dias 31–60:</strong> reavaliar canais e páginas por serviço com dados comparáveis; manter exames de sangue em Laboratorial.</li><li><strong>Dias 61–90:</strong> só avaliar CAC/ROAS ou modelos temporais quando a cobertura e as definições de eventos forem suficientes; não prever posições do Google.</li></ul><p>O arquivo atualizado está em <a href="plano-90-dias.html">plano-90-dias.html</a>.</p></section>
<section id="fontes"><h2>Fontes, cobertura e limitações</h2><ul><li><a href="{PR_URL}">GitHub PR #123</a>, aberto e em rascunho; base main commit c079cf3, commit da correção 34740be.</li><li><a href="{CI_URL}">GitHub Actions</a>, execução 49020373863: testes, tipos e build concluídos com sucesso.</li><li><a href="https://n8n-edqm.srv1554023.hstgr.cloud/workflow/g8Fgxc7Kqt2SQgws">ADS-01 no n8n</a>: captura, normalização e gravação; leitura visual da configuração, sem salvar alterações.</li><li><a href="https://n8n-edqm.srv1554023.hstgr.cloud/home/workflows">Painel/diagnóstico do n8n</a>: resultados agregados e estrutura, sem conteúdo de mensagens.</li><li>Histórico anterior: <a href="../2026-12-10_062757-correcao-atribuicao/relatorio-correcao-atribuicao.html">correção de atribuição de 10/12</a>.</li><li>Limites: Studio sem sessão autenticada; erros globais não atribuíveis ao ADS-01; nenhuma implantação; sem sete dias pós-restauração; sem dados identificáveis de pacientes.</li></ul></section>'''

nav = "".join(f"<li><a href=\"#{i}\">{t}</a></li>" for i, t in [("resumo", "Resumo"), ("prioridades", "Cinco prioridades"), ("p1", "P1"), ("p2", "P2"), ("p3", "P3"), ("p4", "P4"), ("p5", "P5"), ("plano", "Plano"), ("fontes", "Fontes")])
cards = '<div class="wrap cards"><div class="card"><span class="label">P1 · CI</span><span class="value">Aprovado</span><span class="note">PR em rascunho</span></div><div class="card"><span class="label">P2 · Banco</span><span class="value">Conciliado</span><span class="note">com ressalva de Studio</span></div><div class="card attention"><span class="label">P3 · Ingestão</span><span class="value">Pendente</span><span class="note">rejeições sem contador</span></div><div class="card attention"><span class="label">P4 · Desfechos</span><span class="value">Aguardar</span><span class="note">7 dias após restauração</span></div><div class="card"><span class="label">P5 · Rotina</span><span class="value">Ativa</span><span class="note">domingo 00:00 BRT</span></div></div>'

template = TEMPLATE.read_text(encoding="utf-8")
def render(title, subtitle, content):
    return template.replace("{{TITLE}}", title).replace("{{SUBTITLE}}", subtitle).replace("{{CARDS}}", cards).replace("{{NAV}}", nav).replace("{{BODY}}", content).replace("{{GENERATED}}", f"{STAMP} · America/Sao_Paulo")

report_path = RUN / "relatorio-aplicacao-prioridades.html"
report_path.write_text(render("Cinco prioridades de atribuição", "Correções encaminhadas, conciliação do banco e dependências de ingestão e mensuração · 12/12/2026", body), encoding="utf-8")
plan_body = f'''<section id="imediato"><h2>Dias 1–7: restabelecer medição confiável</h2><p>O PR #123 está em rascunho e a CI passou. Revisar a configuração real, homologar com dados sintéticos e manter a publicação bloqueada até validar captura e persistência. Especificar a instrumentação P3 em cópia inativa.</p>{table(status)}</section><section id="mes1"><h2>Dias 8–30: reconstruir a linha de base</h2><p>Após restauração validada, contar sete dias completos e reconciliar clique, contato recebido, agendamento confirmado e realização. Sem essa janela, não ajustar investimento por CAC/ROAS. A origem de banco está conciliada com alta confiança; a confirmação no Studio deve ser repetida quando a sessão voltar.</p></section><section id="mes2"><h2>Dias 31–60: comparar canais e serviços</h2><p>Comparar apenas eventos com definição estável e períodos equivalentes. Integrar conversões offline e jornada só após deduplicação e consentimento. Manter exames de sangue em Laboratorial.</p></section><section id="mes3"><h2>Dias 61–90: validar melhorias</h2><p>Usar validação temporal somente com cobertura suficiente; modelos não devem prever posição de busca. Priorizar conteúdo e páginas por evidência de consulta e exame. A diretriz permanece: “O cliente quer clareza para dar o próximo passo.”</p></section><section id="criterios"><h2>Critérios de conclusão</h2><ul><li>P1: PR revisado, destino real configurado e homologação sintética aprovada antes da implantação.</li><li>P2: mesma origem reconciliada por credencial, serviço e séries; confirmar diretamente no Studio quando disponível.</li><li>P3: métricas agregadas de aceitos, rejeitados, duplicados, persistidos e falhas em fluxo homologado.</li><li>P4: sete dias completos após restauração, com etapas separadas e sem receita inferida.</li><li>P5: revisão dominical ativa, HTML e histórico preservados.</li></ul><p>Atualizado em {STAMP}. Consulte <a href="relatorio-aplicacao-prioridades.html">o relatório desta execução</a>.</p></section>'''
plan_nav = "<li><a href=\"#imediato\">Dias 1–7</a></li><li><a href=\"#mes1\">Dias 8–30</a></li><li><a href=\"#mes2\">Dias 31–60</a></li><li><a href=\"#mes3\">Dias 61–90</a></li><li><a href=\"#criterios\">Critérios</a></li>"
plan = template.replace("{{TITLE}}", "Plano de 90 dias — atribuição e aquisição").replace("{{SUBTITLE}}", "P1–P5 atualizadas em 12/12/2026; dependências explícitas e critérios de conclusão").replace("{{CARDS}}", cards).replace("{{NAV}}", plan_nav).replace("{{BODY}}", plan_body).replace("{{GENERATED}}", f"{STAMP} · America/Sao_Paulo")
(RUN / "plano-90-dias.html").write_text(plan, encoding="utf-8")
root_plan = plan.replace('href="relatorio-aplicacao-prioridades.html"', f'href="historico/{RUN_ID}/relatorio-aplicacao-prioridades.html"')
(OUT / "plano-90-dias.html").write_text(root_plan, encoding="utf-8")

observations = {
    "run_id": RUN_ID,
    "consolidado_em": STAMP,
    "ci": {"status": "success", "workflow_run": 49020373863, "componentes": ["Testes", "Tipos", "Build"]},
    "ads_01": {"normalizacao": "Código inválido é descartado com continue", "persistencia": "INSERT com ON CONFLICT (codigo) DO NOTHING", "historico_execucoes": "nenhuma execução encontrada na aba de execuções"},
    "n8n_geral": {"falhas_producao": 327, "observacao": "Agregado da instância; não atribuível ao ADS-01"},
    "banco": {"reconciliacao": "alta confiança por credencial compartilhada, host de serviço correspondente e tabela/cache do diagnóstico", "studio": "não autenticou nesta sessão"},
    "sem_alteracao_publicada": True,
}
(RUN / "observacoes.json").write_text(json.dumps(observations, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

pointer_path = OUT / "ultima-coleta.json"
pointer = json.loads(pointer_path.read_text(encoding="utf-8-sig"))
pointer["ultima_aplicacao_prioridades"] = {"run_id": RUN_ID, "data_referencia": "2026-12-12", "consolidado_em": STAMP, "diretorio": str(RUN), "relatorio": str(report_path), "plano_90_dias": str(RUN / "plano-90-dias.html"), "zip_evidencias": str(RUN / "evidencias.zip"), "status": "p1_ci_aprovado_p2_reconciliada_p3_p4_pendentes_p5_ativa"}
pointer["run_id"] = RUN_ID
pointer["data_referencia"] = "2026-12-12"
pointer["consolidado_em"] = STAMP
pointer["diretorio"] = str(RUN)
pointer["relatorio"] = str(report_path)
pointer["plano_90_dias"] = str(RUN / "plano-90-dias.html")
pointer["zip_evidencias"] = str(RUN / "evidencias.zip")
pointer["tipo"] = "aplicacao_prioridades_atribuicao"
pointer["status"] = "p1_ci_aprovado_p2_reconciliada_p3_p4_pendentes_p5_ativa"
pointer["formato_relatorio"] = "html"
pointer_path.write_text(json.dumps(pointer, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

index = (OUT / "index.html").read_text(encoding="utf-8-sig")
index = re.sub(r"ultima atualização [^<]*", "última atualização 12/12/2026 · última coleta semanal 06/12/2026", index, count=1, flags=re.I)
section = f'''<section id="prioridades-20261212"><h2>12/12/2026 · Cinco prioridades de atribuição</h2><p><strong>P1:</strong> correção proposta no PR #123; CI passou, PR permanece em rascunho. <strong>P2:</strong> banco reconciliado com alta confiança; Studio sem autenticação. <strong>P3/P4:</strong> instrumentação e sete dias pós-restauração pendentes. <strong>P5:</strong> rotina semanal ativa.</p><p><a href="historico/{RUN_ID}/relatorio-aplicacao-prioridades.html">Abrir relatório HTML das cinco prioridades</a> · <a href="historico/{RUN_ID}/plano-90-dias.html">Plano de 90 dias atualizado</a> · <a href="historico/{RUN_ID}/evidencias.zip">Evidências</a> · <a href="{PR_URL}">PR #123</a></p></section>'''
index = re.sub(r'<section id="prioridades-20261212">.*?</section>', "", index, count=1, flags=re.S)
index = index.replace('<main id="conteudo">', '<main id="conteudo">' + section, 1)
index = re.sub(r"Revisão 29/11/2026 · America/Sao_Paulo · [^<]*", f"Atualização 12/12/2026 · America/Sao_Paulo · {STAMP}", index, count=1)
(OUT / "index.html").write_text(index, encoding="utf-8")

manifest = {}
for path in sorted(RUN.iterdir()):
    if path.is_file() and path.name not in {"manifesto-sha256.json", "evidencias.zip", "consolidar_execucao.py"}:
        manifest[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
(RUN / "manifesto-sha256.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
with zipfile.ZipFile(RUN / "evidencias.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for name in ["relatorio-aplicacao-prioridades.html", "plano-90-dias.html", "configuracao.json", "acoes.json", "fontes-e-limites.json", "observacoes.json", "manifesto-sha256.json"]:
        archive.write(RUN / name, arcname=name)
print(json.dumps({"run": str(RUN), "report": str(report_path), "plan": str(RUN / "plano-90-dias.html"), "zip": str(RUN / "evidencias.zip"), "manifest_count": len(manifest)}, ensure_ascii=False))

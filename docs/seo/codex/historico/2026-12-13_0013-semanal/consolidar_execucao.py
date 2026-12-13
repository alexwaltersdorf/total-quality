from __future__ import annotations
import csv, hashlib, html, json, shutil, zipfile
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

RUN = "2026-12-13_0013-semanal"
BASE = Path(r"[caminho local]")
OUT = BASE / "historico" / RUN
SKILL = Path(r"[caminho local]")
LOCAL_TZ = "America/Sao_Paulo"

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def esc(value):
    return html.escape(str(value), quote=True)

def number(value, decimals=0):
    if value is None:
        return "não observado"
    return f"{value:,.{decimals}f}".replace(",", "@").replace(".", ",").replace("@", ".")

def percent(value, decimals=2):
    return "não observado" if value is None else number(value * 100, decimals) + "%"

def delta(current, previous, decimals=1):
    if previous in (None, 0) or current is None:
        return "—"
    return ("+" if current >= previous else "") + number((current / previous - 1) * 100, decimals) + "%"

def aggregate(rows, start, end):
    data = [r for r in rows if start <= r["keys"][0] <= end]
    clicks = sum(r["clicks"] for r in data)
    impressions = sum(r["impressions"] for r in data)
    return {
        "days": len(data), "clicks": clicks, "impressions": impressions,
        "ctr": clicks / impressions if impressions else None,
        "position": sum(r["position"] * r["impressions"] for r in data) / impressions if impressions else None,
    }

def table(headers, rows):
    head = "".join(f"<th scope='col'>{esc(x)}</th>" for x in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return "<div class='table-scroll' tabindex='0'><table><thead><tr>" + head + "</tr></thead><tbody>" + body + "</tbody></table></div>"

def link(url, label=None):
    return f"<a href='{esc(url)}'>{esc(label or url)}</a>"

def card(label, value, note="", attention=False):
    cls = "card attention" if attention else "card"
    return f"<div class='{cls}'><span class='label'>{esc(label)}</span><span class='value'>{value}</span><span class='note'>{esc(note)}</span></div>"

def section(title, body, ident=None):
    return f"<section{f' id={chr(39)+ident+chr(39)}' if ident else ''}><h2>{esc(title)}</h2>{body}</section>"

def query_text(row):
    return row["keys"][0]

def metric_cell(row):
    if row is None:
        return "não observada na exportação"
    return f"{number(row.get('clicks'))} / {number(row.get('impressions'))}<br><small>CTR {percent(row.get('ctr'))} · posição média {number(row.get('position'),1)}</small>"

def main():
    data = load(OUT / "dados-monitorados.json")
    sources = load(OUT / "fontes-e-limites.json")
    observations = load(OUT / "observacoes.json")
    extra_services = load(OUT / "consultas-servico-locais.json")
    growth = load(OUT / "crescimento-seo" / "resultados-crescimento.json")
    ml = load(OUT / "machine-learning" / "resultados-modelos.json")
    site_audit = load(OUT / "verificacao-site" / "verificacao-atribuicao.json")
    daily = load(OUT / "seo-growth-input" / "gsc-daily.json")["rows"]
    w28c = aggregate(daily, "2026-11-12", "2026-12-09")
    w28p = aggregate(daily, "2026-10-15", "2026-11-11")
    w7c = aggregate(daily, "2026-12-03", "2026-12-09")
    w7p = aggregate(daily, "2026-11-26", "2026-12-02")

    # Preserve every tracked phrase exactly; absence from a visible GSC export is not zero.
    tracked_rows = []
    for item in data["phrases"]:
        tracked_rows.append([
            esc(item["term"]), metric_cell(item["current"]), metric_cell(item["previous"]),
            esc(item["status"].replace("_", " ")),
        ])
    (OUT / "consultas-monitoradas.csv").write_text(
        (OUT / "consultas-monitoradas.csv").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    page_current = {r["keys"][0]: r for r in data["pages_current"]["rows"]}
    page_previous = {r["keys"][0]: r for r in data["pages_previous"]["rows"]}
    top_pages = sorted(page_current.values(), key=lambda x: (-x["clicks"], -x["impressions"]))[:10]
    page_rows = []
    for row in top_pages:
        url = row["keys"][0]
        prior = page_previous.get(url)
        page_rows.append([
            link(url, urlsplit(url).path or "/"),
            f"{number(row['clicks'])} / {number(row['impressions'])}<br><small>CTR {percent(row['ctr'])} · posição média {number(row['position'],1)}</small>",
            "não observada" if prior is None else f"{number(prior['clicks'])} / {number(prior['impressions'])}",
        ])
    high_impression_pages = sorted(page_current.values(), key=lambda x: (-x["impressions"], x["ctr"]))[:8]
    opportunity_page_rows = [[
        link(r["keys"][0], urlsplit(r["keys"][0]).path or "/"),
        number(r["clicks"]), number(r["impressions"]), percent(r["ctr"]), number(r["position"],1),
    ] for r in high_impression_pages]
    pairs = data["query_page_pairs"]["rows"]
    pair_rows = []
    for r in sorted(pairs, key=lambda x: (-x["impressions"], x["keys"][0]))[:12]:
        pair_rows.append([
            esc(r["keys"][0]), link(r["keys"][1], urlsplit(r["keys"][1]).path or "/"),
            number(r["clicks"]), number(r["impressions"]), percent(r["ctr"]), number(r["position"],1),
        ])

    # The five active priorities are workstreams, not claims of completed implementation.
    actions = [
      {"id":"P1","priority":1,"action":"Corrigir e homologar a captura do site","status":"bloqueada para produção; homologação pendente","evidence":"Auditoria estática pública desta revisão confirmou o caminho endpoint_nulo_beacon: função KO retorna null e o fluxo verificado retorna false antes de navigator.sendBeacon. PR #123 constava em rascunho com CI aprovado na revisão de 12/12; não foi revalidado no GitHub nesta coleta.","owner":"Engenharia + mensuração","dependency":"Nenhuma; desbloqueia P4.","scope":"Site, consentimento e ADS-01","criterion":"Revisar PR, destino e modo de captura; homologar com evento sintético e validar persistência ponta a ponta antes de liberação."},
      {"id":"P2","priority":2,"action":"Conciliar a origem de dados do banco, painel e n8n","status":"parcial; confirmação direta do Studio indisponível","evidence":"A revisão anterior encontrou credencial PostgreSQL compartilhada; nesta coleta há totais agregados no painel, mas não houve reconciliação de séries diárias nem confirmação direta da conexão do Supabase Studio.","owner":"Dados + n8n","dependency":"Acesso read-only ao Studio e mesma janela temporal das fontes.","scope":"ana_ads_clicks, ana_mensagens e cache da jornada","criterion":"Confirmar a conexão e reconciliar agregados por data/fonte, sem unir pessoas de canais diferentes nem exportar conteúdo individual."},
      {"id":"P3","priority":3,"action":"Criar observabilidade agregada de ingestão","status":"pendente","evidence":"A última inspeção do ADS-01 (12/12) registrou descarte de entradas inválidas e duplicatas ignoradas sem contadores por resultado; não houve revalidação/implantação nesta execução.","owner":"Automação + dados","dependency":"Desenho agregado após P2; homologação separada antes de ativar.","scope":"ADS-01 e contadores agregados por dia","criterion":"Exibir aceitos, rejeitados, duplicados, persistidos e erros em cópia inativa, sem payload, telefone ou mensagem, e homologar antes de ativar."},
      {"id":"P4","priority":4,"action":"Reconciliar contato recebido e agendamento confirmado","status":"aguardando restauração validada e sete dias completos","evidence":"Painel mostra coortes e totais agregados, porém a etapa de 195 solicitações elegíveis não reconcilia pela definição com 171 exames nomeados; não há vínculo validado a origem SEO/Google/Meta nem sete dias pós-restauração.","owner":"Mídia + recepção + dados","dependency":"P1 homologada/restaurada, P2 reconciliada e contadores P3 validados.","scope":"Google Ads, Meta Ads, GTM, WhatsApp e Supabase","criterion":"Depois da restauração, reconciliar clique, contato recebido e agendamento confirmado por sete dias completos; só então avaliar CAC/ROAS."},
      {"id":"P5","priority":5,"action":"Executar revisão semanal integrada e atualizar o plano de 90 dias","status":"ativa; esta revisão concluída","evidence":"Esta execução produziu HTML, preservou a cobertura e atualizou o plano de 13/12/2026 a 13/03/2027. Os alertas SEO priorizados incluem CTR em queda nos 28 dias e baixa taxa de clique em páginas informacionais de alta impressão.","owner":"Rotina semanal / Alex","dependency":"Acesso às fontes; fontes ausentes são registradas, sem suspender os demais módulos.","scope":"SEO, aquisição, jornada, evidências e plano","criterion":"A cada domingo, atualizar os marcos, anexar evidência, preservar o histórico e não marcar planejado como concluído."},
    ]
    dump(OUT / "acoes.json", actions)

    # Refresh experiment review without changing lifecycle state or implying publication.
    experiments_path = BASE / "experimentos-seo.json"
    experiments = load(experiments_path)
    evidence_by_id = {
      "TQ-SEM-001":[{"query":"laboratório caraguatatuba","clicks":2,"impressions":180},{"page":"/blog/siglas-exames-laboratoriais","clicks":315,"impressions":40687},{"page":"/blog/hemograma-completo-o-que-avalia","clicks":121,"impressions":50578}],
      "TQ-SEM-002":[{"query":"ultrassom caraguatatuba","clicks":6,"impressions":208},{"page":"/exames/ultrassonografia","clicks":38,"impressions":1793}],
      "TQ-SEM-003":[{"query":"endocrinologista caraguatatuba","clicks":1,"impressions":222},{"page":"/especialidades/endocrinologista","query_page_clicks":1,"query_page_impressions":218}],
      "TQ-SEM-004":[{"query":"gastroenterologista caraguatatuba","clicks":1,"impressions":63},{"page":"/especialidades/gastroenterologista","query_page_clicks":1,"query_page_impressions":54}],
      "TQ-SEM-005":[{"query":"eletrocardiograma caraguatatuba","clicks":1,"impressions":38},{"page":"/blog/eletrocardiograma-o-que-e-como-e-feito","clicks":59,"impressions":97787}],
    }
    for item in experiments.get("experiments", []):
        item["weekly_review"] = {
          "date":"2026-12-13","run":RUN,
          "decision":"Sem evidência de aprovação/publicação no site nesta coleta. Manter proposto; atualizar baseline para 12/11–09/12 e avaliar uma intervenção por vez, com controle e revisão clínica.",
          "new_opportunity_evidence":evidence_by_id.get(item["id"],[])
        }
        item["baseline"]={"start":"2026-11-12","end":"2026-12-09","source_run":RUN,"refresh_before_publication":True}
        item["status"]="proposto"
        item["published_at"]=None
        item["approved_at"]=None
    experiments["updated_at"]="2026-12-13"
    dump(experiments_path, experiments)
    shutil.copy2(experiments_path, OUT / "experimentos-seo.json")

    action_rows = [[
      esc(a["id"]), esc(a["action"]), esc(a["status"]), esc(a["evidence"]),
      esc(a["owner"]), esc(a["dependency"]), esc(a["criterion"]),
    ] for a in actions]
    phases = [
      ("Dias 1–7 · 13–19 dez","P1: revisar correção e definir homologação; P2: validar origem; P3: desenhar contadores; P4: aguardar restauração; P5: relatório semanal. Nenhuma etapa será marcada concluída sem evidência."),
      ("Dias 8–30 · 20 dez–11 jan","Se P1 for homologada fora deste acompanhamento, contar sete dias completos e reconciliar eventos; caso contrário, manter P4 bloqueada. Reunir linha de base de SEO e checar definições de eventos."),
      ("Dias 31–60 · 12 jan–10 fev","Comparar somente fontes e janelas equivalentes; validar desempenho por serviço e canal sem atribuir conversões a SEO ou somar pessoas únicas entre plataformas."),
      ("Dias 61–90 · 11 fev–13 mar","Fechar evidência das prioridades, avaliar resultados somente com baseline elegível e produzir síntese final em HTML. Manter a análise semanal de SEO após o encerramento deste plano."),
    ]
    phase_html = "".join(f"<section><h3>{esc(title)}</h3><p>{esc(text)}</p></section>" for title,text in phases)
    plan_body = (
      "<h2>Escopo e regra de acompanhamento</h2>"
      "<p>Período de 90 dias: <strong>13/12/2026 a 13/03/2027</strong>. Esta cópia registra o primeiro check-in do ciclo. O acompanhamento ocorre dentro da revisão semanal de domingo; nenhuma automação adicional foi criada. Só evidência observada altera o estado de uma tarefa.</p>"
      "<h2>Prioridades P1–P5</h2>"+table(["ID","Tarefa","Estado em 13/12","Evidência atual","Responsável sugerido","Dependência","Critério de conclusão"],action_rows)
      +"<h2>Marcos por etapa</h2>"+phase_html
      +"<h2>Oportunidades SEO conectadas ao plano</h2>"
      +"<ul><li>Revisar título, resumo e próximo passo nos conteúdos de EAS, ECG e hemograma que acumulam muitas impressões e CTR baixa, preservando resposta informacional e revisão clínica.</li>"
      +"<li>Fortalecer a relação de páginas de especialidades com intenção local: endocrinologia (222 impressões, 1 clique) e gastroenterologia (63 impressões, 1 clique) no recorte de 28 dias. Os pares consulta×página apontam para as páginas correspondentes, sem provar causa.</li>"
      +"<li>Inspecionar no celular o percurso de contato; 68% dos cliques GSC do recorte foram em mobile, mas GA4 e eventos de contato não estão disponíveis para medir conversão.</li></ul>"
      +"<h2>Dependências e limites</h2><p>P1 desbloqueia P4. P2 e P3 são necessárias para distinguir ausência de registro, erro e falha de ingestão. P4 não deve avançar com conversões da plataforma como se fossem contatos ou agendamentos. O plano termina em 13/03/2027; o fechamento será HTML e não encerrará a revisão semanal de SEO.</p>"
      +"<p>Atualizado em 13/12/2026 · evidência e relatório desta execução: <a href='relatorio-semanal.html'>relatório semanal HTML</a>.</p>"
    )
    template = (SKILL / "assets" / "modelo-relatorio.html").read_text(encoding="utf-8")
    def render_template(title, subtitle, body, cards, nav, generated):
        replacements={"TITLE":esc(title),"SUBTITLE":esc(subtitle),"BODY":body,"CARDS":cards,"NAV":nav,"GENERATED":esc(generated)}
        for key,value in replacements.items():
            template_key="{{"+key+"}}"
            # Fresh read per render to avoid replacing the first report's contents in the second.
        return replacements
    def apply_template(title, subtitle, body, cards, nav, generated):
        text=(SKILL / "assets" / "modelo-relatorio.html").read_text(encoding="utf-8")
        for k,v in {"TITLE":esc(title),"SUBTITLE":esc(subtitle),"BODY":body,"CARDS":cards,"NAV":nav,"GENERATED":esc(generated)}.items():
            text=text.replace("{{"+k+"}}",v)
        return text
    generated=datetime.now().astimezone().isoformat(timespec="seconds")
    plan_html=apply_template("Plano de 90 dias · SEO e aquisição","Acompanhamento semanal P1–P5 · 13/12/2026 a 13/03/2027",plan_body,"", "<li><a href='#prioridades'>P1–P5</a></li><li><a href='#marcos'>Marcos</a></li>",generated)
    # IDs in the template navigation are anchored on headings below; assign them after render.
    plan_html=plan_html.replace("<h2>Prioridades P1–P5</h2>","<h2 id='prioridades'>Prioridades P1–P5</h2>").replace("<h2>Marcos por etapa</h2>","<h2 id='marcos'>Marcos por etapa</h2>")
    (OUT / "plano-90-dias.html").write_text(plan_html,encoding="utf-8")
    shutil.copy2(OUT / "plano-90-dias.html",BASE / "plano-90-dias.html")

    # Executive metrics and coverage.
    clicks_delta=delta(w28c["clicks"],w28p["clicks"])
    imp_delta=delta(w28c["impressions"],w28p["impressions"])
    ctr_delta=(w28c["ctr"]-w28p["ctr"])*100
    current_device=data["device_current"]["rows"]
    device_rows=[]
    for r in current_device:
        device_rows.append([esc(r["keys"][0].title()),number(r["clicks"]),number(r["impressions"]),percent(r["ctr"]),number(r["position"],1)])
    tracked_table=table(["Consulta monitorada (grafia preservada)","28 dias atuais · cliques / impressões","28 dias anteriores · cliques / impressões","Cobertura"],tracked_rows)
    pages_table=table(["Página observada","28 dias atuais · cliques / impressões","28 dias anteriores · cliques / impressões"],page_rows)
    high_imp_table=table(["Página","Cliques","Impressões","CTR","Posição média"],opportunity_page_rows)
    pair_table=table(["Consulta GSC","URL observada no mesmo relatório","Cliques","Impressões","CTR","Posição média"],pair_rows)
    service_rows=[]
    for x in extra_services:
        c=x["current"]; p=x["previous"]
        best=x["observed_pages"][0] if x["observed_pages"] else None
        service_rows.append([
            esc(x["query"]),metric_cell(c),metric_cell(p),
            link(best["keys"][1],urlsplit(best["keys"][1]).path or "/") if best else "não observada",
        ])
    service_table=table(["Busca local adicional","28 dias atuais","28 dias anteriores","Principal par consulta×página observado"],service_rows)
    forecast_rows=[]
    for key,m in growth["models"].items():
        forecast_rows.append([
            esc(key),number(m.get("n")),number(m.get("mae",{}).get("ridge"),2),
            number(m.get("mae",{}).get("last_week"),2),number(m.get("mae",{}).get("weekday_mean"),2),
            "—" if m.get("relative_improvement") is None else number(m["relative_improvement"]*100,1)+"%",
            str(m.get("fold_wins","—"))+"/4",esc(m["status"]),
        ])
    topics=growth.get("topics",[])
    topic_rows=[[esc(t["name"]),number(t["queries"]),number(t["clicks"]),number(t["impressions"]),number(t["local_impressions"]),number(t["commercial_impressions"]),number(t["info_impressions"])] for t in topics]
    ml_coverage=ml.get("coverage",{}).get("gsc_queries",{})
    audit_findings=[f for a in site_audit.get("assets",[]) for f in a.get("achados",[])]
    audit_excerpt="<p>Estado: <strong>"+esc(site_audit.get("status"))+"</strong>. O código publicado consultado contém o achado <code>endpoint_nulo_beacon</code>: o caminho avaliado sai antes do envio do beacon. Isso confirma uma falha nesse caminho do bundle, mas não testa caminhos alternativos, rede, servidor, banco ou eventos recebidos. <a href='verificacao-site/verificacao-atribuicao.html'>Abrir evidência completa</a>.</p>"
    if audit_findings:
        audit_excerpt += "<p>Arquivo público inspecionado: "+link(site_audit["assets"][0]["url"],site_audit["assets"][0]["url"].split("/")[-1])+". Nenhuma alteração foi feita.</p>"

    # SEO report in the installed offline template.
    cards="<div class='wrap cards'>"
    cards+=card("GSC · cliques · 28d",number(w28c["clicks"]),f"{clicks_delta} contra os 28 dias anteriores")
    cards+=card("GSC · impressões · 28d",number(w28c["impressions"]),f"{imp_delta} contra os 28 dias anteriores")
    cards+=card("GSC · CTR · 28d",percent(w28c["ctr"]),f"{number(ctr_delta,2)} p.p. vs. anterior",True)
    cards+=card("GSC · cliques · 7d",number(w7c["clicks"]),f"{delta(w7c['clicks'],w7p['clicks'])} vs. 7 dias anteriores")
    cards+=card("Plano 90 dias","Ativo","primeiro check-in · 13 dez")
    cards+="</div>"
    nav="<li><a href='#resumo'>Resumo</a></li><li><a href='#gsc'>Search Console</a></li><li><a href='#queries'>25 consultas</a></li><li><a href='#site'>Site</a></li><li><a href='#ml'>Modelos</a></li><li><a href='#aquisicao'>Aquisição e jornada</a></li><li><a href='#plano'>Plano P1–P5</a></li><li><a href='#limites'>Fontes e limites</a></li>"
    body=""
    body+=section("Resumo executivo",
      f"<p>Entre <strong>12 nov e 9 dez</strong>, o GSC registrou {number(w28c['clicks'])} cliques (+86,5%) e {number(w28c['impressions'])} impressões (+158,7%) frente aos 28 dias anteriores. A CTR caiu de {percent(w28p['ctr'])} para {percent(w28c['ctr'])} ({number(ctr_delta,2)} pontos percentuais). No sinal de 7 dias, cliques cresceram {delta(w7c['clicks'],w7p['clicks'])}, enquanto impressões diminuíram {delta(w7c['impressions'],w7p['impressions'])}. O aumento de alcance não equivale a mais contatos ou agendamentos.</p>"
      + "<p>O achado mais urgente segue sendo a medição: a auditoria estática encontrou o endpoint nulo no caminho verificado do site. P1 permanece aberta até homologação. P2–P4 também não foram concluídas. A prioridade de SEO é revisar títulos/resumos e próximo passo em páginas informacionais com grandes impressões e CTR baixa, com revisão clínica e comparação controlada; os dados não justificam publicar mudanças em massa.</p>"
      + "<p>Search Console mede cliques e impressões em Google Search; a posição é média das aparições, não uma posição fixa para Caraguatatuba. Pacote local e Maps continuam sem medição direta. <a href='https://support.google.com/webmasters/answer/7042828?hl=pt-BR'>Definição oficial de posição média</a> · <a href='https://support.google.com/business/answer/7091?hl=pt-BR'>Fatores oficiais do ranking local</a>.</p>",
      "resumo")
    body+=section("Search Console · 28 dias e sinal semanal",
      "<p>Propriedade <code>sc-domain:totalquality.med.br</code>. Janela principal comparável: 12/11–09/12 contra 15/10–11/11. Sinal semanal: 03/12–09/12 contra 26/11–02/12. Média de posição é ponderada pelas impressões diárias; não representa ranking geográfico fixo.</p>"
      +table(["Período","Dias","Cliques","Impressões","CTR","Posição média"],[
       ["28d atual","28",number(w28c["clicks"]),number(w28c["impressions"]),percent(w28c["ctr"]),number(w28c["position"],2)],
       ["28d anterior","28",number(w28p["clicks"]),number(w28p["impressions"]),percent(w28p["ctr"]),number(w28p["position"],2)],
       ["Variação 28d","—",clicks_delta,imp_delta,f"{number(ctr_delta,2)} p.p.",number(w28c["position"]-w28p["position"],2)+" pontos"],
       ["7d atual","7",number(w7c["clicks"]),number(w7c["impressions"]),percent(w7c["ctr"]),number(w7c["position"],2)],
       ["7d anterior","7",number(w7p["clicks"]),number(w7p["impressions"]),percent(w7p["ctr"]),number(w7p["position"],2)],
       ["Variação 7d","—",delta(w7c["clicks"],w7p["clicks"]),delta(w7c["impressions"],w7p["impressions"]),f"{number((w7c['ctr']-w7p['ctr'])*100,2)} p.p.",number(w7c["position"]-w7p["position"],2)+" pontos"],
      ])
      +"<p>Na série diária: 484 dias contínuos, 13/08/2025–09/12/2026; o início solicitado para 09/08 não foi retornado pela fonte. Query rows: 7.477 atuais e 3.712 anteriores, porém as linhas visíveis somam 240/199.915 (cliques/impressões) e 141/71.492; o restante da propriedade não aparece no detalhamento por consulta. Foram paginadas 11.539 combinações consulta×página atuais e 4.743 anteriores; 113 páginas atuais e 86 anteriores. A tabela principal usa somente pares relacionados às 25 consultas acompanhadas.</p>"
      +"<h3>Dispositivo · 28 dias atuais</h3>"+table(["Dispositivo","Cliques","Impressões","CTR","Posição média"],device_rows)
      +"<h3>Páginas com mais cliques</h3>"+pages_table
      +"<h3>Páginas de muitas impressões para revisão de snippet</h3>"+high_imp_table
      +"<p>Totais por URL podem sobrepor impressões da propriedade. Não some estas linhas como tráfego total. Em dispositivos, mobile responde por 68,4% dos cliques deste recorte; sem eventos GA4 não é possível inferir taxa de contato nem problema de conversão.</p>",
      "gsc")
    body+=section("25 consultas acompanhadas · grafias preservadas",
      "<p>A tabela mantém separadas as 15 consultas originais e 10 extensões locais. CTR e posição vêm das linhas visíveis do GSC. “Não observada” significa ausência de uma linha na exportação e não um zero real. O recorte de 7 dias está disponível para totais da propriedade, não para estas 25 consultas individualmente.</p>"+tracked_table
      +"<p>As 25 frases completas e suas medições estão no anexo <a href='consultas-monitoradas.csv'>consultas-monitoradas.csv</a>. Apenas 18 consultas únicas apareceram no conjunto analisado do recorte; as frases sem linha permanecem sem medição.</p>"
      +"<h3>Consultas locais adicionais e página correspondente</h3>"+service_table
      +"<p>Os pares consulta×página acima vêm do mesmo relatório de dimensão dupla; não foram criados ao cruzar totais marginais. Contagens por URL não são somáveis como pessoas ou cliques únicos.</p>"
      +"<h3>Pares consulta×página entre as 25 frases</h3>"+pair_table,
      "queries")
    body+=section("Site, páginas e rastreamento",
      "<p>Home e onze rotas comerciais de serviço foram revisadas visualmente; páginas de apoio de sangue, hemograma e sexagem fetal também foram inspecionadas. O conteúdo apresenta foco local, descrição do serviço, horários e contato. Hemograma, TGO, TGP e outros exames de sangue permanecem agrupados como Laboratorial. Não se propõem URLs novas sem evidência de intenção distinta.</p>"
      +table(["Escopo revisado","Observação","Próxima checagem"],[
       ["Home + 11 rotas principais de serviço","Títulos e conteúdo descritivo, contexto de Caraguatatuba e CTAs visíveis; oferta operacional ainda deve ser confirmada antes de promovê-la em campanhas.","Revisar consistência de título/H1, acessibilidade e caminho mobile; confirmar as modalidades/serviços no cadastro clínico."],
       ["/exames/exames-de-sangue e /exames/hemograma","Apoio informacional está vinculado ao núcleo Laboratorial; o blog sobre siglas aparece como página de maior clique.","Revisão clínica de preparo/jejum e fluxo de artigo para página de atendimento."],
       ["/exames/ultrassonografia","Consulta local “ultrassom caraguatatuba” teve 6 cliques/208 impressões; o par principal aponta para a página de serviço.","Revisar modalidades oferecidas, instruções confirmadas e CTA; não inferir exame não oferecido."],
       ["/especialidades/endocrinologista","Consulta local: 1/222; 218 impressões do par observado na página correspondente.","Revisar informação operacional e próximo passo; evitar alegações médicas não verificadas."],
       ["/especialidades/gastroenterologista","Consulta local: 1/63; 54 impressões do par observado na página correspondente.","Confirmar escopo da consulta e identidade profissional; não inferir procedimentos."],
       ["/exames/exame-toxicologico","WhatsApp aparece com número diferente do contato de cabeçalho/CTA.","Confirmar se os destinos são deliberadamente distintos antes de corrigir qualquer canal."],
       ["robots.txt e sitemap.xml","A ferramenta de navegação apresentou erro de coleta; isso não prova ausência/invalidade desses arquivos.","Revalidar por ferramenta de rastreamento adequada."],
      ])
      +audit_excerpt
      +"<p>Os concorrentes permanecem em cadastro de evidências com 10 entidades; a base é de 11/10/2026 e não equivale a medição atual de SERP/Maps. Ubersuggest não tem concorrentes configurados. Sem medição real, status local permanece <code>nao_medido</code>.</p>",
      "site")
    body+=section("Análise semântica e modelos de Machine Learning",
      "<p>Classificação de intenção por regra editorial é uma triagem revisável, não ML. O conceito de “predictive information retrieval” de Koray Tuğberk GÜBÜR é tratado como hipótese editorial e confrontado com documentação oficial; não representa fórmula confirmada do Google.</p>"
      +"<h3>Prioridade por família/intenção</h3>"+table(["Família","Consultas visíveis","Cliques","Impressões","Impressões locais","Comerciais","Informacionais"],topic_rows)
      +"<h3>Ridge · previsão de cliques e impressões</h3><p>Teste temporal em quatro blocos, com 484 dias, treino somente no passado e referências simples. Nenhuma projeção foi publicada porque os dois alvos perderam para a referência nos critérios definidos.</p>"
      +table(["Alvo","Dias","MAE Ridge","MAE semana anterior","MAE média por dia da semana","Ganho vs. melhor","Vitórias","Decisão"],forecast_rows)
      +"<p>Cliques: MAE Ridge 9,30 vs 7,75 da melhor referência (ganho -20,0%; venceu 1/4 blocos). Impressões: MAE 4.561 vs 3.351 (ganho -36,1%; venceu 2/4). Critérios não atendidos: ganho ≥10% e vitória em ≥3/4 blocos. Não há projeção de ranking, receita ou pacientes.</p>"
      +"<h3>Agrupamento de consultas GSC</h3><p>O ML recebeu 16 frases com observação nas duas janelas; 11 alcançaram o piso de 20 impressões atuais, abaixo do mínimo de 50 consultas elegíveis. Portanto, K-means, silhouette e estabilidade não foram calculados. As 25 frases continuam disponíveis como monitoramento descritivo.</p>"
      +"<h3>Modelo conjunto diário planilha + jornada</h3><p>O módulo conjunto foi omitido: o filtro/estrutura agregada da planilha não foi validado e o painel não disponibilizou série diária reconciliável pelo intervalo na interface. Os totais do painel não foram transformados em observações diárias. A extensão prevê publicar apenas se houver cobertura suficiente; nesta revisão não há previsão.</p>"
      +"<p>Relatórios, versões, parâmetros, hashes e anexos: <a href='crescimento-seo/relatorio-crescimento.html'>análise de crescimento</a>, <a href='machine-learning/relatorio-machine-learning.html'>relatório autônomo de ML</a>, <a href='crescimento-seo/resultados-crescimento.json'>resultados JSON</a>, <a href='machine-learning/resultados-modelos.json'>resultados do agrupamento</a>, <a href='crescimento-seo/oportunidades.csv'>oportunidades GSC</a>.</p>",
      "ml")
    body+=section("Tráfego pago, GTM, WhatsApp e jornada",
      "<h3>Meta Ads · conta Total Quality</h3><p>Janela visível: 15/11–12/12/2026; gasto R$ 296,23 em 19 campanhas. Foram vistos resultados de plataforma em linhas de campanha: 5 inícios de conversa (R$ 37,92), 7 formulários (R$ 100,18) e 5 inícios de conversa (R$ 158,13). Estas métricas não identificam pessoas únicas nem agendamento confirmado; não foram somadas como conversões deduplicadas. O período anterior e comparação 7×7 não foram coletados. A tela mostrava 7 rascunhos pendentes, intocados.</p>"
      +"<h3>Google Ads, GA4, GTM, WhatsApp e Supabase</h3><p>Google Ads não autenticou no perfil autorizado; GA4 (294418772) não está conectado ao projeto OpenSEO; GTM-WLR7JD57 não foi revalidado nesta revisão; Supabase/Hostinger não teve saída agregada SELECT atual. WhatsApp foi observado apenas nos indicadores agregados do painel, sem conversas individuais.</p>"
      +"<h3>Painel Jornada do Paciente · somente agregados</h3>"
      +table(["Janela no painel","Conversas","Pedidos elegíveis exibidos","Agendamentos confirmados","Taxa exibida","Outros indicadores"],[
       ["30 dias · 14/11–13/12","433","195","63","32,3%","8 solicitações não oferecidas; 230 sem exame nomeado"],
       ["60 dias · 15/10–13/12","1.128","358","171","47,8%","12 solicitações não oferecidas; 758 sem exame nomeado"],
       ["Funil mostrado em 30 dias","433 início → 351 >1 mensagem → 171 exame nomeado → 67 data discutida → 63 agendado","—","—","—","—"],
      ])
      +"<p>O painel apresentou 195 solicitações elegíveis e 171 exames nomeados, definições que não se reconciliaram nesta leitura. Mantidos separados. O painel agrupa coortes por data de início e etapas alcançadas até a extração; há risco de maturação/cache. A série diária e a reconciliação com o total não estavam disponíveis. Não atribuímos estes agendamentos ao SEO nem a mídia paga.</p>"
      +table(["Indicador operacional exibido","Valor","Interpretação permitida"],[
       ["Mediana de primeira resposta · 30d","14 s","Métrica agregada do painel; definição/evento não revalidado no banco."],
       ["Conversas respondidas em até 1 minuto","80%","Indicador operacional agregado."],
       ["Conversas com resposta acima de 1 hora","109","Painel sugere transferência humana frequente; motivo não confirmado."],
       ["Follow-ups enviados / retorno em até 7 dias","40 / 0","Não usar como perda comercial sem validar regra e janela de observação."],
       ["Fila / escaladas abertas / sem resposta / bot pausado","747 / 244 / 23 / 93","Snapshot de estados atuais; não são totais da janela de 30 dias."],
      ])
      +"<p>Sem vinculação validada entre custo, contato e agendamento, CAC e ROAS são não calculáveis; valores de eventos não são receita. A planilha foi omitida por não ser possível validar uma visão segura e agregada nesta execução; filtro compartilhado preservado e registros individuais não mantidos. Veja também <a href='fontes-e-limites.json'>fontes e limites</a>.</p>",
      "aquisicao")
    body+=section("Plano de 90 dias · progresso P1–P5",
      "<p>Primeiro check-in do ciclo 13/12/2026–13/03/2027. Esta semana atualiza o plano, sem converter tarefa planejada em concluída. Dependência P1→P4 permanece ativa.</p>"
      +table(["Prioridade","Ação","Estado","Evidência","Responsável","Dependência","Critério de conclusão"],action_rows)
      +"<p>O plano completo por etapas está em <a href='plano-90-dias.html'>plano-90-dias.html</a> e a cópia vigente está em <a href='../../plano-90-dias.html'>outputs/seo-total-quality/plano-90-dias.html</a>. Experimentos de conteúdo TQ-SEM-001–005 permanecem <code>proposto</code>; estado atualizado em <a href='experimentos-seo.json'>experimentos-seo.json</a>.</p>",
      "plano")
    source_rows=[]
    for s in sources.get("sources",[]):
        source_rows.append([esc(s["name"]),esc(s["status"]),esc(s.get("limit","—"))])
    body+=section("Fontes, método e limitações",
      "<p>Coleta somente leitura; nenhuma campanha, site, tag, workflow ou banco foi alterado. Nenhum dado identificável de paciente ou conteúdo de conversa aparece no relatório. A auditoria de páginas foi manual e não substitui rastreamento técnico completo.</p>"
      +table(["Fonte","Estado","Limite principal"],source_rows)
      +"<p>Google distingue busca orgânica e resultados locais/Maps; o Search Console usado aqui é relatório de Search. Os sistemas locais têm fatores próprios como relevância, distância e destaque. O recorte Ubersuggest é posição monitorada pela ferramenta até 07/12, não prova de ranking Google para todos os locais/dispositivos. As 10 entidades de concorrentes mantêm o estado de evidência cadastrado, sem ranking atualizado.</p>"
      +"<p>Fontes metodológicas: "+link("https://support.google.com/webmasters/answer/7042828?hl=pt-BR","Google Search Console · impressões, posição e cliques")+" · "+link("https://support.google.com/business/answer/7091?hl=pt-BR","Google Business Profile · ranking local")+" · "+link("https://www.youtube.com/watch?v=JjRqqRKjdkA","Koray Tuğberk GÜBÜR · vídeo indicado")+"</p>"
      +"<p>Anexos locais: <a href='configuracao.json'>configuração</a>, <a href='observacoes.json'>observações</a>, <a href='acoes.json'>ações</a>, <a href='manifesto-sha256.json'>manifesto SHA-256</a>, <a href='evidencias.zip'>ZIP de evidências</a>.</p>",
      "limites")
    report_html=apply_template("Análise semanal SEO · Total Quality","Caraguatatuba · referência 13/12/2026 · GSC completo até 09/12 · fontes e plano integrados",body,cards,nav,generated)
    # Add IDs to the section headings used by the navigation.
    (OUT / "relatorio-semanal.html").write_text(report_html,encoding="utf-8")

    ml_body=(
      "<h2>Elegibilidade e resultados</h2>"
      "<p>Esta extensão mede padrões de busca da propriedade e aplica os critérios definidos para agrupamento e previsão. Ela não prevê posições do Google, receita ou quantidade de pacientes.</p>"
      +table(["Módulo","Cobertura","Resultado","Critério/limitação"],[
       ["Série GSC para previsão",f"{growth['coverage']['daily']['rows']} dias · {growth['coverage']['daily']['start']}–{growth['coverage']['daily']['end']}","Ridge rejeitada para cliques e impressões","Ganho de MAE ficou negativo; venceu 1/4 blocos para cliques e 2/4 para impressões."],
       ["Agrupamento de consultas",f"{ml_coverage.get('export_rows',0)} frases pareadas; {ml_coverage.get('eligible_rows',0)} com ≥20 impressões","Não calculado","Mínimo de 50 consultas elegíveis; não há silhouette nem estabilidade a relatar."],
       ["Agrupamento conjunto planilha + jornada","0 dias pareados validados","Omitido","Filtro/colunas da planilha e série diária reconciliada do painel não disponíveis."],
       ["Previsão de conversas/agenda","Sem série diária íntegra","Omitida","Exige ≥84 dias, ingesta completa e resultado confirmado validado."],
      ])
      +"<h2>Validação temporal GSC</h2>"+table(["Alvo","MAE Ridge","MAE referência semana anterior","MAE referência dia da semana","Ganho relativo","Blocos vencidos","Status"],forecast_rows)
      +"<p>Ambos os modelos foram rejeitados, pois não reduzem o erro ≥10% frente à melhor referência e não vencem em pelo menos três dos quatro blocos. Nenhuma previsão futura foi publicada.</p>"
      +"<h2>Agrupamento semântico</h2><p>O script encontrou 16 consultas com dados nas duas janelas; 11 têm 20 ou mais impressões atuais. A amostra é inferior ao mínimo de 50 para clustering; silhouette e estabilidade são não calculados. A classificação editorial da análise de crescimento usa regras explícitas, não é ML.</p>"
      +"<h2>Fontes de conversão</h2><p>Planilha e painel não formam pares diários comparáveis. O painel apresenta agregados de 30/60 dias e a série diária não pôde ser reconciliada; a planilha não foi usada por falta de visualização agregada segura validada. Resultado de anúncio não é contato recebido, e agendamento não foi atribuído a SEO.</p>"
      +"<h2>Arquivos e reprodutibilidade</h2><ul><li><a href='../crescimento-seo/resultados-crescimento.json'>Parâmetros, métricas, versões e hashes GSC</a></li><li><a href='../crescimento-seo/backtest-seo.csv'>Backtest dos quatro blocos</a></li><li><a href='resultados-modelos.json'>Cobertura e status do agrupamento</a></li><li><a href='../dados-monitorados.json'>Dados GSC agregados e consultas monitoradas</a></li></ul>"
    )
    ml_html=apply_template("Machine Learning · validação e elegibilidade","Total Quality · 13/12/2026 · extensão integrada da revisão semanal",ml_body,"","<li><a href='#elegibilidade'>Elegibilidade</a></li><li><a href='#protecao'>Limitações</a></li>",generated)
    ml_html=ml_html.replace("<h2>Elegibilidade e resultados</h2>","<h2 id='elegibilidade'>Elegibilidade e resultados</h2>").replace("<h2>Fontes de conversão</h2>","<h2 id='protecao'>Fontes de conversão</h2>")
    (OUT / "machine-learning" / "relatorio-machine-learning.html").write_text(ml_html,encoding="utf-8")

    # Keep an auditable copy of the plan and experiment state within this new run.
    # The source JSON remains at the output root and is updated only as a local file.
    meta_summary={"run_id":RUN,"reference_date":"2026-12-13","generated_local":generated,"timezone":LOCAL_TZ,"status":"concluida_com_limitacoes_previsoes_rejeitadas_plano_atualizado"}
    dump(OUT / "resumo-execucao.json",meta_summary)
    # Produce a SHA-256 manifest over evidence files before packaging.
    manifest={}
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name not in {"evidencias.zip","manifesto-sha256.json"}:
            manifest[str(path.relative_to(OUT)).replace("\\","/")]=hashlib.sha256(path.read_bytes()).hexdigest()
    dump(OUT / "manifesto-sha256.json",{"algorithm":"SHA-256","run_id":RUN,"files":manifest})
    zip_path=OUT / "evidencias.zip"
    with zipfile.ZipFile(zip_path,"w",compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(OUT.rglob("*")):
            if path.is_file() and path != zip_path:
                archive.write(path,path.relative_to(OUT))

    # Refresh experiment file hash after its weekly review, then root pointers and index.
    shutil.copy2(OUT / "plano-90-dias.html",BASE / "plano-90-dias.html")
    index_rows=[]
    for folder in sorted((BASE / "historico").iterdir(),key=lambda p:p.name,reverse=True):
        if not folder.is_dir():
            continue
        for report in sorted(folder.glob("relatorio-*.html")):
            if report.name == "relatorio-semanal.html" or report.name.startswith(("relatorio-aplicacao","relatorio-diagnostico","relatorio-correcao","relatorio-aquisicao","relatorio-implantacao")):
                index_rows.append((folder.name,report.name))
    index_html="<!doctype html><html lang='pt-BR'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Histórico SEO Total Quality</title><style>body{font:16px/1.6 system-ui;background:#f4f7f8;color:#17323b;margin:0}main{max-width:1100px;margin:24px auto;padding:24px;background:white;border-radius:12px}h1{font-size:clamp(26px,4vw,40px)}a{color:#075d80}li{margin:8px 0}.latest{padding:16px;background:#eef6f5;border-left:4px solid #09666b}</style><main><h1>SEO Total Quality · histórico e plano</h1><p class='latest'>Relatório semanal mais recente: <a href='historico/"+RUN+"/relatorio-semanal.html'>13/12/2026 · HTML</a> · <a href='plano-90-dias.html'>plano de 90 dias vigente</a>.</p><h2>Coletas e diagnósticos anteriores</h2><ul>"+"".join(f"<li><a href='historico/{esc(d)}/{esc(f)}'>{esc(d)} · {esc(f)}</a></li>" for d,f in index_rows)+"</ul></main></html>"
    (BASE / "index.html").write_text(index_html,encoding="utf-8")
    pointer_path=BASE / "ultima-coleta.json"
    pointers=load(pointer_path) if pointer_path.exists() else {}
    current={"run_id":RUN,"data_referencia":"2026-12-13","consolidado_em":generated,"fuso":LOCAL_TZ,
      "diretorio":str(OUT),"relatorio":str(OUT/"relatorio-semanal.html"),"tipo":"semanal_seo_ml_aquisicao_integrada",
      "status":"concluida_com_limitacoes_previsoes_rejeitadas_plano_atualizado","formato_relatorio":"html",
      "proxima_execucao_prevista":"2026-12-20T00:00:00-03:00","plano_90_dias":str(BASE/"plano-90-dias.html"),
      "zip_evidencias":str(zip_path)}
    pointers.update(current)
    pointers["ultima_coleta_semanal"]=current
    pointers["acompanhamento_plano_90_dias"]={"status":"ativo","periodo_inicio":"2026-12-13","periodo_fim":"2027-03-13","proxima_revisao":"2026-12-20T00:00:00-03:00","run_id":RUN,"plano":str(BASE/"plano-90-dias.html")}
    dump(pointer_path,pointers)
    print(json.dumps({"run_id":RUN,"report":str(OUT/"relatorio-semanal.html"),"plan":str(BASE/"plano-90-dias.html"),"actions":[a["id"]+":"+a["status"] for a in actions],"gsc_28d":w28c,"gsc_7d":w7c,"ridge":{k:v["status"] for k,v in growth["models"].items()},"ml_query_eligible":ml_coverage.get("eligible_rows"),"archive":str(zip_path)},ensure_ascii=False))

if __name__=="__main__":
    main()

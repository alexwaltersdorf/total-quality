import json, shutil
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
WORK=Path(__file__).resolve().parent
RUN=Path((WORK/'run.txt').read_text(encoding='utf-8'))
roots=[Path('[caminho local]
note='''

## Verificação da captura no site — incorporada em 09/12/2026

Antes de interpretar uma lacuna de atribuição, executar a checagem pública somente leitura:

```powershell
python scripts/audit_site_attribution.py --site https://totalquality.med.br/ --output CAMINHO_DA_EXECUCAO/verificacao-site
```

O módulo produz `verificacao-atribuicao.html`, JSON, hashes e os arquivos públicos inspecionados. Não chama webhooks, não envia eventos nem executa JavaScript remoto. Incorporar o achado ao HTML principal e às cinco prioridades totais; incluir os anexos no ZIP.

Em 09/12, o bundle `/assets/index-BhrtjzYg.js` continha `function KO(){return null}`. A rotina de envio verificava esse retorno antes de `navigator.sendBeacon`; o caminho retornava false e a função que montava a mensagem não acrescentava o código TQ. Reprodução local com transporte simulado confirmou esse comportamento. Este achado é do caminho cliente observado; não determina a data inicial da falha, todos os caminhos alternativos nem o número de contatos perdidos. Não atribuir automaticamente toda a lacuna histórica a ele.

Resultados: `falha_confirmada_no_codigo` é uma guarda constante nula identificada no caminho do beacon; `nao_verificado_estaticamente` significa que o padrão não foi reconhecido, nunca aprovação; `fonte_indisponivel` não é zero. A cada novo bundle, revalidar em vez de fixar nomes minificados. O reconhecedor é limitado ao padrão documentado. Os testes de simulação de 09/12 não são testes de produção.

Não corrigir diretamente o arquivo minificado. Localizar a função/configuração no código-fonte, confirmar se a pausa é deliberada, validar o destino e as condições de consentimento já aprovadas, recompilar e testar em homologação. A proposta é tornar o estado explícito (ativo/configurado ou pausado com motivo), evitar endpoint nulo silencioso e monitorar falhas agregadas. Publicação e mudanças no tracking continuam fora desta rotina.

`sendBeacon=true` é enfileiramento no navegador, não confirmação de INSERT. Exigir evidência agregada do recebimento e persistência, deduplicação e vinculação; não enviar pacientes ou conversões de teste em produção. Nunca registrar telefones, mensagens, click IDs ou tokens nos anexos.

O fluxo ADS-01 estava publicado; sua tela de execuções não tinha resultados e as opções de salvar execuções indicavam o padrão Save. Retenção global não foi verificada: a lista vazia não prova zero chamadas. Não havia Error Workflow selecionado. O normalizador aceita JSON/texto e descarta silenciosamente códigos inválidos. Essas condições devem ser revalidadas antes de recomendar alteração.

Foi observado um fluxo PAINEL — API da jornada (banco novo), criado em 06/12. Ele e ADS-01 selecionavam o mesmo alias de conexão Postgres account 2; isso não prova igualdade com a instância Supabase usada em coletas anteriores. Um diagnóstico existente, exclusivamente SELECT e agregado, confirmou em 09/12 cache às 03:03 UTC e 2.708 linhas na view ana_leads_planilha. Não substituir a série histórica ou a planilha autorizada por essa view sem reconciliar origem, cobertura e definição; linhas não equivalem a pessoas únicas. Contagens atuais de ana_ads_clicks não foram revalidadas nessa leitura.

Priorizar a conciliação das bases antigas/atuais por esquema, conexão e cobertura temporal. Revalidar a regra de confirmação de agendamento e manter ML pago/CAC/ROAS bloqueados enquanto ingestão e desfechos não forem confiáveis. Preservar Laboratorial para exames de sangue e a revisão semântica de SEO existente.
'''
for i,root in enumerate(roots):
    backup=RUN/'estado-anterior'/('skill-instalada' if i==0 else 'skill-copia')
    for rel in ['SKILL.md','references/aquisicao-paga-e-jornada.md']:
        src=root/rel; dest=backup/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.exists():raise RuntimeError('Backup existente: instalação já realizada.')
        shutil.copy2(src,dest)
    ref=root/'references/aquisicao-paga-e-jornada.md'
    ref.write_text(ref.read_text(encoding='utf-8')+note,encoding='utf-8')
    skill=root/'SKILL.md'
    text=skill.read_text(encoding='utf-8')
    anchor='## Invariantes de decisão'
    addition='Em cada revisão, executar também `scripts/audit_site_attribution.py --site https://totalquality.med.br/ --output CAMINHO_DA_EXECUCAO/verificacao-site`. A checagem pública identifica a falha documentada de destino nulo no envio da atribuição, gera HTML e distingue falha de padrão desconhecido/fonte indisponível. Não envia eventos. Reconciliar mudanças de banco antes de comparar séries, conforme a referência de aquisição.\n\n'
    assert anchor in text
    skill.write_text(text.replace(anchor,addition+anchor),encoding='utf-8')
    (root/'scripts').mkdir(exist_ok=True)
    shutil.copy2(WORK/'audit_site_attribution.py',root/'scripts/audit_site_attribution.py')
    (root/'tests').mkdir(exist_ok=True)
    shutil.copy2(WORK/'test_audit_site_attribution.py',root/'tests/test_audit_site_attribution.py')
for root in roots:
    assert (root/'scripts/audit_site_attribution.py').read_bytes()==(WORK/'audit_site_attribution.py').read_bytes()
(RUN/'implementacao-local.json').write_text(json.dumps({'instalado_em':datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),'modulo':'audit_site_attribution.py','versao':'1.0.0','escopo':'checagem somente leitura na skill semanal existente','roots':[str(r.resolve()) for r in roots],'producao_alterada':False,'agendamento_alterado':False},ensure_ascii=False,indent=2),encoding='utf-8')
print('Skill instalada e cópia local atualizadas; backups preservados.')

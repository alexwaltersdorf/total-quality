# Auditoria pública SEO — 07/12/2026

Base: main 19b26cd (#117 e #118 já integrados). PR #109 atualizado, sem duplicata. CLAUDE.md, SEO_STANDARDS.md, seo-laboratorio-operacao, seo-relatorio e seo-plano consultados. PRs #116 (coleta semanal de GSC) e #119 (fotos de microbiota) abertos e preservados, sem replicar seus escopos.

## Principal

52 URLs do sitemap consultadas por HTTP. Todas passaram nos checks executados de canonical, title, description, H1, indexabilidade pública, presença/sintaxe JSON-LD, conteúdo inicial e atributos alt/width/height das imagens. Sem titles/descriptions duplicados. Dez páginas laboratoriais prioritárias e 38 destinos internos sem achados no audit-seo.mjs. Isso não comprova indexação pelo Google, validade semântica de Schema.org ou ranking.

A pendência antiga de /cartao foi corrigida pelo #117 em 06/12: H1 e conteúdo inicial estão no HTML público. /exames agora usa SSR React e hidratação. Atualizada a documentação SEO_STANDARDS.md, que ainda afirmava o contrário. Preços e conteúdo operacional dessas páginas não foram alterados nesta rodada.

## Migração: parcial, sem alteração desde 30/11

Oito URLs históricas conhecidas verificadas. Quatro divergem da regra da aplicação. Cabeçalhos observados indicam Hostinger, sem evidência de atendimento pela Vercel nesta amostra; CNAME/IP e regras do painel não foram consultados. Código preparado não garante que regras externas encaminhem os pedidos ao mesmo middleware.

| Caminho antigo | Cadeia pública | Contrato preparado |
|---|---|---|
| / | 301 /blog → 200 | 301 /blog |
| /category/dicas-de-saude | 301 /blog → 200 | 301 /blog |
| /category/exames-de-imagem | 404 | 301 /blog |
| /posts/ultrassom-de-tireoide-para-que-serve-e-como-e-feito | 301 /exames/ultrassonografia → 200 | 301 /blog/ultrassom-de-tireoide |
| /posts/tirzepatida-exames-de-acompanhamento-e-alerta-da-anvisa-sobre-falsificacao | 301 /exames/exames-de-sangue → 200 | 301 /blog/tirzepatida-exames-e-falsificacao |
| /posts/hipoglicemia-o-que-voce-precisa-saber-para-manter-sua-saude-em-dia | 301 /blog/hipoglicemia-sintomas-e-exames → 200 | 301 /blog/hipoglicemia-sintomas-e-exames |
| /posts/hormonios-do-amor-o-que-sao-e-como-agem | 301 /blog → 200 | 410 |
| /posts/hemograma-completo-o-que-ele-pode-revelar | 301 /blog/hemograma-completo-o-que-avalia → 200 | 301 /blog/hemograma-completo-o-que-avalia |

Robots.txt e sitemap.xml antigos: 404 com HTML de erro da Hostinger, não falha de rede. O inventário atual fica limitado aos caminhos historicamente comprovados; o recorte de páginas consultado no GSC não acrescentou caminhos antigos. Para ampliar cobertura são necessários XMLs antigos arquivados ou exportações históricas adicionais; não foram inventadas URLs nem solicitados anexos nesta execução sem interação.

## Correção reproduzível do auditor

O CSS global publicado pelo #117 contém o comentário “width/height no <img>”. A expressão de inventário tratava esse exemplo como elemento real, registrando uma imagem vazia em cada página. A inspeção agora exclui comentários HTML, script e style antes de extrair elementos; JSON-LD é analisado separadamente e continua presente. Um teste novo preserva imagem real/JSON-LD e ignora exemplos de tags em CSS/JS/comentários. Revalidação pública após a correção: 52 páginas sem falhas nesses checks.

Não foi removida nenhuma imagem do site, alterado CSS ou afrouxado guard-rail. Foram preservadas as correções do #117 e a publicação do #118. Não foram tocados texto clínico, revisão médica, fotos do #119, coleta do #116, preços, horários, convênios, serviços, credenciais ou rastreamento.

## Workflow e validação

As sete execuções mais recentes listadas de SEO laboratory health (29/11 a 06/12) concluíram com sucesso. Logs de 06/12 confirmam 10 páginas, 38 destinos e issues vazio: https://github.com/alexwaltersdorf/total-quality/actions/runs/47691296202 . A extensão de migração ainda está apenas no #109.

1.857 testes aprovados, 34 ignorados; 14 testes focados do auditor aprovados. Build Vite/esbuild concluído. TypeScript: 13 erros herdados, saída idêntica à main atual em worktree separado; git diff --check sem problemas. Sem navegador, Tag Assistant, Rich Results Test, PageSpeed ou Core Web Vitals nesta rodada.

Search Console web/final comparado em dois períodos completos de 28 dias: 06/11–03/12 e 09/10–05/11, por consulta, página, país e dispositivo. Consultas paginadas até o fim; resultados privados entregues somente ao Alex, sem exportar métricas ao GitHub. Ausência de linha não foi tratada como zero. Não foram estimadas posições no Maps.

## Decisões pendentes

As quatro divergências da hospedagem e o tratamento de sitemap/robots antigos permanecem pendentes de confirmação específica do Alex e captura das regras/registros atuais para reversão. O plano do relatório de 23/11 continua aplicável; não executar mudanças usando valores de DNS presumidos. Não houve alteração de DNS, nameservers, Hostinger/Vercel/Airticles nem remoção de conteúdo externo. Não mergear automaticamente: main dispara deploy.

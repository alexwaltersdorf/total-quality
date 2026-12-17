# Auditoria pública de SEO e migração — 30/11/2026

Base main: fb47f01 (PRs #110 e #111). PR #109 continua aberto; atualizado sem criar duplicata. CLAUDE.md, SEO_STANDARDS.md e os documentos seo-laboratorio-operacao, seo-relatorio e seo-plano consultados. Documentos de 15 e 23/11 são registros históricos.

## Mudanças desde 23/11

- Os artigos de tireoide e tirzepatida foram publicados pelo PR #110, com revisão do Alex registrada em 25/11. Esta auditoria não alterou nem concedeu aprovação médica. No principal, ambos agora são 200/indexáveis, com canonical próprio e no sitemap (51 URLs).
- O host antigo agora responde com `platform: hostinger`, sem `x-vercel-id` na amostra. Parte dos redirects já está ativa. Isso é comportamento público medido; não foi acessado o painel nem comprovado o CNAME/IP vigente.
- Migração **parcial**: quatro das oito URLs conhecidas correspondem ao contrato da aplicação; quatro divergem. Não se deve declarar migração concluída por ter feito merge de #94 ou por ver 301 na home.

## Inventário histórico verificado por URL

| Caminho no blog antigo | Cadeia pública | Esperado pela main atual |
|---|---|---|
| / | 301 /blog → 200 | 301 /blog |
| /category/dicas-de-saude | 301 /blog → 200 | 301 /blog |
| /category/exames-de-imagem | 404 | 301 /blog |
| /posts/ultrassom-de-tireoide-para-que-serve-e-como-e-feito | 301 /exames/ultrassonografia → 200 | 301 /blog/ultrassom-de-tireoide |
| /posts/tirzepatida-exames-de-acompanhamento-e-alerta-da-anvisa-sobre-falsificacao | 301 /exames/exames-de-sangue → 200 | 301 /blog/tirzepatida-exames-e-falsificacao |
| /posts/hipoglicemia-o-que-voce-precisa-saber-para-manter-sua-saude-em-dia | 301 /blog/hipoglicemia-sintomas-e-exames → 200 | 301 /blog/hipoglicemia-sintomas-e-exames |
| /posts/hormonios-do-amor-o-que-sao-e-como-agem | 301 /blog → 200 | 410 |
| /posts/hemograma-completo-o-que-ele-pode-revelar | 301 /blog/hemograma-completo-o-que-avalia → 200 | 301 /blog/hemograma-completo-o-que-avalia |

`robots.txt` e `sitemap.xml` antigos retornam **404 com HTML de erro da Hostinger**. É status observado, não bloqueio de rede. O inventário usa as oito URLs históricas previamente comprovadas em sitemap/links e confirma que o recorte de páginas do Search Console não acrescentou novos caminhos. Não representa inventário completo atual do domínio: para ampliá-lo são necessários os XMLs antigos arquivados ou exportação das URLs históricas. Nesta execução sem interação não foi solicitada anexação.

Tireoide e tirzepatida ainda usam os destinos de serviço previstos enquanto eram rascunhos. Como agora estão publicados, o resolver atual já seleciona os artigos. A categoria `exames-de-imagem` ainda dá 404; o artigo retirado de hormônios retorna 301 para o hub, enquanto o contrato da aplicação é 410. Esses comportamentos não reproduzem o middleware da main; corrigir seu código não garante mudar regras externas que interceptam o host.

## Domínio principal e workflow

51 URLs do sitemap consultadas por HTTP: canonical, robots, title, description, H1, JSON-LD, conteúdo inicial e imagens inventariados. Sem titles/descriptions duplicados na amostra completa. Exceção conhecida: `/cartao` continua sem H1/conteúdo inicial suficiente; decisão anterior do Alex preservada. Nenhuma outra falha desses checks reproduzida. Os dois artigos publicados têm HTML inicial e canonical próprio.

O workflow de 25/11 falhou por `fetch failed` em todas as requisições e zero páginas observadas: isso não comprova defeito do site nem identifica a causa da falha de transporte. As execuções de 26 a 29/11 passaram. Logs de 29/11 confirmam dez páginas e 38 destinos, sem achados. Links:

- https://github.com/alexwaltersdorf/total-quality/actions/runs/45695822770
- https://github.com/alexwaltersdorf/total-quality/actions/runs/46300984648

O job de migração continua apenas no #109, sem execução diária na main até integração autorizada.

## Correções no mesmo PR

- Atualização com a main atual, preservando publicação/revisão existente e mudanças do painel. Sem alterar textos clínicos ou integrações.
- Auditor agora registra robots 404 com status concreto e inventário parcial; antes podia omitir a ausência do robots.
- Com redirects já presentes, rota histórica 404 passa a gerar erro explícito de contrato. Antes aparecia apenas como migração parcial/aviso. Dois testes novos cobrem as duas situações.
- Resultado público: quatro divergências de contrato e duas limitações do inventário (robots/sitemap 404). Não suprimir esses achados para deixar o job verde.
- A tabela compartilhada continua derivando os destinos da publicação real dos artigos. Não reintroduzir o fallback para serviço no código só para imitar a hospedagem.

## Validação e decisões pendentes

1.747 testes aprovados, 34 ignorados. Build Vite/esbuild concluído. TypeScript: mesmos 13 erros herdados, comparados com main fb47f01 em worktree separado; sem erros novos. git diff --check sem problemas. Sem validação de navegador, Rich Results Test, Core Web Vitals ou Tag Assistant nesta rodada.

Search Console consultado com autorização existente: web/final, 30/10–26/11 versus 02/10–29/10, 28 dias completos cada, por consulta, página, país e dispositivo. Consultas paginadas até o fim. Dados privados não foram enviados ao GitHub; resultados resumidos entregues ao Alex. Nenhuma posição de Maps foi presumida.

Ajustar regras externas exige confirmação específica do Alex, cópia prévia dos registros/regras efetivos e plano de reversão. Não houve alteração de DNS, nameservers, hospedagem, Airticles, preços, horários, convênios, serviços, credenciais ou rastreamento. O plano de reversão do relatório de 23/11 continua válido, com captura atual obrigatória antes de qualquer alteração. Não mergear automaticamente: main dispara deploy.

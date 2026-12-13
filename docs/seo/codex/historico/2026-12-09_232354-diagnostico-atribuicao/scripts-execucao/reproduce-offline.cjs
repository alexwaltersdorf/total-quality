// Execução isolada de trechos revisados, com todas as chamadas externas simuladas.
const fs=require('node:fs'), path=require('node:path'), vm=require('node:vm'), assert=require('node:assert/strict');
const run=fs.readFileSync(path.join(__dirname,'run.txt'),'utf8').trim();
const bundle=fs.readFileSync(path.join(run,'publico','asset-1.js'),'utf8');
const start=bundle.indexOf('const Up="ABCDEFGHJKLMNPQRSTUVWXYZ23456789"');
const end=bundle.indexOf('function ov()',start);
const ms=bundle.indexOf('function iE(a,i)');
const me=bundle.indexOf('function qp(',ms);
assert(start>=0 && end>start && ms>=0 && me>ms,'O bundle mudou: revisar os trechos antes de testar.');
const fragment=bundle.slice(start,end)+'\n'+bundle.slice(ms,me);
assert(fragment.includes('function KO(){return null}'));
const endpoint='https://n8n-edqm.srv1554023.hstgr.cloud/webhook/ads-whatsapp-click';
function simulate(fixed=false,queued=true){
 const calls=[];
 const sandbox={Uint8Array,Blob,crypto:{getRandomValues(a){a.fill(0);return a}},
  navigator:{sendBeacon(url,body){calls.push({url,body});if(queued==='throw')throw new Error('simulado');return queued}},
  window:{location:{href:'https://totalquality.med.br/'}},document:{referrer:''},QO:()=>({})};
 const context=vm.createContext(sandbox,{codeGeneration:{strings:false,wasm:false}});
 const code=fixed?fragment.replace('function KO(){return null}',`function KO(){return ${JSON.stringify(endpoint)}}`):fragment;
 new vm.Script(code).runInContext(context,{timeout:1000});
 return {calls,run:expr=>new vm.Script(expr).runInContext(context,{timeout:1000})};
}
const tests=[];
function test(name,fn){fn();tests.push({name,status:'pass'});}
test('Código publicado: retorno false, sem chamada de rede',()=>{const x=simulate();assert.equal(x.run('ZO("TQ-ABCDE","teste_sintetico")'),false);assert.equal(x.calls.length,0)});
test('Código publicado: mensagem permanece sem referência',()=>{const x=simulate();assert.equal(x.run('iE("Solicitação sintética","teste_sintetico")'),'Solicitação sintética');assert.equal(x.calls.length,0)});
test('Hipótese local com destino: um beacon enfileirado',()=>{const x=simulate(true);assert.equal(x.run('ZO("TQ-ABCDE","teste_sintetico")'),true);assert.equal(x.calls.length,1);assert.equal(x.calls[0].url,endpoint)});
test('Hipótese local com destino: código acompanha a mensagem',()=>{const x=simulate(true);assert.equal(x.run('iE("Solicitação sintética","teste_sintetico")'),'Solicitação sintética\n\n[TQ-AAAAA]');assert.equal(x.calls.length,1)});
test('Código inválido não é enviado',()=>{const x=simulate(true);assert.equal(x.run('ZO("INVALIDO","teste_sintetico")'),false);assert.equal(x.calls.length,0)});
test('Falha de enfileiramento preserva o contato sem código',()=>{const x=simulate(true,false);assert.equal(x.run('iE("Solicitação sintética","teste_sintetico")'),'Solicitação sintética');assert.equal(x.calls.length,1)});
test('Exceção do transporte não impede o texto do contato',()=>{const x=simulate(true,'throw');assert.equal(x.run('iE("Solicitação sintética","teste_sintetico")'),'Solicitação sintética')});
const out=path.join(run,'testes');fs.mkdirSync(out,{recursive:true});
fs.writeFileSync(path.join(out,'trechos-publicados.js'),fragment);
fs.writeFileSync(path.join(out,'reproducao.json'),JSON.stringify({tested_at:new Date().toISOString(),node:process.version,tests,network:'nenhuma chamada real; navigator.sendBeacon simulado',scope:'reprodução do caminho cliente e hipótese de configuração; não valida servidor, consentimento nem produção'},null,2));
console.log(JSON.stringify({tests:tests.length,passed:tests.length,network_calls_real:0}));


const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
class El{constructor(value=''){this.value=value;this.children=[];this.textContent='';this.innerHTML=''}replaceChildren(){this.children=[];this.innerHTML=''}appendChild(c){this.children.push(c)}addEventListener(){}}
const els={pfrom:new El('2026-11-01'),pto:new El('2026-11-28'),sfrom:new El('2026-09-12'),sto:new El('2026-10-29'),scategory:new El('all')};
const document={getElementById(id){return els[id]??=new El()},createElement(){return new El()}};
const context={document,Intl};vm.createContext(context);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),context);
function panel(a,b,part,n){els.pfrom.value=a;els.pto.value=b;vm.runInContext('panelFilter()',context);assert.ok(els.pstatus.textContent.includes(part),els.pstatus.textContent);assert.equal(els.pbody.children.length,n)}
panel('2026-11-01','2026-11-28','396 conversas · 56 agendamentos',28);
panel('2026-08-16','2026-11-28','2.498 conversas · 330 agendamentos',105);
panel('2026-11-22','2026-11-28','76 conversas · 9 agendamentos',7);
panel('2026-11-26','2026-11-26','0 conversas · 0 agendamentos',1);
panel('2026-11-29','2026-11-28','Intervalo inválido.',0);
assert.ok(els.sstatus.textContent.includes('551 registros'));
els.scategory.value='Laboratorial';vm.runInContext('sheetFilter()',context);assert.ok(els.sstatus.textContent.includes('96 registros'));assert.equal(els.sbody.children.length,4);
for(const path of ['/exames/hemograma','/exames/tgo','/exames/tgp'])assert.equal(vm.runInContext('category('+JSON.stringify(path)+')',context),'Laboratorial');
els.sfrom.value='2026-11-01';els.sto.value='2026-11-28';vm.runInContext('sheetFilter()',context);assert.ok(els.sstatus.textContent.includes('não equivale a demanda zero'));assert.equal(els.sbody.children.length,0);
els.sfrom.value='2026-12-01';vm.runInContext('sheetFilter()',context);assert.equal(els.sstatus.textContent,'Intervalo inválido.');
console.log(JSON.stringify({ok:true,metodo:'Lógica JavaScript com DOM simulado; não substitui conferência visual',casos:11}));

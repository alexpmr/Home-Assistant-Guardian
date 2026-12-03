/* PT2VHF Support no Chromium, com o painel real do Guardian (aiohttp, mesmas rotas do Ingress).
   O backend de apoio é o real, com configuração assinada por uma chave DESCARTÁVEL e rede
   simulada (tests/ui/support_ui_server.py). Nenhum acesso ao site PT2VHF e nenhum pagamento.

   node tests/ui/test_ui_support.cjs          (PYTHON=caminho do python, se não for "python3")
*/
const {chromium}=require('playwright');
const {spawn,spawnSync}=require('child_process');
const fs=require('fs');
const os=require('os');
const path=require('path');
const assert=require('assert/strict');

const PY=process.env.PYTHON||'python3';
const SERVER=path.join(__dirname,'support_ui_server.py');
const DECODE=path.join(__dirname,'decode_qr.py');
// Vetores da implementação de referência (Mesh Analyzer v0.7.0) para a chave Pix fictícia de teste.
const REF={
 '10.00':'00020126520014br.gov.bcb.pix0130teste-nao-usar@example.invalid520400005303986540510.005802BR5914TESTE NAO USAR6008BRASILIA62070503***6304AC22',
 '25.50':'00020126520014br.gov.bcb.pix0130teste-nao-usar@example.invalid520400005303986540525.505802BR5914TESTE NAO USAR6008BRASILIA62070503***63044FC4',
 'free':'00020126520014br.gov.bcb.pix0130teste-nao-usar@example.invalid5204000053039865802BR5914TESTE NAO USAR6008BRASILIA62070503***63044881'};
const WARNING='Antes de confirmar o Pix, confira o nome e os dados do beneficiário apresentados pelo seu banco.';
const UNAVAILABLE='Contribuições temporariamente indisponíveis. As demais funcionalidades permanecem operacionais.';
const norm=s=>String(s).replace(/ | /g,' ').replace(/\s+/g,' ').trim();

function startServer(port,mode,lang){
 return new Promise((resolve,reject)=>{
  const p=spawn(PY,[SERVER,'--port',String(port),'--mode',mode,'--lang',lang],{stdio:['ignore','pipe','inherit']});
  const timer=setTimeout(()=>reject(new Error('servidor não subiu')),20000);
  p.stdout.on('data',d=>{if(String(d).includes('ready')){clearTimeout(timer);resolve(p);}});
  p.on('exit',c=>reject(new Error('servidor saiu: '+c)));
 });
}

(async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'guardian-ui-'));
 const servers=[];let browser;
 try{
  servers.push(await startServer(8871,'ok','pt-BR'),await startServer(8872,'offline','pt-BR'),
               await startServer(8873,'tampered','pt-BR'),await startServer(8874,'ok','en'));
  const options={headless:true,args:['--no-sandbox']};
  if(process.env.GUARDIAN_CHROMIUM_EXE)options.executablePath=process.env.GUARDIAN_CHROMIUM_EXE;
  browser=await chromium.launch(options);
  const context=await browser.newContext({viewport:{width:1300,height:900},acceptDownloads:true,locale:'pt-BR'});
  await context.grantPermissions(['clipboard-read','clipboard-write'],{origin:'http://127.0.0.1:8871'});
  const external=[];
  // Nenhuma requisição sai do painel para fora: abas novas (links) são registradas e bloqueadas.
  await context.route(u=>!/^http:\/\/127\.0\.0\.1:887\d\//.test(u.href),r=>{external.push(r.request().url());r.abort();});
  const page=await context.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('dialog',d=>d.dismiss());
  const $text=sel=>page.textContent(sel);
  const calls=async port=>(await (await fetch(`http://127.0.0.1:${port}/__test__/calls`)).json()).length;
  const out={};

  // 1) Botão permanente na barra lateral do painel; nada abre nem é consultado sozinho.
  await page.goto('http://127.0.0.1:8871/');
  await page.waitForSelector('#supportButton');
  out.button=await page.evaluate(()=>{const b=document.getElementById('supportButton'),r=b.getBoundingClientRect();
   return {text:b.textContent.trim(),title:b.title,inNav:!!b.closest('nav'),visible:r.width>0&&r.height>0&&r.right<=innerWidth};});
  assert.equal(out.button.text,'♥Apoie o projeto');
  assert(out.button.title.startsWith('Apoie o projeto: contribuição voluntária'),out.button.title);
  assert(out.button.inNav&&out.button.visible,JSON.stringify(out.button));
  await page.waitForTimeout(1500);
  assert.equal(await page.evaluate(()=>document.getElementById('supportDialog').classList.contains('open')),false,'não abre sozinho');
  assert.equal(await calls(8871),0,'nada é consultado antes de o usuário abrir a tela');

  // 2) Abre: "verificando" e depois os meios da configuração assinada (busca real em segundo plano).
  await page.click('#supportButton');
  await page.waitForSelector('#supportDialog.open');
  assert.equal(await page.evaluate(()=>document.activeElement.id),'supportClose');
  assert.equal(await $text('#supportStatus'),'Verificando os meios de contribuição...');
  await page.waitForFunction(()=>!document.getElementById('supportPix').hidden,null,{timeout:10000});
  assert.equal(await calls(8871),2,'baixou support.json e support.json.sig uma vez');
  out.amounts=(await page.$$eval('#supportAmounts button',bs=>bs.map(b=>b.textContent))).map(norm);
  assert.deepEqual(out.amounts,['R$ 10,00','R$ 25,00','R$ 50,00','R$ 100,00','Valor livre']);
  assert.equal(norm(await $text('#supportRange')),'Mínimo R$ 1,00 · máximo R$ 10.000,00');
  assert.equal(await $text('.supportWarning'),WARNING);
  assert.equal(await page.isVisible('.supportWarning'),true,'aviso do Pix visível antes de gerar o código');
  out.links=await page.evaluate(()=>['supportBmc','supportSponsors'].map(id=>{const a=document.getElementById(id);
   return {hidden:a.hidden,href:a.getAttribute('href'),target:a.target,rel:a.rel,host:a.querySelector('small').textContent};}));
  assert.deepEqual(out.links,[
   {hidden:false,href:'https://buymeacoffee.com/pt2vhf',target:'_blank',rel:'noopener noreferrer',host:'buymeacoffee.com'},
   {hidden:false,href:'https://github.com/sponsors/alexpmr',target:'_blank',rel:'noopener noreferrer',host:'github.com'}]);
  assert.deepEqual(await page.evaluate(()=>{const a=document.getElementById('supportSite');return [a.href,a.target,a.rel,a.textContent];}),
   ['https://www.pt2vhf.com/','_blank','noopener noreferrer','www.pt2vhf.com']);

  // 3) Valor sugerido: QR Code e Copia e Cola gerados no add-on, iguais à implementação de referência.
  await page.click('#supportAmounts button:nth-of-type(1)');
  await page.waitForSelector('#supportPixResult:not([hidden])');
  assert.equal(await page.inputValue('#supportPayload'),REF['10.00']);
  assert.equal(await $text('#supportBeneficiary'),'TESTE NAO USAR — BRASILIA');
  assert.equal(norm(await $text('#supportAmountText')),'R$ 10,00');
  // O QR desenhado no canvas é lido de volta por um decodificador independente (zxing-cpp).
  const png=Buffer.from((await page.evaluate(()=>document.getElementById('supportQr').toDataURL('image/png'))).split(',')[1],'base64');
  const qrFile=path.join(dir,'canvas.png');fs.writeFileSync(qrFile,png);
  const decoded=spawnSync(PY,[DECODE,qrFile],{encoding:'utf8'});
  if(decoded.status===3)console.log('AVISO: zxing-cpp não instalado; leitura do QR pulada');
  else{assert.equal(decoded.status,0,decoded.stderr);assert.equal(decoded.stdout.trim(),REF['10.00'],'QR lido = Copia e Cola');out.qrDecoded=true;}

  // 4) Copiar usa o código em memória, não o campo (que pode ter sido alterado na tela).
  await page.click('#supportCopy');
  await page.waitForFunction(()=>document.getElementById('supportCopyStatus').textContent.includes('copiado'));
  assert.equal(await page.evaluate(()=>navigator.clipboard.readText()),REF['10.00']);
  assert((await $text('#supportCopyStatus')).includes('Copiar não confirma o pagamento'));
  await page.evaluate(()=>{const t=document.getElementById('supportPayload');t.readOnly=false;t.value='00020126CHAVE-DE-OUTRA-PESSOA';
   document.getElementById('supportCopyStatus').textContent='';});
  await page.click('#supportCopy');
  await page.waitForFunction(()=>document.getElementById('supportCopyStatus').textContent.includes('copiado'));
  assert.equal(await page.evaluate(()=>navigator.clipboard.readText()),REF['10.00'],'copia o código do backend');
  assert.equal(await page.inputValue('#supportPayload'),REF['10.00'],'campo adulterado é restaurado');

  // 5) PNG do QR Code.
  const [download]=await Promise.all([page.waitForEvent('download'),page.click('#supportSavePng')]);
  assert.equal(download.suggestedFilename(),'PT2VHF-Pix-QRCode.png');
  const saved=path.join(dir,'qr.png');await download.saveAs(saved);
  assert.equal(fs.readFileSync(saved).subarray(0,8).toString('hex'),'89504e470d0a1a0a');

  // 6) Outro valor, valor vazio, valor livre e valores recusados pelo backend.
  await page.fill('#supportCustom','25,5');await page.press('#supportCustom','Enter');
  await page.waitForFunction(()=>!document.getElementById('supportPixResult').hidden&&document.getElementById('supportPayload').value.includes('25.50'));
  assert.equal(await page.inputValue('#supportPayload'),REF['25.50']);
  await page.fill('#supportCustom','   ');await page.click('#supportCustomGo');
  await page.waitForFunction(()=>document.getElementById('supportStatus').textContent==='Informe um valor.');
  assert.equal(await page.isVisible('#supportPixResult'),false);
  await page.click('#supportAmounts button:nth-of-type(5)');
  await page.waitForSelector('#supportPixResult:not([hidden])');
  assert.equal(await page.inputValue('#supportPayload'),REF.free);
  assert((await $text('#supportAmountText')).startsWith('Valor livre'));
  for(const [typed,message] of [['99999','Valor fora da faixa permitida.'],['0,50','Valor fora da faixa permitida.'],['1e3','Valor inválido.']]){
   await page.fill('#supportCustom',typed);await page.click('#supportCustomGo');
   await page.waitForFunction(m=>document.getElementById('supportStatus').textContent===m,message);
   assert.equal(await page.isVisible('#supportPixResult'),false,typed);
  }

  // 7) Links: abrem em aba nova do navegador, só no endereço exato; endereço adulterado não abre.
  const [popup]=await Promise.all([context.waitForEvent('page'),page.click('#supportSponsors')]);
  await popup.waitForEvent('requestfailed').catch(()=>{});
  assert(external.includes('https://github.com/sponsors/alexpmr'),JSON.stringify(external));
  await popup.close();
  await page.evaluate(()=>document.getElementById('supportBmc').setAttribute('href','https://buymeacoffee.com.evil.example/pt2vhf'));
  const pagesBefore=context.pages().length;
  await page.click('#supportBmc',{force:true});
  await page.waitForTimeout(500);
  assert.equal(context.pages().length,pagesBefore,'endereço adulterado não abre');
  assert.equal(await page.evaluate(()=>document.getElementById('supportBmc').hidden),true);
  assert(!external.some(u=>u.includes('evil.example')),JSON.stringify(external));

  // 8) Esc fecha e devolve o foco ao botão.
  await page.keyboard.press('Escape');
  await page.waitForFunction(()=>!document.getElementById('supportDialog').classList.contains('open'));
  assert.equal(await page.evaluate(()=>document.activeElement.id),'supportButton');
  // Reabrir dentro de 1 h não consulta o site de novo (cache validado).
  await page.click('#supportButton');
  await page.waitForFunction(()=>!document.getElementById('supportPix').hidden);
  assert.equal(await calls(8871),2,'sem nova consulta dentro de 1 h');
  await page.keyboard.press('Escape');

  // 9) Janela estreita (celular) e tema escuro.
  await page.setViewportSize({width:380,height:760});
  await page.emulateMedia({colorScheme:'dark'});
  await page.click('#supportButton');
  await page.waitForFunction(()=>!document.getElementById('supportPix').hidden);
  out.narrow=await page.evaluate(()=>{const b=document.querySelector('#supportDialog .supportBox').getBoundingClientRect();
   return {left:b.left,right:b.right,width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,
    bg:getComputedStyle(document.querySelector('#supportDialog .supportBox')).backgroundColor};});
  assert(out.narrow.left>=0&&out.narrow.right<=out.narrow.width&&!out.narrow.overflow,JSON.stringify(out.narrow));
  assert.equal(out.narrow.bg,'rgb(26, 32, 41)','tema escuro do painel');
  await page.keyboard.press('Escape');
  await page.screenshot({path:path.join(dir,'narrow-dark.png')});

  // 10) Falha de rede e assinatura adulterada: aviso de indisponível, sem meios, painel normal.
  for(const port of [8872,8873]){
   const p=await context.newPage();p.on('pageerror',e=>errors.push(String(e)));
   await p.goto(`http://127.0.0.1:${port}/`);
   await p.click('#supportButton');
   await p.waitForFunction(m=>document.getElementById('supportStatus').textContent===m,UNAVAILABLE,{timeout:10000});
   assert.equal(await p.isVisible('#supportPix'),false);
   assert.equal(await p.isVisible('#supportLinks'),false);
   assert.equal(await p.isVisible('[data-rescan]'),true,'o restante do painel continua');
   await p.close();
  }

  // 11) Inglês.
  const en=await context.newPage();en.on('pageerror',e=>errors.push(String(e)));
  await en.goto('http://127.0.0.1:8874/');
  assert.equal((await en.textContent('#supportButton')).trim(),'♥Support the project');
  await en.click('#supportButton');
  await en.waitForFunction(()=>!document.getElementById('supportPix').hidden,null,{timeout:10000});
  assert.equal(norm(await en.textContent('#supportAmounts button')),'R$10.00');
  assert.equal(await en.textContent('.supportWarning'),"Before confirming the Pix, check the recipient's name and details shown by your bank.");
  await en.fill('#supportCustom','abc');await en.click('#supportCustomGo');
  await en.waitForFunction(()=>document.getElementById('supportStatus').textContent==='Invalid amount.');

  assert.deepEqual(errors,[],'sem erros de JavaScript');
  assert(external.every(u=>u==='https://github.com/sponsors/alexpmr'),'nenhuma outra requisição externa: '+JSON.stringify(external));
  console.log('test_ui_support: OK',JSON.stringify({qrDecoded:!!out.qrDecoded,external,screenshot:path.join(dir,'narrow-dark.png')}));
 }finally{
  if(browser)await browser.close();
  for(const s of servers)s.kill();
 }
})().catch(e=>{console.error(e);process.exit(1);});

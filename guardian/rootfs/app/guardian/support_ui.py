"""Tela "Apoie o projeto" (PT2VHF Support) do painel do Guardian.

Só o painel ao vivo (Ingress do HA) tem esta tela: os relatórios gravados em arquivo não têm
botão, rotas nem script de apoio. A tela só abre por clique; nada é consultado antes disso.

Este módulo só monta HTML, CSS e JavaScript. Ele não importa ``guardian.support`` (nem a
``cryptography``), para que uma falha do módulo de apoio nunca impeça o painel de abrir. Os
dados recebidos do backend entram na tela só como texto (``textContent``), nunca como HTML.
Porte da interface do PT2VHF Mesh Analyzer v0.7.0 (``mesh_analyzer/ui.html``).
"""
from __future__ import annotations

import html
import json

from .i18n import tr

MESSAGE_UNAVAILABLE = ("Contribuições temporariamente indisponíveis. "
                       "As demais funcionalidades permanecem operacionais.")
WARNING = "Antes de confirmar o Pix, confira o nome e os dados do beneficiário apresentados pelo seu banco."

# Textos da tela (pt-BR é o texto-fonte; a tradução fica em i18n.EXACT).
PHRASES = (
    "Apoie o projeto", "Apoie o projeto: contribuição voluntária. O Guardian é e continuará gratuito.",
    "Todos os aplicativos PT2VHF são 100% gratuitos, sem publicidade, assinaturas obrigatórias ou limitações de "
    "funcionalidades. Sua contribuição voluntária ajuda a manter a infraestrutura, os equipamentos de teste e o "
    "desenvolvimento de novas funcionalidades.",
    "Verificando os meios de contribuição...", MESSAGE_UNAVAILABLE,
    "Pix — contribuição em reais", "Escolha um valor para gerar o QR Code e o Pix Copia e Cola.",
    "Valor da contribuição", "Outro valor (R$)", "Gerar Pix", "Valor livre",
    "O valor é informado por você no aplicativo do banco", "Valor livre (informado por você no aplicativo do banco)",
    "Mínimo", "máximo", "Beneficiário esperado:", "Valor:", "Pix Copia e Cola", "Copiar código Pix",
    "Salvar QR Code (PNG)", "QR Code Pix",
    "Como pagar: abra o aplicativo do seu banco, escolha Pix e leia o QR Code, ou cole o código em Pix Copia e Cola.",
    WARNING,
    "O Guardian nunca pede senha, token, código de autenticação ou dados de cartão, e não acompanha nem confirma "
    "pagamentos.",
    "contribuição internacional", "contribuição avulsa ou recorrente",
    "Os links abrem em uma nova aba do seu navegador. O pagamento é feito no site do serviço, nunca dentro do "
    "Guardian.",
    "Obrigado pelo apoio! 73 de PT2VHF", "Fechar",
    "Código Pix copiado. Copiar não confirma o pagamento: conclua no aplicativo do seu banco.",
    "Não foi possível copiar. Selecione o código e copie manualmente.",
    "Download do QR Code solicitado. Verifique a pasta de downloads.", "Não foi possível salvar o QR Code.",
    "Informe um valor.", "Valor inválido.", "Valor fora da faixa permitida.",
)
# Só estes textos vão para o script (os demais já saem traduzidos no HTML).
_JS_PHRASES = (
    "Verificando os meios de contribuição...", MESSAGE_UNAVAILABLE, "Valor livre",
    "O valor é informado por você no aplicativo do banco", "Valor livre (informado por você no aplicativo do banco)",
    "Mínimo", "máximo",
    "Código Pix copiado. Copiar não confirma o pagamento: conclua no aplicativo do seu banco.",
    "Não foi possível copiar. Selecione o código e copie manualmente.",
    "Download do QR Code solicitado. Verifique a pasta de downloads.", "Não foi possível salvar o QR Code.",
    "Informe um valor.",
)

CSS = """
#supportButton{display:inline-flex;align-items:center;gap:6px;font-weight:600}
.supportHeart{color:#e5484d}#supportButton .supportHeart{font-size:14px;transition:transform .15s}
#supportButton:hover .supportHeart,#supportButton:focus-visible .supportHeart{transform:scale(1.2)}
@media(prefers-reduced-motion:reduce){#supportButton .supportHeart{transition:none}}
#supportDialog{position:fixed;inset:0;z-index:1000;display:none;align-items:center;justify-content:center;padding:16px;background:#040a11b3}
#supportDialog.open{display:flex}
#supportDialog .supportBox{width:min(580px,96vw);max-height:92vh;overflow:auto;background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:12px;box-shadow:0 20px 60px #0008;padding:22px}
#supportDialog h2{font-size:20px;margin:0 0 8px;display:flex;align-items:center;gap:8px}
#supportDialog section{border:0;border-radius:0;padding:0;margin:0;background:none}
#supportDialog h3{font-size:15px;margin:14px 0 6px}#supportDialog p{margin:6px 0;line-height:1.45}
#supportDialog button,#supportDialog input,#supportDialog textarea{font:inherit;font-size:14px;color:var(--fg);background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:5px 10px}
#supportDialog button{cursor:pointer}
.supportAmounts{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.supportAmounts button{min-width:88px;font-weight:600}
.supportAmounts button[aria-pressed="true"]{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent) inset}
.supportRow{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0}.supportRow input{width:120px}
.supportPixResult{display:grid;grid-template-columns:auto minmax(0,1fr);gap:14px;align-items:start;margin:10px 0;padding:12px;border:1px solid var(--line);border-radius:9px}
.supportPixResult[hidden],.supportLinks[hidden],.supportLink[hidden],#supportPix[hidden]{display:none}
@media(max-width:540px){.supportPixResult{grid-template-columns:minmax(0,1fr)}}
#supportQr{width:200px;height:200px;max-width:100%;background:#fff;border-radius:8px;image-rendering:pixelated}
#supportPayload{width:100%;min-height:78px;font-family:ui-monospace,Consolas,monospace;font-size:11px;word-break:break-all;resize:vertical}
.supportWarning{border-left:3px solid var(--warn);padding:6px 10px;background:#d9770618;border-radius:4px}
.supportLinks{display:flex;flex-direction:column;gap:8px;margin:12px 0 4px}
.supportLink{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 12px;border:1px solid var(--line);border-radius:9px;color:var(--fg);text-decoration:none;background:var(--bg)}
.supportLink:hover,.supportLink:focus-visible{border-color:var(--accent)}.supportLink small{color:var(--muted);white-space:nowrap}
.supportFooter{margin-top:14px;padding-top:10px;border-top:1px solid var(--line);display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:center}
.supportFooter a{color:var(--accent)}#supportDialog .supportClose{display:flex;justify-content:flex-end;margin-top:10px}
@media print{#supportButton,#supportDialog{display:none!important}}
"""

# A tela só abre por clique do usuário: não há aviso automático nem lembrete periódico.
# Os meios vêm de support/status, que só devolve o que passou pela assinatura Ed25519.
JS = r"""
// PT2VHF Support: contribuições voluntárias (Pix, Buy Me a Coffee, GitHub Sponsors).
(function(){
const SUPPORT_URLS={"github_sponsors":"https://github.com/sponsors/alexpmr","buy_me_a_coffee":"https://buymeacoffee.com/pt2vhf"};
const ST=__SUPPORT_TEXTS__,LOCALE=__SUPPORT_LOCALE__,HDR={'X-Guardian-Support':'1'};
const st=k=>ST[k]||k,$s=id=>document.getElementById(id);
let current=null,poll=null,tries=0,opener=null;
function money(v){return new Intl.NumberFormat(LOCALE,{style:'currency',currency:'BRL'}).format(Number(v));}
function safeUrl(method,url){
 // Conferência na interface, além da do backend: comparação exata com os endereços embutidos.
 return Object.prototype.hasOwnProperty.call(SUPPORT_URLS,method)&&typeof url==='string'&&url===SUPPORT_URLS[method]?url:null;
}
function isOpen(){return $s('supportDialog').classList.contains('open');}
function render(s){
 const pix=s.methods&&s.methods.pix,usable=s.available===true;
 $s('supportStatus').textContent=s.state==='loading'?st('Verificando os meios de contribuição...'):(usable?'':st('Contribuições temporariamente indisponíveis. As demais funcionalidades permanecem operacionais.'));
 $s('supportPix').hidden=!(usable&&pix&&pix.enabled===true);
 if(!$s('supportPix').hidden){
  const box=$s('supportAmounts');box.textContent='';
  for(const amount of pix.amounts){
   const b=document.createElement('button');b.type='button';b.dataset.amount=String(amount);
   b.textContent=money(amount);b.setAttribute('aria-pressed','false');box.appendChild(b);
  }
  const free=document.createElement('button');free.type='button';free.dataset.free='1';
  free.textContent=st('Valor livre');free.title=st('O valor é informado por você no aplicativo do banco');
  free.setAttribute('aria-pressed','false');box.appendChild(free);
  $s('supportRange').textContent=st('Mínimo')+' '+money(pix.min_amount)+' · '+st('máximo')+' '+money(pix.max_amount);
 }
 let any=false;
 for(const [id,method] of [['supportBmc','buy_me_a_coffee'],['supportSponsors','github_sponsors']]){
  const entry=s.methods&&s.methods[method],link=$s(id);
  const url=usable&&entry&&entry.enabled===true?safeUrl(method,entry.url):null;
  link.hidden=!url;
  if(url){link.setAttribute('href',url);link.dataset.method=method;link.querySelector('small').textContent=new URL(url).hostname;any=true;}
  else{link.removeAttribute('href');delete link.dataset.method;}
 }
 $s('supportLinks').hidden=!any;
}
function resetPix(){
 current=null;$s('supportPixResult').hidden=true;$s('supportPayload').value='';
 $s('supportCopyStatus').textContent='';$s('supportBeneficiary').textContent='';$s('supportAmountText').textContent='';
}
async function call(path,body){
 const opt=body===undefined?{headers:HDR,cache:'no-store'}:{method:'POST',headers:Object.assign({'Content-Type':'application/json'},HDR),body:JSON.stringify(body)};
 const r=await fetch(path,opt);let j;try{j=await r.json();}catch(e){j={};}
 if(!r.ok||j.success===false)throw new Error(typeof j.error==='string'?j.error:'');
 return j;
}
async function load(){
 clearTimeout(poll);let s;
 try{s=await call('support/status');}catch(e){s={available:false,state:'unavailable',methods:{}};}
 if(!isOpen())return;
 if(s.state==='loading'&&tries++<25){render(s);poll=setTimeout(load,800);return;}
 render(s.state==='loading'?{available:false,state:'unavailable',methods:{}}:s);
}
function openSupport(){
 if(isOpen())return;
 opener=document.activeElement;tries=0;resetPix();$s('supportCustom').value='';
 render({state:'loading',available:false,methods:{}});
 $s('supportDialog').classList.add('open');$s('supportClose').focus();load();
}
function closeSupport(){
 clearTimeout(poll);$s('supportDialog').classList.remove('open');resetPix();
 if(opener&&document.contains(opener))opener.focus();opener=null;
}
function drawQr(rows){
 const canvas=$s('supportQr'),quiet=4,total=rows.length+quiet*2,scale=Math.max(2,Math.floor(480/total));
 canvas.width=canvas.height=total*scale;const ctx=canvas.getContext('2d');
 ctx.fillStyle='#ffffff';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.fillStyle='#000000';
 rows.forEach((row,r)=>{for(let c=0;c<row.length;c++)if(row[c]==='1')ctx.fillRect((c+quiet)*scale,(r+quiet)*scale,scale,scale);});
}
async function generate(amount,button){
 // amount null = valor livre. O valor vai só para o backend local do add-on; nada vai ao site PT2VHF.
 resetPix();for(const b of $s('supportAmounts').querySelectorAll('button'))b.setAttribute('aria-pressed','false');
 if(amount===''){$s('supportStatus').textContent=st('Informe um valor.');$s('supportCustom').focus();return;}
 try{
  const r=await call('support/pix',{amount});
  if(!isOpen())return;
  current=r;$s('supportStatus').textContent='';if(button)button.setAttribute('aria-pressed','true');
  $s('supportBeneficiary').textContent=r.merchant_name+' — '+r.merchant_city;
  $s('supportAmountText').textContent=r.amount?money(r.amount):st('Valor livre (informado por você no aplicativo do banco)');
  $s('supportPayload').value=r.payload;drawQr(r.qr);$s('supportPixResult').hidden=false;
 }catch(e){$s('supportStatus').textContent=e.message||st('Contribuições temporariamente indisponíveis. As demais funcionalidades permanecem operacionais.');}
}
async function copyPix(){
 if(!current)return;
 // A cópia sai sempre do código recebido do backend e guardado em memória, não do que estiver no campo.
 const text=current.payload;if($s('supportPayload').value!==text)$s('supportPayload').value=text;
 let ok=false;
 try{await navigator.clipboard.writeText(text);ok=true;}
 catch(e){try{$s('supportPayload').select();ok=document.execCommand('copy');}catch(_){ok=false;}}
 $s('supportCopyStatus').textContent=ok?st('Código Pix copiado. Copiar não confirma o pagamento: conclua no aplicativo do seu banco.'):st('Não foi possível copiar. Selecione o código e copie manualmente.');
}
async function savePng(){
 if(!current)return;
 try{
  const blob=await new Promise(resolve=>$s('supportQr').toBlob(resolve,'image/png'));if(!blob)throw new Error('png');
  const url=URL.createObjectURL(blob),a=document.createElement('a');
  a.href=url;a.download='PT2VHF-Pix-QRCode.png';a.style.display='none';document.body.appendChild(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
  $s('supportCopyStatus').textContent=st('Download do QR Code solicitado. Verifique a pasta de downloads.');
 }catch(e){$s('supportCopyStatus').textContent=st('Não foi possível salvar o QR Code.');}
}
function openLink(event){
 // O endereço é conferido de novo na hora de abrir; abre em nova aba do navegador, nunca dentro do painel.
 const a=event.currentTarget,url=safeUrl(a.dataset.method,a.getAttribute('href'));
 if(!url){event.preventDefault();a.hidden=true;a.removeAttribute('href');}
}
$s('supportButton').addEventListener('click',openSupport);
$s('supportClose').addEventListener('click',closeSupport);
$s('supportDialog').addEventListener('mousedown',e=>{if(e.target===$s('supportDialog'))closeSupport();});
// Esc fecha mesmo se o foco saiu da janela (por exemplo, depois de abrir um link em outra aba).
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&isOpen()){e.preventDefault();closeSupport();}});
$s('supportDialog').addEventListener('keydown',e=>{
 if(e.key!=='Tab')return;
 const items=[...$s('supportDialog').querySelectorAll('button,a[href],input,textarea')].filter(x=>x.offsetParent!==null);
 if(!items.length)return;const first=items[0],last=items[items.length-1];
 if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
 else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
});
$s('supportAmounts').addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 $s('supportCustom').value='';generate(b.dataset.free?null:b.dataset.amount,b);
});
$s('supportCustomGo').addEventListener('click',()=>generate($s('supportCustom').value.trim(),null));
$s('supportCustom').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();generate($s('supportCustom').value.trim(),null);}});
$s('supportCopy').addEventListener('click',copyPix);
$s('supportSavePng').addEventListener('click',savePng);
for(const id of ['supportBmc','supportSponsors'])$s(id).addEventListener('click',openLink);
})();
"""


def _e(text: str) -> str:
    return html.escape(text, quote=True)


def _t(text: str) -> str:
    return _e(tr(text))


def button_html() -> str:
    """Botão ♥ permanente do painel (na barra lateral, junto das ações)."""
    return (f'<button type="button" id="supportButton" aria-haspopup="dialog" '
            f'title="{_t("Apoie o projeto: contribuição voluntária. O Guardian é e continuará gratuito.")}">'
            f'<span class="supportHeart" aria-hidden="true">♥</span>'
            f'<span class="supportLabel">{_t("Apoie o projeto")}</span></button>')


def dialog_html() -> str:
    intro = ("Todos os aplicativos PT2VHF são 100% gratuitos, sem publicidade, assinaturas obrigatórias ou "
             "limitações de funcionalidades. Sua contribuição voluntária ajuda a manter a infraestrutura, os "
             "equipamentos de teste e o desenvolvimento de novas funcionalidades.")
    return f"""<div id="supportDialog" role="dialog" aria-modal="true" aria-labelledby="supportTitle" aria-describedby="supportIntro">
<div class="supportBox">
<h2 id="supportTitle"><span class="supportHeart" aria-hidden="true">♥</span><span translate="no">PT2VHF Support</span></h2>
<p id="supportIntro">{_t(intro)}</p>
<p id="supportStatus" class="muted" role="status" aria-live="polite"></p>
<section id="supportPix" hidden aria-labelledby="supportPixTitle">
<h3 id="supportPixTitle">{_t("Pix — contribuição em reais")}</h3>
<p>{_t("Escolha um valor para gerar o QR Code e o Pix Copia e Cola.")}</p>
<div id="supportAmounts" class="supportAmounts" role="group" aria-label="{_t("Valor da contribuição")}"></div>
<div class="supportRow"><label for="supportCustom">{_t("Outro valor (R$)")}</label><input id="supportCustom" type="text" inputmode="decimal" autocomplete="off" maxlength="9" placeholder="0,00"><button type="button" id="supportCustomGo">{_t("Gerar Pix")}</button><small id="supportRange" class="muted"></small></div>
<div id="supportPixResult" class="supportPixResult" hidden>
<canvas id="supportQr" width="200" height="200" role="img" aria-label="{_t("QR Code Pix")}"></canvas>
<div>
<p><b>{_t("Beneficiário esperado:")}</b> <span id="supportBeneficiary"></span></p>
<p><b>{_t("Valor:")}</b> <span id="supportAmountText"></span></p>
<label for="supportPayload">{_t("Pix Copia e Cola")}</label>
<textarea id="supportPayload" readonly rows="4" spellcheck="false"></textarea>
<div class="supportRow"><button type="button" id="supportCopy">{_t("Copiar código Pix")}</button><button type="button" id="supportSavePng">{_t("Salvar QR Code (PNG)")}</button></div>
<p id="supportCopyStatus" class="muted" role="status" aria-live="polite"></p>
</div>
</div>
<p>{_t("Como pagar: abra o aplicativo do seu banco, escolha Pix e leia o QR Code, ou cole o código em Pix Copia e Cola.")}</p>
<p class="supportWarning"><b>{_t(WARNING)}</b></p>
<p class="muted">{_t("O Guardian nunca pede senha, token, código de autenticação ou dados de cartão, e não acompanha nem confirma pagamentos.")}</p>
</section>
<div id="supportLinks" class="supportLinks" hidden>
<a id="supportBmc" class="supportLink" hidden target="_blank" rel="noopener noreferrer"><span><span aria-hidden="true">☕ </span><b translate="no">Buy Me a Coffee</b> — <span>{_t("contribuição internacional")}</span></span><small></small></a>
<a id="supportSponsors" class="supportLink" hidden target="_blank" rel="noopener noreferrer"><span><span class="supportHeart" aria-hidden="true">♥ </span><b translate="no">GitHub Sponsors</b> — <span>{_t("contribuição avulsa ou recorrente")}</span></span><small></small></a>
<p class="muted">{_t("Os links abrem em uma nova aba do seu navegador. O pagamento é feito no site do serviço, nunca dentro do Guardian.")}</p>
</div>
<div class="supportFooter"><span>{_t("Obrigado pelo apoio! 73 de PT2VHF")}</span><a id="supportSite" href="https://www.pt2vhf.com" target="_blank" rel="noopener noreferrer">www.pt2vhf.com</a></div>
<div class="supportClose"><button type="button" id="supportClose">{_t("Fechar")}</button></div>
</div>
</div><!-- /supportDialog -->"""


def script(lang: str) -> str:
    texts = {text: tr(text, lang) for text in _JS_PHRASES}
    locale = "pt-BR" if lang == "pt-BR" else "en-US"
    # json.dumps com "</" escapado: nenhum texto consegue fechar a tag <script>.
    as_js = lambda value: json.dumps(value, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
    return JS.replace("__SUPPORT_TEXTS__", as_js(texts)).replace("__SUPPORT_LOCALE__", as_js(locale))

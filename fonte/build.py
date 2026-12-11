# Monta a página a partir de src.html. Uso: python3 fonte/build.py
# Sai em fonte/out/ (preview, prod, teste) e a versão publicada é copiada para docs/index.html.
import re, pathlib, sys
import os
os.chdir(pathlib.Path(__file__).resolve().parent)
src = pathlib.Path("src.html").read_text(encoding="utf-8")

SEARCH = '<meta name="claude:search" content="Página de links da bio (link na bio) da perfumaria @LOJABIT, de Volta Redonda, no visual creme, preto e dourado do site. Botão principal para a loja online, perfume do último vídeo, todas as categorias, mais vendidos, duas portas para o concierge (descubra seu perfume e cheiro parecido), prove antes com decant, bloco sazonal, Grupo VIP, loja aberta em tempo real, loja física com rota, avaliações no Google, por que confiar e posts do Instagram. Substitui o Linktree.">'

HEAD_PROD = '''<link rel="canonical" href="https://links.lojabit.com/">
<meta name="theme-color" content="#111111">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="@LOJABIT">
<meta property="og:title" content="@LOJABIT · Links oficiais">
<meta property="og:description" content="Perfumes árabes, de nicho e importados 100% originais, decants e relógios. Loja física em Volta Redonda (RJ) desde 2014.">
<meta property="og:url" content="https://links.lojabit.com/">
<meta property="og:image" content="https://links.lojabit.com/compartilhar-1200x630.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="icone-512.png">
<link rel="apple-touch-icon" href="icone-180.png">
<!-- Google: GA4 + Google Ads (os mesmos IDs do site) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-8Y0XXBEQFY"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","G-8Y0XXBEQFY");gtag("config","AW-16570895609");</script>
<!-- Pixel do Meta (os mesmos dois IDs que o site dispara) -->
<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");fbq("init","1503158770429145");fbq("init","835389311782485");fbq("track","PageView");</script>'''

TRACK_PROD = '''<script>
/* conta o clique de cada botão no GA4 (evento linkbio_click) e no Meta (LinkBioClick) */
document.addEventListener("click",function(e){
  var a=e.target&&e.target.closest?e.target.closest("a[data-slot]"):null;if(!a)return;
  var s=a.getAttribute("data-slot");
  try{gtag("event","linkbio_click",{link_slot:s,link_url:a.href.split("?")[0],transport_type:"beacon"})}catch(x){}
  try{fbq("trackCustom","LinkBioClick",{slot:s})}catch(x){}
},true);
</script>'''

IG_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7.3A4.7 4.7 0 1012 16.7 4.7 4.7 0 0012 7.3zm0 7.7a3 3 0 110-6 3 3 0 010 6zM17 3H7a4 4 0 00-4 4v10a4 4 0 004 4h10a4 4 0 004-4V7a4 4 0 00-4-4zm2.3 14A2.3 2.3 0 0117 19.3H7A2.3 2.3 0 014.7 17V7A2.3 2.3 0 017 4.7h10A2.3 2.3 0 0119.3 7zM17.3 5.6a1.1 1.1 0 100 2.2 1.1 1.1 0 000-2.2z"/></svg>'

# página publicada: o bloco oficial do Instagram entra por script (data-src); o link abaixo fica de reserva
IG_PROD = '''  <div class="fbox" id="igbox" data-src="https://www.instagram.com/lojabit/embed/">
    <a class="fph" data-slot="instagram_posts" href="https://www.instagram.com/lojabit">''' + IG_ICON + '''<b>Ver os posts mais recentes</b><span>@lojabit no Instagram</span></a>
  </div>'''

# prévia no Claude: lá não entra conteúdo de outros sites, então vai uma foto do bloco como ele aparece
import base64
IG_IMG = base64.b64encode(pathlib.Path("ig-exemplo.jpg").read_bytes()).decode()
IG_PREV = '''  <div class="fbox on" id="igbox">
    <a data-slot="instagram_posts" href="https://www.instagram.com/lojabit"><img width="517" height="667" alt="Bloco do Instagram: perfil @lojabit e os 6 posts mais recentes" src="data:image/jpeg;base64,''' + IG_IMG + '''"></a>
  </div>
  <p class="fnote">Nesta prévia o bloco é uma foto de exemplo. Na página publicada entram os 6 posts mais recentes, ao vivo.</p>'''

# cupom da bio: o INSTA5 foi criado na Loja Integrada em 11/12/2026 (5%, todos os produtos, 1 uso por cliente,
# sem validade, ACUMULATIVO desde 11/12/2026: na sacola o cupom tira 5% e o Pix tira mais 10% em cima). O texto de
# "regra" tem de dizer o que o cupom faz de verdade; se mudar o cupom no painel, mude aqui. Para tirar o bloco: CUPOM = None
CUPOM = {"codigo": "INSTA5", "titulo": "5% off com o cupom", "regra": "1 uso por cliente · soma com os 10% do Pix"}
if CUPOM:
    CUPOM_HTML = ('<div class="cup"><p>' + CUPOM["titulo"] + ' <b>' + CUPOM["codigo"] + '</b><small>' + CUPOM["regra"] + '</small></p>'
                  '<button type="button" id="cupb" data-c="' + CUPOM["codigo"] + '" aria-label="Copiar o cupom ' + CUPOM["codigo"] + '">Copiar</button></div>\n')
else:
    CUPOM_HTML = ""
src = src.replace("<!--CUPOM-->\n", CUPOM_HTML)
assert "<!--CUPOM" not in src

src_prev = src.replace("<!--IG-->", IG_PREV)
src_prod = src.replace("<!--IG-->", IG_PROD)
prev = src_prev.replace("<!--SEARCH-->", SEARCH).replace("<!--HEAD_EXTRA-->\n", "").replace("<!--TRACK-->\n", "")
prod = src_prod.replace("<!--SEARCH-->\n", "").replace("<!--HEAD_EXTRA-->", HEAD_PROD).replace("<!--TRACK-->", TRACK_PROD)
for name, txt in (("preview", prev), ("prod", prod)):
    assert "<!--IG" not in txt and "<!--SEARCH" not in txt and "<!--HEAD_EXTRA" not in txt and "<!--TRACK" not in txt, name
pathlib.Path("out").mkdir(exist_ok=True)
pathlib.Path("out/preview").mkdir(exist_ok=True)
pathlib.Path("out/prod").mkdir(exist_ok=True)
pathlib.Path("out/preview/index.html").write_text(prev, encoding="utf-8")
pathlib.Path("out/prod/index.html").write_text(prod, encoding="utf-8")
print(len(prev.encode()), len(prod.encode()))

# cópia só para conferir no navegador: igual à publicada (Instagram ao vivo), mas sem os pixels, para não sujar as métricas
teste = src_prod.replace("<!--SEARCH-->\n", "").replace("<!--HEAD_EXTRA-->\n", "").replace("<!--TRACK-->\n", "")
pathlib.Path("out/teste").mkdir(exist_ok=True)
pathlib.Path("out/teste/index.html").write_text(teste, encoding="utf-8")

# a página publicada é a de docs/ (o GitHub Pages serve essa pasta em links.lojabit.com)
docs = pathlib.Path("../docs")
if docs.is_dir():
    (docs / "index.html").write_text(prod, encoding="utf-8")

# Página de links da bio da @LOJABIT

Página leve que substitui o Linktree: https://links.lojabit.com

## Pastas
- `docs/`: o que vai ao ar (GitHub Pages serve esta pasta). Tem a página (`index.html`), o domínio (`CNAME`), os ícones e a imagem de compartilhar.
- `fonte/`: de onde a página é montada. Edite `fonte/src.html` e rode `python3 fonte/build.py`; ele atualiza `docs/index.html`.

## O que dá para mudar sem mexer no visual
- Horário e feriados da loja: lista no fim de `fonte/src.html` (o aviso "Loja aberta agora" sai dali).
- Bloco sazonal (Natal, Dia das Mães etc.): troca sozinho pela data; as datas e os textos ficam no mesmo trecho.
- "Vi no vídeo?": o botão aponta para o perfume do último vídeo; troque o nome e o link quando sair vídeo novo.
- Cupom da bio: em `fonte/build.py`, a linha `CUPOM = None`. Só ligue quando o cupom existir na Loja Integrada.

## Medição
- Todo link para o site leva `utm_source=linkbio&utm_medium=social&utm_campaign=bio&utm_content=<botão>`.
- A página publicada dispara o GA4, o Google Ads e os dois pixels do Meta que o site usa, e conta o clique de cada botão (`linkbio_click` no GA4, `LinkBioClick` no Meta).

## Conferir antes de publicar
- `node fonte/test.js` confere o aviso de loja aberta e o bloco sazonal em várias datas.
- `fonte/out/teste/index.html` é igual à publicada, mas sem os pixels, para abrir no navegador sem sujar as métricas.

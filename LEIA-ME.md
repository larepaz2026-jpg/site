# Site do Réveillon 2027 em Copacabana

## Publicar
A pasta `site/` é o site. Envie **o conteúdo dela** para a raiz da hospedagem (cPanel, Netlify, Cloudflare Pages etc.).
`.htaccess` é um arquivo oculto: confira se foi enviado (Apache). Netlify, Cloudflare Pages e GitHub Pages usam `404.html` sozinhos.

## Antes de divulgar (obrigatório)
1. Abra `config.json` e preencha `dominio` (ex.: `https://www.suaagencia.com.br`), datas, empresa, CNPJ, Cadastur, hotel e condições.
2. Rode `python3 build.py` e envie `site/` de novo.
   Sem o domínio, a imagem de compartilhamento (og:image), o endereço canônico e o sitemap **não funcionam**.

Editar os HTML à mão também funciona, mas o próximo `build.py` sobrescreve a edição.

## Fotos reais
Coloque em `fotos/` com estes nomes (.jpg, .png ou .webp) e rode o build. Precisa de `pip install pillow`.
`praia, fogos, casal, morro, calcadao, cafe, jantar, janela` (janela = hospedagem).
A conversão para WebP é automática. Depois, confira se o texto alternativo (`ALT`, em `build.py`) descreve a foto.
Use só fotos suas ou com licença para uso comercial, e autorização das pessoas que aparecem.
O fundo do banner é `site/assets/img/hero.webp`; a imagem de compartilhamento é `og-image.jpg` (1200x630).
`src/ilustracoes.py` recria as ilustrações (não é preciso rodá-lo).

## Avaliações, casos e equipe
Ficam ocultos enquanto as listas estiverem vazias. Só publique material real e autorizado:

    "avaliacoes": [{"nome": "", "texto": "", "data": "", "autorizado": true}]
    "casos":      [{"titulo": "", "texto": "", "autorizado": true}]
    "equipe":     [{"nome": "", "funcao": "", "foto": "assets/img/nome.webp"}]

## Google Analytics 4
Preencha `ga4_id` (formato `G-XXXXXXXXXX`). O GA só carrega depois que o visitante aceita os cookies.
Eventos: `whatsapp_click` (com a posição do botão), `generate_lead` (página de agradecimento),
`mapa_aberto` e `pagina_nao_encontrada`. Marque `generate_lead` como evento principal no GA4.
Um clique não é uma reserva: confira as vendas pelas conversas.

## Os 20 itens
| # | Item | Situação |
|---|------|----------|
| 1 | Página 404 | Pronta |
| 2 | robots.txt | Pronto (depende do domínio) |
| 3 | Título por página | Pronto |
| 4 | Meta description | Pronta |
| 5 | Links internos | Prontos |
| 6 | Breadcrumbs | Prontos (no celular, ocultos no banner inicial) |
| 7 | Alt text | Pronto |
| 8 | Privacidade | Modelo pronto; preencher o responsável e revisar |
| 9 | GA4 | Preparado; falta o ID |
| 10 | CTA acima da dobra | Pronto |
| 11 | CTA fixo no celular | Pronto |
| 12 | Página de agradecimento | Pronta |
| 13 | og:image | Pronta; falta o domínio |
| 14 | Perguntas frequentes | Prontas |
| 15 | Casos reais | Oculto até haver casos autorizados |
| 16 | Avaliações reais | Oculto até haver avaliações reais |
| 17 | Mapa | Pronto (Copacabana; usa o hotel quando preenchido) |
| 18 | Schema TravelAgency | Ativa ao preencher o nome da empresa |
| 19 | Fotos da equipe | Oculto até haver fotos |
| 20 | Dados estruturados | Prontos (WebPage, TouristTrip, FAQPage, BreadcrumbList) |

Nada disso garante posição no Google nem citação por sistemas de IA.

## Atenção na revisão
- O aviso de transporte na seção de localização vale para 31/12/2026. Atualize ou remova depois (em `build.py`).
- O roteiro é uma sugestão. Ajuste se houver passeios realmente incluídos.
- Atualize `vagas` conforme vender. Anunciar escassez que não existe é propaganda enganosa.

#!/usr/bin/env python3
"""Gera a pasta site/ a partir do config.json.  Uso: python3 build.py"""
import json, re, shutil, datetime
from html import escape
from pathlib import Path
from urllib.parse import quote, urlparse

R = Path(__file__).resolve().parent
S = R / "site"
C = json.loads((R / "config.json").read_text(encoding="utf-8"))
E, H, K = C["empresa"], C["hotel"], C["condicoes"]
DOM = C["dominio"].rstrip("/")
BASE = (urlparse(DOM).path.rstrip("/") + "/") if DOM else "/"
MARCA = E["nome"] or "Réveillon em Copacabana"
MSG = (f"Olá! Vi o site e quero garantir minha vaga no pacote Réveillon 2027 em Copacabana "
       f"(7 dias, {C['preco']} o casal). Ainda há disponibilidade?")
ZAP = f"https://wa.me/{C['whatsapp']}?text={quote(MSG)}"
e = lambda v: escape(str(v), quote=True)
ou = lambda v, alt="A confirmar pelo WhatsApp": e(v) if v else alt
url = lambda p: f"{DOM}/{p}" if DOM else p

def zap(pos, classe="btn", texto="Quero garantir minha vaga"):
    return f'<a class="{classe}" href="{e(ZAP)}" target="_blank" rel="noopener" data-zap="{pos}">{texto}</a>'

# ---------- fotos: fotos/<nome>.jpg|png substitui a ilustração ----------
ALT = {
 "praia": ("Praia de Copacabana em dia de sol, com mar azul, areia clara, prédios da orla e o Pão de Açúcar ao fundo", "Praia de Copacabana"),
 "fogos": ("Queima de fogos dourados e brancos sobre o mar de Copacabana, com a multidão de branco na areia", "Queima de fogos na virada"),
 "casal": ("Casal abraçado na areia olhando o pôr do sol no mar do Rio de Janeiro", "Fim de tarde a dois"),
 "morro": ("Pão de Açúcar visto a partir da água sob céu dourado", "Pão de Açúcar"),
 "calcadao": ("Ondas em preto e branco do calçadão de pedras portuguesas de Copacabana", "Calçadão de Copacabana"),
 "cafe": ("Mesa de café da manhã com pães, café e suco de laranja", "Café da manhã"),
 "jantar": ("Mesa de jantar à luz de vela com prato servido e taça de vinho", "Jantar"),
 "janela": ("Janela de um quarto com vista para o mar e o Pão de Açúcar", "Hospedagem"),
}
IMG = S / "assets/img"
def foto(nome, lazy=True):
    alt, leg = ALT[nome]
    real = next((p for x in ("jpg", "jpeg", "png", "webp") if (p := R / f"fotos/{nome}.{x}").exists()), None)
    origem = IMG / f"{nome}.webp"
    if real:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(real)).convert("RGB")
        im.thumbnail((1600, 1600)); im.save(IMG / f"{nome}-foto.webp", quality=80, method=6)
        arq, (w, h) = f"{nome}-foto.webp", im.size
    else:
        arq, w, h = origem.name, 1200, 900
        leg += " (ilustração)"
        if nome == "janela": leg = "Ilustração. Não é o hotel do pacote"
    carga = ' loading="lazy" decoding="async"' if lazy else ""
    return f'<figure class="foto"><img src="assets/img/{arq}" alt="{e(alt)}" width="{w}" height="{h}"{carga}><figcaption>{e(leg)}</figcaption></figure>'

# ---------- dados estruturados ----------
def migalhas(nome):
    itens = [("Início", "index.html")] + ([(nome, None)] if nome else [])
    return '<nav aria-label="Você está em"><ol class="migalhas">' + "".join(
        f'<li><a href="{(BASE + p) if nome == "Página não encontrada" else p}">{n}</a></li>' if p else f'<li aria-current="page">{n}</li>'
        for n, p in itens) + "</ol></nav>"

def limpar(d):
    if isinstance(d, dict):
        r = {k: limpar(v) for k, v in d.items()}
        return {k: v for k, v in r.items() if v not in ("", None, {}, [])}
    return [limpar(x) for x in d] if isinstance(d, list) else d

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(limpar(obj), ensure_ascii=False).replace("<", "\\u003c") + "</script>"

# ---------- moldura ----------
def pagina(arq, chave, titulo, desc, corpo, extra="", noindex=False, fixo=True):
    b = BASE if chave == "404" else ""
    home = "" if chave == "home" else f"{b}index.html"
    canon = f'<link rel="canonical" href="{DOM}/{"" if arq == "index.html" else arq}">\n<meta property="og:url" content="{DOM}/{"" if arq == "index.html" else arq}">' if DOM and chave != "404" else ""
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    nav = "".join(f'<a href="{home}#{i}">{n}</a>' for i, n in (("pacote", "Pacote"), ("roteiro", "Roteiro"), ("preco", "Preço"), ("duvidas", "Dúvidas"), ("local", "Como chegar")))
    emp = [E["razao_social"], f"CNPJ {E['cnpj']}" if E["cnpj"] else "", f"Cadastur {E['cadastur']}" if E["cadastur"] else "", E["email"]]
    site = json.dumps({"ga4": C["ga4_id"], "obrigado": b + "obrigado.html"})
    html = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#07183a">
{robots}{canon}
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{url('assets/img/og-image.jpg')}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Réveillon 2027 em Copacabana: 7 dias para o casal por {e(C['preco'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{b}assets/img/icone.svg" type="image/svg+xml">
<link rel="preload" href="{b}assets/fonts/gloock.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{b}assets/css/estilo.css">
{extra}
</head>
<body data-pagina="{chave}">
<header class="topo"><div class="wrap"><a class="marca" href="{b}index.html">{e(MARCA)}</a><nav aria-label="Seções">{nav}</nav></div></header>
<main>
{corpo}
</main>
<footer><div class="wrap">
<a href="{b}index.html">Início</a><a href="{b}politica-de-privacidade.html">Política de privacidade</a><a href="{e(ZAP)}" target="_blank" rel="noopener" data-zap="rodape">WhatsApp {e(C['whatsapp_exibicao'])}</a>
<p>{e(" | ".join(x for x in emp if x))}</p>
<p>Preço e vagas sujeitos à confirmação de disponibilidade no momento da reserva.</p>
</div></footer>
{zap("fixo_celular", "btn zap-fixo", "Reservar pelo WhatsApp") if fixo else ""}
<div class="consent" id="consent" hidden role="region" aria-label="Cookies">Podemos usar cookies do Google Analytics para medir visitas? <a href="{b}politica-de-privacidade.html">Saiba mais</a><br><button class="btn" data-consent="sim">Aceitar</button><button class="btn escuro" data-consent="nao">Recusar</button></div>
<script>window.SITE={site}</script>
<script src="{b}assets/js/site.js" defer></script>
</body>
</html>"""
    (S / arq).write_text(html, encoding="utf-8")

# ---------- página principal ----------
FAQ = [
 ("Quanto custa o pacote?", f"{C['preco']} para o casal, por 7 dias, com café da manhã e jantar inclusos."),
 ("Posso ir sozinho ou em grupo?", "O pacote é exclusivo para casais. Dois casais fazem duas reservas, sujeitas às vagas."),
 ("Quais refeições estão inclusas?", "Café da manhã e jantar. Almoço, lanches e bebidas fora dessas refeições devem ser considerados à parte, salvo confirmação por escrito."),
 ("Quantas vagas existem?", f"A oferta foi anunciada com somente {C['vagas']} vagas. Confirme a disponibilidade atual pelo WhatsApp."),
 ("O transporte até o Rio está incluso?", "Não consta nesta oferta. Passagens e traslados são por conta do casal, salvo confirmação por escrito."),
 ("Quais são as datas?", C["datas"] or "Confirme as datas exatas de entrada e saída pelo WhatsApp antes de pagar."),
 ("Qual é o hotel?", f"{H['nome']}, {H['endereco']}." if H["nome"] else "Peça pelo WhatsApp o nome e o endereço da hospedagem antes de pagar."),
 ("Crianças podem ir?", K["criancas"] or "O pacote é voltado a casais. Consulte as condições antes de reservar."),
 ("Como faço a reserva?", "Toque em “Quero garantir minha vaga”. A conversa abre no WhatsApp com a pergunta de disponibilidade pronta. O clique não reserva a vaga sozinho."),
]
ROTEIRO = [
 ("Chegada", "Entrada na hospedagem e primeiro passeio pelo calçadão."),
 ("Praia de Copacabana", "Dia de mar e caminhada até o Forte de Copacabana."),
 ("Pão de Açúcar", "Sugestão: subir de bondinho no fim da tarde."),
 ("Cristo Redentor", "Sugestão: visitar pela manhã, com o tempo aberto."),
 ("Ipanema e Arpoador", "Praia e pôr do sol na pedra do Arpoador."),
 ("Noite da virada", "Roupa branca e queima de fogos na orla. Combine o ponto de encontro e leve pouca coisa."),
 ("Despedida", "Café da manhã, últimas fotos e saída conforme o horário combinado."),
]

def extras():
    out = ""
    av = [a for a in C["avaliacoes"] if a.get("autorizado") is True]
    if av:
        out += '<section id="avaliacoes"><div class="wrap"><h2>Avaliações de clientes</h2><div class="cartoes">' + "".join(
            f'<blockquote><p>{e(a["texto"])}</p><p><strong>{e(a["nome"])}</strong> {e(a.get("data",""))}</p></blockquote>' for a in av) + "</div></div></section>"
    ca = [a for a in C["casos"] if a.get("autorizado") is True]
    if ca:
        out += '<section id="casos" class="branco"><div class="wrap"><h2>Viagens que já organizamos</h2><div class="cartoes">' + "".join(
            f'<article><h3>{e(a["titulo"])}</h3><p>{e(a["texto"])}</p></article>' for a in ca) + "</div></div></section>"
    if C["equipe"]:
        out += '<section id="equipe"><div class="wrap"><h2>Quem vai atender vocês</h2><div class="cartoes">' + "".join(
            f'<figure class="foto"><img src="{e(p["foto"])}" alt="{e(p["nome"])}, {e(p["funcao"])}" loading="lazy" width="600" height="450"><figcaption>{e(p["nome"])}, {e(p["funcao"])}</figcaption></figure>' for p in C["equipe"]) + "</div></div></section>"
    return out

def ficha(pares):
    return '<dl class="ficha">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in pares) + "</dl>"

local = f"{H['nome']}, {H['endereco']}" if H["nome"] and H["endereco"] else "Praia de Copacabana, Rio de Janeiro"
datas = e(C["datas"]) if C["datas"] else "Datas exatas confirmadas pelo WhatsApp"

corpo = f"""
<div class="hero">
<img src="assets/img/hero.webp" alt="Ilustração da orla de Copacabana à noite, com o Pão de Açúcar iluminado pela virada" width="1600" height="900" fetchpriority="high">
<canvas id="fogos" aria-hidden="true"></canvas>
<div class="wrap">{migalhas("Réveillon 2027 em Copacabana")}
<div class="grade">
<div><h1>7 dias em Copacabana na virada de ano 2027</h1>
<p class="quando">Réveillon a dois, no Rio de Janeiro. {datas}.</p></div>
<div class="oferta">
<p class="preco">{e(C['preco'])}</p><p class="casal">para o casal</p>
<p class="inclui">Café da manhã e jantar inclusos</p>
<p class="vagas">Somente {C['vagas']} vagas</p>
{zap("banner")}
<small>Exclusivo para casais. Reserva pelo WhatsApp.</small></div>
</div></div>
<div class="calcadao"></div></div>

<section id="pacote" class="branco"><div class="wrap duas">
<div><h2>A virada em Copacabana, para dois</h2>
<p>São 7 dias no Rio, com hospedagem, café da manhã e jantar, para vocês receberem 2027 perto da praia mais conhecida da virada no Brasil.</p>
<p>Veja abaixo <a href="#roteiro">uma sugestão de roteiro</a>, o que está <a href="#preco">incluído no preço</a> e <a href="#local">como chegar</a>.</p></div>
{foto("casal")}</div></section>

<section id="galeria"><div class="wrap"><h2>Copacabana e o Rio</h2>
<div class="galeria">{foto("fogos")}{foto("praia")}{foto("morro")}{foto("calcadao")}</div></div></section>

<section id="beneficios" class="branco"><div class="wrap"><h2>Por que passar a virada assim</h2>
<ul class="lista">
<li><h3>Um preço para os dois</h3><p>{e(C['preco'])} é o valor anunciado para o casal, não por pessoa.</p></li>
<li><h3>Duas refeições resolvidas</h3><p>Café da manhã e jantar fazem parte do pacote.</p></li>
<li><h3>Tempo para a cidade</h3><p>Sete dias permitem curtir a praia e os cartões-postais sem correria.</p></li>
<li><h3>Atendimento direto</h3><p>Tirem as dúvidas e confiram as condições por WhatsApp antes de pagar.</p></li>
</ul></div></section>

<section id="refeicoes"><div class="wrap"><h2>Café da manhã e jantar inclusos</h2>
<p>Cardápio, horários e local das refeições são confirmados no atendimento. Avisem sobre restrições alimentares antes de reservar.</p>
<div class="duas" style="margin-top:24px">{foto("cafe")}{foto("jantar")}</div></div></section>

<section id="hospedagem" class="branco"><div class="wrap duas">
<div><h2>Hospedagem</h2>
{ficha([("Nome", ou(H["nome"])), ("Endereço", ou(H["endereco"])), ("Tipo de quarto", ou(H["quarto"])), ("Entrada", ou(H["check_in"])), ("Saída", ou(H["check_out"]))])}</div>
{foto("janela")}</div></section>

<section id="roteiro"><div class="wrap"><h2>Sugestão de roteiro para os 7 dias</h2>
<p>Os passeios são ideias para o tempo livre. Ingressos, guia e transporte não fazem parte desta oferta. A noite da virada é sempre 31 de dezembro, então a ordem dos dias muda conforme as datas da sua reserva.</p>
<ol class="roteiro">{"".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in ROTEIRO)}</ol></div></section>

<section id="preco" class="azul"><div class="wrap duas">
<div><h2>Preço e condições</h2><p class="valor">{e(C['preco'])}</p><p>para o casal, por 7 dias. Somente {C['vagas']} vagas.</p>
<p style="margin-top:24px">{zap("preco")}</p></div>
<div>{ficha([("Incluso", "7 dias de hospedagem, café da manhã e jantar"), ("Não consta", "Passagens, traslados, almoço, passeios e ingressos"), ("Público", "Exclusivamente casais"), ("Datas", ou(C["datas"])), ("Pagamento", ou(K["pagamento"])), ("Cancelamento", ou(K["cancelamento"]))])}</div>
</div></section>
{extras()}
<section id="duvidas" class="branco"><div class="wrap"><h2>Perguntas frequentes</h2>
{"".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)}</div></section>

<section id="local"><div class="wrap duas">
<div><h2>Localização e como chegar</h2>
<p>Copacabana fica na Zona Sul do Rio. Os aeroportos são o Santos Dumont e o Galeão, e o bairro tem as estações de metrô Cardeal Arcoverde, Siqueira Campos e Cantagalo.</p>
<p><strong>Atenção para o dia 31/12/2026:</strong> haverá bloqueios no trânsito e operação especial no metrô, das 19h às 5h, com passaporte próprio de embarque. Confira os <a href="https://www.riotur.rio/noticias/prefeitura-do-rio-apresenta-planejamento-operacional-para-o-encontro-de-natal" target="_blank" rel="noopener">avisos oficiais da Riotur</a> antes de sair.</p>
<p><a href="https://www.google.com/maps/dir/?api=1&destination={quote(local)}" target="_blank" rel="noopener">Traçar rota no Google Maps</a></p></div>
<div class="mapa"><div><p><strong>{e(local)}</strong></p><p><button class="btn escuro" id="abrir-mapa" data-local="{e(local)}">Mostrar o mapa</button></p></div></div>
</div></section>

<section id="reservar" class="azul final"><div class="wrap">
<h2>Recebam 2027 em Copacabana</h2>
<p>{e(C['preco'])} o casal, com café da manhã e jantar. Somente {C['vagas']} vagas.</p>
<p style="margin-top:24px">{zap("final")}</p></div></section>
<div class="calcadao"></div>
"""

TITULO = f"Réveillon 2027 em Copacabana: 7 dias para casal por {C['preco']}"
DESC = f"Virada de ano no Rio: 7 dias em Copacabana por {C['preco']} o casal, com café da manhã e jantar. Somente {C['vagas']} vagas. Consulte pelo WhatsApp."
pid = url("index.html")
grafo = [
 {"@type": "WebPage", "@id": pid + "#pagina", "name": TITULO, "description": DESC, "inLanguage": "pt-BR", "url": url("")},
 {"@type": "TouristTrip", "name": "Réveillon 2027 em Copacabana, 7 dias para casal", "description": DESC,
  "touristType": "Casais",
  "offers": {"@type": "Offer", "price": C["preco_numero"], "priceCurrency": "BRL", "url": url(""),
             "validFrom": "", "availability": "https://schema.org/LimitedAvailability"}},
 {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
 {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Início", "item": url("")},
                                               {"@type": "ListItem", "position": 2, "name": "Réveillon 2027 em Copacabana"}]},
]
# TravelAgency só com dados reais da empresa
if E["nome"]:
    grafo.append({"@type": "TravelAgency", "name": E["nome"], "url": url(""), "telephone": "+" + C["whatsapp"], "email": E["email"],
                  "address": {"@type": "PostalAddress", "streetAddress": E["endereco_rua"], "addressLocality": E["cidade"],
                              "addressRegion": E["uf"], "postalCode": E["cep"], "addressCountry": "BR"} if E["endereco_rua"] else {}})
pagina("index.html", "home", TITULO, DESC, corpo, ld({"@context": "https://schema.org", "@graph": grafo}))

def simples(nome, inner):
    return f'<section class="simples"><div class="wrap">{migalhas(nome)}{inner}</div></section>'

pagina("obrigado.html", "obrigado", "Falta pouco: conclua seu contato no WhatsApp",
       "Envie a mensagem no WhatsApp para consultar a disponibilidade do pacote de Réveillon.",
       simples("Obrigado", f"""<h1>Obrigado! Agora envie a mensagem</h1>
<p>A vaga ainda não está reservada. Envie a mensagem na conversa do WhatsApp e aguarde a confirmação de disponibilidade.</p>
<p>Antes de pagar, peçam por escrito: datas, hotel com endereço, o que está incluído, regras de cancelamento, CNPJ e Cadastur.</p>
{zap("obrigado", texto="Abrir o WhatsApp")} <a class="btn escuro" href="index.html">Voltar ao pacote</a>"""), noindex=True, fixo=False)

resp = e(E["razao_social"] or E["nome"] or "[PREENCHER: razão social do responsável]")
contato = e(E["email"]) if E["email"] else f"WhatsApp {e(C['whatsapp_exibicao'])}"
pagina("politica-de-privacidade.html", "privacidade", f"Política de privacidade | {MARCA}",
       "Saiba quais dados este site trata, para quê, e como exercer seus direitos pela LGPD.",
       simples("Política de privacidade", f"""<h1>Política de privacidade</h1>
<p>Responsável pelo tratamento: {resp}{", CNPJ " + e(E["cnpj"]) if E["cnpj"] else ""}. Contato: {contato}.</p>
<h2>Dados tratados</h2><p>Este site não tem formulário. Ao falar conosco pelo WhatsApp, recebemos seu número, nome de perfil e o que você escrever. Para uma reserva, podemos pedir os dados necessários à hospedagem e ao pagamento.</p>
<h2>Finalidade e base legal</h2><p>Responder ao seu contato e executar a reserva (procedimentos preliminares e contrato) e cumprir obrigações legais. As estatísticas de visita dependem do seu consentimento.</p>
<h2>Cookies e serviços de terceiros</h2><p>Se você aceitar, usamos o Google Analytics 4 para contar visitas e cliques. A escolha fica salva no seu navegador e pode ser desfeita limpando os dados do site. O mapa do Google só é carregado quando você pede. O WhatsApp e o Google seguem as políticas próprias deles e podem tratar dados fora do Brasil.</p>
<h2>Compartilhamento e guarda</h2><p>Compartilhamos apenas o necessário com o fornecedor da hospedagem e do pagamento, e guardamos os dados pelo tempo necessário à viagem e às obrigações legais.</p>
<h2>Seus direitos</h2><p>Você pode pedir acesso, correção, exclusão, portabilidade, informações sobre compartilhamento ou retirar o consentimento, conforme a Lei 13.709/2018 (LGPD). Também pode reclamar à ANPD.</p>
<p>Atualizada em {datetime.date.today():%d/%m/%Y}.</p>"""))

pagina("404.html", "404", f"Página não encontrada | {MARCA}", "O endereço não existe. Volte ao pacote de Réveillon 2027 em Copacabana.",
       simples("Página não encontrada", f"""<h1>Essa página não existe</h1><p>O link pode estar errado ou ter mudado. A oferta continua na página inicial.</p>
<a class="btn" href="{BASE}index.html">Ver o pacote</a> {zap("404", "btn escuro", "Perguntar no WhatsApp")}"""), noindex=True)

# ---------- arquivos de apoio ----------
(S / "assets/css").mkdir(parents=True, exist_ok=True); (S / "assets/js").mkdir(exist_ok=True)
shutil.copy(R / "src/estilo.css", S / "assets/css/estilo.css")
shutil.copy(R / "src/site.js", S / "assets/js/site.js")
(IMG / "onda.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="88" height="44" viewBox="0 0 88 44"><g fill="none" stroke="#141c33" stroke-width="9"><path d="M-44 16q22-16 44 0t44 0 44 0 44 0"/><path d="M-44 38q22-16 44 0t44 0 44 0 44 0"/></g></svg>')
(IMG / "icone.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#07183a"/><g fill="none" stroke="#f2c35b" stroke-width="6"><path d="M4 26q14-14 28 0t28 0"/><path d="M4 44q14-14 28 0t28 0"/></g></svg>')
mapa = DOM or "https://www.seudominio.com.br"
hoje = datetime.date.today().isoformat()
(S / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {mapa}/sitemap.xml\n")
(S / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{mapa}/{p}</loc><lastmod>{hoje}</lastmod></url>\n" for p in ("", "politica-de-privacidade.html")) + "</urlset>\n")
(S / ".htaccess").write_text(f"ErrorDocument 404 {BASE}404.html\n")

falta = [n for n, v in (("dominio", DOM), ("ga4_id", C["ga4_id"]), ("datas", C["datas"]), ("empresa.nome", E["nome"]), ("empresa.cnpj", E["cnpj"]),
         ("empresa.cadastur", E["cadastur"]), ("hotel.nome", H["nome"]), ("hotel.endereco", H["endereco"]), ("condicoes.pagamento", K["pagamento"]), ("condicoes.cancelamento", K["cancelamento"])) if not v]
print("Site gerado em", S)
if falta: print("Falta preencher no config.json:", ", ".join(falta))

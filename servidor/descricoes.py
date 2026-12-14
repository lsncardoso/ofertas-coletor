"""Atualiza a descrição do Canal e do Grupo VIP no WhatsApp (Whapi) e baixa os arquivos do site.
Rodar no servidor: lê o WHAPI_TOKEN do .env do bot da Amazon. Não imprime o token."""
import json, os, urllib.request

ENV = os.path.expanduser("~/bots/amazon-ofertas/.env")
tok = ""
for l in open(ENV):
    if l.startswith("WHAPI_TOKEN="):
        tok = l.split("=", 1)[1].strip().strip('"').strip("'")
CANAL_ID = "120363432321331568@newsletter"
GRUPO_ID = "120363431215964550@g.us"
SITE = "https://cacadescontos.net"
CANAL = "https://whatsapp.com/channel/0029Vb9kc0PGJP8Ec2jmoT0H"
GRUPO = "https://chat.whatsapp.com/GkXufDO8JFp3lqQ53UmyUN"

DESC_CANAL = f"""Ofertas com desconto real da Amazon, AliExpress e Shopee.

Um sistema acompanha os preços 24 horas por dia e só publica o que passa no filtro: desconto de verdade, produto bem avaliado e preço menor que nas lojas concorrentes.

🌐 Site com todas as ofertas, busca e filtros:
{SITE}

⭐ Grupo VIP, só as melhores, com comparação de preços:
{GRUPO}

Preços podem mudar a qualquer momento. Links de afiliado: como Associado da Amazon, ganhamos com compras qualificadas, sem custo extra para você."""

DESC_GRUPO = f"""Caça-Descontos VIP: só as melhores ofertas da Amazon, AliExpress e Shopee.

Cada oferta é comparada com outras lojas antes de ser postada. Se não está mais barata que a concorrência, não entra aqui.

🌐 Todas as ofertas: {SITE}
📢 Canal com mais ofertas: {CANAL}

Preços podem mudar a qualquer momento. Links de afiliado, sem custo extra para você."""


def whapi(metodo, caminho, corpo):
    req = urllib.request.Request("https://gate.whapi.cloud" + caminho, method=metodo,
                                 data=json.dumps(corpo).encode(),
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json",
                                          "Accept": "application/json", "User-Agent": "python-requests/2.32.3"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return f"ok ({r.status})"
    except urllib.error.HTTPError as e:
        return f"erro {e.code}: {e.read()[:200].decode(errors='replace')}"


if not tok:
    print("WHAPI_TOKEN não encontrado no .env")
else:
    print("Canal:", whapi("PATCH", f"/newsletters/{CANAL_ID}", {"description": DESC_CANAL}))
    print("Grupo:", whapi("PUT", f"/groups/{GRUPO_ID}", {"description": DESC_GRUPO}))

R = "https://api.github.com/repos/lsncardoso/ofertas-coletor/contents/site/"
for nome in ("index.html", "robots.txt", "sitemap.xml"):
    req = urllib.request.Request(R + nome + "?ref=main", headers={"Accept": "application/vnd.github.raw",
                                                                  "User-Agent": "cacadescontos"})
    with urllib.request.urlopen(req, timeout=30) as r, open(os.path.expanduser("~/bots/site/" + nome), "wb") as f:
        f.write(r.read())
    print("Site:", nome, "atualizado")

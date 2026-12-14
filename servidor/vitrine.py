"""Vitrine: grava as ofertas postadas por cada bot num arquivo JSON que o site lê.

Cada bot (Amazon, AliExpress, Shopee) chama registrar(...) quando posta uma oferta.
Arquivo: <VITRINE_DIR>/<loja>.json  (padrão ~/bots/site/dados/)
Guarda só os últimos VITRINE_DIAS dias, no máximo VITRINE_MAX ofertas por loja.
Nunca levanta exceção: se der erro, só registra no log e o bot segue.
"""
import json, logging, os, threading, time
from datetime import datetime, timezone

DIR = os.path.expanduser(os.getenv("VITRINE_DIR", "~/bots/site/dados"))
DIAS = float(os.getenv("VITRINE_DIAS", "4"))
MAX = int(os.getenv("VITRINE_MAX", "400"))
_lock = threading.Lock()

# categorias da Amazon (gl_*) -> nomes do site (os outros bots já podem mandar o nome final)
CATS = {
    "home": "Casa", "furniture": "Casa", "home_improvement": "Casa", "lawn_and_garden": "Casa",
    "kitchen": "Cozinha", "grocery": "Mercado", "wine": "Bebidas",
    "beauty": "Beleza", "luxury_beauty": "Beleza", "drugstore": "Beleza", "personal_care_appliances": "Beleza",
    "apparel": "Moda", "shoes": "Moda", "luggage": "Moda", "jewelry": "Moda", "watch": "Moda",
    "wireless": "Eletrônicos", "electronics": "Eletrônicos", "pc": "Eletrônicos", "camera": "Eletrônicos",
    "video_games": "Games", "toy": "Brinquedos", "baby_product": "Bebê",
    "sports": "Esporte", "outdoors": "Esporte", "pet_products": "Pet",
    "tools": "Ferramentas", "automotive": "Ferramentas", "biss": "Ferramentas",
    "office_product": "Papelaria", "book": "Livros", "digital_ebook_purchase": "Livros",
    "music": "Música", "musical_instruments": "Música",
}


def categoria(cat):
    c = (cat or "").replace("gl_", "")
    return CATS.get(c) or (cat if cat and not cat.startswith("gl_") else "Outros")


def _num(x):
    try:
        return round(float(x), 2)
    except (TypeError, ValueError):
        return None


def registrar(loja, id, titulo, preco, de=None, img=None, url=None, cat=None, nota=None, aval=None,
              comp=None, frase=None):
    """comp = [[nome da loja, preço], ...] (comparação com outras lojas, se houver)."""
    try:
        p, d = _num(preco), _num(de)
        if not (id and titulo and p and url):
            return
        pc = round((1 - p / d) * 100) if d and d > p else 0
        novo = {"id": str(id), "t": str(titulo)[:160], "p": p, "d": d, "pc": pc, "img": img, "url": url,
                "cat": categoria(cat), "nota": _num(nota), "na": int(aval) if aval else None,
                "comp": [[str(l)[:30], _num(v)] for l, v in (comp or [])[:4] if _num(v)],
                "frase": (frase or "")[:80] or None, "ts": int(time.time())}
        novo = {k: v for k, v in novo.items() if v not in (None, [], "")}
        arq = os.path.join(DIR, f"{loja}.json")
        with _lock:
            os.makedirs(DIR, exist_ok=True)
            try:
                with open(arq) as f:
                    itens = json.load(f).get("itens", [])
            except (OSError, ValueError):
                itens = []
            corte = time.time() - DIAS * 86400
            itens = [i for i in itens if i.get("id") != novo["id"] and i.get("ts", 0) >= corte]
            itens.insert(0, novo)
            dados = {"loja": loja, "gerado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                     "itens": itens[:MAX]}
            tmp = arq + ".tmp"
            with open(tmp, "w") as f:
                json.dump(dados, f, ensure_ascii=False, separators=(",", ":"))
            os.replace(tmp, arq)
    except Exception as e:  # a vitrine nunca derruba o bot
        logging.info(f"Vitrine: falhou ({e!r})")

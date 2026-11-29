"""Aviso no celular (ntfy) quando alguém visita o site ou clica no WhatsApp.

Configuração (Railway > Variables):
  NTFY_TOPIC     tópico do app ntfy (o mesmo do sistema serve). Vazio = nenhum aviso.
  NTFY_VISITAS   "0" desliga o aviso de visita (o do WhatsApp e o do formulário continuam).

Como funciona
- O navegador do visitante manda um sinal para /aviso quando abre o site (1 vez por visita) e quando clica no WhatsApp.
  Robôs do Google e afins não rodam esse código, então quase não geram aviso; os conhecidos são filtrados de novo aqui.
- Limites para não lotar o celular: visita 1 por pessoa a cada 30 min; WhatsApp 1 por pessoa a cada 2 min;
  no máximo 40 avisos por hora no total.
- Nenhum dado pessoal vai para o aviso: só a página, de onde a pessoa veio (Google, Instagram...) e se é celular.
- Para não receber aviso das suas próprias visitas: abra uma vez www.livizsoftware.com.br/?eu=1 em cada aparelho seu.
"""
import os
import re
import threading
import time
import urllib.request

from flask import request

BOT = re.compile(r"bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|headless|lighthouse|python|curl|wget", re.I)
LIMITE = {"visita": 30 * 60, "whatsapp": 2 * 60, "formulario": 60}
_ultimo = {}
_hora = []
_lock = threading.Lock()


def topico():
    return os.getenv("NTFY_TOPIC", "").strip()


def _origem(ref, utm):
    if utm:
        return utm[:40]
    ref = (ref or "").lower()
    if not ref or "livizsoftware.com.br" in ref:
        return "direto"
    for chave, nome in (("google", "Google"), ("instagram", "Instagram"), ("facebook", "Facebook"), ("fb.", "Facebook"),
                        ("tiktok", "TikTok"), ("bing", "Bing"), ("chatgpt", "ChatGPT"), ("wa.me", "WhatsApp"), ("whatsapp", "WhatsApp")):
        if chave in ref:
            return nome
    return re.sub(r"^https?://(www\.)?", "", ref).split("/")[0][:40] or "outro site"


def _pode(tipo, quem):
    agora = time.time()
    with _lock:
        _hora[:] = [t for t in _hora if agora - t < 3600]
        if len(_hora) >= 40:
            return False
        chave = (tipo, quem)
        if agora - _ultimo.get(chave, 0) < LIMITE[tipo]:
            return False
        _ultimo[chave] = agora
        _hora.append(agora)
        if len(_ultimo) > 5000:
            for k in [k for k, t in _ultimo.items() if agora - t > 3600]:
                _ultimo.pop(k, None)
    return True


def _envia(titulo, texto, prioridade, tags):
    try:
        req = urllib.request.Request("https://ntfy.sh/" + topico(), data=texto.encode("utf-8"), method="POST")
        req.add_header("Title", titulo.encode("utf-8").decode("latin-1", "ignore"))
        req.add_header("Priority", prioridade)
        req.add_header("Tags", tags)
        urllib.request.urlopen(req, timeout=10).close()
    except Exception:  # noqa: BLE001  (aviso nunca derruba o site)
        pass


def avisar(tipo, pagina="", origem="", botao="", extra=""):
    """Manda o aviso em segundo plano. Devolve True se foi enviado."""
    if not topico() or tipo not in LIMITE:
        return False
    if tipo == "visita" and os.getenv("NTFY_VISITAS", "1").strip() == "0":
        return False
    ua = request.headers.get("User-Agent", "")
    if BOT.search(ua):
        return False
    quem = (request.headers.get("X-Forwarded-For", request.remote_addr or "").split(",")[0].strip()) + "|" + ua[:60]
    if not _pode(tipo, quem):
        return False
    aparelho = "celular" if re.search(r"Mobile|Android|iPhone", ua) else "computador"
    pagina = (pagina or "/")[:80]
    if tipo == "visita":
        titulo, prio, tags = "Visita no site", "low", "eyes"
        texto = f"Página: {pagina}\nVeio de: {origem or 'direto'} · {aparelho}"
    elif tipo == "whatsapp":
        titulo, prio, tags = "Clique no WhatsApp do site!", "high", "speech_balloon,tada"
        texto = f"Página: {pagina}\nBotão: {botao or '-'}\nVeio de: {origem or 'direto'} · {aparelho}\nFique de olho no WhatsApp."
    else:
        titulo, prio, tags = "Formulário de contato enviado", "high", "email,tada"
        texto = f"{extra}\nConfira o e-mail contato@livizsoftware.com.br."
    threading.Thread(target=_envia, args=(titulo, texto, prio, tags), daemon=True).start()
    return True


def registrar(app):
    @app.post("/aviso")
    def aviso():
        try:
            d = request.get_json(force=True, silent=True) or {}
            avisar(str(d.get("tipo", ""))[:20], str(d.get("pagina", ""))[:120], _origem(str(d.get("ref", ""))[:300], str(d.get("utm", ""))[:60]),
                   re.sub(r"\s+", " ", str(d.get("botao", "")))[:60])
        except Exception:  # noqa: BLE001
            pass
        return "", 204

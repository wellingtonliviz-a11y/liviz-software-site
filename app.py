from urllib.parse import quote
from flask import Flask, Response, abort, render_template, request, url_for
import os
import json
import smtplib
import ssl
from email.message import EmailMessage

import segmentos

app = Flask(__name__)

WHATSAPP_NUMBER = "5511927206740"
CONTACT_EMAIL = "contato@livizsoftware.com.br"
SITE_URL = os.getenv("SITE_URL", "https://www.livizsoftware.com.br").rstrip("/")   # endereço oficial, com www (sitemap e canonical)

# Medição (Render > Environment). Vazio = não carrega. Ver README, "Medição e Google".
TRACKING = {
    "gtm": os.getenv("GTM_ID", "").strip(),                     # GTM-XXXXXXX
    "ga4": os.getenv("GA4_ID", "").strip(),                     # G-XXXXXXXXXX (não repetir o GA4 dentro do GTM)
    "pixel": os.getenv("META_PIXEL_ID", "").strip(),            # número do Pixel da Meta
    "gsc": os.getenv("GOOGLE_SITE_VERIFICATION", "").strip(),   # código da tag de verificação do Search Console
}

# Clientes que usam sistemas da Liviz no dia a dia (telas reais; painéis internos com dados de exemplo).
CLIENTS = [
    {
        "slug": "gaucha-lanches",
        "name": "Gaúcha Lanches",
        "category": "Lanchonete · Cardápio digital personalizado",
        "description": "Cardápio digital com a identidade da Gaúcha, pedidos pelo WhatsApp com adicionais, central de pedidos com comanda impressa e taxa de entrega calculada pelo endereço.",
        "logo": "img/clientes/gaucha-lanches-logo.png", "logo_bg": "#1a0d08",
        "link": "https://gestao.livizsoftware.com.br/c/gaucha-lanches", "link_label": "Ver o cardápio no ar",
        "features": ["Cardápio digital com a marca da casa", "Lanches com adicionais e observações", "Central de pedidos em tempo real",
                     "Comanda na impressora térmica, até pelo celular", "Taxa de entrega calculada pela distância", "Estoque de insumos e fechamento do dia"],
        "gallery": [("img/clientes/gaucha-lanches/tela-01.webp", "Cardápio digital no computador"),
                    ("img/clientes/gaucha-lanches/tela-02.webp", "Lanches com foto, preço e adicionais"),
                    ("img/clientes/gaucha-lanches/tela-03.webp", "No celular do cliente", "m")],
    },
    {
        "slug": "brumas-pizzaria",
        "name": "Bruma's Pizzaria",
        "category": "Pizzaria delivery · Montagem de pizza",
        "description": "Cardápio digital em que o cliente monta a pizza (meio a meio, bordas e adicionais), central de pedidos, comanda pelo celular e taxa de entrega por distância.",
        "logo": "img/clientes/brumas-pizzaria-logo.png", "logo_bg": "#14110e",
        "link": "https://gestao.livizsoftware.com.br/c/brumas-pizzaria", "link_label": "Ver o cardápio no ar",
        "features": ["Monte sua pizza: sabores, meio a meio, bordas", "Cardápio escuro e dourado com a marca", "Central de pedidos e fechamento diário",
                     "Comanda na impressora Bluetooth pelo celular", "Taxa de entrega por distância", "Manual de uso em PDF para a equipe"],
        "gallery": [("img/clientes/brumas-pizzaria/tela-01.webp", "Abertura do cardápio com a marca"),
                    ("img/clientes/brumas-pizzaria/tela-02.webp", "Sabores com ingredientes e preços"),
                    ("img/clientes/brumas-pizzaria/tela-03.webp", "Cardápio no celular", "m"),
                    ("img/clientes/brumas-pizzaria/tela-04.webp", "Painel de pedidos e cardápio", "c")],
    },
    {
        "slug": "brisa-burguers",
        "name": "Brisa Burguer's",
        "category": "Hamburgueria delivery · Cardápio personalizado",
        "description": "Cardápio preto e dourado com o lanche em destaque no topo, combos com pagamento no Pix, pedido direto no WhatsApp e cálculo da taxa de entrega.",
        "logo": "img/clientes/brisa-burguers-logo.png", "logo_bg": "#0b0b0b",
        "link": "https://gestao.livizsoftware.com.br/c/brisa-burguers", "link_label": "Ver o cardápio no ar",
        "features": ["Visual exclusivo com a marca", "Lanches artesanais com fotos inteiras", "Combos com pagamento no Pix",
                     "Pedido pronto no WhatsApp da loja", "Taxa de entrega pelo endereço", "Painel de pedidos e relatórios"],
        "gallery": [("img/clientes/brisa-burguers/tela-01.webp", "Topo com o lanche da casa"),
                    ("img/clientes/brisa-burguers/tela-02.webp", "Lanches e combos"),
                    ("img/clientes/brisa-burguers/tela-03.webp", "No celular", "m")],
    },
    {
        "slug": "consulmed",
        "name": "Consulmed",
        "category": "Faturamento médico · Convênios",
        "description": "Sistema de faturamento para clínicas e médicos: produção, envio aos convênios, glosas e recursos, fechamento mensal por cliente e portal próprio com a marca da Consulmed.",
        "logo": "img/clientes/consulmed-logo.png", "logo_bg": "#ffffff",
        "features": ["Lançamento da produção e importação de planilhas", "Lotes por convênio e previsão de recebimento", "Glosas e recursos com prazos",
                     "Fechamento mensal por clínica e médico", "Portal para clínicas e médicos enviarem documentos", "Acessos por perfil da equipe"],
        "gallery": [("img/clientes/consulmed/tela-01.webp", "Painel do faturamento (dados de exemplo)", "c"),
                    ("img/clientes/consulmed/tela-02.webp", "Portal com a marca da Consulmed")],
    },
    {
        "slug": "am-imoveis",
        "name": "A.M. Imóveis",
        "category": "Imobiliária · Gestão completa e vitrine",
        "description": "Sistema da imobiliária da Amanda Magalhães: CRM de leads, imóveis com fotos, agenda de visitas, locações, contratos em PDF e Word, financiamentos, comissões e vitrine online.",
        "logo": "img/clientes/am-imoveis-logo.png", "logo_bg": "#ffffff",
        "features": ["CRM de leads e funil de vendas", "Imóveis com fotos e ficha em PDF", "Agenda de visitas da equipe",
                     "Locações, recibos e reajustes", "Contratos em PDF e no Word da imobiliária", "Financiamentos, comissões e vitrine pública"],
        "gallery": [("img/clientes/am-imoveis/tela-01.webp", "Painel da imobiliária (dados de exemplo)"),
                    ("img/clientes/am-imoveis/tela-02.webp", "CRM da equipe (dados de exemplo)"),
                    ("img/clientes/am-imoveis/tela-03.webp", "Vitrine de imóveis online"),
                    ("img/clientes/am-imoveis/tela-04.webp", "Vitrine no celular", "m")],
    },
    {
        "slug": "ohana-restaurantes",
        "name": "Ohana Restaurantes",
        "category": "Restaurante e marmitaria · Pedidos do WhatsApp",
        "description": "Sistema sob medida para o Cantinho da Ohana: pedidos que chegam pelo WhatsApp viram comanda organizada, cardápio do dia, entregas por bairro, comanda térmica e fechamento.",
        "logo": "img/clientes/ohana-logo.png", "logo_bg": "#ffffff",
        "features": ["Novo pedido rápido no balcão ou WhatsApp", "Cardápio do dia: marmitex, açaí, pizzas e lanches", "Comanda térmica de 58 mm",
                     "Taxa de entrega por bairro", "Custos, CMV e resultado do mês", "Fechamento diário do caixa"],
        "gallery": [("img/clientes/ohana/tela-01.webp", "Novo pedido (dados de exemplo)"),
                    ("img/clientes/ohana/tela-02.webp", "Cardápio do dia e disponibilidade"),
                    ("img/clientes/ohana/tela-03.webp", "Gestão do negócio (dados de exemplo)")],
    },
]

for _p in CLIENTS:
    _p["client"] = True
ALL_PROJECTS = CLIENTS

# A área médica vem primeiro (foco comercial): a Consulmed abre a lista de clientes.
CLIENTS.sort(key=lambda c: c["slug"] != "consulmed")

# Sistemas prontos (mesmos cartões do catálogo do WhatsApp). Gerado de sistemas.json.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sistemas.json"), encoding="utf-8") as _f:
    SYSTEMS = json.load(_f)
SEGS, SEG_MAP = segmentos.montar(SYSTEMS)   # uma página por modelo (/sistema-de-faturamento-medico...)
SYSTEMS.sort(key=lambda x: (x["cat"] != "saude", x["num"] != "01"))
SYSTEM_CATS = segmentos.CATS


def whatsapp_url(message="Olá! Conheci a Liviz Software pelo site e gostaria de conversar sobre um sistema para o meu negócio."):
    return f"https://wa.me/{WHATSAPP_NUMBER}?text={quote(message)}"


def systems_wa():
    """Modelos prontos com a mensagem de WhatsApp já preenchida para cada um."""
    return [dict(x, whatsapp=whatsapp_url(f"Olá! Vi o {x['full']} no site da Liviz Software e gostaria de saber mais."))
            for x in SYSTEMS]


SAUDE_WA = "Olá! Trabalho com faturamento médico/clínica e quero conhecer o sistema da Liviz Software."


@app.context_processor
def inject_company_data():
    return {
        "whatsapp_url": whatsapp_url(),
        "whatsapp_saude": whatsapp_url(SAUDE_WA),
        "whatsapp_number_display": "(11) 92720-6740",
        "contact_email": CONTACT_EMAIL,
        "site_url": SITE_URL,
        "canonical": SITE_URL + (request.path if request.path != "/" else "/"),
        "tracking": TRACKING,
        "segs": SEGS,
    }


@app.route("/")
def home():
    saude = [x for x in SEGS if x["saude"]]
    return render_template("index.html", clients=CLIENTS, systems=systems_wa(), system_cats=SYSTEM_CATS, saude=saude)


@app.route("/projetos")
def projetos():
    return render_template("projetos.html", clients=CLIENTS, systems=systems_wa(), system_cats=SYSTEM_CATS)


@app.route("/sistemas")
def sistemas():
    return render_template("sistemas.html", systems=systems_wa(), system_cats=SYSTEM_CATS)


@app.route("/projetos/<slug>")
def projeto(slug):
    project_data = next((item for item in ALL_PROJECTS if item["slug"] == slug), None)
    if not project_data:
        abort(404)
    project_whatsapp = whatsapp_url(
        f"Olá! Vi o projeto {project_data['name']} no site da Liviz Software e gostaria de conversar sobre uma solução para o meu negócio."
    )
    return render_template("projeto.html", project=project_data, project_whatsapp=project_whatsapp)


@app.route("/contato", methods=["GET", "POST"])
def contato():
    status = None
    form_data = {"nome": "", "email": "", "telefone": "", "empresa": "", "mensagem": ""}

    if request.method == "POST":
        for field in form_data:
            form_data[field] = request.form.get(field, "").strip()

        # Campo invisível: bots costumam preenchê-lo.
        if request.form.get("website", "").strip():
            return render_template("contato.html", status="success", form_data=form_data)

        if not form_data["nome"] or not form_data["email"] or not form_data["mensagem"]:
            status = "required"
        else:
            smtp_host = os.getenv("SMTP_HOST", "email-ssl.com.br")
            smtp_port = int(os.getenv("SMTP_PORT", "465"))
            smtp_user = os.getenv("SMTP_USER", CONTACT_EMAIL)
            smtp_password = os.getenv("SMTP_PASSWORD", "")

            if not smtp_password:
                app.logger.error("SMTP_PASSWORD não configurada no ambiente.")
                status = "error"
            else:
                try:
                    msg = EmailMessage()
                    msg["Subject"] = f"Novo contato pelo site — {form_data['nome']}"
                    msg["From"] = f"Liviz Software <{smtp_user}>"
                    msg["To"] = CONTACT_EMAIL
                    msg["Reply-To"] = form_data["email"]
                    msg.set_content(
                        "Nova solicitação recebida pelo site da Liviz Software\n\n"
                        f"Nome: {form_data['nome']}\n"
                        f"E-mail: {form_data['email']}\n"
                        f"Telefone: {form_data['telefone'] or 'Não informado'}\n"
                        f"Empresa: {form_data['empresa'] or 'Não informada'}\n\n"
                        f"Mensagem:\n{form_data['mensagem']}\n"
                    )

                    context = ssl.create_default_context()
                    with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context, timeout=20) as server:
                        server.login(smtp_user, smtp_password)
                        server.send_message(msg)
                    status = "success"
                    form_data = {key: "" for key in form_data}
                except Exception:
                    app.logger.exception("Falha ao enviar formulário de contato por SMTP")
                    status = "error"

    return render_template("contato.html", status=status, form_data=form_data)


# ======================================================================= modelos de site (catálogo à parte)
SITE_MODELS = [
    {"slug": "lancamento-imobiliario", "nome": "Lançamento imobiliário", "cat": "Imobiliária e construtora",
     "resumo": "Torre interativa: o cliente toca no andar e vê a planta mobiliada em 3D, as unidades livres e o valor.",
     "destaques": ["Torre com os andares clicáveis", "Planta 3D montada na tela", "Unidades livres e vendidas", "Agendamento de visita com a unidade"],
     "template": "modelos/lancamento.html", "thumb": "modelos/thumb-lancamento.webp"},
    {"slug": "clinica", "nome": "Clínica e consultório", "cat": "Saúde",
     "resumo": "Especialidades, corpo clínico, convênios aceitos e agendamento pelo WhatsApp já com a especialidade escolhida.",
     "destaques": ["Busca de convênio na hora", "Médicos com CRM e especialidade", "Agendamento pelo WhatsApp", "Estrutura pronta para o Google"],
     "template": "modelos/clinica.html", "thumb": "modelos/thumb-clinica.webp"},
    {"slug": "oficina", "nome": "Oficina mecânica", "cat": "Automotivo",
     "resumo": "O cliente toca na parte do carro, escolhe o sintoma e o pedido de orçamento chega pronto no WhatsApp.",
     "destaques": ["Carro interativo com as partes", "Sintoma e provável serviço", "Revisão pela quilometragem", "Leva e traz e garantia"],
     "template": "modelos/oficina.html", "thumb": "modelos/thumb-oficina.webp"},
    {"slug": "odontologia", "nome": "Clínica odontológica", "cat": "Saúde",
     "resumo": "Antes e depois do sorriso arrastando na tela, tratamentos em etapas e agendamento de avaliação.",
     "destaques": ["Antes e depois interativo", "Plano de tratamento em etapas", "Botão de urgência para dor", "Agendamento de avaliação"],
     "template": "modelos/odontologia.html", "thumb": "modelos/thumb-odontologia.webp"},
    {"slug": "pet-shop", "nome": "Pet shop e banho e tosa", "cat": "Pet",
     "resumo": "O tutor monta o banho do pet (porte, pelagem e extras), vê o valor na hora e agenda com a ficha do pet.",
     "destaques": ["Monte o banho com valor na hora", "Ficha do pet com nome e raça", "Táxi dog", "Pacotes mensais"],
     "template": "modelos/pet.html", "thumb": "modelos/thumb-pet.webp"},
    {"slug": "barbearia", "nome": "Barbearia", "cat": "Beleza",
     "resumo": "Agenda de verdade na tela: escolha o barbeiro, o dia e um horário livre; o pedido vai pronto no WhatsApp.",
     "destaques": ["Horários livres e ocupados", "Barbeiros com especialidade", "Cortes com valor e duração", "Plano mensal de cortes"],
     "template": "modelos/barbearia.html", "thumb": "modelos/thumb-barbearia.webp"},
    {"slug": "estetica-automotiva", "nome": "Estética automotiva", "cat": "Automotivo",
     "resumo": "O visitante passa o dedo e lava o carro sujo na tela. Pacotes pelo tamanho do carro e agendamento.",
     "destaques": ["Lave o carro com o dedo", "Pacotes por tamanho do carro", "Polimento, vitrificação e higienização", "Agendamento pelo WhatsApp"],
     "template": "modelos/estetica.html", "thumb": "modelos/thumb-estetica.webp"},
    {"slug": "advocacia", "nome": "Escritório de advocacia", "cat": "Jurídico",
     "resumo": "O cliente responde três perguntas e vê a área do caso, os documentos para levar e se há prazo correndo.",
     "destaques": ["Triagem do caso em 3 perguntas", "Documentos e prazos por situação", "Dentro das regras de publicidade da OAB", "Contato pelo WhatsApp já com o caso"],
     "template": "modelos/advocacia.html", "thumb": "modelos/thumb-advocacia.webp"},
    {"slug": "arquitetura", "nome": "Arquitetura e interiores", "cat": "Arquitetura",
     "resumo": "Planta baixa com o antes e o depois da reforma arrastando na tela, cômodos clicáveis e projetos vindos do Instagram.",
     "destaques": ["Planta antes e depois", "Cômodos com o que mudou", "Projetos do Instagram com filtro", "Prazo do projeto por m²"],
     "template": "modelos/arquitetura.html", "thumb": "modelos/thumb-arquitetura.webp"},
]
SITE_MODEL_MAP = {m["slug"]: m for m in SITE_MODELS}


@app.route("/modelos-de-site")
def modelos_site():
    return render_template("modelos_site.html", modelos=[dict(m, whatsapp=whatsapp_url(
        f"Olá! Vi o modelo de site \"{m['nome']}\" no site da Liviz Software e quero um site assim.")) for m in SITE_MODELS])


@app.route("/modelos-de-site/<slug>")
def modelo_site(slug):
    m = SITE_MODEL_MAP.get(slug)
    if not m:
        abort(404)
    return render_template(m["template"], modelo=m, modelo_whatsapp=whatsapp_url(
        f"Olá! Vi o modelo de site \"{m['nome']}\" no site da Liviz Software e quero um site assim."))


# ======================================================================= páginas por segmento e Google
@app.route("/<slug>")
def segmento(slug):
    seg = SEG_MAP.get(slug)
    if not seg:
        abort(404)
    cliente = next((c for c in CLIENTS if c["slug"] == seg.get("cliente")), None)
    irmaos = [x for x in SEGS if x["cat"] == seg["cat"] and x["slug"] != slug][:3]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}}
                             for q, r in seg.get("faq", [])]} if seg.get("faq") else None
    return render_template("segmento.html", seg=seg, cliente=cliente, irmaos=irmaos, seg_whatsapp=whatsapp_url(seg["wa"]), faq_ld=faq_ld)


@app.route("/privacidade")
def privacidade():
    return render_template("privacidade.html")


@app.route("/robots.txt")
def robots():
    return Response(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    urls = [("/", "1.0"), (url_for("sistemas"), "0.7"), (url_for("projetos"), "0.7"), (url_for("contato"), "0.5"),
            (url_for("privacidade"), "0.2")]
    urls += [(url_for("segmento", slug=x["slug"]), "0.9" if x["saude"] else "0.6") for x in SEGS]
    urls += [(url_for("projeto", slug=c["slug"]), "0.5") for c in CLIENTS]
    urls += [(url_for("modelos_site"), "0.7")]   # as demonstrações (negócios fictícios) ficam fora do Google: noindex
    corpo = "".join(f"<url><loc>{SITE_URL}{u}</loc><priority>{p}</priority></url>" for u, p in urls)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{corpo}</urlset>'
    return Response(xml, mimetype="application/xml")


@app.errorhandler(404)
def nao_encontrado(_e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)

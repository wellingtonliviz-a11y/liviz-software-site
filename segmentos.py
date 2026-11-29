"""Páginas por segmento (uma por modelo pronto), para o Google e para anúncio.

- As da área da saúde têm texto próprio (SAUDE). O Faturamento Médico é a página principal da Liviz.
- As demais são montadas a partir de sistemas.json (texto do catálogo).
- Só escrevemos o que o sistema faz de verdade (conferido no LIVIZ Gestão em 29/11/2026).
"""
import re
import unicodedata

# Grupos do catálogo. "beleza_pet" separa barbearia e hotel pet da área da saúde.
CATS = [("todos", "Todos"), ("saude", "Saúde"), ("alimentacao", "Alimentação"), ("veiculos", "Veículos"),
        ("servicos", "Serviços e locação"), ("beleza_pet", "Beleza e pet")]
CAT_FIX = {"14": "beleza_pet", "25": "beleza_pet"}   # barbearia e hotel pet

# Endereço de cada modelo (o que a pessoa digita no Google). Os demais: sistema-para-<título>.
SLUGS = {"01": "sistema-de-faturamento-medico", "12": "sistema-para-clinica-veterinaria", "13": "sistema-para-clinica-odontologica"}

SAUDE = {
    "01": dict(
        kicker="FATURAMENTO MÉDICO",
        h1="Faturamento médico sem planilha e sem glosa esquecida.",
        title="Sistema de Faturamento Médico: glosas, recursos e fechamento por médico | Liviz Software",
        description=("Sistema de faturamento médico para empresas de faturamento, clínicas e médicos: produção por convênio, "
                     "glosas e recursos com prazo, repasse dos hospitais, fechamento mensal e portal com a sua marca."),
        lead=("Para empresas de faturamento, clínicas e médicos. A produção do mês, os lotes por convênio, as glosas e o "
              "fechamento de cada médico num lugar só, com um portal da sua marca para clínicas e médicos acompanharem."),
        cta="Quero ver o sistema de faturamento",
        wa="Olá! Vi o Sistema de Faturamento Médico no site da Liviz Software e quero agendar uma demonstração.",
        dores=["A produção do mês espalhada em planilhas, e-mails e mensagens",
               "Glosa que ninguém recorreu dentro do prazo",
               "Cirurgia esperando o repasse do hospital há meses, sem ninguém cobrar",
               "Fechamento do mês feito à mão, médico por médico",
               "Clínica e médico ligando para perguntar quanto vão receber"],
        recursos=[("Produção do mês", "Lançamento por convênio, hospital e médico, e importação das planilhas que você já usa."),
                  ("Convênios e tabela TUSS", "Cada convênio com seu prazo de pagamento e os códigos de procedimento."),
                  ("Glosas e recursos", "Cada glosa com o motivo, o valor e o prazo do recurso, para nada vencer esquecido."),
                  ("Repasse dos hospitais", "O que está aguardando repasse, há quantos dias, com alerta para o que está atrasado."),
                  ("Fechamento mensal", "Fechamento por clínica e por médico, com o relatório em PDF pronto para enviar."),
                  ("Pagamento dos médicos", "Extrato de cada médico em PDF, ou todos de uma vez num arquivo só."),
                  ("Portal com a sua marca", "Clínicas e médicos enviam documentos e veem atendimentos, extratos e pagamentos."),
                  ("Acesso por perfil", "Administração, faturista, clínica e médico: cada um vê só o que é dele.")],
        passos=[("Trazemos a sua produção", "Importamos as planilhas atuais e cadastramos convênios, hospitais, clínicas e médicos."),
                ("A equipe lança e acompanha", "Produção, lotes, glosas e repasses num painel só, com o que vence primeiro no topo."),
                ("Clínicas e médicos acompanham", "Pelo portal com a sua marca, sem precisar ligar para perguntar.")],
        seguranca=["Cada usuário entra com o próprio login e vê só o que o perfil permite",
                   "Clínicas e médicos acessam apenas os próprios atendimentos e extratos",
                   "Cópia de segurança diária do banco de dados",
                   "Acesso pelo navegador com conexão segura (HTTPS), sem instalar nada"],
        cliente="consulmed",
        faq=[("Preciso instalar alguma coisa?", "Não. O sistema funciona no navegador, no computador e no celular."),
             ("Consigo trazer as planilhas que eu já uso?", "Sim. A produção pode ser importada de planilhas, e ajudamos na primeira carga."),
             ("O portal fica com a marca da minha empresa?", "Sim. Clínicas e médicos entram num portal com o seu nome e a sua identidade, como faz a Consulmed."),
             ("Serve para clínica que fatura a própria produção?", "Sim. O mesmo sistema atende a empresa de faturamento e a clínica que fatura sozinha.")],
    ),
    "13": dict(
        kicker="CLÍNICA ODONTOLÓGICA",
        h1="Agenda da clínica cheia, sem paciente esquecido.",
        title="Sistema para Clínica Odontológica: agenda por dentista e confirmação de consultas | Liviz Software",
        description="Sistema para clínica odontológica: agenda por dentista, cadastro de pacientes, tratamentos e confirmação de consultas. Online, com a marca da sua clínica.",
        lead="Agenda por dentista, pacientes, tratamentos e confirmação de consultas num sistema online com a marca da sua clínica.",
        cta="Quero ver o sistema da clínica",
        wa="Olá! Vi o Sistema para Clínica Odontológica no site da Liviz Software e quero saber mais.",
    ),
    "12": dict(
        kicker="CLÍNICA VETERINÁRIA",
        h1="Nenhuma vacina vencida passa sem aviso.",
        title="Sistema para Clínica Veterinária: agenda, pacientes e vacinas a vencer | Liviz Software",
        description="Sistema para clínica veterinária: agenda, pacientes e tutores, vacinas a vencer e agendamento pelo site. Online, com a marca da sua clínica.",
        lead="Agenda, pacientes e tutores, vacinas a vencer e agendamento pelo site, num sistema online com a marca da sua clínica.",
        cta="Quero ver o sistema da clínica",
        wa="Olá! Vi o Sistema para Clínica Veterinária no site da Liviz Software e quero saber mais.",
    ),
}


def _slugify(txt):
    txt = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", txt).strip("-")


def _itens(texto):
    """'Agenda, pacientes e tutores, vacinas (A, B).' -> ['Agenda', 'Pacientes e tutores', 'Vacinas (A, B)'].
    Divide só nas vírgulas fora de parênteses; o último item com " e " fica inteiro."""
    partes, cur, nivel = [], "", 0
    for ch in texto.strip().rstrip("."):
        nivel += (ch == "(") - (ch == ")")
        if ch == "," and nivel == 0:
            partes.append(cur); cur = ""
        else:
            cur += ch
    partes.append(cur)
    partes = [p.strip(" .") for p in partes if p.strip(" .")]
    return [p[:1].upper() + p[1:] for p in partes if len(p) > 2]


def montar(systems):
    """Recebe sistemas.json e devolve (lista de segmentos, dict slug -> segmento). Corrige o grupo de cada modelo."""
    segs = []
    for s in systems:
        s["cat"] = CAT_FIX.get(s["num"], s["cat"])
        slug = SLUGS.get(s["num"]) or "sistema-para-" + _slugify(s["title"])
        s["slug"] = slug
        base = dict(num=s["num"], slug=slug, cat=s["cat"], name=s["title"], full=s["full"], image=s["image"],
                    demo=s["link"] if "gestao." in s["link"] else "", text=s["text"], itens=_itens(s["text"]),
                    kicker=s["title"].upper(), h1=s["full"] + ".",
                    title=f"{s['full']} | Liviz Software",
                    description=f"{s['full']}: {s['text']} Online, com a marca do seu negócio. Liviz Software.",
                    lead=s["text"] + " Tudo online, com a marca do seu negócio.",
                    cta="Quero este sistema",
                    wa=f"Olá! Vi o {s['full']} no site da Liviz Software e gostaria de saber mais.",
                    saude=s["cat"] == "saude", rico=False)
        if s["num"] in SAUDE:
            base.update(SAUDE[s["num"]])
            base["rico"] = "recursos" in SAUDE[s["num"]]
        segs.append(base)
    # Saúde primeiro (faturamento médico na frente), depois a ordem do catálogo
    segs.sort(key=lambda x: (not x["saude"], x["num"] != "01"))
    return segs, {x["slug"]: x for x in segs}

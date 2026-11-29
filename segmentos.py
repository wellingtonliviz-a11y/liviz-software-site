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


# Raio-X de marketing (29/11/2026): alimentação contada pela rotina do dono, não pela tecnologia.
# Só o que o LIVIZ Food faz hoje: cardápio, pedido, taxa por distância, central, comanda (térmica/RawBT),
# horário de funcionamento, formas de pagamento, entrega/retirada/comer no local, fechamento do dia, montagem de pizza.
ALIMENTACAO = {
    "03": dict(
        kicker="HAMBURGUERIA",
        h1="Sexta à noite, 40 pedidos e nenhum errado.",
        title="Sistema para Hamburgueria: cardápio digital, pedidos e comanda sem erro | Liviz Software",
        description=("Sistema para hamburgueria: cardápio digital com fotos e adicionais, pedido pronto sem digitar, taxa de entrega "
                     "calculada pela distância, central de pedidos e comanda impressa, até pelo celular. Sem comissão por pedido."),
        lead=("O cliente monta o lanche no seu cardápio digital, a taxa de entrega já sai calculada pela distância e o pedido "
              "chega pronto na central para virar comanda. Ninguém precisa copiar pedido do WhatsApp para o papel."),
        cta="Quero ver na minha hamburgueria",
        wa="Olá! Vi o sistema para hamburgueria no site da Liviz Software e quero ver como fica na minha hamburgueria.",
        dores_h2="O que o pedido anotado à mão custa na sexta à noite.",
        dores=["Pedido copiado do WhatsApp para o papel, com adicional trocado ou esquecido",
               "Cliente pedindo o cardápio e o preço de novo em cada conversa",
               "Taxa de entrega no olho, com prejuízo nas entregas mais longe",
               "Mensagens acumulando sem resposta enquanto a chapa não para",
               "No fim da noite, ninguém sabe ao certo quanto vendeu"],
        recursos_h2="O que muda na noite da sua hamburgueria.",
        recursos=[("Cardápio com foto", "Um link com a sua marca para colocar no Instagram, no WhatsApp e no status."),
                  ("Pedido pronto, sem digitar", "O cliente escolhe o lanche, os adicionais e escreve a observação. Chega tudo certo."),
                  ("Taxa calculada pela distância", "O sistema calcula a entrega pelo endereço do cliente. Sem conta de cabeça."),
                  ("Central de pedidos", "Novo, em preparo, pronto e finalizado numa tela que se atualiza sozinha."),
                  ("Comanda impressa", "Na impressora térmica do balcão ou pelo celular, com o app RawBT no Bluetooth."),
                  ("Aberto ou fechado", "O cardápio mostra o horário e não aceita pedido com a loja fechada."),
                  ("Do jeito que o cliente quer", "Entrega, retirada ou comer no local. Pix, cartão, dinheiro e vale-refeição."),
                  ("Fechamento do dia", "Quanto vendeu, quanto foi de taxa de entrega e o que ainda está em aberto.")],
        passos_h2="Do cardápio no ar à primeira sexta cheia.",
        passos=[("Montamos o seu cardápio", "Lanches, fotos, preços, adicionais, horário e o endereço da loja para a taxa."),
                ("Você divulga o link", "No Instagram, no WhatsApp e no status. O cliente pede sozinho, a qualquer hora em que a loja estiver aberta."),
                ("O pedido vira comanda", "Chega na central, você aceita e imprime. A equipe só faz o lanche.")],
        tour="burger",
        cliente="gaucha-lanches",
        banner_h2="Quer ver a sexta à noite da sua hamburgueria assim?",
        faq=[("Preciso instalar alguma coisa?", "Não. O cardápio abre no celular do cliente e o painel funciona no navegador, no computador ou no celular."),
             ("Tem comissão por pedido?", "Não. Você paga a mensalidade do sistema, e o valor de cada pedido fica todo com você."),
             ("Funciona com a impressora que eu já tenho?", "Funciona com impressora térmica de cupom no computador, e com impressora Bluetooth pelo celular Android usando o app RawBT."),
             ("O cardápio fica com a minha marca?", "Sim. Nome, logo e cores da sua hamburgueria, como fazem a Gaúcha Lanches e a Brisa Burguer's.")],
    ),
    "04": dict(
        kicker="PIZZARIA",
        h1="Meio a meio, borda recheada e o pedido certo na primeira.",
        title="Sistema para Pizzaria: monte sua pizza, pedidos e comanda | Liviz Software",
        description=("Sistema para pizzaria: o cliente monta a pizza no cardápio digital (tamanho, meio a meio, borda e adicionais), "
                     "o preço sai calculado, a taxa de entrega vem pela distância e o pedido vira comanda. Sem comissão por pedido."),
        lead=("O cliente escolhe o tamanho, os sabores, a borda e os adicionais no seu cardápio digital. O preço sai calculado, "
              "a taxa de entrega também, e o pedido chega na central pronto para a comanda."),
        cta="Quero ver na minha pizzaria",
        wa="Olá! Vi o sistema para pizzaria no site da Liviz Software e quero ver como fica na minha pizzaria.",
        dores_h2="O que a pizza anotada à mão custa num sábado cheio.",
        dores=["Meio a meio anotado errado e pizza voltando para o forno",
               "Preço de meio a meio calculado na hora, cada um de um jeito",
               "Borda e adicional esquecidos na comanda",
               "Taxa de entrega no olho, com prejuízo nas entregas mais longe",
               "Fila de mensagens no WhatsApp enquanto o forno está cheio"],
        recursos_h2="O que muda na noite da sua pizzaria.",
        recursos=[("Monte sua pizza", "Tamanho, um ou dois sabores, borda e adicionais, num passo a passo simples para o cliente."),
                  ("Preço sem conta de cabeça", "Cada tamanho com o seu valor e o meio a meio pela média ou pelo sabor mais caro, como você preferir."),
                  ("Taxa calculada pela distância", "O sistema calcula a entrega pelo endereço do cliente."),
                  ("Central de pedidos", "Novo, em preparo, pronto e finalizado numa tela que se atualiza sozinha."),
                  ("Comanda completa", "Sabores, borda e adicionais na comanda, na impressora térmica ou pelo celular com o RawBT."),
                  ("Aberto ou fechado", "O cardápio mostra o horário, inclusive o que passa da meia-noite, e não aceita pedido fora dele."),
                  ("Do jeito que o cliente quer", "Entrega, retirada ou comer no local. Pix, cartão, dinheiro e vale-refeição."),
                  ("Fechamento do dia", "Quanto vendeu, quanto foi de taxa de entrega e o que ainda está em aberto.")],
        passos_h2="Do cardápio no ar ao primeiro sábado cheio.",
        passos=[("Montamos o seu cardápio", "Sabores, tamanhos, bordas, adicionais, horário e o endereço da pizzaria para a taxa."),
                ("Você divulga o link", "No Instagram, no WhatsApp e no status. O cliente monta a pizza sozinho."),
                ("O pedido vira comanda", "Chega na central com os sabores e a borda certos. É só aceitar e imprimir.")],
        tour="pizza",
        cliente="brumas-pizzaria",
        banner_h2="Quer ver o sábado da sua pizzaria assim?",
        faq=[("Preciso instalar alguma coisa?", "Não. O cardápio abre no celular do cliente e o painel funciona no navegador, no computador ou no celular."),
             ("Tem comissão por pedido?", "Não. Você paga a mensalidade do sistema, e o valor de cada pedido fica todo com você."),
             ("Como fica o preço do meio a meio?", "Você escolhe: a média dos dois sabores ou o valor do sabor mais caro. O sistema calcula sozinho."),
             ("Funciona com a impressora que eu já tenho?", "Funciona com impressora térmica de cupom no computador, e com impressora Bluetooth pelo celular Android usando o app RawBT, como faz a Bruma's Pizzaria.")],
    ),
}

# Simulação da rotina (dados de exemplo), mostrada nas páginas com "tour".
TOURS = {
    "burger": dict(titulo="Uma sexta à noite no sistema", passos=[
        ("19:42", "Novo pedido #128", "2 X-Bacon, 1 batata grande · sem cebola no 2º", "Pedido pelo cardápio"),
        ("19:42", "Taxa calculada", "Jardim das Flores · 3,8 km · entrega R$ 7,00", "Pela distância"),
        ("19:43", "Comanda impressa", "Itens, observações, endereço e forma de pagamento", "Impressora do balcão"),
        ("19:58", "Pronto", "Pedido separado para o entregador", "Central de pedidos"),
        ("20:01", "Saiu para entrega", "Total R$ 78,90 · Pix", "Entra no fechamento do dia")]),
    "pizza": dict(titulo="Um sábado à noite no sistema", passos=[
        ("20:05", "Novo pedido #214", "Grande meio a meio: calabresa e quatro queijos · borda catupiry", "Montada pelo cliente"),
        ("20:05", "Preço calculado", "Meio a meio pelo sabor mais caro · borda + R$ 10,00", "Sem conta de cabeça"),
        ("20:05", "Taxa calculada", "Vila Nova · 2,6 km · entrega R$ 6,00", "Pela distância"),
        ("20:06", "Comanda impressa", "Sabores, borda, adicionais e endereço", "Pelo celular, com o RawBT"),
        ("20:31", "Saiu para entrega", "Total R$ 95,00 · cartão na entrega", "Entra no fechamento do dia")]),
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
        extra = SAUDE.get(s["num"]) or ALIMENTACAO.get(s["num"])
        if extra:
            base.update(extra)
            base["rico"] = "recursos" in extra
        if base.get("tour"):
            base["tour_data"] = TOURS[base["tour"]]
        segs.append(base)
    # Saúde primeiro (faturamento médico na frente), depois a ordem do catálogo
    segs.sort(key=lambda x: (not x["saude"], x["num"] != "01"))
    return segs, {x["slug"]: x for x in segs}

"""Pessoas, conversas e mensagens inventadas das duas contas do WhatsApp demo.

O DDD 20 não existe no Brasil: nenhum número daqui pertence a alguém.
"""

import re

UNIT = {"s": 1, "m": 60, "h": 3600, "d": 86400}
PAIR = "@s.whatsapp.net"


def ago(text):
    return sum(int(n) * UNIT[u] for n, u in re.findall(r"(\d+)([smhd])", text))


class Account:
    def __init__(self, name, phone, lid, photo, about, business=""):
        self.me = phone + PAIR
        self.info = {"jid": self.me, "phone": phone, "name": name, "lid": lid + "@lid", "business": bool(business), "businessName": business}
        self.about = about
        self.people = {"eu": {"jid": self.me, "name": "", "push": name, "photo": photo, "about": about}}
        self.chats = []
        self.favorites = []

    def person(self, key, phone, name="", push="", photo="", about="", **extra):
        self.people[key] = {"jid": phone + ("" if "@" in phone else PAIR), "name": name, "push": push or name.split(" ")[0], "photo": photo, "about": about, **extra}

    def chat(self, key, **extra):
        c = {"jid": self.people[key]["jid"], "key": key, "kind": "user", "unread": 0, "msgs": [], **extra}
        self.chats.append(c)
        return Writer(self, c)

    def group(self, jid, name, photo, members, admins=(), **extra):
        c = {"jid": jid + "@g.us", "key": jid, "kind": "group", "name": name, "photo": photo, "members": members, "admins": admins, "unread": 0, "msgs": [], **extra}
        self.chats.append(c)
        return Writer(self, c)


class Writer:
    def __init__(self, account, chat):
        self.a, self.c = account, chat

    def __call__(self, who, when, text="", kind="text", ref=None, **extra):
        m = {"who": who, "ago": ago(when), "text": text, "kind": kind, "ref": ref, **extra}
        self.c["msgs"].append(m)
        return self

    def sys(self, who, when, type, value=None, people=()):
        return self(who, when, kind="system", sys=(type, value, list(people)))


def tag(account, key):
    return "@" + account.people[key]["jid"].split("@")[0]


def personal():
    a = Account("Marina Duarte", "5520900000001", "190000000000001", "p_marina", "Entre um café e outro")
    a.person("rafa", "5520900000101", "Rafael Prado", "Rafa", "p_rafael", "Pedalando por aí")
    a.person("helena", "5520900000102", "Vó Helena", "Helena", "p_helena", "Deus é fiel")
    a.person("otavio", "5520900000103", "Pai", "Otávio Duarte", "p_otavio", "Disponível")
    a.person("bia", "5520900000104", "Bia Fontes", "bia", "p_bia", "se for urgente, liga")
    a.person("caio", "5520900000105", "Caio Lemos", "Caio", "p_caio", "Na trilha, sem sinal")
    a.person("dora", "5520900000106", "Dora Vilar", "Dora", "p_dora", "")
    a.person("enzo", "5520900000107", "", "Enzo M.", "p_enzo", "🎸")
    a.person("yara", "5520900000108", "Yara Campos", "Yara", "p_yara", "bióloga")
    a.person("sofia", "5520900000109", "Sofia Antunes", "Sofia", "p_sofia", "Professora de yoga")
    a.person("igor", "5520900000110", "Igor Salles", "Igor", "p_igor", "")
    a.person("semnome", "5520900000111", "", "", "", "")
    a.person("padaria", "5520900000120", "", "Padaria Trigo Bom", "b_padaria", "Pão quente às 7h e às 16h", business="Padaria Trigo Bom", verified=True)
    a.person("rota", "5520900000121", "", "Rota Entregas", "b_rota", "", business="Rota Entregas")
    a.person("bot", "13135550002@bot", "", "Assistente", "", "")
    a.person("oficial", "0" + PAIR, "WhatsApp", "WhatsApp", "", "")
    for i, n in enumerate(("Aline Porto", "Bruno Teles", "Clara Braga", "Davi Rocha", "Elisa Prates", "Fábio Queiroz", "Gustavo Lins", "Íris Valença", "João Moraes", "Karen Dias")):
        a.person("contato%d" % i, "55209000002%02d" % i, n, n.split(" ")[0], "", "")
    a.biz = {
        "padaria": {"description": "Pães de fermentação natural, bolos e café.", "website": ["https://trigobom.example"], "address": "Rua das Amoras, 45, Vila Nova", "email": "oi@trigobom.example",
                    "category": "Padaria", "hours": [{"day": d, "mode": "specific_hours", "open": 420, "close": 1200} for d in range(6)] + [{"day": 6, "mode": "appointment_only", "open": 0, "close": 0}],
                    "tz": -10800, "maps": "https://maps.example/?q=Rua+das+Amoras+45"},
        "rota": {"description": "Entregas no mesmo dia.", "website": None, "address": "", "email": "", "category": "Transporte", "hours": [{"day": d, "mode": "open_24h", "open": 0, "close": 0} for d in range(7)]},
    }

    w = a.chat("rafa", pin=300, unread=2, fav=1)
    w("eu", "3d2h", "Oi! Conseguiu ver a *bike*?", status=3)
    w("rafa", "3d1h50m", "Vi sim. _Quadro ótimo_, mas o câmbio está ~novo~ gasto")
    w("rafa", "3d1h49m", "O modelo é `TR-900`, olha o que o vendedor mandou:\n```peso: 9,8 kg\naro: 29```")
    w("eu", "3d1h40m", "Fechado então 🚲", status=3, reactions={"rafa": "🔥"})
    w("rafa", "1d5h", kind="call", call={"outcome": "answered", "secs": 754})
    w("eu", "1d4h", kind="call", call={"outcome": "unanswered", "video": True})
    w("rafa", "1d3h", kind="ptt", asset="voz2.ogg")
    w("eu", "1d2h50m", kind="ptt", asset="voz1.ogg", status=4)
    w("rafa", "1d2h", "Achei esse mirante no caminho", kind="image", asset="montanha.jpg", key="mirante", reactions={"eu": "😍"})
    w("eu", "1d1h55m", "Que lugar! Vamos no sábado?", ref="mirante", status=3)
    w("rafa", "1d1h50m", "Bora. Saímos às 6h, pode ser?\n- levar água\n- lanche leve\n- capa de chuva", edited=True, star=True)
    w("eu", "26m", "Pode! Vou ver o pneu hoje ainda", status=3)
    w("rafa", "9m", "Te mando o ponto de encontro")
    w("rafa", "8m", kind="location", loc={"lat": -22.9012, "lon": -45.3077, "name": "Mirante do Vento", "addr": "Estrada do Vento, km 12", "url": ""}, asset="mapa.jpg")

    w = a.group("120363000000000001", "Família Duarte", "g_familia", ["eu", "otavio", "helena", "bia", "caio", "semnome"], ["otavio"], pin=200, unread=4, fav=2,
                about="Almoço de domingo na casa da vó. Quem falta lava a louça.")
    w.sys("otavio", "40d", "group_create", "Família")
    w.sys("otavio", "39d23h", "group_subject", "Família Duarte")
    w.sys("otavio", "39d22h", "group_icon")
    w.sys("otavio", "39d21h", "group_description", "Almoço de domingo na casa da vó.")
    w.sys("otavio", "39d20h", "group_add", people=["helena", "bia"])
    w("helena", "2d6h", "Bom dia, meus amores ☀️🙏", reactions={"eu": "❤️", "otavio": "❤️", "bia": "🥰", "caio": "🙏"})
    w("helena", "2d5h59m", kind="sticker", asset="s_feliz.webp")
    w("bia", "2d3h", "Fotos da praia!", kind="image", asset="praia.jpg", key="album")
    w("bia", "2d2h59m58s", kind="image", asset="plantas.jpg")
    w("bia", "2d2h59m56s", kind="image", asset="cafe.jpg")
    w("bia", "2d2h59m54s", kind="image", asset="cidade.jpg")
    w("bia", "2d2h59m52s", kind="image", asset="cachorro.jpg")
    w("otavio", "2d2h", "Lindas, filha", ref="album")
    w("semnome", "1d8h", "Oi, sou eu, o primo do Caio. Troquei de número")
    w.sys("otavio", "1d7h", "pin")
    w("otavio", "1d6h", "O que vamos fazer no domingo?", kind="poll", poll=(["Churrasco 🍖", "Massa da vó 🍝", "Pedir pizza 🍕"], False), key="enquete",
      votes={"helena": [1], "bia": [1], "caio": [0], "otavio": [0]})
    w("eu", "1d5h", "Voto na massa, sempre", ref="enquete", status=3)
    w("caio", "22h", "Chego %s 13h. %s leva a sobremesa?" % ("umas", tag(a, "eu")), key="convite")
    w("eu", "21h", "Levo o bolo 🎂", kind="image", asset="bolo.jpg", status=3, reactions={"helena": "😋", "bia": "😋", "caio": "👏"})
    w("bia", "3h", "@all confirmem até amanhã, por favor")
    w("helena", "2h50m", kind="ptt", asset="voz3.ogg")
    w("otavio", "2h40m", "https://receitas.example/massa-da-vo\nEssa é a receita", link=("https://receitas.example/massa-da-vo", "Massa fresca da vó", "Quatro ingredientes e uma tarde de domingo.", "cafe.jpg"))
    w("caio", "2h30m", "", kind="revoked")
    w("helena", "31m", "Já separei os ovos 🥚")

    w = a.chat("bia", unread=0)
    w("bia", "4d", "Você viu o vídeo que o Caio mandou?")
    w("bia", "3d23h", "Olha isso", kind="video", asset="barco.mp4", key="video")
    w("eu", "3d22h", "kkkkk não acredito", ref="video", status=3)
    w("bia", "3d21h", kind="ptv", asset="recado.mp4")
    w("eu", "3d20h", kind="gif", asset="danca.mp4", status=3)
    w("bia", "3d19h", kind="sticker", asset="s_pulo.webp")
    w("eu", "3d18h", kind="sticker", asset="s_amor.webp", status=3)
    w("bia", "2d1h", kind="view_once", of="image")
    w("eu", "2d", "Vi! Apaguei daqui", status=3)
    w("bia", "5h", "😂😂😂")
    w("bia", "4h50m", "❤️")
    w("eu", "4h40m", "Te ligo mais tarde", status=2)

    w = a.group("120363000000000002", "Trilha de sábado", "g_trilha", ["eu", "rafa", "caio", "enzo", "yara", "igor", "sofia", "dora"], ["eu", "rafa"], unread=7, mute=-1,
                about="Saída às 6h. Tragam água.", owner="eu")
    w.sys("eu", "20d", "group_create", "Trilha de sábado")
    w.sys("eu", "20d", "group_add", people=["rafa", "caio", "yara", "igor", "sofia", "dora"])
    w.sys("enzo", "19d", "group_join", people=["enzo"])
    w.sys("eu", "19d", "group_promote", people=["rafa"])
    w.sys("eu", "18d23h", "group_demote", people=["yara"])
    w.sys("eu", "18d", "group_restrict", True)
    w.sys("eu", "17d", "group_announce", False)
    w.sys("eu", "16d", "ephemeral", "0")
    w.sys("igor", "15d", "change_number", people=["igor"])
    w.sys("eu", "14d", "group_remove", people=["semnome"])
    w.sys("semnome", "14d", "group_leave", people=["semnome"])
    w("rafa", "6h", "Trilha do Mirante", kind="event", event={"name": "Trilha do Mirante", "desc": "Nível médio, 9 km. Encontro no posto.", "in": 2 * 86400, "for": 5 * 3600, "canceled": False, "place": "Posto da Serra"})
    w("yara", "5h50m", "Vou! Levo o binóculo 🦜")
    w("enzo", "5h40m", "Alguém tem barraca sobrando?")
    w("sofia", "5h30m", "Equipamentos", kind="poll", poll=(["Barraca", "Fogareiro", "Kit de primeiros socorros", "Corda"], True), votes={"yara": [2], "igor": [0, 3], "sofia": [1, 2]})
    w("igor", "5h20m", "Roteiro completo", kind="document", asset="roteiro.pdf", name="Roteiro da trilha.pdf")
    w("igor", "5h19m", kind="document", asset="gastos.csv", name="gastos-divididos.csv")
    w("caio", "5h", kind="live_location", loc={"lat": -22.915, "lon": -45.29})
    w("dora", "4h30m", "Encaminhando do outro grupo: previsão de sol o dia todo", fwd=1)
    w("yara", "4h", "Leiam com calma, vale para todo mundo", fwd=6)

    w = a.chat("helena", unread=1)
    w("helena", "6h", "Filha, me liga quando puder")
    w("helena", "5h", kind="call", call={"outcome": "missed", "phone": True})

    w = a.chat("padaria", unread=1)
    w("eu", "1d2h", "Bom dia! Vocês fazem bolo por encomenda?", status=3)
    w("padaria", "1d1h59m", "Olá, Marina! Fazemos sim 🍞\nEscolha uma opção abaixo.", kind="card", asset="b_padaria.jpg", media_kind="image",
      card={"title": "Encomendas", "footer": "Padaria Trigo Bom", "buttons": [{"text": "Ver cardápio", "url": "https://trigobom.example/cardapio", "kind": "url"}, {"text": "Falar com atendente", "kind": "reply"},
                                                                             {"text": "Ligar", "kind": "call"}, {"text": "Copiar cupom PAO10", "kind": "copy"}, {"text": "Sabores", "kind": "list"}]})
    w("eu", "1d1h58m", "Falar com atendente", status=3)
    w("padaria", "50m", "Seu bolo de cenoura fica pronto às 15h. Total: *R$ 68,00*")

    w = a.chat("rota")
    w("rota", "7h", "Seu pedido *#48213* saiu para entrega.\nAcompanhe: https://rota.example/r/48213", link=("https://rota.example/r/48213", "Pedido 48213", "Saiu para entrega", "b_rota.jpg"))
    w("rota", "6h30m", "Código de entrega", kind="card", card={"title": "Código de entrega: 4821", "buttons": [{"text": "Copiar código", "kind": "copy"}]})

    w = a.chat("dora", ephemeral=86400)
    w.sys("dora", "3d", "ephemeral", "86400")
    w.sys("dora", "2d23h", "security_code", people=["dora"])
    w("dora", "3h", "Essa conversa some em 24 horas 👻", expires=21 * 3600)
    w("eu", "2h", "Perfeito, então posso falar do presente", status=3, expires=22 * 3600)
    w("dora", "23h58m", "Primeira ideia: um violão usado", expires=95)

    w = a.chat("enzo", unread=1)
    w("enzo", "12h", "Oi, peguei seu número no grupo da trilha. Tudo bem?")

    w = a.chat("caio")
    w("caio", "2d", "Contato da oficina", kind="contact", contacts=[{"name": "Oficina do Tonho", "phones": [{"number": "+55 20 90000-0301", "wa": "5520900000301"}]}])
    w("caio", "1d23h", "", kind="contact", contacts=[{"name": "Aline Porto", "phones": [{"number": "+55 20 90000-0200", "wa": "5520900000200"}]}, {"name": "Guia local", "phones": [{"number": "+55 20 3000-0000"}]}])
    w("eu", "1d22h", "Valeu!", status=1)
    w("eu", "1d21h", "Mensagem que não saiu", status=-1)
    w("caio", "1d20h", kind="audio", asset="musica.mp3")

    w = a.chat("yara")
    w("yara", "3d", kind="placeholder")
    w("yara", "2d23h", kind="unsupported")
    w("yara", "2d22h", "Entra no grupo de aves!", kind="invite", invite={"group": "Observadores de aves", "jid": "120363000000000077@g.us", "code": "EXEMPLO123"}, asset="g_trilha.jpg")
    w("eu", "2d21h", "Entro sim 🐦", status=3)

    w = a.chat("sofia", archived=True)
    w("sofia", "9d", "A aula de quinta mudou para as 19h")
    w("eu", "9d", "Combinado, obrigada!", status=3)

    w = a.chat("igor", mute=8 * 3600, archived=False, marked=True, unread=1)
    w("igor", "3d", kind="call", call={"outcome": "rejected", "video": True})
    w("igor", "2d23h", kind="call", call={"outcome": "elsewhere", "secs": 95})
    w("eu", "2d22h", "Me chama por texto, estou em reunião", status=3)

    w = a.group("120363000000000003", "Avisos do Condomínio", "", ["eu", "otavio", "contato1", "contato2"], ["otavio"], ro="admins", unread=1, announce=True, about="Somente administradores enviam.")
    w("otavio", "8h", "Manutenção do elevador amanhã, das 9h às 12h.")

    w = a.group("120363000000000004", "Amigo Secreto 2025", "", ["bia", "caio", "dora"], ["dora"], ro="left", archived=True)
    w("dora", "300d", "Obrigada a todos, foi lindo! 🎁")
    w.sys("eu", "299d", "group_leave", people=["eu"])

    w = a.chat("semnome", ro="cant")
    w("semnome", "35d", "Esse número vai mudar")

    w = a.chat("oficial", kind="official", ro="official")
    w("oficial", "12d", "Novidade: agora você organiza as conversas em listas.")

    w = a.chat("bot")
    w("eu", "5d", "Quantos gramas tem uma xícara de farinha?", status=3)
    w("bot", "5d", "Cerca de *120 g*.\n\n1. Meça sem compactar\n2. Nivele com uma faca")

    w = a.chat("eu", kind="self")
    w("eu", "2d", "Lista: ração, lâmpada, presente da Dora", status=3, star=True)
    w("eu", "1d", "https://trigobom.example/cardapio", status=3)
    a.favorites = ["s_feliz.webp", "s_tchau.webp"]
    a.older = {"rafa": 2, "120363000000000001": 2}
    return a


def work():
    a = Account("Marina", "5520900000002", "190000000000002", "g_projeto", "Atendimento de segunda a sexta, das 9h às 18h", business="Estúdio Lume")
    a.person("livia", "5520900000401", "Lívia Torres", "Lívia", "p_livia", "Gerente de projetos")
    a.person("nando", "5520900000402", "Nando Alvim", "Nando", "p_nando", "Obra e reforma")
    a.person("paula", "5520900000403", "Paula Freire (cliente)", "Paula", "p_paula", "")
    a.person("tiago", "5520900000404", "Tiago Moura", "Tiago", "p_tiago", "Desenvolvedor")
    a.person("lead", "5520900000405", "", "Carla", "", "")
    a.person("rota", "5520900000121", "", "Rota Entregas", "b_rota", "", business="Rota Entregas")
    for i, n in enumerate(("Marcenaria Pinho", "Gráfica Traço", "Contadora Regina", "Vidraçaria Luz")):
        a.person("contato%d" % i, "55209000005%02d" % i, n, n.split(" ")[0], "", "")
    a.biz = {"rota": {"description": "Entregas no mesmo dia.", "website": None, "address": "", "email": "", "category": "Transporte", "hours": []}}

    w = a.group("120363000000000101", "Projeto Casa Lume", "g_projeto", ["eu", "livia", "nando", "tiago", "paula"], ["livia", "eu"], pin=100, unread=3, about="Entrega em 30 dias.")
    w.sys("livia", "12d", "group_create", "Projeto Casa Lume")
    w("livia", "5h", "Bom dia! Quadro atualizado depois da reunião", kind="image", asset="quadro.jpg", key="quadro")
    w("nando", "4h50m", "O gesso termina na quinta 👷", ref="quadro")
    w("paula", "4h", "Podemos trocar a cor da sala?")
    w("eu", "3h30m", "Podemos sim, Paula. %s, ajusta o cronograma?" % tag(a, "livia"), status=2)
    w("livia", "20m", "%s feito! Ganhamos dois dias de folga" % tag(a, "eu"))
    w("tiago", "15m", kind="ptt", asset="voz1.ogg")
    w("paula", "12m", "Amei 😍")

    w = a.chat("paula", unread=1)
    w("paula", "1d", "Oi, Marina! Recebeu o orçamento assinado?")
    w("eu", "23h", "Segue a versão final", kind="document", asset="roteiro.pdf", name="Orçamento final.pdf", status=3)
    w("paula", "14m", "Recebi, obrigada! Quando começa a pintura?")

    w = a.chat("tiago")
    w("tiago", "2d", "O site novo está em https://casalume.example", link=("https://casalume.example", "Estúdio Lume", "Projetos de interiores", ""))
    w("eu", "1d20h", "Ficou lindo!", status=3, reactions={"tiago": "🙌"})

    w = a.chat("lead", unread=2)
    w("lead", "40m", "Olá! Vi o trabalho de vocês e queria um orçamento")
    w("lead", "39m", kind="image", asset="plantas.jpg")

    w = a.chat("nando", mute=-1)
    w("nando", "3d", "Lista de materiais atualizada", kind="document", asset="gastos.csv", name="materiais.csv")

    w = a.chat("rota")
    w("rota", "4d", "Coleta agendada para amanhã, das 8h às 10h.")
    a.older = {}
    return a


BUILD = {"personal": personal, "work": work}

FILLER = ["Combinado então", "Vou verificar e te aviso", "Pode ser na terça?", "Mandei por e-mail", "Kkkk boa", "Já estou saindo", "Obrigada pela ajuda ontem", "Tem um minuto?",
          "Achei a chave na gaveta", "O mercado fecha às 20h", "Chegou a encomenda", "Vou levar o guarda-chuva", "Gostei da segunda opção", "Passa aqui depois do almoço",
          "A reunião mudou de sala", "Esqueci o carregador", "Que dia bonito hoje", "Me lembra amanhã, por favor", "O número do pedido é %d", "Faltam %d dias"]
FIRST = ["Ana", "Breno", "Cecília", "Danilo", "Eva", "Felipe", "Glória", "Heitor", "Inês", "Júlio", "Lara", "Mário", "Nina", "Olavo", "Pilar", "Raul", "Selma", "Túlio", "Vera", "Zeca"]
LAST = ["Amaral", "Barreto", "Cardim", "Dantas", "Esteves", "Farias", "Godoy", "Hering", "Ibarra", "Junqueira", "Leal", "Macedo", "Nogueira", "Otero", "Peixoto", "Quintela", "Rangel", "Serrano", "Tavares", "Uchoa"]

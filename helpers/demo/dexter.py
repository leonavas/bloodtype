"""Elenco `dexter`: as contas do demo no universo da série, uma homenagem de fã. BLOODY_DEMO_CAST=dexter.

Os números 555-01xx são reservados para ficção.
"""

from wa_data import Account, ago, tag

CDN = "https://ca.slack-edge.com/bloody-demo/dexter/"
ME = "U0ME"


def people(a, *rows):
    for key, phone, name, push, photo, about, extra in rows:
        a.person(key, "130555501" + phone, name, push, "dexter/" + photo if photo else "", about, **extra)


def personal():
    a = Account("Dexter Morgan", "13055550101", "190000000000101", "dexter/p_dexter", "Tonight's the night")
    people(a,
           ("deb", "02", "Deb", "Debra Morgan", "p_deb", "Homicide. Yes, really.", {}),
           ("rita", "03", "Rita", "Rita", "p_rita", "Home by six", {}),
           ("astor", "04", "Astor", "Astor", "p_astor", "", {}),
           ("cody", "05", "Cody", "Cody", "p_cody", "", {}),
           ("harry", "06", "Harry", "Harry Morgan", "p_harry", "Remember the Code", {}),
           ("angel", "07", "Angel Batista", "Angel", "p_angel", "Salsa and justice", {}),
           ("lila", "08", "", "Lila", "p_lila", "Fire is misunderstood", {}),
           ("brian", "09", "", "B.", "p_brian", "", {}),
           ("donut", "20", "", "Rosa's Donuts", "b_donut", "Fresh at 6 AM", {"business": "Rosa's Donuts", "verified": True}),
           ("marine", "21", "", "Bay Harbor Marine Supply", "b_marine", "Rope, wrap and bags", {"business": "Bay Harbor Marine Supply", "verified": True}))
    a.biz = {k: {"description": d, "website": None, "address": "Miami, FL", "email": "", "category": c, "hours": [{"day": n, "mode": "open_24h", "open": 0, "close": 0} for n in range(7)]}
             for k, d, c in (("donut", "A dozen fixes everything.", "Bakery"), ("marine", "Everything for a spotless boat.", "Marine supply"))}

    w = a.chat("deb", pin=300, unread=2, fav=1)
    w("deb", "1d3h", "Steak at your place tonight?")
    w("eu", "1d2h", "Can't. Working late", status=3)
    w("deb", "1d1h", "You're a lab geek. What the f*** is \"late\" for a lab geek", reactions={"eu": "😬"})
    w("eu", "5h", "Blood never sleeps", status=3)
    w("deb", "12m", "Where are you?? Crime scene. Marina. NOW")
    w("deb", "11m", "And bring donuts 🍩")

    w = a.group("120363000000000201", "Morgan Family", "dexter/g_family", ["eu", "deb", "rita", "astor", "cody"], ["rita", "eu"], pin=200, unread=3, fav=2, about="Dinner at six. Dexter, that means you.")
    w.sys("rita", "90d", "group_create", "Morgan Family")
    w("rita", "5h", "Boat day on Sunday? ☀️", kind="image", asset="dexter/boat.jpg", key="boat", reactions={"cody": "🎉", "astor": "🙄"})
    w("cody", "4h50m", "Can I drive this time??", ref="boat")
    w("astor", "4h20m", "He almost hit a manatee")
    w("eu", "3h30m", "Sunday works. %s, I just need to clean the boat first" % tag(a, "rita"), status=3)
    w("deb", "28m", "%s who the hell cleans a boat TWICE a week" % tag(a, "eu"))
    w("rita", "24m", kind="ptt", asset="voz1.ogg")
    w("astor", "21m", "He irons the trash bags 😂")

    w = a.chat("harry", ephemeral=86400)
    w.sys("harry", "3d", "ephemeral", "86400")
    w("harry", "4h", "What's the first rule?", expires=20 * 3600)
    w("eu", "3h50m", "Don't get caught", status=3, expires=20 * 3600)
    w("harry", "3h40m", "And the blood slides?", expires=20 * 3600)
    w("eu", "3h30m", "What blood slides? 😇", status=3, expires=20 * 3600)
    w("harry", "3h20m", "Good boy.", expires=20 * 3600)

    w = a.chat("marine", unread=1)
    w("eu", "1d5h", "Hi! Do you have the heavy-duty plastic wrap?", status=3)
    w("marine", "1d4h", "Again? 😄 For you, always. How many rolls?")
    w("eu", "1d4h", "Twelve. I'm painting a room", status=3)
    w("marine", "46m", "Ready for pickup: *12 rolls of plastic wrap*, 40 trash bags. Total $86.40")

    w = a.chat("angel")
    w("angel", "7h", "Dominoes on Friday, socio. Bring the rum 🥃")
    w("eu", "6h40m", "I'll bring ice too", status=3)

    w = a.chat("brian", unread=1)
    w("brian", "2h10m", "Missed me, little brother? 🧊")

    w = a.chat("lila")
    w("lila", "2d", "You can't hide who you are from me")
    w("eu", "1d22h", "I hide it from everyone. It's fine", status=3)

    w = a.chat("donut")
    w("eu", "8h", "A dozen, the usual", status=3)
    w("donut", "7h50m", "On the counter in 10 minutes, Dexter 🍩", kind="image", asset="dexter/donuts.jpg")
    a.favorites = ["s_feliz.webp", "s_tchau.webp"]
    a.older = {}
    return a


def work():
    a = Account("Kyle Butler", "13055550199", "190000000000199", "dexter/g_build", "Not my real name")
    people(a, ("arthur", "30", "Arthur Mitchell", "Arthur", "p_arthur", "Deacon. Builder. Family man.", {}), ("sally", "31", "Sally", "Sally", "p_rita", "", {}))
    a.biz = {}
    w = a.group("120363000000000301", "Four Walls One Heart", "dexter/g_build", ["eu", "arthur", "sally"], ["arthur"], about="We build homes.")
    w.sys("arthur", "20d", "group_create", "Four Walls One Heart")
    w("arthur", "1d", "Saturday build, 7 AM sharp. Hammers are on me 🔨")
    w("eu", "23h", "I'll be there", status=3)
    w = a.chat("arthur", unread=1)
    w("eu", "1d2h", "Great sermon, Arthur", status=3)
    w("arthur", "35m", "Hello, Kyle Butler. Or should I say something else?")
    a.older = {}
    return a


BUILD = {"personal": personal, "work": work}


def person(id, handle, name, title, photo, **profile):
    url = CDN + photo + ".jpg"
    bot = "bot_id" in profile
    return {"id": id, "name": handle, **({"is_bot": True} if bot else {}), "profile": {"display_name": name, "real_name": name, "title": title, "image_72": url, "image_192": url, "image_512": url, **profile},
            "tz_label": "Eastern Standard Time", "tz_offset": -18000}


def channel(id, name, members, topic="", **extra):
    return {"id": id, "name": name, "is_channel": True, "is_member": True, "num_members": members, "topic": {"value": topic}, **extra}


def picture(id, user, name, title, now):
    url = CDN + name
    return {"id": id, "name": title, "title": title, "mimetype": "image/jpeg", "filetype": "jpg", "pretty_type": "JPEG", "size": 182113, "user": user, "created": now, "timestamp": now, "url_private": url, "permalink": url,
            "thumb_720": url, "thumb_720_w": 960, "thumb_720_h": 600, "thumb_360": url, "thumb_360_w": 480, "thumb_360_h": 300}


def reaction(name, *users):
    return {"name": name, "users": list(users), "count": len(users)}


def rich(*els):
    return [{"type": "rich_text", "elements": list(els)}]


def run(text, **style):
    return {"type": "text", "text": text, **({"style": style} if style else {})}


def words(*els):
    return {"type": "rich_text_section", "elements": list(els)}


def sections(prefix, *middle):
    kinds = [("STARS", "stars")] * bool(middle) + [("CHAN", "channels"), ("DMS", "direct_messages")]
    out = [{"channel_section_id": prefix + k, "type": t, "name": "", "channel_ids_page": {"channel_ids": []}} for k, t in kinds]
    out[1:1] = middle
    for a, b in zip(out, out[1:] + [{}]):
        a["next_channel_section_id"] = b.get("channel_section_id", "")
    return out


def metro(now, ts):
    deb, angel, maria, vince, doakes, quinn, camilla = "U0PRIYA", "U0DIEGO", "U0SAM", "U0LENA", "U0TOMAS", "U0NOAH", "U0HANA"
    marina = picture("F0SPATTER", angel, "spatter.jpg", "marina-wall-3.jpg", now - 17000)
    history = {
        "C0GENERAL": [{"user": maria, "ts": ts("1d3h"), "text": "Press conference at 4. Nobody talks to the press but me."}, {"user": camilla, "ts": ts("40m"), "text": "<!here> key lime pie in the records room :pie:"}],
        "C0ENG": [
            {"user": vince, "ts": ts("1d2h"), "text": "Luminol is back in stock. You're welcome :sparkles:"},
            {"user": angel, "ts": ts("4h40m"), "text": "New one at the marina. Can you read this wall before noon?", "files": [marina], "reactions": [reaction("drop_of_blood", vince, deb, quinn), reaction("nauseated_face", quinn)]},
            {"user": ME, "ts": ts("2h20m"), "text": "One blow, left-handed", "blocks": rich(
                words(run("Easy. The "), run("angle", code=True), run(" says "), run("one blow", bold=True), run(", left-handed:")),
                {"type": "rich_text_preformatted", "elements": [run("angle = asin(width / length)   # 27°\nstrikes = 1")]},
                words(run("Report goes to "), {"type": "channel", "channel_id": "C0RELEASES"}, run(" after lunch.")))},
            {"user": vince, "ts": ts("2h10m"), "text": "Most beautiful arterial spray I've seen all week :heart_eyes:", "reactions": [reaction("face_with_raised_eyebrow", deb, angel, maria), reaction("drop_of_blood", ME)]},
            {"user": "U0SHIP", "ts": ts("1h20m"), "text": "", "attachments": [{"color": "#e8262a", "pretext": "Lab results are in", "title": "Case 0482 · Marina", "title_link": "https://cases.miamimetro.example/0482", "text": "No prints, no DNA. The scene is spotless.",
                                                                               "fields": [{"title": "Suspects", "value": "0", "short": True}, {"title": "Donuts left", "value": "2", "short": True}], "footer": "CaseBot", "ts": now - 4800}]},
            {"user": doakes, "ts": ts("9m"), "text": "<@U0ME> a spotless scene, and you're smiling. I'm watching you, Morgan.", "reactions": [reaction("eyes", ME)]}],
        "C0RANDOM": [{"user": ME, "ts": ts("8h"), "text": "Donuts in the break room :doughnut:"}, {"user": deb, "ts": ts("7h50m"), "text": "You're my favorite brother"}, {"user": quinn, "ts": ts("55m"), "text": "Who took the last glazed one?"}],
        "C0DESIGN": [{"user": vince, "ts": ts("2d"), "text": "Reminder: the blood bags in the fridge are *not* juice."}, {"user": camilla, "ts": ts("1d20h"), "text": "Again, Vince?"}],
        "C0LAUNCH": [{"user": angel, "ts": ts("1d1h"), "text": "Divers found more bags. Same knots, same tape."}, {"user": maria, "ts": ts("3h"), "text": "I want a name for this one before the papers pick it."}],
        "C0RELEASES": [{"user": "U0SHIP", "ts": ts("2d4h"), "text": "Case 0479 closed by <@U0PRIYA> :tada:"}],
        "G0LEADS": [{"user": maria, "ts": ts("1d6h"), "text": "Bay Harbor task force meets at nine."}],
        "C0ALERTS": [{"user": "U0WATCH", "ts": ts("6m"), "text": "", "attachments": [{"color": "danger", "title": "10-54 at Coral Cove Marina", "text": "Units respond. Bring forensics.", "footer": "Dispatch"}]}],
        "D0PRIYA": [{"user": deb, "ts": ts("1d2h"), "text": "Did you finish my report?"}, {"user": ME, "ts": ts("1d1h"), "text": "It's on your desk, with the blood type"}, {"user": deb, "ts": ts("14m"), "text": "I love you, you weirdo :heart:"}],
        "D0SAM": [{"user": maria, "ts": ts("7m"), "text": "Dexter, my office. Bring the marina file."}],
        "D0DIEGO": [{"user": angel, "ts": ts("1d4h"), "text": "You bowling on Thursday?"}, {"user": ME, "ts": ts("1d3h"), "text": "Wouldn't miss it"}],
        "D0LENA": [{"user": vince, "ts": ts("16m"), "text": "Want to see something disgusting?"}],
        "D0ME": [{"user": ME, "ts": ts("3d"), "text": "Buy: gloves, wrap, milk"}],
    }
    return {
        "id": "T0DEMO", "name": "Miami Metro", "domain": "miamimetro", "icon": CDN + "t_metro.jpg",
        "users": [person(ME, "dexter", "Dexter Morgan", "Blood Spatter Analyst", "p_dexter", status_emoji=":microscope:", status_text="In the lab"),
                  person(deb, "debra", "Debra Morgan", "Detective", "p_deb"), person(angel, "angel", "Angel Batista", "Detective Sergeant", "p_angel"),
                  person(maria, "maria", "María LaGuerta", "Lieutenant", "p_laguerta"), person(vince, "vince", "Vince Masuka", "Lead Forensics", "p_masuka"),
                  person(doakes, "doakes", "James Doakes", "Sergeant", "p_doakes", status_emoji=":eyes:", status_text="Watching"), person(quinn, "quinn", "Joey Quinn", "Detective", "p_quinn"),
                  person(camilla, "camilla", "Camilla Figg", "Records", "p_camilla"), person("U0SHIP", "casebot", "CaseBot", "", "u_case", bot_id="B0SHIP"), person("U0WATCH", "dispatch", "Dispatch", "", "u_dispatch", bot_id="B0WATCH"),
                  person("USLACKBOT", "slackbot", "Slackbot", "", "u_case")],
        "convs": [channel("C0GENERAL", "general", 48, "Miami Metro Homicide", is_general=True), channel("C0ENG", "blood-spatter", 8, "Ask Dexter. He likes it too much"), channel("C0RANDOM", "donuts", 45, "Whoever finishes the box buys the next"),
                  channel("C0DESIGN", "forensics", 9), channel("C0LAUNCH", "bay-harbor", 14, "Everything about the bags"), channel("C0RELEASES", "case-closed", 30), channel("G0LEADS", "task-force", 5, is_private=True), channel("C0ALERTS", "dispatch", 60)]
        + [{"id": "D0" + u[2:], "is_im": True, "user": u} for u in (deb, angel, maria, vince, ME)],
        "open": ["D0PRIYA", "D0DIEGO", "D0SAM", "D0LENA", "D0ME"],
        "sections": sections("L0", {"channel_section_id": "L0PROJ", "type": "standard", "name": "Open cases", "emoji": "drop_of_blood", "channel_ids_page": {"channel_ids": ["C0LAUNCH", "C0RELEASES"]}}),
        "history": history, "replies": {}, "threads": [], "custom": {}, "files": [marina],
        "counts": {"C0GENERAL": {"unread": True, "mentions": 1, "last_read": ts("1d3h")}, "C0ENG": {"unread": True, "mentions": 1, "last_read": ts("1h20m")}, "C0RANDOM": {"unread": True, "mentions": 0, "last_read": ts("7h50m")},
                   "C0ALERTS": {"unread": True, "mentions": 0, "last_read": ts("5d")}, "D0PRIYA": {"unread": True, "mentions": 1, "last_read": ts("1d1h")}, "D0SAM": {"unread": True, "mentions": 1, "last_read": ts("5d")}, "D0LENA": {"unread": True, "mentions": 1, "last_read": ts("5d")}},
        "stars": [{"type": "channel", "channel": "C0ENG"}], "vips": [], "active": [deb, maria, vince, doakes, ME],
    }


def bowling(now, ts):
    return {
        "id": "T0SIDE", "name": "Bowl Till You Bleed", "domain": "bowltillyoubleed", "icon": CDN + "t_bowl.jpg",
        "users": [person(ME, "dexter", "Dexter Morgan", "Strike analyst", "p_dexter"), person("U0KAI", "angel", "Angel Batista", "Captain", "p_angel"), person("U0ROSA", "vince", "Vince Masuka", "Shirts", "p_masuka")],
        "convs": [channel("C1GENERAL", "general", 6, "Thursdays, lane 9", is_general=True), channel("C1IDEAS", "team-shirts", 6), {"id": "D1KAI", "is_im": True, "user": "U0KAI"}], "open": ["D1KAI"], "sections": sections("L1"),
        "history": {"C1GENERAL": [{"user": "U0KAI", "ts": ts("1d7h"), "text": "Lane 9 on Thursday. Dexter, you're on spares :bowling:"}], "C1IDEAS": [{"user": "U0ROSA", "ts": ts("1h5m"), "text": "New shirts are in. More blood on the logo, as requested :bowling:"}],
                    "D1KAI": [{"user": "U0KAI", "ts": ts("2d"), "text": "Nice strike, socio"}]},
        "replies": {}, "threads": [], "custom": {}, "files": [], "stars": [], "vips": [], "active": ["U0KAI", ME],
        "counts": {"C1IDEAS": {"unread": True, "mentions": 0, "last_read": ts("5d")}},
    }


def slack(team, now):
    count = [0]
    seen = {}

    def ts(when):
        if when not in seen:
            count[0] += 1
            seen[when] = "%d.%06d" % (now - ago(when), 700000 + count[0])
        return seen[when]
    d = (metro if team == "T0DEMO" else bowling)(now, ts)
    d.update(saved=[], pins={}, directory=[], snoozed={}, live=None, assets={}, bytes={}, full={}, scheduled=[], usergroups={}, managers={}, thread_read={}, prefs={}, activity_read=set(), commands=[], invites=[])
    for u in d["users"]:
        u["team_id"] = team
        u["profile"]["email"] = u["name"] + "@" + d["domain"] + ".example"
    return d

"""O que o Demo.js não tem: volume, Block Kit completo, arquivos, avisos, apps. Tudo inventado."""

from urllib.parse import quote

from wa_data import FIRST, LAST, ago

CDN = "https://ca.slack-edge.com/bloody-demo/"
ME = "U0ME"


def text(t, kind="mrkdwn"):
    return {"type": kind, "text": t}


def plain(t):
    return {**text(t, "plain_text"), "emoji": True}


def option(label, value, description=None):
    o = {"text": plain(label), "value": value}
    if description:
        o["description"] = plain(description)
    return o


OPTIONS = [option("Staging", "staging", "Safe to break"), option("Production", "production", "Needs two approvals"), option("Preview", "preview")]


def rich(*elements):
    return {"type": "rich_text", "block_id": "rt", "elements": list(elements)}


def section(*els):
    return {"type": "rich_text_section", "elements": list(els)}


def run(t, **style):
    return {"type": "text", "text": t, **({"style": style} if style else {})}


def bullets(style, items, indent=0, offset=0):
    return {"type": "rich_text_list", "style": style, "indent": indent, **({"offset": offset} if offset else {}), "elements": [section(run(i)) for i in items]}


def block_messages(now, ts):
    app = {"user": "U0SHIP", "bot_id": "B0SHIP", "app_id": "A0SHIP", "bot_profile": {"id": "B0SHIP", "app_id": "A0SHIP", "name": "Shipyard", "icons": {"image_72": CDN + "shipyard.png"}}}
    controls = {
        "Buttons": [{"type": "button", "action_id": "approve", "text": plain("Approve"), "style": "primary", "value": "yes"},
                    {"type": "button", "action_id": "reject", "text": plain("Reject"), "style": "danger", "value": "no",
                     "confirm": {"title": plain("Reject this release?"), "text": text("The team is told *right away*."), "confirm": plain("Reject"), "deny": plain("Keep"), "style": "danger"}},
                    {"type": "button", "action_id": "open_modal", "text": plain("Open form"), "value": "form"},
                    {"type": "button", "action_id": "only_me", "text": plain("Tell only me"), "value": "me"},
                    {"type": "button", "action_id": "link", "text": plain("Open docs"), "url": "https://docs.acme.example"},
                    {"type": "workflow_button", "action_id": "workflow", "text": plain("Run workflow"), "workflow": {"trigger": {"url": "https://workflows.acme.example/run"}}},
                    {"type": "overflow", "action_id": "more", "options": [option("Edit", "edit"), option("Archive", "archive"), {**option("History", "history"), "url": "https://docs.acme.example/history"}]}],
        "Selects": [{"type": "static_select", "action_id": "env", "placeholder": plain("Environment"), "options": OPTIONS, "initial_option": OPTIONS[0]},
                    {"type": "static_select", "action_id": "grouped", "placeholder": plain("Region"), "option_groups": [{"label": plain("Europe"), "options": [option("Lisbon", "lis"), option("Berlin", "ber")]}, {"label": plain("Americas"), "options": [option("Recife", "rec")]}]},
                    {"type": "users_select", "action_id": "owner", "placeholder": plain("Owner"), "initial_user": "U0PRIYA"},
                    {"type": "conversations_select", "action_id": "where", "placeholder": plain("Conversation")},
                    {"type": "channels_select", "action_id": "channel", "placeholder": plain("Channel"), "initial_channel": "C0RELEASES"},
                    {"type": "external_select", "action_id": "ticket", "placeholder": plain("Find a ticket"), "min_query_length": 2}],
        "Multiple": [{"type": "multi_static_select", "action_id": "m_env", "placeholder": plain("Environments"), "options": OPTIONS},
                     {"type": "multi_users_select", "action_id": "m_users", "placeholder": plain("Reviewers"), "initial_users": ["U0DIEGO", "U0LENA"]},
                     {"type": "multi_conversations_select", "action_id": "m_conv", "placeholder": plain("Conversations")},
                     {"type": "multi_channels_select", "action_id": "m_chan", "placeholder": plain("Channels")},
                     {"type": "multi_external_select", "action_id": "m_ext", "placeholder": plain("Tickets")}],
        "Dates and choices": [{"type": "datepicker", "action_id": "day", "initial_date": "2027-01-15", "placeholder": plain("Date")},
                              {"type": "timepicker", "action_id": "hour", "initial_time": "09:30", "placeholder": plain("Time")},
                              {"type": "datetimepicker", "action_id": "moment", "initial_date_time": now + 86400},
                              {"type": "checkboxes", "action_id": "checks", "options": OPTIONS, "initial_options": [OPTIONS[1]]},
                              {"type": "radio_buttons", "action_id": "radio", "options": OPTIONS, "initial_option": OPTIONS[2]}],
    }
    out = [{**app, "ts": ts("3h50m"), "text": name, "blocks": [{"type": "header", "block_id": "h", "text": plain(name)}, {"type": "actions", "block_id": "a_" + str(i), "elements": els}]}
           for i, (name, els) in enumerate(controls.items())]
    for i, m in enumerate(out):
        m["ts"] = ts("%dm" % (230 - i * 5))
    inputs = [("Title", {"type": "plain_text_input", "action_id": "title", "placeholder": plain("Short title"), "initial_value": "Cache TTL"}), ("Notes", {"type": "plain_text_input", "action_id": "notes", "multiline": True}),
              ("Email", {"type": "email_text_input", "action_id": "email"}), ("Link", {"type": "url_text_input", "action_id": "url"}), ("Hours", {"type": "number_input", "action_id": "hours", "is_decimal_allowed": False, "min_value": "1", "max_value": "40"}),
              ("Rich notes", {"type": "rich_text_input", "action_id": "rich"}), ("Files", {"type": "file_input", "action_id": "files", "max_files": 3})]
    out.append({**app, "ts": ts("205m"), "text": "Incident form", "blocks": [
        {"type": "input", "block_id": "i%d" % i, "label": plain(label), "element": el, "optional": i > 1, "dispatch_action": i == 0, **({"hint": plain("Shown in the report")} if i == 0 else {})} for i, (label, el) in enumerate(inputs)]
        + [{"type": "actions", "block_id": "send", "elements": [{"type": "button", "action_id": "submit", "text": plain("Send"), "style": "primary", "value": "send"}]}]})
    out.append({**app, "ts": ts("200m"), "text": "Release 4.13 report", "blocks": [
        {"type": "section", "block_id": "s1", "text": text("*Release 4.13* is ready.\n>Two migrations, no downtime"), "accessory": {"type": "image", "image_url": CDN + "latency-dashboard-png.png", "alt_text": "Dashboard"}},
        {"type": "section", "block_id": "s2", "fields": [text("*Owner*\n<@U0TOMAS>"), text("*Risk*\nLow :large_green_circle:"), text("*Window*\n<!date^%d^{date_short} {time}|soon>" % (now + 7200)), text("Plain field", "plain_text")]},
        {"type": "divider", "block_id": "d"},
        {"type": "image", "block_id": "im", "title": plain("Traffic, last 24 h"), "image_url": CDN + "latency-dashboard-png.png", "alt_text": "Traffic chart", "image_width": 960, "image_height": 600, "image_bytes": 60000},
        {"type": "video", "block_id": "v", "title": plain("Walkthrough"), "title_url": "https://video.acme.example/1", "video_url": "https://video.acme.example/embed/1", "thumbnail_url": CDN + "trail-sunset-png.png", "alt_text": "Walkthrough", "description": plain("Six seconds of calm sea"), "author_name": "Shipyard", "provider_name": "Acme Video"},
        {"type": "context", "block_id": "c", "elements": [{"type": "image", "image_url": CDN + "shipyard.png", "alt_text": "Shipyard"}, text("Built by *Shipyard* in 3m 12s"), text("plain", "plain_text")]},
        {"type": "file", "block_id": "f", "external_id": "demo-remote", "source": "remote", "file": {"id": "F0API"}}]})
    out.append({**app, "ts": ts("195m"), "text": "Markdown report", "blocks": [
        {"type": "markdown", "block_id": "md", "text": "# Weekly report\n\nThe **p95** went from ~~410 ms~~ to *180 ms*.\n\n- [x] Cache\n- [ ] Retry budget\n\n1. Deploy\n2. Watch\n\n| Service | p95 | Errors |\n|:--|--:|:-:|\n| api | 180 ms | 0.1% |\n| web | 95 ms | 0% |\n\n```sql\nselect count(*) from sessions;\n```\n\n---\n\n[Full report](https://docs.acme.example/weekly)"},
        {"type": "table", "block_id": "tb", "column_settings": [{"align": "left"}, {"align": "right"}, {"align": "center"}],
         "rows": [[{"type": "raw_text", "text": c} for c in row] for row in (("Region", "Requests", "Status"), ("Lisbon", "1.2M", "ok"), ("Recife", "840k", "ok"))] + [[rich(section(run("Berlin", bold=True))), {"type": "raw_text", "text": "95k"}, rich(section({"type": "emoji", "name": "warning"}))]]}]})
    out.append({"user": "U0PRIYA", "ts": ts("190m"), "text": "Everything a composer can write", "blocks": [rich(
        section(run("Bold ", bold=True), run("italic ", italic=True), run("strike ", strike=True), run("underline ", underline=True), run("code", code=True), run(" and "), run("all of it", bold=True, italic=True, strike=True), run("\nHello "),
                {"type": "user", "user_id": "U0DIEGO"}, run(" in "), {"type": "channel", "channel_id": "C0ENG"}, run(" with "), {"type": "usergroup", "usergroup_id": "S0PLATFORM"}, run(" and "), {"type": "broadcast", "range": "here"}, run(" "),
                {"type": "emoji", "name": "wave", "unicode": "1f44b-1f3fd", "skin_tone": 4}, {"type": "emoji", "name": "partyparrot"}, run(" "), {"type": "link", "url": "https://acme.example/plan?a=1&b=2", "text": "the plan"}, run(" "), {"type": "link", "url": "https://acme.example/bare"},
                run(" due "), {"type": "date", "timestamp": now + 86400, "format": "{date_long} at {time}", "fallback": "tomorrow"}, run(" "), {"type": "color", "value": "#7c6cff"}, run(", tracked in "),
                {"type": "attachment_mention", "url": "https://tracker.acme.example/PLAT-482", "text": "PLAT-482", "icon_url": CDN + "shipyard.png"}, run(" and "), {"type": "channel", "channel_id": "C0NOACCESS"}),
        bullets("bullet", ["First", "Second"]), bullets("bullet", ["Nested", "Again"], 1), bullets("bullet", ["Deeper"], 2), bullets("ordered", ["One", "Two"]), bullets("ordered", ["Three, after a break"], 0, 2), bullets("ordered", ["Letters", "Follow"], 1),
        {"type": "rich_text_quote", "elements": [run("Slow is smooth, "), run("smooth is fast", italic=True)]}, {"type": "rich_text_preformatted", "elements": [run("npm run build\nnpm run ship")], "border": 0, "language": "bash"})]})
    out.append({**app, "ts": ts("185m"), "text": "", "attachments": [
        {"id": 1, "color": "warning", "fallback": "Deploy waiting", "callback_id": "deploy_42", "title": "Deploy 42 is waiting", "text": "Choose what happens next.", "mrkdwn_in": ["text"],
         "actions": [{"id": "1", "name": "go", "text": "Continue", "type": "button", "value": "go", "style": "primary"}, {"id": "2", "name": "stop", "text": "Stop", "type": "button", "value": "stop", "style": "danger", "confirm": {"title": "Stop?", "text": "The deploy is thrown away.", "ok_text": "Stop", "dismiss_text": "Keep"}},
                     {"id": "3", "name": "delay", "text": "Delay…", "type": "select", "options": [{"text": "10 minutes", "value": "10"}, {"text": "1 hour", "value": "60"}]}]},
        {"id": 2, "color": "#7c6cff", "service_name": "Acme Docs", "service_icon": CDN + "icone-acme.png", "author_name": "Priya Raman", "author_icon": CDN + "priya-raman.png", "author_link": "https://acme.example/priya", "title": "Launch notes", "title_link": "https://docs.acme.example/launch",
         "text": "What changes on *launch day*.", "fields": [{"title": "Status", "value": "Draft", "short": True}, {"title": "Pages", "value": "4", "short": True}, {"title": "Summary", "value": "Longer field across the row", "short": False}],
         "image_url": CDN + "trail-sunset-png.png", "image_width": 960, "image_height": 600, "thumb_url": CDN + "deployed.png", "footer": "Acme Docs", "footer_icon": CDN + "icone-acme.png", "ts": now - 9000}]})
    out.append({"user": "U0NOAH", "ts": ts("180m"), "text": "<https://tracker.acme.example/PLAT-482>", "attachments": [
        {"id": 1, "from_url": "https://tracker.acme.example/PLAT-482", "app_unfurl_url": "https://tracker.acme.example/PLAT-482", "is_app_unfurl": True, "app_id": "A0SHIP", "bot_id": "B0SHIP", "fallback": "PLAT-482",
         "blocks": [{"type": "actions", "block_id": "wo", "elements": [{"type": "button", "action_id": "assign", "text": plain("Assign to me"), "value": "PLAT-482"}]}],
         "work_object_entity": {"entity_id": "Et0PLAT482", "entity_type": "task", "external_url": "https://tracker.acme.example/PLAT-482", "app_name": "Tracker", "product_name": "Tracker", "app_icons": {"image_36": {"image_url": CDN + "shipyard.png"}},
                                "layouts": {"expanded": {"header_title": text("Tracker"), "title": text("PLAT-482 Session cache TTL"), "subtitle": text("Platform · Bug"), "product_icon": {"image_url": CDN + "shipyard.png"}, "updated_at": now - 5400,
                                                         "fields": {"elements": [{"label": "Status", "tag": [{"text": "In review", "color": "blue"}]}, {"label": "Assignee", "text": "Diego Alvarez"}, {"label": "Due", "value": "Friday"}]},
                                                         "actions": {"primary_actions": [{"type": "button", "action_id": "assign", "text": plain("Assign to me"), "value": "PLAT-482"}], "overflow_actions": {"app_actions": [{"type": "button", "action_id": "close", "text": plain("Close"), "value": "PLAT-482"}]}}}}}}]})
    out.append({**app, "ts": ts("175m"), "user": "USLACKBOT", "bot_id": "B0SLACKBOT", "text": "", "attachments": [
        {"id": 1, "fallback": "App request", "callback_id": "whitelist_A0POLLS_Ar0REQ1_T0DEMO", "text": "<@U0LENA> wants to add *Polls* to Acme.", "actions": [{"id": "1", "name": "review", "text": "Review and Approve for Workspace", "type": "button", "value": "approved", "style": "primary"}, {"id": "2", "name": "deny", "text": "Deny", "type": "button", "value": "deny"}]}]})
    out.append({"user": ME, "ts": ts("170m"), "text": "Worth a read before the review", "attachments": [
        {"id": 1, "is_msg_unfurl": True, "is_share": True, "channel_id": "C0GENERAL", "channel_name": "general", "author_id": "U0SAM", "author_name": "Sam Okafor", "author_icon": CDN + "sam-okafor.png", "text": "and remember to set your *status* before you go", "from_url": "https://acme.slack.com/archives/C0GENERAL/p%s" % ts("7050s").replace(".", ""),
         "ts": ts("7050s"), "footer": "Posted in #general", "message_blocks": []}]})
    out.append({"subtype": "bot_message", "username": "Night Owl", "icons": {"emoji": ":owl:"}, "bot_id": "B0HOOK", "ts": ts("165m"), "text": "Backup finished in 41 s"})
    out.append({"subtype": "bot_message", "username": "Weather", "icons": {"image_72": CDN + "deployed.png"}, "bot_id": "B0HOOK", "ts": ts("164m"), "text": "18 °C and clear"})
    return out


def life_messages(ts):
    rows = [("channel_join", "has joined the channel", {}), ("channel_topic", "set the channel topic", {"topic": "Critiques on Wednesdays &amp; Fridays"}), ("channel_purpose", "set the channel description", {"purpose": "Where the <https://acme.example|site> is made"}),
            ("channel_name", "has renamed the channel", {"old_name": "web", "name": "channel-life"}), ("pinned_item", "pinned a message", {}), ("channel_archive", "archived the channel", {}), ("channel_unarchive", "un-archived the channel", {}),
            ("channel_convert_to_private", "made this channel private", {}), ("channel_convert_to_public", "made this channel public", {}), ("channel_leave", "has left the channel", {})]
    out = [{"user": "U0HANA", "subtype": st, "ts": ts("%dm" % (900 - i * 10)), "text": "<@U0HANA> " + t, **extra} for i, (st, t, extra) in enumerate(rows)]
    out.append({"user": "U0LENA", "subtype": "channel_join", "inviter": "U0SAM", "ts": ts("790m"), "text": "<@U0LENA> has joined the channel"})
    out += [{"user": "U0SAM", "subtype": st, "ts": ts("%dm" % (780 - i)), "text": t, **x} for i, (st, t, x) in enumerate([("group_topic", "set the channel topic", {"topic": "Quiet please"}), ("group_purpose", "set the channel description", {"purpose": "Plans"}), ("group_name", "renamed", {"old_name": "a", "name": "b"}),
                                                                                                                           ("group_join", "joined", {}), ("group_leave", "left", {}), ("group_archive", "archived", {}), ("group_unarchive", "un-archived", {})])]
    out.append({"user": "U0SAM", "subtype": "huddle_thread", "ts": ts("700m"), "text": "A huddle started", "room": {"id": "R0DEMO", "date_start": 0, "date_end": 0, "participants": ["U0SAM", "U0DIEGO"]}})
    out.append({"user": "U0DIEGO", "subtype": "me_message", "ts": ts("690m"), "text": "is on the roof fixing the antenna"})
    out.append({"user": "U0NOAH", "ts": ts("680m"), "text": "One\n> quoted line\n```code\nblock```\n`inline` ~old~ *new* _soft_ <mailto:oi@acme.example|write us> &lt;tag&gt; &amp;amp; <!date^1735689600^{date_long}|1 Jan> <!subteam^S0PLATFORM|@platform> <!channel>"})
    out.append({"user": "U0HANA", "ts": ts("670m"), "text": ":one::two::three: :shipit: :partyparrot: :deployed: :not_an_emoji:"})
    out.append({"user": "USLACKBOT", "subtype": "tombstone", "hidden": True, "ts": ts("660m"), "text": "This message was deleted.", "thread_ts": ts("660m"), "reply_count": 2, "reply_users": ["U0DIEGO", ME], "reply_users_count": 2, "latest_reply": ts("640m")})
    out.append({"user": "U0DIEGO", "subtype": "thread_broadcast", "ts": ts("640m"), "thread_ts": ts("660m"), "text": "Also sending this to the channel", "root": {"user": "USLACKBOT", "ts": ts("660m"), "text": "This message was deleted.", "thread_ts": ts("660m")}})
    return out


def file(team, id, name, mime, filetype, pretty, user, created, size, **extra):
    base = "https://files.slack.com/files-pri/%s-%s/" % (team, id)
    return {"id": id, "name": name, "title": extra.pop("title", name), "mimetype": mime, "filetype": filetype, "pretty_type": pretty, "user": user, "created": created, "timestamp": created, "size": size, "mode": extra.pop("mode", "hosted"), "is_external": False,
            "url_private": base + quote(name), "url_private_download": base + "download/" + quote(name), "permalink": "https://acme.slack.com/files/%s/%s/%s" % (user, id, quote(name.lower())), **extra}


SNIPPET = "import time\n\n\ndef retry(call, tries=3):\n    for n in range(tries):\n        try:\n            return call()\n        except OSError:\n            time.sleep(2 ** n)\n    raise RuntimeError(\"gave up\")\n"


def file_messages(d, now, ts):
    T = "T0DEMO"
    a = d["assets"] = {"F0DASH": "slack/latency-dashboard-png.png", "F0SUNSET": "slack/trail-sunset-png.png", "F0DEMO": "barco.mp4"}
    d["bytes"] = {"F0PY": SNIPPET, "F0POST": "Decisions and owners\n\n- Cache: Diego\n- Launch page: Hana\n"}
    def image(id, name, asset, w, h, user, when):
        a[id] = asset
        u = "https://files.slack.com/files-tmb/%s-%s/" % (T, id)
        return file(T, id, name, "image/jpeg", "jpg", "JPEG", user, now - ago(when), 40000, original_w=w, original_h=h, thumb_360=u + name, thumb_360_w=360, thumb_360_h=360 * h // w, thumb_720=u + name, thumb_720_w=720, thumb_720_h=720 * h // w)
    a.update(F0VID="barco.mp4", F0CLIP="recado.mp4", F0VOICE="voz1.ogg", F0SONG="musica.mp3", F0PDF="roteiro.pdf", F0GIF="slack/partyparrot.gif", F0STUB="cafe.jpg")
    vid = file(T, "F0VID", "calm-sea.mp4", "video/mp4", "mp4", "MPEG 4 Video", "U0NOAH", now - ago("7h"), 82069, duration_ms=6000, thumb_video="https://files.slack.com/files-tmb/T0DEMO-F0VID/poster.jpg", thumb_video_w=640, thumb_video_h=360)
    a["F0VID:poster.jpg"] = "barco.f.jpg"
    clip = file(T, "F0CLIP", "video_message.mp4", "video/mp4", "mp4", "MPEG 4 Video", "U0PRIYA", now - ago("6h50m"), 53839, duration_ms=4000, subtype="slack_video", thumb_video="https://files.slack.com/files-tmb/T0DEMO-F0CLIP/poster.jpg", thumb_video_w=400, thumb_video_h=400)
    a["F0CLIP:poster.jpg"] = "recado.f.jpg"
    voice = file(T, "F0VOICE", "audio_message.ogg", "audio/ogg", "ogg", "Ogg Audio", "U0DIEGO", now - ago("6h40m"), 16099, duration_ms=7000, subtype="slack_audio", audio_wave_samples=WAVE, transcription={"status": "complete", "preview": {"content": "Deploy is done, all green", "has_more": False}})
    song = file(T, "F0SONG", "jingle.mp3", "audio/mpeg", "mp3", "MP3", "U0SAM", now - ago("6h30m"), 72621, duration_ms=12000)
    snip = file(T, "F0PY", "retry.py", "text/plain", "python", "Python", "U0LENA", now - ago("6h20m"), len(SNIPPET), mode="snippet", editable=True, preview="\n".join(SNIPPET.split("\n")[:5]), preview_highlight="", lines=10, lines_more=5)
    post = file(T, "F0POST", "Meeting notes", "text/plain", "space", "Post", "U0SAM", now - ago("6h10m"), 900, mode="post", preview="Decisions and owners")
    pdf = file(T, "F0PDF", "travel-plan.pdf", "application/pdf", "pdf", "PDF", "U0HANA", now - ago("6h"), 2100, thumb_pdf="https://files.slack.com/files-tmb/T0DEMO-F0PDF/thumb.png", thumb_pdf_w=480, thumb_pdf_h=270)
    a["F0PDF:thumb.png"] = "roteiro.t.jpg"
    ext = file(T, "F0EXT", "Roadmap", "application/vnd.external", "gsheet", "Spreadsheet", "U0LENA", now - ago("5h50m"), 0, mode="external")
    ext.update(is_external=True, external_type="gdrive", external_url="https://docs.example/roadmap", url_private="https://docs.example/roadmap")
    gif = {**image("F0GIF", "celebration.gif", "slack/partyparrot.gif", 128, 128, "U0NOAH", "5h40m"), "mimetype": "image/gif", "filetype": "gif", "pretty_type": "GIF"}
    stub = {"id": "F0STUB", "mode": "file_access", "file_access": "check_file_info", "created": 0, "timestamp": 0, "user": "U0PRIYA"}
    d["full"] = {"F0STUB": image("F0STUB", "coffee.jpg", "cafe.jpg", 1280, 960, "U0PRIYA", "5h30m")}
    photos = [image("F0P%d" % i, n + ".jpg", n + ".jpg", w, h, "U0PRIYA", "5h20m") for i, (n, w, h) in enumerate((("praia", 1280, 960), ("cidade", 960, 1280), ("montanha", 1280, 960), ("bolo", 960, 1280)))]
    rows = [("U0NOAH", "7h", "The demo video", [vid]), ("U0PRIYA", "6h50m", "", [clip]), ("U0DIEGO", "6h40m", "", [voice]), ("U0SAM", "6h30m", "New jingle?", [song]), ("U0LENA", "6h20m", "Small helper", [snip]), ("U0SAM", "6h10m", "", [post]), ("U0HANA", "6h", "", [pdf]),
            ("U0LENA", "5h50m", "", [ext]), ("U0NOAH", "5h40m", "", [gif]), ("U0PRIYA", "5h30m", "From my phone", [stub]), ("U0PRIYA", "5h20m", "Offsite photos :sunrise:", photos), ("U0DIEGO", "5h10m", "This one is gone", [{"id": "F0GONE", "mode": "tombstone"}]),
            ("U0DIEGO", "5h5m", "Too old for the free plan", [{"id": "F0LIMIT", "mode": "hidden_by_limit"}])]
    d["files"] += [vid, clip, voice, song, snip, post, pdf, ext, gif, d["full"]["F0STUB"], *photos, {"id": "F0GONE", "mode": "tombstone"}]
    return [{"user": u, "ts": ts(w), "text": t, "files": fs, "upload": True, "display_as_bot": False} for u, w, t, fs in rows]


WAVE = [((i * 37) % 71) + 20 for i in range(100)]


def extend(d, now):
    counter = [0]
    fixed = {}
    def ts(when):
        if when not in fixed:
            counter[0] += 1
            fixed[when] = "%d.%06d" % (now - ago(when), 700000 + counter[0])
        return fixed[when]
    d.update(assets={}, bytes={}, full={}, scheduled=[], usergroups={}, managers={}, thread_read={}, prefs={}, activity_read=set())
    me = next(u for u in d["users"] if u["id"] == ME)
    me.update(is_admin=True, is_owner=False)
    for u in d["users"]:
        u.setdefault("team_id", d["id"])
        u["profile"].setdefault("email", u["name"] + "@" + d["domain"] + ".example")
        if u["profile"].get("bot_id"):
            u["profile"]["api_app_id"] = "A" + u["id"][1:]
    if d["id"] != "T0DEMO":
        d["commands"] = []
        return
    def person(id, handle, name, title, **extra):
        u = {"id": id, "team_id": d["id"], "name": handle, "profile": {"display_name": name, "real_name": name, "title": title, "email": handle + "@acme.example", "phone": ""}, "tz_label": "Brasilia Standard Time", "tz_offset": -10800, **extra}
        d["users"].append(u)
        return u
    person("U0GUEST", "olga", "Olga Winter", "Agency partner", is_restricted=True)
    person("U0GONE", "peter", "Peter Lang", "Left in spring", deleted=True)
    person("U0LONG", "wilhelmina", "Wilhelmina Anastasia Featherstonehaugh-Montgomery", "Senior Principal Distinguished Coordination Specialist for International Affairs")
    for i in range(226):
        n = "%s %s" % (FIRST[i % 20], LAST[(i // 20 + i) % 20])
        person("U1%05d" % i, "p%03d" % i, n, ["Support", "Sales", "Finance", "People", "Legal"][i % 5])
    member = {"is_member": True, "is_channel": True}
    d["convs"] += [
        {"id": "C0BLOCKS", "name": "app-messages", **member, "num_members": 6, "topic": {"value": "Everything an app can post"}, "created": now - 86400 * 90, "creator": ME},
        {"id": "C0FILES", "name": "files-lab", **member, "num_members": 8, "topic": {"value": "Files of every type"}},
        {"id": "C0LIFE", "name": "channel-life", **member, "num_members": 4, "purpose": {"value": "System messages"}},
        {"id": "C0HISTORY", "name": "support-log", **member, "num_members": 21, "topic": {"value": "Long history, for scrolling"}},
        {"id": "C0SHARED", "name": "shared-agency", **member, "num_members": 5, "is_ext_shared": True, "is_shared": True},
        {"id": "C0QUIET", "name": "quiet-corner", **member, "num_members": 3, "properties": {"is_dormant": True}},
        {"id": "D0GONE", "is_im": True, "user": "U0GONE", "is_user_deleted": True},
        {"id": "D0GUEST", "is_im": True, "user": "U0GUEST"},
        {"id": "D0SLACKBOT", "is_im": True, "user": "USLACKBOT"},
    ]
    d["open"] += ["D0GUEST"]
    h = d["history"]
    h["C0BLOCKS"], h["C0LIFE"], h["C0FILES"] = block_messages(now, ts), life_messages(ts), file_messages(d, now, ts)
    d["replies"]["C0LIFE/" + ts("660m")] = [{"user": "U0DIEGO", "ts": ts("640m"), "text": "Also sending this to the channel", "subtype": "thread_broadcast"}, {"user": ME, "ts": ts("630m"), "text": "Thanks!"}]
    lines = ["Order %d is late", "Customer %d says thanks :heart:", "Ticket %d solved", "Can someone call back number %d?", "Refund %d approved", "Printer %d is out of paper again"]
    who = ["U0PRIYA", "U0DIEGO", "U0HANA", "U0NOAH", ME]
    h["C0HISTORY"] = [{"user": who[(i * 7 // 3) % 5], "ts": "%d.%06d" % (now - 86400 * 9 - (320 - i) * 2700, 100 + i), "text": lines[i % 6] % (1000 + i)} for i in range(320)]
    root = h["C0HISTORY"][-3]
    replies = [{"user": who[i % 5], "ts": "%d.%06d" % (int(float(root["ts"])) + 60 * (i + 1), 300 + i), "text": "Update number %d" % (i + 1)} for i in range(230)]
    d["replies"]["C0HISTORY/" + root["ts"]] = replies
    root.update(thread_ts=root["ts"], reply_count=230, reply_users=who[:3], reply_users_count=5, latest_reply=replies[-1]["ts"], text="Very long thread, kept for paging")
    h["C0SHARED"] = [{"user": "U0GUEST", "ts": ts("3d"), "text": "First drafts are in the folder"}]
    h["C0QUIET"] = [{"user": "U0LENA", "ts": ts("200d"), "text": "Is anyone still here?"}]
    h["D0GONE"] = [{"user": "U0GONE", "ts": ts("260d"), "text": "It was a pleasure, all the best!"}]
    h["D0GUEST"] = [{"user": "U0GUEST", "ts": ts("2d3h"), "text": "Hi! Do you have the brand colors?"}, {"user": ME, "ts": ts("2d2h"), "text": "#7c6cff and #2fd39a"}]
    h["D0SLACKBOT"] = [{"user": "USLACKBOT", "ts": ts("30d"), "text": "Hello, I'm Slackbot. I keep reminders and notes."}]
    h["C0DESIGN"] += [{"user": "U0HANA", "ts": ts("26h"), "text": "<!subteam^S0PLATFORM|@platform> can we ship the darker hero?"}, {"user": "U0NOAH", "ts": ts("25h"), "text": "<!channel> critique moves to 4pm"}, {"user": "U0PRIYA", "ts": ts("24h"), "text": "<!everyone> new icons are in :art:"}, {"user": "U0LENA", "ts": ts("23h"), "text": "The roadmap has a keyword you follow: latency"}]
    d["usergroups"] = {"S0PLATFORM": {"id": "S0PLATFORM", "handle": "platform", "name": "Platform team", "users": [ME, "U0DIEGO", "U0TOMAS"]}}
    d["sections"].insert(2, {"channel_section_id": "L0LAB", "type": "standard", "name": "Lab", "emoji": "test_tube", "channel_ids_page": {"channel_ids": ["C0BLOCKS", "C0FILES", "C0LIFE", "C0HISTORY"]}})
    for a, b in zip(d["sections"], d["sections"][1:] + [{}]):
        a["next_channel_section_id"] = b.get("channel_section_id", "")
    d["custom"].update(deployed="https://emoji.slack-edge.com/bloody-demo/deployed.png", ship="alias:deployed", parrot="alias:partyparrot")
    d["saved"] += [{"item_type": "message", "item_id": "D0PRIYA", "ts": h["D0PRIYA"][2]["ts"], "state": "in_progress", "date_created": now - 7200, "date_due": now + 5400}, {"item_type": "message", "item_id": "C0HISTORY", "ts": h["C0HISTORY"][-1]["ts"], "state": "in_progress", "date_created": now - 90000, "date_due": now - 3600},
                   {"item_type": "message", "item_id": "C0LIFE", "ts": ts("690m"), "state": "completed", "date_created": now - 99000}, {"item_type": "file", "item_id": "F0LAUNCH", "ts": "", "state": "in_progress", "date_created": now - 99999}]
    d["scheduled"] = [{"id": "Q0DEMO1", "channel_id": "C0GENERAL", "post_at": now + 86400, "date_created": now - 600, "text": "Good morning! Standup in ten minutes :sunny:"}, {"id": "Q0DEMO2", "channel_id": "D0SAM", "post_at": now + 3 * 86400, "date_created": now - 900, "text": "Happy birthday, Sam! :birthday:"}]
    d["directory"] += [{"id": "C1%04d" % i, "name": "team-%s-%d" % (LAST[i % 20].lower(), i), "num_members": 2 + i * 3 % 40, "purpose": {"value": "Invented channel %d" % i}, "is_archived": i % 9 == 0, "created": now - 86400 * i} for i in range(60)]
    d["managers"] = {"C0GENERAL": ["U0SAM"], "C0ENG": ["U0SAM", ME]}
    d["commands"] = [{"name": "/remind", "type": "core", "desc": "Set a reminder", "usage": "[@someone or #channel] [what] [when]"}, {"name": "/away", "type": "core", "desc": "Toggle your away status"}, {"name": "/status", "type": "core", "desc": "Set your status", "usage": "[:emoji:] [text]"}, {"name": "/topic", "type": "core", "desc": "Set the topic", "usage": "[topic]"},
                     {"name": "/shrug", "type": "core", "desc": "Appends a shrug", "usage": "[message]"}, {"name": "/me", "type": "core", "desc": "Displays action text", "usage": "[message]"}, {"name": "/dnd", "type": "core", "desc": "Pause notifications", "usage": "[time]"}, {"name": "/open", "type": "core", "desc": "Open a channel", "usage": "[#channel]"}, {"name": "/join", "type": "core", "desc": "Join a channel", "usage": "[#channel]", "alias_of": "/open"},
                     {"name": "/msg", "type": "core", "desc": "Send a direct message", "usage": "[@someone] [message]"}, {"name": "/poll", "type": "app", "desc": "Start a quick poll", "usage": '"question" "option" "option"', "app_name": "Polls", "is_runnable_from_thread": True, "icons": {"image_32": CDN + "watchtower.png"}},
                     {"name": "/deploy", "type": "app", "desc": "Deploy a service", "usage": "[service]", "app_name": "Shipyard", "icons": {"image_32": CDN + "shipyard.png"}}, {"name": "/lunch", "type": "service", "desc": "What's for lunch", "service_name": "Kitchen"}]
    d["invites"] = [("internal_channel_invite", "C0SHARED", "U0SAM"), ("external_channel_invite", "C0SHARED", "U0GUEST")]
    d["counts"]["D0GUEST"] = {"last_read": ts("2d2h")}


def bulk(d, now, chats, messages, people):
    def name(i):
        return "%s %s" % (FIRST[i % 20], LAST[i // 20 % 20])
    for i in range(people):
        d["users"].append({"id": "U2%06d" % i, "team_id": d["id"], "name": "bulk%d" % i, "profile": {"display_name": "%s %d" % (name(i), i), "real_name": "%s %d" % (name(i), i), "title": "Bulk person %d" % i}})
    for i in range(max(chats, 1 if messages else 0)):
        cid = "C2%06d" % i
        d["convs"].append({"id": cid, "name": "bulk-%05d" % i, "is_channel": True, "is_member": True, "num_members": 5 + i % 40})
        total = messages if i == 0 and messages else 1 + i % 3
        users = ["U0ME", "U0PRIYA", "U0DIEGO", "U0HANA"] if d["id"] == "T0DEMO" else ["U0ME", "U0KAI", "U0ROSA"]
        d["history"][cid] = [{"user": users[(k * 5 // 3) % len(users)], "ts": "%d.%06d" % (now - 200 - i * 30 - (total - k) * 45, k % 1000000), "text": "Bulk message %d about %s" % (k, name(k * 7).lower())} for k in range(total)]

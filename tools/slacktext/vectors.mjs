import fs from 'fs'; import path from 'path'; import { load, ROOT } from './load.mjs'
const OUT = path.join(ROOT, 'pkg/slacktext/vectors')
const M = load('omaslack', 'Mrkdwn.js'), K = load('omaslack', 'Markup.js'), R = load('omaslack', 'RichDoc.js'), E = load('omaslack', 'Emoji.js')
const Md = load('omaslack', 'Model.js'), U = load('omaslack', 'Util.js'), D = load('omaslack', 'Demo.js'), F = load('omawhats', 'Format.js'), WE = load('omawhats', 'Emoji.js')

let seed = 7
const rnd = n => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return Math.floor((seed >>> 8) / 16777216 * n) }
const pick = a => a[rnd(a.length)]
const some = (a, lo, hi, sep = '') => Array.from({ length: lo + rnd(hi - lo + 1) }, () => pick(a)).join(sep)

const PEOPLE = { U1: 'Ana Lima', U2: 'João', UME: 'Alex' }, CHATS = { C1: 'general', C2: 'a-equipe' }
for (const u of D.acme.users) PEOPLE[u.id] = u.profile.display_name || u.profile.real_name || u.name
for (const c of D.acme.convs) if (c.name) CHATS[c.id] = c.name
const CUSTOM = { parrot: 'https://e.example/parrot.gif', blob_wave: 'https://e.example/blob_wave.png' }, ALIASES = { shipit: '🚀' }
const C = { link: 'LINK', mention: 'M', mentionBg: 'MBG', meText: 'ME', meBg: 'MEBG', code: 'C', codeBg: 'CBG', dim: 'D', text: 'T' }
const ctx = { me: 'UME', lang: 'en', clock24: true, user: id => PEOPLE[id] || '', conv: id => CHATS[id] ? { name: CHATS[id], private: false } : null, custom: CUSTOM, aliases: ALIASES, c: C, emojiPx: 20 }
M.dateToken = body => { const p = body.split('^'); return `D(${parseInt(p[1] || '0', 10)};${p[2] || '{date_short}'})` }
const linkToken = M.linkToken
M.linkToken = (inner, c) => inner.startsWith('!date^') ? M.dateToken(inner.slice(1).split('|')[0]) : linkToken(inner, c)

const NBSP = '\u00a0'
const dec = s => s.replace(/&nbsp;/g, NBSP).replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#8201;/g, '').replace(/&amp;/g, '&')
function join(runs) {
  const out = []
  for (const r of runs) { const l = out[out.length - 1]; if (!r.text && !r.atom) continue; if (l && !l.atom && !r.atom && l.b === r.b && l.l === r.l) l.text += r.text; else out.push({ ...r }) }
  return out.map(r => `${r.b}{${r.l}}${r.atom ? `[[${r.text}]]` : r.text}`).join('')
}
function lines(html, wa) {
  html = String(html || '').replace(/&nbsp;<span style="color:#[0-9a-fA-F]+;">■<\/span>/g, '').replace(/\u00a0<span style="color:#[0-9a-fA-F]+;">■<\/span>/g, '')
  const out = [[]]; let bits = [], link = [], spans = []
  const b = () => bits.reduce((a, x) => a | x, 0)
  const put = (text, atom) => { const pill = spans.find(s => s.pill); if (pill) { pill.text += text; return } out[out.length - 1].push({ b: b(), l: link[link.length - 1] || '', text, atom }) }
  for (const m of html.matchAll(/<(\/?)([a-z]+)([^>]*)>|([^<]+)/g)) {
    if (m[4] !== undefined) { let t = dec(m[4]); const code = spans.find(s => s.code && !s.pill); if (code) { code.text += t; continue } t.split('\n').forEach((x, i) => { if (i) out.push([]); put(x) }); continue }
    const [, close, tag, attr] = m, BIT = { b: 1, i: 2, u: 4, s: 8 }
    if (BIT[tag]) { close ? bits.pop() : bits.push(BIT[tag]); continue }
    if (tag === 'br') { const code = spans.find(s => s.code); if (code) code.text += '\n'; else out.push([]); continue }
    if (tag === 'img') { const alt = attr.match(/alt="([^"]*)"/); if (alt) put(dec(alt[1]), true); continue }
    if (tag === 'a') { if (close) link.pop(); else link.push(dec(attr.match(/href="([^"]*)"/)[1])); continue }
    if (tag === 'span') {
      if (!close) {
        const s = { text: '' }
        if (/background-color:M?E?BG|background-color:MBG/.test(attr)) s.pill = true
        else if (/monospace/.test(attr) && /CBG/.test(attr) && !wa) { s.code = true; s.pad = true; bits.push(16) }
        else if (/monospace/.test(attr)) { s.mono = true; bits.push(16) }
        spans.push(s)
      } else {
        const s = spans.pop(); if (!s) continue
        if (s.pill) {
          let t = s.text.slice(1, -1).replace(/ \u00a0/g, ' '), l = link[link.length - 1] || ''
          const id = l.match(/^slackqs:\/\/(?:user|channel)\/(.*)$/)
          if (id) { t = `${id[1]}=${t}`; l = '' } else if (!l) t = `=${t}`
          out[out.length - 1].push({ b: b(), l, text: t, atom: true })
        } else if (s.code) {
          let t = s.text
          if (s.pad) { t = t.slice(1, -1); t = t.replace(/\u00a0+/g, (r, at) => ' '.repeat(at > 0 && at + r.length < t.length ? r.length - 1 : r.length)) }
          t.split('\n').forEach((x, i) => { if (i) out.push([]); out[out.length - 1].push({ b: b(), l: link[link.length - 1] || '', text: x }) }); bits.pop()
        } else if (s.mono) bits.pop()
      }
    }
  }
  return out.map(join)
}
const text = html => lines(html).map(l => l.replace(/\d+\{[^}]*\}(?:\[\[(.*?)\]\])?/g, '$1')).join('\n').replace(/^:[a-z_]+:\s*/, '').trim()
const P = (k, html) => lines(html).map(l => `${k} ${l}`)
const run = t => t ? `0{}${t}` : ''
const code = t => t.split('\n').map(l => `c ${run(l)}`)
const https = u => /^https:\/\//.test(u || '') ? u : ''

function ctl(c, el) {
  if (!c) return 'ctl none'
  const buttonish = /button$/.test(el.type), sel = /select$/.test(el.type)
  const label = buttonish ? text(c.html) : sel && !c.placeholder ? 'picked ' + text(c.html) : c.kind === 'input' ? 'set ' + c.initial : el.initial_date || el.initial_time || (el.initial_date_time ? String(el.initial_date_time) : '')
  const opts = (c.options || []).map(o => `${text(o.html)}~${text(o.desc)}~${o.url}~${o.value}~${o.on ? 1 : 0}`)
  return `ctl ${el.type}|${label}|${c.url}|${c.style}|${c.multi && c.kind === 'input' ? 1 : 0}|${c.hint || (el.placeholder && el.placeholder.text) || ''}|${opts.join(';')}`
}
function parts(ps) {
  const out = []
  for (const p of ps) {
    const j = p.jumbo ? 'J' : ''
    switch (p.t) {
      case 'text': out.push(...P(j + 'p', p.html)); break
      case 'quote': out.push(...P('q', p.html)); break
      case 'code': out.push(...code(p.text)); break
      case 'header': out.push(...P('h' + (p.level || 0), p.html)); break
      case 'divider': out.push('divider'); break
      case 'section':
        out.push('section'); if (p.html) out.push(...P('p', p.html)); out.push(...parts(p.sub))
        for (const f of p.fields) out.push('field', ...P('p', f))
        if (p.accessory) out.push(p.accessory.kind === 'image' ? `pic ${https(p.accessory.url)}|${p.accessory.alt}` : ctl(p.accessory, p.accessory.el))
        break
      case 'context': out.push('context'); for (const b of p.bits) b.image ? out.push(`pic ${https(b.image)}`) : out.push('bit', ...P('p', b.html)); break
      case 'actions': out.push('actions', ...p.items.map(c => ctl(c, c.el))); break
      case 'input': out.push(`input ${text(p.label)}|${text(p.hint)}|${p.optional ? 1 : 0}`, p.ctl ? ctl(p.ctl, p.ctl.el) : 'ctl none'); break
      case 'image': out.push(`image ${https(p.url)}|${text(p.titleHtml || '')}|${p.alt || ''}|${p.w}x${p.h}|${p.bytes || 0}`); break
      case 'video': out.push(`video ${p.title}|${p.url}|${https(p.thumb)}`); break
      case 'table': out.push(`table ${p.align.join(',')}`); for (const r of p.rows) { out.push('row'); for (const c of r) out.push('cell', ...P('p', c)) } break
      case 'attachment': out.push(...attachment(p)); break
      default: throw new Error(p.t)
    }
  }
  return out
}
const COLOR = { good: '2eb886', warning: 'daa038', danger: 'a30200' }
function attachment(p) {
  if (p.isMsg) {
    const o = [`shared ${p.channelId}|${p.channelId ? p.ts : ''}|${p.thread ? p.threadTs || p.ts : ''}|${p.author}|${p.authorId}|${text(p.footer)}`, ...parts(p.parts)]
    if (p.image) o.push(`image ${https(p.image.url)}|||${p.image.w}x${p.image.h}|0`)
    return o.concat(p.files.map(f => file(Md.parseFile(f), f)), 'end')
  }
  if (p.work) {
    const w = p.work
    return [`work ${w.header}|${w.title}|${w.subtitle}|${w.entityId}|${w.updatedAt}|${w.url}|${w.link}|${https(w.icon)}|${https(w.badge)}`, ...w.fields.map(f => `wfield ${f.label}|${f.tags.map(t => `${t.text}~${t.color}~${https(t.icon)}`).join(';')}`), ...w.actions.map(c => `${c.blockId} ${ctl(c, c.el)}`), ...w.more.map(c => `more ${c.blockId} ${ctl(c, c.el)}`)]
  }
  const o = [`attachment ${p.id}|${COLOR[p.color] || p.color.replace('#', '').toLowerCase()}|${p.service}|${https(p.serviceIcon)}|${p.author}|${https(p.authorIcon)}|${p.authorLink}|${https(p.thumb)}|${text(p.footer)}|${p.when ? Math.floor(Number(p.ts)) : 0}`]
  o.push(`title ${text(p.title)}|${p.titleLink}`)
  if (p.pretext) o.push('pretext', ...P('p', p.pretext))
  o.push(...parts(p.parts))
  for (const f of p.fields) o.push(`afield ${text(f.title)}|${f.short ? 1 : 0}`, ...P('p', f.html))
  if (p.image) o.push(`image ${https(p.image.url)}|||${p.image.w}x${p.image.h}|0`)
  for (const a of p.actions) o.push(`legacy ${text(M.plainHtml(a.label, ctx, 20))}|${a.style}|${a.url}`)
  return o.concat('end')
}
function file(f, raw) {
  const l = Md.parseListedFile(raw), kind = { excel: 'Sheet', sheet: 'Sheet', ppt: 'Slides', slides: 'Slides', word: 'Document', gdoc: 'Document', zip: 'Archive', other: 'Document' }[l.kind] || l.kind[0].toUpperCase() + l.kind.slice(1)
  const base = `${raw.subtype === 'slack_audio' ? 'Voice' : kind}|${f.id}|${f.name}|${f.title}|${https(f.thumb)}|${f.w || f.posterW}x${f.h || f.posterH}|${f.size}|${f.prettyType}|${f.mimetype}|${f.duration}|${https(f.poster)}|${f.stub ? 1 : 0}|${f.external ? 1 : 0}|${l.externalUrl || f.permalink}|${l.user}|${l.created}|${l.updated}|${l.viewed}|${l.readtime}`
  return U.isSnippet({ ...f, preview: f.preview }) ? `snippet ${base}|${f.lines}|${f.linesMore}|${f.preview.replace(/\n/g, '⏎')}` : `file ${base}`
}
function message(raw) {
  const m = Md.parseMessage(raw)
  const ps = M.render(m, ctx), body = ps.filter(p => p.t !== 'attachment'), at = ps.filter(p => p.t === 'attachment')
  const out = parts(raw.subtype === 'me_message' ? body.map(p => p.t === 'text' ? { ...p, html: p.html.slice(3, -4) } : p) : body)
  return out.filter((l, i) => !(out.length === 1 && l === 'p ')).concat((raw.files || []).filter(f => f && f.mode !== 'tombstone').map(f => file(Md.parseFile(f), f)), parts(at))
}

const all = {}
const add = (op, id, input, want) => (all[op] ||= []).push({ id: `${op}/${id}`, in: input, want })

const TEXTS = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools/slacktext/cases.json'), 'utf8'))
const SOUP = ['*', '_', '~', '`', '**', 'a', 'bc', 'é', ' ', ' ', '\n', '> ', '&gt; ', '&lt;', '&amp;', ':+1:', ':nope:', ':parrot:', ':wave::skin-tone-3:', '<@U1>', '<@U2|jo>', '<#C1>', '<#C9|x>', '<!here>', '<https://a.example/x|*la* bel>', '<https://a.example/?a=1&amp;b=2>', '<mailto:a@b.example>', '👍', '```', '- ', '1. ', '.', ',', '(', ')', 'word', '\n\n']
const fixFlat = m => {
  const fix = (x, lit) => Array.isArray(x) ? x.map(y => fix(y, lit)) : !x || typeof x !== 'object' ? x
    : x.type === 'rich_text_preformatted' ? { ...x, elements: fix(x.elements, true) }
    : x.type === 'text' && !lit && !(x.style && x.style.code) ? { ...x, text: E.shortcodes(x.text, CUSTOM, ALIASES, n => `:${n}:`) }
    : x.type === 'color' ? { type: 'text', text: x.value }
    : x.type === 'emoji' && !x.unicode ? { type: 'text', text: (r => r && r.glyph || `:${x.name}:`)(E.resolve(x.skin_tone ? `${x.name}::skin-tone-${x.skin_tone}` : x.name, CUSTOM, ALIASES)) }
    : x.elements ? { ...x, elements: fix(x.elements, lit) } : x
  return m.blocks ? { ...m, blocks: fix(m.blocks, false) } : m
}
const bare = s => s.replace(/[*_~`>\ufe0f\ue000\ue001]/g, '').replace(/\s+/g, '')
const mrk = TEXTS.mrkdwn.concat(Array.from({ length: 400 }, () => some(SOUP, 2, 14)))
mrk.forEach((t, i) => add('mrkdwn', i, t, parts(M.mrkdwnParts(t, ctx, 20))))
mrk.forEach((t, i) => add('flat', i, { text: t }, [bare(M.flat({ text: t }, ctx, 0))]))

const mdSoup = ['**', '*', '_', '__', '~~', '`', 'a', 'bc', ' ', '\n', '\n', '# ', '- ', '1. ', '> ', '[x](https://a.example)', '[y](https://a.example "t")', '|', '\n|--|:-:|\n', '\\*', '---\n', '- [x] ', ':+1:', '<https://b.example>', '  - ', 'word', '```\n']
TEXTS.markdown.concat(Array.from({ length: 300 }, () => some(mdSoup, 2, 16))).forEach((t, i) => add('markdown', i, t, parts(M.markdownParts(t, ctx, 20))))

const style = () => rnd(3) ? undefined : Object.fromEntries(['bold', 'italic', 'strike', 'code', 'underline'].filter(() => !rnd(3)).map(k => [k, true]))
function element() {
  const st = style(), w = e => st ? { ...e, style: st } : e
  return pick([() => w({ type: 'text', text: some(['a', ' ', 'bc', '\n', ':+1:', '👍', '&', '<x>', 'é'], 1, 5) }), () => w({ type: 'text', text: 'word ' }), () => w({ type: 'link', url: 'https://a.example/' + rnd(9), text: rnd(2) ? 'here' : undefined }),
    () => w({ type: 'user', user_id: pick(['U1', 'U2', 'UME', 'U77']) }), () => w({ type: 'channel', channel_id: pick(['C1', 'C2']) }), () => w({ type: 'broadcast', range: pick(['here', 'channel', 'everyone']) }),
    () => ({ type: 'emoji', name: pick(['+1', 'wave', 'parrot', 'nope', 'shipit']), skin_tone: rnd(4) ? undefined : 3 }), () => ({ type: 'emoji', name: 'x', unicode: '1f44b-1f3fd' }), () => w({ type: 'date', timestamp: 1700000000, format: '{date_long}', fallback: 'then' }), () => w({ type: 'color', value: '#ff00aa' }),
    () => w({ type: 'attachment_mention', text: 'ABC-1 title', url: 'https://j.example/ABC-1' })])()
}
const section = () => ({ type: 'rich_text_section', elements: Array.from({ length: rnd(5) }, element) })
const rich = () => ({ type: 'rich_text', elements: Array.from({ length: 1 + rnd(4) }, () => pick([section, section, () => ({ type: 'rich_text_quote', elements: section().elements }), () => ({ type: 'rich_text_preformatted', elements: [{ type: 'text', text: some(['x', '\n', ' y', '<z>'], 1, 5) }] }),
  () => ({ type: 'rich_text_list', style: pick(['bullet', 'ordered']), indent: rnd(4), offset: rnd(3) ? undefined : 4, elements: Array.from({ length: 1 + rnd(3) }, section) })])()) })
const richBlocks = TEXTS.rich.concat(Array.from({ length: 400 }, rich))
richBlocks.forEach((b, i) => add('rich', i, b, parts(M.richTextParts(b, ctx, 20))))
richBlocks.forEach((b, i) => add('flat', 'r' + i, { blocks: [b] }, [bare(M.flat(fixFlat({ blocks: [b] }), ctx, 0))]))

const demo = []
for (const team of [D.acme.id, ...Object.keys(D.spaces || {})]) for (const h of Object.values((D.spaces?.[team] || D.acme).history)) for (const m of h) demo.push(m)
const threads = Object.values(D.acme.replies || D.acme.threadReplies || {}).flat().filter(m => m && m.ts)
const seenTs = new Set(), msgs = TEXTS.messages.concat(demo.concat(threads).filter(m => !seenTs.has(m.ts + m.text) && seenTs.add(m.ts + m.text)))
msgs.forEach((m, i) => { const s = M.systemText(m, 'en'); s ? add('system', i, m, [M.flatMrkdwn(s, ctx)]) : m.subtype === 'huddle_thread' || m.subtype === 'tombstone' ? 0 : (add('message', i, m, message(m)), add('flat', 'm' + i, m, [bare(M.flat(fixFlat(Md.parseMessage(m)), ctx, 0))])) })
add('mention', 0, 0, []); all.mention = []
mrk.slice(0, 200).forEach((t, i) => add('mention', i, { text: t }, [String(M.mentionsMe({ text: t }, 'U1')), String(M.mentions({ text: t }, 'U1'))]))

const ED = ['*', '_', '~', '`', 'a', 'bc', 'é', ' ', ' ', '\n', '> ', '- ', '1. ', '  - ', '    2. ', ':+1:', ':wave::skin-tone-2:', '<@U1>', '<#C1>', '<!here>', '<!subteam^S1>', '<https://a.example/x|here>', 'https://a.example/y', '(https://a.example/z).', '```', 'word', '<', '>', '&', ', ']
const marks = TEXTS.markup.concat(Array.from({ length: 500 }, () => some(ED, 1, 14)))
const dctx = { user: id => PEOPLE[id] || '', conv: id => CHATS[id] || '', group: id => 'team', custom: CUSTOM, aliases: ALIASES, emoji: (n, t) => { const r = E.resolve(t ? `${n}::skin-tone-${t}` : n, CUSTOM, ALIASES); return r || {} } }
marks.forEach((t, i) => { const doc = R.fromMarkup(t, dctx); add('outgoing', i, t, [JSON.stringify(R.toBlocks(doc)), R.toMarkup(doc), K.escape(R.toMarkup(doc)), K.escape(t)]) })
TEXTS.markup.concat(marks.slice(-200)).forEach((t, i) => { const b = K.blocks(t); add('reload', i, b, [JSON.stringify(R.toBlocks(R.fromBlocks(b, dctx) || R.empty()))]) })

const freq = ['joy', 'eyes', 'parrot', 'wave']
const names = E.names.length ? E.names : (E.standard('x'), E.names)
const queries = [...new Set(['+1', 'thmup', 'tada', 'he', 'h', 'pepe', 'brain', 'smile', 'thumb', 'flag', ':wave:', 'par', 'ship', 'blob', '100', 'zzzz', 'ok_h', 'cry'].concat(Array.from({ length: 260 }, () => { const n = pick(names), a = rnd(3) ? 0 : rnd(n.length); return n.slice(a, a + 1 + rnd(6)) })))]
queries.forEach((q, i) => add('emoji_name', i, q, E.search(q, CUSTOM, ALIASES, 12, freq).map(x => `${x.name} ${x.hl.map(h => h.join('-')).join(',')}`)))
const ptWords = ['cora', 'cora verde', 'coracaoverde', 'coração', 'coração verde', 'risada', 'riso', 'fogo', 'festa', 'feliz', 'triste', 'joinha', 'polegar', 'gato', 'cachorro', 'cão', 'bandeira brasil', 'brasil', 'mão', 'ok', 'a', 'sol', 'praia', 'cerveja', 'bolo', 'heart', 'smile', 'green heart', 'flag', 'carro', 'relógio', 'chuva', 'neve', 'foguete', 'olho', 'olhos', 'beijo', 'raiva', 'zzz', '1', 'x y z']
const stems = ptWords.concat(Array.from({ length: 200 }, () => { const w = pick(ptWords); return w.slice(0, 1 + rnd(w.length)) }))
stems.forEach((q, i) => { for (const lang of ['pt-BR', 'en']) add('emoji_words', `${i}${lang}`, { q, pt: lang !== 'en' }, WE.search(q, 24, lang, ['🔥', '💚', '😭'])) })

const WA = ['*', '_', '~', '`', 'a', 'bc', 'é', ' ', ' ', '\n', '> ', '- ', '* ', '1. ', '12. ', 'www.a.com', 'https://a.example/x_y_z', 'a.com.br', 'jo@a.com', '@5511999', '@all', '@5500000', '. ', ', ', '(', ')', '👍', 'word', '```']
const people = [{ user: '5511999', jid: '5511999@s.whatsapp.net', name: 'Ana' }, { user: 'all', all: true }]
const wctx = { link: 'L', mention: 'M', code: 'C', codeBg: 'CBG', quote: 'Q', quoteText: 'QT', mentions: people, you: 'You' }
const wa = TEXTS.whatsapp.concat(Array.from({ length: 500 }, () => some(WA, 1, 14)))
F.setEveryone('all')
wa.forEach((t, i) => add('whatsapp', i, t, lines(F.render(t, wctx), true)))

const qml = fs.readFileSync(path.join(ROOT, '../omaslack/core/Workspace.qml'), 'utf8')
const fn = n => { const a = qml.indexOf(`function ${n}(`); let d = 0, i = qml.indexOf('{', a); for (const from = i; ; i++) { if (qml[i] === '{') d++; else if (qml[i] === '}' && !--d) return qml.slice(a, i + 1) } }
function world() {
  const root = { blockPicks: {}, clientToken: () => 'T', errorText: () => '', say() {}, api: (m, a) => { root.sent = a } }
  Object.assign(root, new Function('root', 'Date', `${fn('blockState')}\n${fn('blockAction')}\n${fn('attachmentAction')}\nreturn { blockState, blockAction, attachmentAction }`)(root, { now: () => 1790000000123 }))
  return root
}
const o = (v, t) => ({ text: { type: 'plain_text', text: t }, value: v })
const FIELDS = {
  static_select: [el => ({ selected_option: el.options[0] }), 'one', el => el.options[0].value], external_select: [() => null], users_select: [() => ({ selected_user: 'U1' }), 'one', () => 'U1'], conversations_select: [() => ({ selected_conversation: 'C1' }), 'one', () => 'C1'], channels_select: [() => ({ selected_channel: 'C1' }), 'one', () => 'C1'],
  multi_static_select: [el => ({ selected_options: el.options }), 'many', el => el.options.map(x => x.value)], multi_users_select: [() => ({ selected_users: ['U1', 'U2'] }), 'many', () => ['U1', 'U2']], multi_conversations_select: [() => ({ selected_conversations: ['C1'] }), 'many', () => ['C1']], multi_channels_select: [() => ({ selected_channels: ['C2'] }), 'many', () => ['C2']],
  checkboxes: [el => ({ selected_options: el.options.slice(0, 1) }), 'many', el => [el.options[0].value]], radio_buttons: [el => ({ selected_option: el.options[1] }), 'one', el => el.options[1].value], overflow: [el => ({ selected_option: el.options[1] }), 'one', el => el.options[1].value],
  datepicker: [() => ({ selected_date: '2026-11-17' }), 'date', () => '2026-11-17'], timepicker: [() => ({ selected_time: '09:30' }), 'time', () => '09:30'], datetimepicker: [() => ({ selected_date_time: 1700000000 }), 'at', () => 1700000000], plain_text_input: [() => ({ value: 'typed "x"' }), 'text', () => 'typed "x"'], number_input: [() => ({ value: null }), 'text', () => ''], button: [() => null], workflow_button: [() => null]
}
const elementsOf = b => b.type === 'input' ? [b.element] : b.type === 'actions' ? b.elements : b.type === 'section' && b.accessory && b.accessory.type !== 'image' ? [b.accessory] : []
TEXTS.messages.filter(m => (m.blocks || []).some(b => elementsOf(b).length)).forEach((raw, k) => {
  const m = Md.parseMessage(raw)
  m.blocks.forEach(b => elementsOf(b).forEach(el => {
    const f = FIELDS[el.type]; if (!f) return
    const w = world(), fields = f[0](el)
    w.blockAction('C1', m, { el, blockId: b.block_id }, null, fields ? { fields } : null)
    const act = JSON.stringify(w.sent.actions[0])
    if (fields) w.blockPicks[`C1/${m.ts}/${b.block_id || ''}/${el.action_id || ''}`] = { fields }
    const st = w.blockState('C1', m)
    add('action', `${k}/${el.action_id}`, { m: raw, block: b.block_id || '', action: el.action_id, how: f[1] || 'none', pick: f[2] ? f[2](el) : null }, [act, st ? JSON.stringify(st) : ''])
  }))
})
TEXTS.messages.forEach((raw, k) => (raw.attachments || []).forEach(a => (a.actions || []).forEach((x, n) => {
  const w = world(), m = Md.parseMessage(raw); w.attachmentAction('C1', m, { legacy: x, attachmentId: String(a.id ?? ''), callbackId: a.callback_id || '' }, null)
  add('legacy', `${k}/${n}`, { m: raw, n, a: raw.attachments.indexOf(a), root: raw.thread_ts || '' }, [w.sent.payload])
})))

const MARK = { b: 1, i: 2, u: 4, x: 8, c: 16 }, KIND = { p: 'p', q: 'q', pre: 'c', ul: '*', ol: '#' }
const canon = doc => doc.map(l => {
  const rs = []; let last = null
  for (const c of l.cells) { if (c.a) { if (last !== c.a) rs.push({ b: [...c.f].reduce((a, x) => a | MARK[x], 0), l: '', text: c.a.k === 'emoji' ? `:${c.a.name}${c.a.tone ? '::skin-tone-' + c.a.tone : ''}` : c.a.id, atom: true }); last = c.a } else { last = null; rs.push({ b: [...c.f].reduce((a, x) => a | MARK[x], 0), l: c.l, text: c.c }) } }
  return `${KIND[l.k]}${l.k === 'ul' || l.k === 'ol' ? l.n : ''} ${join(rs)}`
})
const toUnits = (doc, pos) => { const p = R.locate(doc, pos); let n = 0, last = null; doc[p.li].cells.slice(0, p.col).forEach(c => { if (c.a) { if (c.a !== last) n++; last = c.a } else { n++; last = null } }); return [p.li, n] }
function script(k) {
  let doc = R.empty(), cur = 0, anc = 0, typing = null, undo = [], redo = []
  const steps = [], want = []
  const change = (d, p, a) => { if (!d) return; undo.push({ doc, cur }); redo = []; doc = d; cur = p; anc = a === undefined ? p : a; typing = null }
  const sel = () => [Math.min(cur, anc), Math.max(cur, anc)]
  for (let n = 0; n < 40; n++) {
    const act = pick(['type', 'type', 'type', 'type', 'type', 'type', 'text', 'select', 'select', 'mark', 'kind', 'newline', 'back', 'del', 'indent', 'undo', 'redo', 'atom', 'link', 'leave', 'paste', 'refs'])
    const [s, e] = sel(); let step = { do: act }
    if (act === 'type') {
      step.text = pick(['a', 'b', ' ', '*', '_', '~', '`', ':', '-', '>', '1', '.', 'é', '*', '`', ' '])
      const f = R.formatAt(doc, s, typing), r = R.insertText(doc, s, e, step.text, f)
      change(r.doc, r.cursor)
      if (s === e) { const af = R.autoformat(doc, cur, dctx); if (af) { change(af.doc, af.cursor); typing = af.typing || null } }
    } else if (act === 'text') {
      step.text = pick(['word', ':+1', 'two\nlines', '*bold', '- ', '``', 'x y'])
      const r = R.insertText(doc, s, e, step.text, R.formatAt(doc, s, typing)); change(r.doc, r.cursor)
    } else if (act === 'select') {
      const size = R.size(doc); cur = R.snap(doc, rnd(size + 1), true); anc = rnd(2) ? cur : R.snap(doc, rnd(size + 1), true); typing = null
      step.a = toUnits(doc, anc); step.c = toUnits(doc, cur)
    } else if (act === 'mark') {
      const m = pick(['b', 'i', 'u', 'x', 'c']); step.mark = MARK[m]
      if (s !== e) { const d = R.toggleMark(doc, s, e, m); if (d) change(d, cur, anc) } else if (R.marksAt(doc, s, s, typing).k !== 'pre') { const f = R.formatAt(doc, s, typing).f; typing = { pos: s, f: R.withMark(f, m, f.indexOf(m) < 0) } }
    } else if (act === 'kind') { const kd = pick(['q', 'pre', 'ul', 'ol']); step.kind = KIND[kd]; change(R.toggleKind(doc, cur, anc, kd), cur, anc) }
    else if (act === 'newline') {
      const L = R.lineAt(doc, s)
      if (s === e && L.len === 0 && ['ul', 'ol', 'q'].includes(L.k)) change(R.setKind(doc, s, s, 'p'), s)
      else { const f = R.formatAt(doc, s, typing), r = R.insertText(doc, s, e, '\n', f); change(r.doc, r.cursor); if (f.f) typing = { pos: cur, f: f.f } }
    } else if (act === 'back' || act === 'del') {
      const L = R.lineAt(doc, s)
      if (act === 'back' && s === e && L.col === 0 && L.k !== 'p' && !((L.k === 'pre' || L.k === 'q') && !L.first)) change((L.k === 'ul' || L.k === 'ol') && L.n > 0 ? R.indent(doc, s, s, -1) : R.setKind(doc, s, s, 'p'), s)
      else { const a = s === e && act === 'back' ? s - 1 : s, b = s === e && act === 'del' ? e + 1 : e; if (a >= 0 && b <= R.size(doc) && a < b) { const r = R.insertText(doc, a, b, '', null); change(r.doc, r.cursor) } }
    } else if (act === 'indent') { step.by = pick([1, 1, -1]); const mk = R.marksAt(doc, cur, anc, typing).k; if (mk === 'ul' || mk === 'ol') { const d = R.indent(doc, cur, anc, step.by); if (d) change(d, cur, anc) } }
    else if (act === 'undo') { const u = undo.pop(); if (u) { redo.push({ doc, cur }); doc = u.doc; cur = anc = u.cur; typing = null } step.select = true }
    else if (act === 'redo') { const u = redo.pop(); if (u) { undo.push({ doc, cur }); doc = u.doc; cur = anc = u.cur; typing = null } step.select = true }
    else if (act === 'atom') { const kd = pick(['+1', 'user']); step.atom = kd; const a = kd === 'user' ? { k: 'user', id: 'U1', label: '@Ana Lima' } : R.mkEmoji('+1', 0, dctx); const f = R.formatAt(doc, s, typing); const r = R.insertAtom(doc, s, e, a, f.f, ''); change(r.doc, r.cursor) }
    else if (act === 'link') { if (s === e || R.marksAt(doc, s, e, null).k === 'pre' || R.locate(doc, s).li !== R.locate(doc, e).li) { step.do = 'skip' } else change(R.setLink(doc, s, e, 'https://l.example/'), e) }
    else if (act === 'leave') { const L = R.lineAt(doc, cur); if (cur === anc && L.last && (L.k === 'pre' || L.k === 'q')) { const end = R.size(doc), r = R.insertText(doc, end, end, '\n', null); change(R.setKind(r.doc, r.cursor, r.cursor, 'p'), r.cursor) } }
    else if (act === 'paste') {
      step.text = pick(['*bold* and _it_', '- a\n- b', 'x\n> q\n```c\nd```', '<@U1> :wave:', 'plain'])
      const mk = R.marksAt(doc, s, e, typing)
      const r = mk.k === 'pre' || mk.c ? R.insertText(doc, s, e, step.text, R.formatAt(doc, s, typing)) : R.insertLines(doc, s, e, R.fromMarkup(step.text, dctx).map(l => l.k === 'p' ? { k: null, n: 0, cells: l.cells } : l))
      if (step.text && (mk.k === 'mixed' || (s !== e && mk.c !== R.formatAt(doc, s, typing).f.includes('c')))) { step.do = 'skip' } else change(r.doc, r.cursor)
    } else step.do = 'skip'
    if (step.select) { anc = cur; typing = null; step.a = step.c = toUnits(doc, cur) }
    steps.push(step); want.push(canon(doc).join('\n') + `\n@${toUnits(doc, cur)}`)
  }
  add('edit', k, steps, want)
}
for (let k = 0; k < 250; k++) script(k)

fs.mkdirSync(OUT, { recursive: true })
for (const op in all) fs.writeFileSync(path.join(OUT, op + '.jsonl'), all[op].map(x => JSON.stringify(x)).join('\n') + '\n')
fs.writeFileSync(path.join(OUT, 'names.json'), JSON.stringify({ people: PEOPLE, chats: CHATS, custom: { ...CUSTOM, shipit: 'alias:rocket' }, freq }))
console.log(Object.entries(all).map(([k, v]) => `${k} ${v.length}`).join(', '))

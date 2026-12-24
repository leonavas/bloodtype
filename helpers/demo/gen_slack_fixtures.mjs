// node gen_slack_fixtures.mjs [pasta lib do omaslack]
// Lê o Demo.js (sem alterar), congela o relógio em BASE e grava um estado por workspace.
// O slack.py desloca todo horário perto de BASE para o "agora".
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import vm from 'node:vm'
import { execFileSync } from 'node:child_process'

const HERE = import.meta.dirname
const LIB = path.resolve(process.argv[2] || path.join(HERE, '../../../omaslack/lib'))
const MEDIA = path.join(HERE, 'media/slack')
const BASE = 2000000000

const FixedDate = class extends Date {
  constructor(...a) { super(...(a.length ? a : [BASE * 1000])) }
  static now() { return BASE * 1000 }
}
const cache = {}
function load(name) {
  if (cache[name]) return cache[name]
  const deps = {}
  const src = fs.readFileSync(`${LIB}/${name}`, 'utf8').replace(/^\.pragma.*$/m, '')
    .replace(/^\.import\s+"([^"]+)"\s+as\s+(\w+)$/mg, (_, f, a) => { deps[a] = load(f); return '' })
  const ctx = vm.createContext({ console, encodeURIComponent, decodeURIComponent, Date: FixedDate, ...deps })
  vm.runInContext(src, ctx, { filename: name })
  return cache[name] = ctx
}

const demo = load('Demo.js')
fs.rmSync(MEDIA, { recursive: true, force: true })
fs.mkdirSync(MEDIA, { recursive: true })
fs.mkdirSync(path.join(HERE, 'fixtures'), { recursive: true })
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'bloody-demo-slack-'))
const seen = new Map()

function raster(uri, hint) {
  if (seen.has(uri)) return seen.get(uri)
  const svg = decodeURIComponent(uri.slice(uri.indexOf(',') + 1))
  const [w, h] = [/width="(\d+)"/, /height="(\d+)"/].map(r => Number(svg.match(r)[1]))
  const scale = w <= 132 ? 384 / w : 1
  const name = hint.toLowerCase().replace(/[^a-z0-9]+/g, '-') + '.png'
  const src = path.join(tmp, name + '.svg')
  fs.writeFileSync(src, svg)
  execFileSync('rsvg-convert', ['-w', String(w * scale), '-h', String(h * scale), src, '-o', path.join(tmp, name)])
  execFileSync('magick', [path.join(tmp, name), '-strip', '-colors', '192', '-define', 'png:compression-level=9', path.join(MEDIA, name)])
  const url = 'https://ca.slack-edge.com/bloody-demo/' + name
  seen.set(uri, url)
  return url
}
function walk(v, hint) {
  if (typeof v === 'string') return v.startsWith('data:image/svg') ? raster(v, hint) : v
  if (Array.isArray(v)) return v.map(x => walk(x, hint))
  if (v && typeof v === 'object') {
    const own = v.profile?.real_name || v.name || hint
    return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, walk(x, typeof own === 'string' ? own : hint)]))
  }
  return v
}

const emoji = 'https://emoji.slack-edge.com/bloody-demo/'
for (const team of ['T0DEMO', 'T0SIDE']) {
  const d = demo.spaces[team]
  const icon = raster(team === 'T0DEMO' ? demo.pics.acme : demo.pics.side, 'icone ' + d.name)
  const state = walk(JSON.parse(JSON.stringify(d)), d.name)
  for (const u of state.users) if (u.id === 'USLACKBOT') u.profile.image_72 = 'https://ca.slack-edge.com/bloody-demo/robo.png'
  if (state.custom.partyparrot) state.custom.partyparrot = emoji + 'partyparrot.gif'
  for (const f of state.files) if (f.external_type === 'gdrive') Object.assign(f, { pretty_type: 'Spreadsheet', url_private: 'https://docs.example/metricas', external_url: 'https://docs.example/metricas' })
  fs.writeFileSync(path.join(HERE, 'fixtures', team + '.json'), JSON.stringify({ base: BASE, icon, ...state }, null, 1) + '\n')
}

const robot = '<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192"><rect width="192" height="192" fill="#3f4d63"/><path d="M96 26v24" stroke="#fff" stroke-width="8"/><circle cx="96" cy="22" r="10" fill="#ffd166"/><rect x="38" y="50" width="116" height="94" rx="26" fill="#e8edf5"/><circle cx="72" cy="92" r="12" fill="#3f4d63"/><circle cx="120" cy="92" r="12" fill="#3f4d63"/><path d="M74 118q22 18 44 0" stroke="#3f4d63" stroke-width="8" fill="none" stroke-linecap="round"/></svg>'
fs.writeFileSync(path.join(tmp, 'robo.svg'), robot)
execFileSync('rsvg-convert', [path.join(tmp, 'robo.svg'), '-o', path.join(MEDIA, 'robo.png')])

const frames = []
for (let i = 0; i < 10; i++) {
  const a = i / 10 * 2 * Math.PI, x = 64 + 12 * Math.cos(a), y = 62 + 8 * Math.sin(a), hue = i * 36
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128"><path d="M${x - 30} 128 Q${x - 44} ${y} ${x} ${y - 34} Q${x + 44} ${y} ${x + 30} 128z" fill="hsl(${hue} 85% 58%)"/><path d="M${x + 14} ${y - 14} q34 0 30 26 q-20 4 -34 -8z" fill="#ffcf5c"/><circle cx="${x + 2}" cy="${y - 10}" r="9" fill="#fff"/><circle cx="${x + 4}" cy="${y - 10}" r="4.5" fill="#222"/><path d="M${x - 8} ${y - 34} q-14 -20 6 -22 q-4 8 8 20z" fill="hsl(${hue + 40} 85% 48%)"/></svg>`
  const f = path.join(tmp, `ave${i}`)
  fs.writeFileSync(f + '.svg', svg)
  execFileSync('rsvg-convert', [f + '.svg', '-o', f + '.png'])
  frames.push(f + '.png')
}
execFileSync('magick', ['-delay', '5', '-dispose', 'background', ...frames, '-loop', '0', '-colors', '48', path.join(MEDIA, 'partyparrot.gif')])
const deploy = '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128"><circle cx="64" cy="64" r="60" fill="#2bb58a"/><path d="M34 66l20 20 40-44" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
fs.writeFileSync(path.join(tmp, 'deployed.svg'), deploy)
execFileSync('rsvg-convert', [path.join(tmp, 'deployed.svg'), '-o', path.join(MEDIA, 'deployed.png')])
fs.rmSync(tmp, { recursive: true, force: true })
console.log(fs.readdirSync(MEDIA).join(' '))

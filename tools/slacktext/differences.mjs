// After a wanted change: run the tests, look at /tmp/slacktext-*.jsonl, then run this to accept them with a reason.
import fs from 'fs'; import path from 'path'; import { ROOT } from './load.mjs'
const dir = path.join(ROOT, 'pkg/slacktext/vectors'), file = path.join(dir, 'differences.jsonl')
const text = x => typeof x.in === 'string' ? x.in : x.in.text || ''
const WHY = {
  mrkdwn: x => /\ue000/.test(text(x)) ? 'search marks become FOUND' : /< (b|y) >/.test(text(x)) ? 'an address that is not http, https, mailto or tel is plain text' : /[*_~]</.test(text(x)) && 'a link right after a mark stays whole',
  markdown: (x, g) => /\|:?-:?(\||\n|$)/.test(text(x)) && g.got.some(l => l.startsWith('table')) ? 'one dash is enough in the rule of a table, as in GFM' : 'no empty line before a rule, a heading or a table', message: x => x.in.ts === '6.1' && 'no empty line before a rule, a heading or a table',
  mention: x => text(x).includes('`') && 'a mention inside code does not call',
  reload: () => ':name: next to a letter is drawn as an emoji, and stays one when the message is edited',
  rich: (x, g) => g.got.some(l => l.includes('@group')) ? 'a user group shows its name, never its id' : JSON.stringify(x.in).includes('javascript:') ? 'an address that is not http, https, mailto or tel is plain text' : g.got.some(l => /^c .*(\{h|\[\[)/.test(l)) ? 'links and mentions work inside a code block' : /\\n"/.test(JSON.stringify(x.in)) && 'a line end that closes inline code is not an empty line',
  flat: x => x.in.blocks ? 'the preview has the emoji of a header, and no table rules' : text(x).includes('`') && 'the preview shows code as it is written',
  emoji_name: () => 'one name, one emoji: a name that two emoji have is listed once',
  emoji_words: () => 'a phrase in two words counts also when the table has it in one word',
  whatsapp: x => { const t = text(x); return /"\*a\*"/.test(t) ? 'marks work next to a quotation mark' : t === 'A.COM' ? 'the ending of a host name can be in capitals' : /(^|[^`])```(?!`)/.test(t) && t.split('```').length % 2 === 0 ? 'three back quotes without a pair stay as they are' : /```[^`]*```/.test(t) ? 'a code block with lines stands alone, and the text after code does not start a list' : /_[a-z0-9]*@/.test(t) ? 'an address does not take the mark before it' : /\*\*/.test(t) && 'two marks together do not close bold' }
}
const out = []
for (const f of fs.readdirSync('/tmp').filter(f => /^slacktext-\w+\.jsonl$/.test(f))) {
  const op = f.slice(10, -6), by = Object.fromEntries(fs.readFileSync(path.join(dir, op + '.jsonl'), 'utf8').trim().split('\n').map(l => JSON.parse(l)).map(x => [x.id, x]))
  for (const l of fs.readFileSync('/tmp/' + f, 'utf8').trim().split('\n')) {
    const g = JSON.parse(l), why = WHY[op] && WHY[op](by[g.id], g)
    if (why) out.push({ id: g.id, got: g.got, why }); else console.log('no reason:', g.id, JSON.stringify(by[g.id].in), '\n  -', by[g.id].want.join('\n    '), '\n  +', g.got.join('\n    '))
  }
}
fs.writeFileSync(file, out.map(x => JSON.stringify(x)).join('\n') + '\n')
const n = {}; for (const x of out) (n[x.id.split('/')[0] + ': ' + x.why] ||= []).push(x.id); for (const k in n) console.log(n[k].length, k)

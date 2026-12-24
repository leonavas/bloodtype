import fs from 'fs'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url'
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')
const cache = {}
export function load(app, name) {
  const key = `${app}/${name}`
  if (cache[key]) return cache[key]
  const deps = {}
  const src = fs.readFileSync(path.join(ROOT, '..', app, 'lib', name), 'utf8').replace(/^\.pragma.*$/m, '')
    .replace(/^\.import\s+"([^"]+)"\s+as\s+(\w+)$/mg, (_, f, a) => { deps[a] = load(app, f); return '' })
  const ctx = vm.createContext({ console, ...deps })
  vm.runInContext('Date.now = () => 1790000000123', ctx)
  vm.runInContext(src, ctx, { filename: name })
  return cache[key] = ctx
}

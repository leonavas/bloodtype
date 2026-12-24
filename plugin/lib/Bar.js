.pragma library

var LIMIT = 262144

function parse(line) {
  if (typeof line !== "string" || line.length === 0 || line.length > LIMIT) return null
  try {
    var x = JSON.parse(line)
    return x && typeof x === "object" && !Array.isArray(x) && typeof x.e === "string" ? x : null
  } catch (e) {
    return null
  }
}

// A list inside a model comes back as a list of Qt, which Array.isArray refuses.
function list(x, most) { return x && typeof x === "object" && typeof x.length === "number" ? Array.prototype.slice.call(x, 0, most || 20) : [] }
function count(x) { return typeof x === "number" && isFinite(x) && x > 0 ? Math.floor(x) : 0 }
function clip(x, most) {
  var s = x === undefined || x === null ? "" : String(x)
  return s.length > most ? s.slice(0, most - 1) + "…" : s
}
function color(x, fallback) { return /^#[0-9a-fA-F]{6}$/.test(String(x || "")) ? String(x) : fallback }

// Only a file that the app has on this disk, never an address.
function picture(path) {
  var p = String(path || "")
  if (p.charAt(0) !== "/" || p.charAt(1) === "/" || p.length > 4096) return ""
  return "file://" + p.split("/").map(encodeURIComponent).join("/")
}

function escape(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;")
}

function marked(text, m) {
  var s = text
  if (m & 1) s = "<b>" + s + "</b>"
  if (m & 2) s = "<i>" + s + "</i>"
  if (m & 4) s = "<s>" + s + "</s>"
  return s
}

function moves(message) { return list(message.runs, 60).some(function(r) { return r.moves === true && picture(r.p) !== "" }) }

function html(message, px) {
  var out = message.by ? "<b>" + escape(clip(message.by, 60)) + "</b>  " : ""
  list(message.runs, 60).forEach(function(r) {
    var src = picture(r.p)
    out += src !== "" ? '<img src="' + src + '" width="' + px + '" height="' + px + '" align="middle">'
                      : marked(escape(clip(r.t, 400)), count(r.m))
  })
  return out
}

// One piece for each word, for a line with pictures that move: a text item cannot hold those.
function pieces(message) {
  var out = []
  if (message.by) clip(message.by, 60).split(/\s+/).forEach(function(w) { out.push({ html: "<b>" + escape(w) + "</b>&nbsp;", src: "", moves: false }) })
  list(message.runs, 60).forEach(function(r) {
    var src = picture(r.p)
    if (src !== "") { out.push({ html: "", src: src, moves: r.moves === true }); return }
    var parts = clip(r.t, 400).split(/(\s+)/)
    for (var i = 0; i < parts.length; i += 2) {
      var gap = i + 1 < parts.length ? "&nbsp;" : ""
      if (parts[i] !== "" || gap !== "") out.push({ html: marked(escape(parts[i]), count(r.m)) + gap, src: "", moves: false })
    }
  })
  return out
}

function badgeLabel(n) { return n > 99 ? "99+" : String(n) }

function directCount(s, threads) {
  return Math.max(0, count(s.direct) - (threads ? 0 : count(s.named)))
}

function channelCount(s, mode, mentionsOnly, threads) {
  if (mode === "None") return 0
  var n = count(s.mentions)
  if (mode === "Mentions") return n
  if (!mentionsOnly) n += count(s.channels) + (mode === "All unread" ? count(s.silentChannels) : 0)
  return n + (threads ? count(s.replies) : 0)
}

function pad(n) { return n < 10 ? "0" + n : String(n) }

function dayOffset(when, now) {
  return Math.round((new Date(when.getFullYear(), when.getMonth(), when.getDate()) - new Date(now.getFullYear(), now.getMonth(), now.getDate())) / 86400000)
}

function dayDate(offset, nowSec) {
  var now = new Date(nowSec * 1000)
  return new Date(now.getFullYear(), now.getMonth(), now.getDate() + offset)
}

function pickerTarget(offset, hour, minute, nowSec) {
  var day = dayDate(offset, nowSec)
  return new Date(day.getFullYear(), day.getMonth(), day.getDate(), hour, minute, 0).getTime() / 1000
}

function pickerDefault(nowSec) {
  var hour = new Date(nowSec * 1000).getHours() + 2
  return { day: hour >= 24 ? 1 : 0, hour: hour % 24, minute: 0 }
}

function minutesUntil(target, nowSec) { return target > nowSec ? Math.ceil((target - nowSec) / 60) : 0 }

function minutesUntilTomorrow(nowSec) {
  var now = new Date(nowSec * 1000)
  return Math.max(1, minutesUntil(pickerTarget(now.getHours() >= 4 ? 1 : 0, 8, 0, nowSec), nowSec))
}

function relative(at, nowSec) {
  var d = Math.max(0, nowSec - count(at))
  if (count(at) === 0) return { key: "", n: 0 }
  if (d < 60) return { key: "ago.now", n: 0 }
  if (d < 3600) return { key: "ago.minutes", n: Math.floor(d / 60) }
  if (d < 86400) return { key: "ago.hours", n: Math.floor(d / 3600) }
  return { key: "ago.days", n: Math.floor(d / 86400) }
}

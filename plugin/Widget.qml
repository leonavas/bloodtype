import QtQuick
import QtQuick.Effects
import QtQuick.Window
import Quickshell
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "lib/Bar.js" as Bar

BarWidget {
  id: root
  moduleName: "leonavas.bloody-chat"

  readonly property string iconStyle: String(setting("iconStyle", "Outline"))
  readonly property string glyph: String(setting("glyph", "󰭹"))
  readonly property int glyphSize: Math.max(0, Math.min(32, Number(setting("glyphSize", 0)) || 0))
  readonly property real glyphOffsetY: Number(setting("glyphOffsetY", 0)) || 0
  readonly property string badgeStyle: String(setting("badge", "Count"))
  readonly property bool combinedBadge: setting("badgeLayout", "Split") === "Combined"
  readonly property string channelBadge: String(setting("channelBadge", "Unread"))
  readonly property real badgeScale: Math.max(0.2, Math.min(0.9, Number(setting("badgeScale", 0.45)) || 0.45))
  readonly property bool tintWhenUnread: setting("tintWhenUnread", false) === true
  readonly property bool dimWhenClosed: setting("dimWhenClosed", true) !== false
  readonly property bool hideWhenNotRunning: setting("hideWhenNotRunning", false) === true
  readonly property bool middleClickCloses: setting("middleClickCloses", true) !== false
  readonly property bool hoverPreview: setting("hoverPreview", true) !== false
  readonly property int previewRows: Math.max(1, Math.min(20, Number(setting("previewRows", 6)) || 6))
  readonly property int previewMessages: Math.max(1, Math.min(5, Number(setting("previewMessages", 3)) || 3))
  readonly property bool previewChannels: setting("previewChannels", false) === true
  readonly property bool channelMentionsOnly: setting("channelMentionsOnly", false) === true
  readonly property bool showReactions: setting("showReactions", true) !== false
  readonly property bool showThreads: setting("showThreads", true) !== false
  readonly property string mutedIndicator: String(setting("mutedIndicator", "Bell"))

  readonly property color foreground: bar ? bar.barForeground : Commons.Color.foreground
  readonly property color directColor: colorSetting("directColor", "#b65f4e", bar ? bar.urgent : Commons.Color.urgent)
  readonly property color channelColor: colorSetting("channelColor", "#467996", directColor)
  readonly property string fontFamily: bar ? bar.fontFamily : Style.font.family

  function colorSetting(key, usual, empty) {
    var v = String(root.setting(key, usual)).trim()
    return v === "" ? empty : v
  }

  Commons.Translations { id: strings; directory: Qt.resolvedUrl("i18n") }
  function t(key) { return strings.t(key) }
  function tn(key, n) { return strings.tn(key, n).arg(Commons.I18n.formatNumber(n)) }

  // Settings that the app has too. One that is not set here follows the app.
  readonly property var sharedKeys: ["specialWorkspace", "openInSpecial", "launchForeground", "autoStart", "notifications", "notificationText"]
  readonly property var sharedDefaults: ({ specialWorkspace: "scratchpad", openInSpecial: false, launchForeground: true, autoStart: false, notifications: true, notificationText: true, hides: true })
  readonly property var sharedOptions: {
    var out = {}
    root.sharedKeys.forEach(function(k) { var v = root.setting(k, null); if (v !== null) out[k] = v })
    var hides = root.setting("hideMode", null)
    if (hides !== null) out.hides = hides !== "Never hide"
    return out
  }
  function shared(key) {
    if (root.sharedOptions[key] !== undefined) return root.sharedOptions[key]
    var o = root.facts.options
    return o && o[key] !== undefined ? o[key] : root.sharedDefaults[key]
  }

  function writeSetting(key, value) {
    var shell = root.bar ? root.bar.shell : null
    if (!shell || typeof shell.updateEntryInline !== "function") return
    var merged = JSON.parse(JSON.stringify(root.settings || {}))
    merged[key] = value
    shell.updateEntryInline(root.moduleName, merged)
  }

  function isPrimary() {
    var peers = root.bar && typeof root.bar.moduleWidgets === "function" ? root.bar.moduleWidgets(root.moduleName) : []
    return peers.length === 0 || peers[0] === root
  }

  App {
    id: app
    command: String(root.setting("command", "bloody"))
    options: root.sharedOptions
    card: root.popupOpen ? { op: "card", open: true, rows: root.previewRows, messages: root.previewMessages, quiet: root.previewChannels,
                             mentionsOnly: root.channelMentionsOnly, threads: root.showThreads, reactions: root.showReactions }
                         : { op: "card", open: false }
    onReaction: function(emoji) { if (root.showReactions && root.visible && !root.muted) floats.add(emoji) }
    onSettingChanged: function(key, value) {
      if (!root.isPrimary()) return
      if (key === "hides") root.writeSetting("hideMode", value === false ? "Never hide" : "Special workspace")
      else if (root.sharedKeys.indexOf(key) >= 0 && typeof value === typeof root.sharedDefaults[key]) root.writeSetting(key, value)
    }
  }

  readonly property var facts: app.facts
  readonly property bool online: app.online
  readonly property bool signedIn: root.online && root.facts.signedIn === true
  readonly property string windowState: root.online ? String(root.facts.window || "closed") : "closed"
  readonly property bool muted: root.signedIn && root.facts.paused === true
  readonly property int waiting: root.signedIn ? Bar.count(root.facts.waiting) : 0
  readonly property var accounts: root.online ? Bar.list(root.facts.accounts, 32) : []
  // One line for all of them when they end together.
  readonly property var pauses: {
    var on = root.accounts.filter(function(a) { return a.pausedUntil !== undefined })
    var same = on.length > 1 && on.length === root.accounts.length
      && on.every(function(a) { return a.pausedUntil === on[0].pausedUntil && a.byYou === on[0].byYou })
    return same ? [{ key: "", name: "", pausedUntil: on[0].pausedUntil, byYou: on[0].byYou }] : on
  }

  property real nowSec: Date.now() / 1000
  function tick() { root.nowSec = Date.now() / 1000 }
  Timer { interval: 20000; repeat: true; running: true; onTriggered: root.tick() }

  function ago(at) {
    var r = Bar.relative(at, root.nowSec)
    return r.key === "" ? "" : r.n === 0 ? root.t(r.key) : root.t(r.key).arg(Commons.I18n.formatNumber(r.n))
  }
  function dayName(offset) {
    if (offset === 0) return root.t("day.today")
    if (offset === 1) return root.t("day.tomorrow")
    return Bar.dayDate(offset, root.nowSec).toLocaleDateString(Qt.locale(Commons.I18n.formatLocale), root.t("day.format"))
  }
  function clock(sec) {
    var when = new Date(sec * 1000)
    var hm = when.toLocaleTimeString(Qt.locale(Commons.I18n.formatLocale), root.facts.clock24 === false ? "h:mm AP" : "HH:mm")
    var days = Bar.dayOffset(when, new Date(root.nowSec * 1000))
    if (days <= 0) return hm
    if (days === 1) return root.t("clock.tomorrow").arg(hm)
    return when.toLocaleDateString(Qt.locale(Commons.I18n.formatLocale), days <= 6 ? "ddd" : root.t("day.format")) + " " + hm
  }
  function pauseText(p) {
    var body = p.byYou === false ? (p.pausedUntil > 0 ? root.t("dnd.until").arg(root.clock(p.pausedUntil)) : root.t("dnd"))
                                 : (p.pausedUntil > 0 ? root.t("pause.until").arg(root.clock(p.pausedUntil)) : root.t("pause.on"))
    return root.accounts.length > 1 && p.key !== "" ? Bar.clip(p.name, 24) + ": " + body : body
  }

  function toggle() {
    root.popupOpen = false
    if (!app.send({ op: "toggle" })) app.start(["--toggle"])
  }
  function openLink(link) {
    root.popupOpen = false
    app.ask({ op: "open", link: link })
  }
  function ask(request) { app.ask(request) }

  property var leaving: ({})
  property var reading: []

  function markRead(link) {
    if (root.leaving[link]) return false
    var next = Object.assign({}, root.leaving)
    next[link] = true
    root.leaving = next
    root.reading = root.reading.concat([link])
    readTimer.restart()
    return true
  }
  Timer {
    id: readTimer
    interval: 640
    onTriggered: {
      root.reading.forEach(function(l) { app.send({ op: "read", link: l }) })
      root.reading = []
      returnTimer.restart()
    }
  }
  Timer {
    id: returnTimer
    interval: 4000
    onTriggered: {
      var keep = {}
      root.reading.forEach(function(l) { keep[l] = true })
      root.leaving = keep
    }
  }

  Timer {
    interval: 2500
    running: true
    onTriggered: if (root.shared("autoStart") === true && !root.online && root.isPrimary()) app.start(["--autostart"])
  }

  property bool popupOpen: false
  property bool menuOpen: false
  function close() {
    root.popupOpen = false
    root.menuOpen = false
  }
  onMenuOpenChanged: if (root.menuOpen) { root.popupOpen = false; root.tick() }
  onPopupOpenChanged: if (root.popupOpen) root.tick()

  readonly property bool cardAvailable: !root.menuOpen && (root.hoverPreview || !root.signedIn)
  readonly property bool hovered: button.tooltipHovered || card.containsMouse
  onCardAvailableChanged: if (!root.cardAvailable) root.popupOpen = false
  onHoveredChanged: {
    if (root.hovered && root.cardAvailable) {
      closeTimer.stop()
      if (!root.popupOpen) openTimer.restart()
    } else {
      openTimer.stop()
      if (root.popupOpen) closeTimer.restart()
    }
  }
  Timer { id: openTimer; interval: 350; onTriggered: if (root.hovered && root.cardAvailable) root.popupOpen = true }
  Timer { id: closeTimer; interval: 250; onTriggered: if (!root.hovered) root.popupOpen = false }

  visible: root.online || app.starting || !root.hideWhenNotRunning
  implicitWidth: root.visible ? button.implicitWidth : 0
  implicitHeight: root.visible ? button.implicitHeight : 0

  readonly property bool badgesOn: root.signedIn && !root.muted && root.badgeStyle !== "None"
  readonly property int directCount: root.badgesOn ? Bar.directCount(root.facts, root.showThreads) : 0
  readonly property int channelCount: root.badgesOn ? Bar.channelCount(root.facts, root.channelBadge, root.channelMentionsOnly, root.showThreads) : 0
  readonly property bool anyBadge: root.directCount > 0 || root.channelCount > 0
  readonly property color badgeColor: root.directCount > 0 ? root.directColor : root.channelColor
  readonly property color inkColor: root.anyBadge && root.tintWhenUnread ? root.badgeColor : root.foreground
  readonly property real markOpacity: root.muted && root.mutedIndicator === "Bell" ? 0.45 : 1
  readonly property url markSource: Qt.resolvedUrl("assets/mono.svg")
  readonly property url colorSource: Qt.resolvedUrl("assets/color.svg")

  readonly property string tooltip: {
    if (app.missing) return root.t("tip.missing")
    if (app.starting) return root.t("tip.starting")
    if (!root.online) return root.t("tip.closed")
    if (!root.signedIn) return root.t("tip.signin")
    if (root.muted) return root.t("tip.paused")
    if (root.waiting > 0) return root.tn("tip.waiting", root.waiting)
    return root.windowState === "parked" ? root.t("tip.hidden") : "Bloody Chat"
  }

  BarIconButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: ""
    iconComponent: root.iconStyle === "Glyph" ? glyphIcon : root.iconStyle === "Mono" ? monoIcon : root.iconStyle === "Color" ? colorIcon : outlineIcon
    active: root.anyBadge
    useActiveColor: root.tintWhenUnread
    dimmed: (root.dimWhenClosed && (!root.signedIn || root.windowState === "closed")) || (root.muted && root.mutedIndicator === "Dim")
    tooltipText: root.cardAvailable ? "" : root.tooltip
    onPressed: function(mouseButton) {
      if (mouseButton === Qt.RightButton) {
        root.menuOpen = !root.menuOpen
      } else if (mouseButton === Qt.MiddleButton) {
        if (root.middleClickCloses) app.send({ op: "hide" })
      } else {
        root.menuOpen = false
        root.toggle()
      }
    }
  }

  component Mark: Image {
    width: Style.bar.iconCanvas
    height: Style.bar.iconCanvas
    opacity: root.markOpacity
    fillMode: Image.PreserveAspectFit
    sourceSize.width: Math.round(Style.bar.iconCanvas * Screen.devicePixelRatio)
    sourceSize.height: Math.round(Style.bar.iconCanvas * Screen.devicePixelRatio)
    smooth: true
  }

  Component { id: colorIcon; Mark { source: root.colorSource } }

  Component {
    id: outlineIcon
    Mark {
      source: root.markSource
      layer.enabled: true
      layer.smooth: true
      layer.effect: MultiEffect {
        shadowEnabled: true
        shadowColor: "#000000"
        shadowOpacity: 0.7
        shadowBlur: 0.2
        blurMax: 6
        shadowScale: 1.05
        shadowHorizontalOffset: 0
        shadowVerticalOffset: 0
      }
    }
  }

  Component {
    id: monoIcon
    Mark {
      source: root.markSource
      layer.enabled: true
      layer.smooth: true
      layer.effect: MultiEffect {
        colorization: 1
        colorizationColor: root.inkColor
        Behavior on colorizationColor { ColorAnimation { duration: Style.duration(160) } }
      }
    }
  }

  Component {
    id: glyphIcon
    Item {
      opacity: root.markOpacity
      TextMetrics {
        id: glyphInk
        font: glyphText.font
        text: root.glyph
      }
      Text {
        id: glyphText
        textFormat: Text.PlainText
        anchors.centerIn: parent
        anchors.horizontalCenterOffset: glyphText.implicitWidth / 2 - (glyphInk.tightBoundingRect.x + Math.max(1, glyphInk.tightBoundingRect.width) / 2)
        anchors.verticalCenterOffset: root.glyphOffsetY
        text: root.glyph
        color: root.inkColor
        font.family: root.fontFamily
        font.pixelSize: root.glyphSize > 0 ? root.glyphSize : Math.max(8, Style.bar.iconFont)
        renderType: Text.NativeRendering
        Behavior on color { ColorAnimation { duration: Style.duration(160) } }
      }
    }
  }

  component CornerBadge: Rectangle {
    id: badge

    property int count: 0
    property int side: 1
    readonly property bool dot: root.badgeStyle === "Dot"

    visible: badge.count > 0
    z: 2
    height: badge.dot ? Math.round(Style.bar.iconCanvas * root.badgeScale) : Math.round(digits.implicitHeight + Style.space(1))
    width: badge.dot ? height : Math.max(height, Math.round(digits.implicitWidth + Style.space(5)))
    radius: height / 2

    readonly property int reachX: badge.dot ? Math.round((Style.bar.iconCanvas - height) / 2) : Math.round(Style.bar.iconCanvas / 2)
    readonly property int reachY: badge.dot ? reachX : Math.round(Style.bar.iconCanvas / 2 + 1)

    anchors.centerIn: parent
    anchors.horizontalCenterOffset: Math.min(reachX, Math.max(0, Math.round((root.width - width) / 2)))
    anchors.verticalCenterOffset: badge.side * Math.min(reachY, Math.max(0, Math.round((root.height - height) / 2)))

    CountText {
      id: digits
      visible: !badge.dot
      text: Bar.badgeLabel(badge.count)
      color: "#ffffff"
      font.family: root.fontFamily
      font.pixelSize: Math.max(7, Math.round(Style.font.caption * 0.85))
      font.bold: true
      renderType: Text.NativeRendering
    }
  }

  CornerBadge {
    count: root.combinedBadge ? root.directCount + root.channelCount : root.directCount
    color: root.combinedBadge ? root.badgeColor : root.directColor
  }
  CornerBadge {
    side: -1
    count: root.combinedBadge ? 0 : root.channelCount
    color: root.channelColor
  }

  Text {
    readonly property int corner: Math.round(Style.bar.iconCanvas / 2 - 1)
    visible: root.muted && root.mutedIndicator === "Bell"
    z: 2
    textFormat: Text.PlainText
    text: "󰂛"
    color: root.foreground
    style: Text.Outline
    styleColor: Qt.rgba(Commons.Color.background.r, Commons.Color.background.g, Commons.Color.background.b, 1)
    font.family: root.fontFamily
    font.pixelSize: Math.max(8, Math.round(Style.bar.iconCanvas * 0.6))
    renderType: Text.NativeRendering
    anchors.centerIn: parent
    anchors.horizontalCenterOffset: Math.min(corner, Math.max(0, Math.round((root.width - implicitWidth) / 2)))
    anchors.verticalCenterOffset: Math.min(corner, Math.max(0, Math.round((root.height - implicitHeight) / 2)))
  }

  Floats {
    id: floats
    widget: root
    edge: root.bar ? String(root.bar.position || "top") : "top"
    barSize: root.barSize
    fontFamily: root.fontFamily
  }

  Card {
    id: card
    widget: root
    link: app
    anchorItem: root
    bar: root.bar
    owner: root
    open: root.popupOpen
  }

  Menu {
    widget: root
    link: app
    anchorItem: root
    bar: root.bar
    owner: root
    open: root.menuOpen
  }
}

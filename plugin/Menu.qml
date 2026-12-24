import QtQuick
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "lib/Bar.js" as Bar

// The right-click menu.
PopupCard {
  id: root

  required property var widget
  required property var link

  readonly property color fg: root.bar ? root.bar.foreground : Commons.Color.foreground
  readonly property bool online: root.widget.online
  readonly property bool signedIn: root.widget.signedIn
  readonly property string update: String(root.widget.facts.update || "")
  readonly property var presence: root.widget.accounts.filter(function(a) { return a.away !== undefined })
  readonly property bool away: root.presence.length > 0 && root.presence.every(function(a) { return a.away })

  contentWidth: root.fittedContentWidth(Style.space(250))
  contentHeight: root.fittedContentHeight(column.implicitHeight)

  // -1 pauses every account.
  property int pauseIndex: -1
  readonly property var pauseAccount: root.widget.accounts[root.pauseIndex] || null
  property bool picking: false
  property int day: 0
  property int hour: 0
  property int minute: 0
  readonly property real target: Bar.pickerTarget(root.day, root.hour, root.minute, root.widget.nowSec)
  readonly property bool valid: Bar.minutesUntil(root.target, root.widget.nowSec) > 0

  onOpenChanged: if (root.open) { root.picking = false; root.pauseIndex = -1; flick.contentY = 0 }

  function pick() {
    var d = Bar.pickerDefault(root.widget.nowSec)
    root.day = d.day
    root.hour = d.hour
    root.minute = d.minute
    root.picking = !root.picking
  }
  function pause(minutes) {
    root.widget.close()
    root.widget.ask({ op: "pause", minutes: minutes, account: root.pauseAccount ? root.pauseAccount.key : "" })
  }
  function ask(request) { root.widget.close(); root.widget.ask(request) }
  function flip(key, value) { root.widget.close(); root.widget.writeSetting(key, value) }

  component Entry: Rectangle {
    id: entry

    property string label: ""
    property bool checkable: false
    property bool checked: false
    property bool heading: false
    property int indent: 0
    signal activated()

    width: column.width
    height: label.implicitHeight + Style.space(12)
    radius: Math.min(Style.cornerRadius, Style.space(8))
    color: !entry.heading && entry.enabled && area.containsMouse ? Qt.rgba(root.fg.r, root.fg.g, root.fg.b, 0.08) : "transparent"
    opacity: !entry.enabled ? 0.4 : entry.heading ? 0.62 : 1

    Text {
      id: label
      textFormat: Text.PlainText
      x: Style.space(8) + entry.indent
      width: entry.width - x - (entry.checkable ? check.width + Style.space(14) : Style.space(8))
      anchors.verticalCenter: parent.verticalCenter
      text: entry.label
      elide: Text.ElideRight
      color: root.fg
      font.family: root.widget.fontFamily
      font.pixelSize: Style.font.bodySmall
    }
    Text {
      id: check
      textFormat: Text.PlainText
      visible: entry.checkable && entry.checked
      anchors.right: parent.right
      anchors.rightMargin: Style.space(8)
      anchors.verticalCenter: parent.verticalCenter
      text: "󰄬"
      color: root.fg
      font.family: root.widget.fontFamily
      font.pixelSize: Style.font.bodySmall
    }
    MouseArea {
      id: area
      anchors.fill: parent
      enabled: !entry.heading
      hoverEnabled: true
      cursorShape: Qt.PointingHandCursor
      onClicked: entry.activated()
    }
  }

  component Arrow: Text {
    id: arrow
    property bool on: true
    signal pressed()
    textFormat: Text.PlainText
    anchors.verticalCenter: parent.verticalCenter
    color: root.fg
    opacity: !arrow.on ? 0.25 : arrowArea.containsMouse ? 1 : 0.62
    font.family: root.widget.fontFamily
    font.pixelSize: Style.font.body
    MouseArea {
      id: arrowArea
      anchors.fill: parent
      anchors.margins: -Style.space(5)
      enabled: arrow.on
      hoverEnabled: true
      cursorShape: Qt.PointingHandCursor
      onClicked: arrow.pressed()
    }
  }

  component Stepper: Item {
    id: stepper

    property string label: ""
    property bool back: true
    property bool forward: true
    signal stepped(int by)

    implicitWidth: Style.space(72)
    implicitHeight: value.implicitHeight + Style.space(10)

    WheelHandler {
      acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
      onWheel: function(event) {
        if (event.angleDelta.y > 0 && stepper.forward) stepper.stepped(1)
        else if (event.angleDelta.y < 0 && stepper.back) stepper.stepped(-1)
      }
    }
    Arrow { id: left; anchors.left: parent.left; text: Commons.I18n.rightToLeft ? "󰅂" : "󰅁"; on: stepper.back; onPressed: stepper.stepped(-1) }
    Text {
      id: value
      textFormat: Text.PlainText
      anchors.left: left.right
      anchors.right: right.left
      anchors.verticalCenter: parent.verticalCenter
      horizontalAlignment: Text.AlignHCenter
      elide: Text.ElideRight
      text: stepper.label
      color: root.fg
      font.family: root.widget.fontFamily
      font.pixelSize: Style.font.bodySmall
      font.bold: true
    }
    Arrow { id: right; anchors.right: parent.right; text: Commons.I18n.rightToLeft ? "󰅁" : "󰅂"; on: stepper.forward; onPressed: stepper.stepped(1) }
  }

  Flickable {
    id: flick
    anchors.fill: parent
    contentHeight: column.implicitHeight
    interactive: contentHeight > height
    clip: interactive
    boundsBehavior: Flickable.StopAtBounds

    Column {
      id: column
      width: parent.width
      spacing: Style.space(1)

      Entry {
        visible: root.online && !root.signedIn
        label: root.widget.t("menu.signin")
        onActivated: root.ask({ op: "dialog", name: "accounts" })
      }
      Entry {
        label: root.widget.t(root.widget.windowState === "closed" ? "menu.open" : root.widget.windowState === "parked" ? "menu.show"
          : root.widget.windowState === "focused" && root.widget.shared("hides") ? "menu.hide" : "menu.focus")
        onActivated: { root.widget.close(); root.widget.toggle() }
      }
      Entry {
        visible: root.update === "available" || root.update === "updating" || root.update === "restart" || root.update === "manual"
        enabled: root.update !== "updating"
        label: root.update === "updating" ? root.widget.t("update.running")
          : root.widget.t(root.update === "restart" ? "menu.restart" : "menu.update").arg(Bar.clip(root.widget.facts.newVersion, 24))
        onActivated: root.ask({ op: "update" })
      }
      Entry {
        visible: root.online && root.widget.facts.updates === true && (root.update === "" || root.update === "checking")
        enabled: root.update === ""
        label: root.widget.t(root.update === "" ? "menu.check" : "menu.checking")
        onActivated: root.ask({ op: "checkUpdate" })
      }

      PanelSeparator { foreground: root.fg }

      Entry { label: root.widget.t("menu.autoStart"); checkable: true; checked: root.widget.shared("autoStart") === true; onActivated: root.flip("autoStart", !checked) }
      Entry { label: root.widget.t("menu.foreground"); checkable: true; checked: root.widget.shared("launchForeground") === true; onActivated: root.flip("launchForeground", !checked) }
      Entry { label: root.widget.t("menu.special"); checkable: true; checked: root.widget.shared("openInSpecial") === true; onActivated: root.flip("openInSpecial", !checked) }
      Entry { label: root.widget.t("menu.group"); checkable: true; checked: root.widget.combinedBadge; onActivated: root.flip("badgeLayout", checked ? "Split" : "Combined") }
      Entry { label: root.widget.t("menu.mentions"); checkable: true; checked: root.widget.channelMentionsOnly; onActivated: root.flip("channelMentionsOnly", !checked) }
      Entry { label: root.widget.t("menu.threads"); checkable: true; checked: root.widget.showThreads; onActivated: root.flip("showThreads", !checked) }
      Entry { label: root.widget.t("menu.reactions"); checkable: true; checked: root.widget.showReactions; onActivated: root.flip("showReactions", !checked) }
      Entry { label: root.widget.t("menu.notifications"); checkable: true; checked: root.widget.shared("notifications") === true; onActivated: root.flip("notifications", !checked) }

      Column {
        visible: root.signedIn
        width: parent.width
        spacing: parent.spacing

        PanelSeparator { foreground: root.fg }

        Repeater {
          model: root.widget.pauses
          Entry {
            required property var modelData
            label: root.widget.accounts.length > 1 && modelData.key !== "" ? root.widget.t("menu.resumeOne").arg(Bar.clip(modelData.name, 24)) : root.widget.t("menu.resume")
            onActivated: root.ask({ op: "resume", account: modelData.key })
          }
        }
        Entry { heading: true; label: root.widget.t("menu.pause") }
        Stepper {
          visible: root.widget.accounts.length > 1
          x: Style.space(18)
          width: parent.width - x - Style.space(8)
          label: root.pauseAccount ? Bar.clip(root.pauseAccount.name, 40) : root.widget.t("menu.everyone")
          onStepped: function(by) {
            var n = root.widget.accounts.length + 1
            root.pauseIndex = (root.pauseIndex + 1 + by + n) % n - 1
          }
        }
        Entry { indent: Style.space(10); label: root.widget.t("pause.30m"); onActivated: root.pause(30) }
        Entry { indent: Style.space(10); label: root.widget.t("pause.1h"); onActivated: root.pause(60) }
        Entry { indent: Style.space(10); label: root.widget.t("pause.2h"); onActivated: root.pause(120) }
        Entry { indent: Style.space(10); label: root.widget.t("pause.tomorrow"); onActivated: root.pause(Bar.minutesUntilTomorrow(Date.now() / 1000)) }
        Entry { indent: Style.space(10); label: root.widget.t("pause.pick"); onActivated: root.pick() }

        Column {
          visible: root.picking
          width: parent.width

          Stepper {
            x: Style.space(18)
            width: parent.width - x - Style.space(8)
            label: root.widget.dayName(root.day)
            back: root.day > 0
            forward: root.day < 30
            onStepped: function(by) { root.day = Math.max(0, Math.min(30, root.day + by)) }
          }
          Row {
            x: Style.space(18)
            spacing: Style.space(4)
            Stepper { label: Bar.pad(root.hour); onStepped: function(by) { root.hour = (root.hour + by + 24) % 24 } }
            Text {
              textFormat: Text.PlainText
              anchors.verticalCenter: parent.verticalCenter
              text: ":"
              color: root.fg
              font.family: root.widget.fontFamily
              font.pixelSize: Style.font.bodySmall
              font.bold: true
            }
            Stepper { label: Bar.pad(root.minute); onStepped: function(by) { root.minute = (root.minute + by * 15 + 60) % 60 } }
          }
          Entry {
            indent: Style.space(10)
            enabled: root.valid
            label: root.valid ? root.widget.t("pause.confirm").arg(root.widget.clock(root.target)) : root.widget.t("pause.past")
            onActivated: {
              var minutes = Bar.minutesUntil(root.target, Date.now() / 1000)
              if (minutes > 0) root.pause(minutes)
            }
          }
        }

        PanelSeparator { foreground: root.fg }

        Entry { visible: root.presence.length > 0; label: root.widget.t(root.away ? "menu.active" : "menu.away"); onActivated: root.ask({ op: "away", on: !root.away }) }
        Entry { visible: root.presence.length > 0; label: root.widget.t("menu.status"); onActivated: root.ask({ op: "dialog", name: "status" }) }
        Entry { label: root.widget.t("menu.readAll"); onActivated: root.ask({ op: "readAll" }) }
        Entry { label: root.widget.t("menu.preferences"); onActivated: root.ask({ op: "dialog", name: "preferences" }) }
      }

      PanelSeparator { visible: root.online; foreground: root.fg }

      Entry { visible: root.online; enabled: root.widget.windowState !== "closed"; label: root.widget.t("menu.close"); onActivated: root.ask({ op: "hide" }) }
      Entry { visible: root.online; label: root.widget.t("menu.quit"); onActivated: { root.widget.close(); root.link.send({ op: "quit" }) } }
    }
  }
}

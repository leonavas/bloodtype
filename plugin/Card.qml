import QtQuick
import QtQuick.Window
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "lib/Bar.js" as Bar

// What waits in both networks, on hover.
PopupCard {
  id: root

  required property var widget
  required property var link

  readonly property color fg: root.bar ? root.bar.foreground : Commons.Color.foreground
  readonly property color dim: Qt.rgba(root.fg.r, root.fg.g, root.fg.b, 0.62)
  readonly property var rows: Bar.list(root.link.content.rows)
  readonly property var threads: Bar.list(root.link.content.threads)
  readonly property var reactions: Bar.list(root.link.content.reactions)
  readonly property int faceSize: Style.space(30)
  readonly property int indent: root.faceSize + Style.space(10)

  triggerMode: "hover"
  contentWidth: root.fittedContentWidth(Style.space(400))
  contentHeight: root.fittedContentHeight(column.implicitHeight)

  component Words: Text {
    textFormat: Text.PlainText
    color: root.fg
    font.family: root.widget.fontFamily
    font.pixelSize: Style.font.bodySmall
  }

  component Small: Words {
    color: root.dim
    font.pixelSize: Style.font.caption
  }

  component Link: Words {
    id: linkText
    signal activated()
    font.bold: true
    font.underline: linkArea.containsMouse
    MouseArea {
      id: linkArea
      anchors.fill: parent
      anchors.margins: -Style.space(4)
      hoverEnabled: true
      cursorShape: Qt.PointingHandCursor
      onClicked: linkText.activated()
    }
  }

  component Message: Loader {
    id: message
    required property var modelData
    readonly property int px: Math.round(metrics.height * 0.95)
    width: parent ? parent.width : 0
    sourceComponent: Bar.moves(message.modelData) ? pieces : plain

    Component {
      id: plain
      Words {
        textFormat: Text.StyledText
        text: Bar.html(message.modelData, message.px)
        color: Qt.rgba(root.fg.r, root.fg.g, root.fg.b, 0.82)
        wrapMode: Text.Wrap
        maximumLineCount: 2
        elide: Text.ElideRight
      }
    }

    Component {
      id: pieces
      Flow {
        height: Math.min(implicitHeight, Math.ceil(metrics.height * 2))
        clip: true
        Repeater {
          model: Bar.pieces(message.modelData)
          Loader {
            required property var modelData
            sourceComponent: modelData.src !== "" ? drawn : word
            Component {
              id: word
              Words { textFormat: Text.StyledText; text: modelData.html; color: Qt.rgba(root.fg.r, root.fg.g, root.fg.b, 0.82) }
            }
            Component {
              id: drawn
              AnimatedImage {
                width: message.px
                height: metrics.height
                source: modelData.src
                playing: modelData.moves && root.open
                fillMode: Image.PreserveAspectFit
                asynchronous: true
              }
            }
          }
        }
      }
    }
  }

  component Conversation: Rectangle {
    id: row

    required property var modelData
    property bool thread: false
    readonly property string key: String(row.modelData.chat || "")
    readonly property bool direct: row.thread ? Bar.count(row.modelData.mentions) > 0 : row.modelData.kind === "direct" || (row.modelData.kind === "group" && row.modelData.net === "slack")
    readonly property color tint: row.direct ? root.widget.directColor : root.widget.channelColor
    readonly property int number: row.thread ? Bar.count(row.modelData.count) : Math.max(Bar.count(row.modelData.mentions), Bar.count(row.modelData.count))
    readonly property bool gone: root.widget.leaving[row.key] === true
    readonly property string opening: Bar.clip(row.modelData.root, 200)

    property real checked: 0
    property real slid: 0
    property real folded: 0

    width: column.width
    height: Math.round((body.implicitHeight + Style.space(12)) * (1 - row.folded))
    visible: row.folded < 1
    clip: row.folded > 0
    radius: Math.min(Style.cornerRadius, Style.space(8))
    color: row.checked > 0 ? Qt.rgba(row.tint.r, row.tint.g, row.tint.b, 0.2 * Math.min(1, row.checked) * (1 - row.slid))
                           : area.containsMouse ? Qt.rgba(root.fg.r, root.fg.g, root.fg.b, 0.08) : "transparent"

    Component.onCompleted: if (row.gone) { row.checked = 1; row.slid = 1; row.folded = 1 }
    onGoneChanged: if (!row.gone) { leave.stop(); row.checked = 0; row.slid = 0; row.folded = 0 }

    SequentialAnimation {
      id: leave
      NumberAnimation { target: row; property: "checked"; to: 1; duration: Style.duration(180); easing.type: Easing.OutBack }
      PauseAnimation { duration: Style.duration(110) }
      NumberAnimation { target: row; property: "slid"; to: 1; duration: Style.duration(190); easing.type: Easing.InCubic }
      NumberAnimation { target: row; property: "folded"; to: 1; duration: Style.duration(150); easing.type: Easing.InOutQuad }
    }

    MouseArea {
      id: area
      anchors.fill: parent
      hoverEnabled: true
      acceptedButtons: Qt.LeftButton | Qt.MiddleButton
      cursorShape: Qt.PointingHandCursor
      onClicked: function(mouse) {
        if (row.gone) return
        if (mouse.button !== Qt.MiddleButton) root.widget.openLink(row.modelData.link)
        else if (root.widget.markRead(row.key)) leave.start()
      }
    }

    Item {
      id: body
      x: Style.space(6) + Math.round(row.slid * Style.space(40))
      y: Style.space(6)
      width: row.width - Style.space(12)
      implicitHeight: Math.max(face.height, words.implicitHeight)
      opacity: 1 - row.slid

      Portrait {
        id: face
        width: root.faceSize
        height: root.faceSize
        face: row.modelData
        fontFamily: root.widget.fontFamily
      }

      Column {
        id: words
        x: root.indent
        width: parent.width - x
        spacing: Style.space(2)

        Item {
          width: parent.width
          height: name.implicitHeight

          Words {
            id: name
            anchors.left: parent.left
            width: Math.min(implicitWidth, when.x - marker.width - Style.space(16))
            text: Bar.clip(row.modelData.name, 80)
            font.bold: true
            elide: Text.ElideRight
          }

          Small {
            id: when
            anchors.right: marker.left
            anchors.rightMargin: Style.space(8)
            anchors.baseline: name.baseline
            text: (row.modelData.account ? Bar.clip(row.modelData.account, 24) + " · " : "") + root.widget.ago(row.modelData.at)
          }

          Rectangle {
            id: marker
            anchors.right: parent.right
            anchors.verticalCenter: name.verticalCenter
            height: row.number > 0 ? digits.implicitHeight + Style.space(2) : Style.space(6)
            width: row.number > 0 ? Math.max(height, digits.implicitWidth + Style.space(8)) : height
            radius: height / 2
            color: row.tint
            opacity: 1 - Math.min(1, row.checked)

            CountText {
              id: digits
              visible: row.number > 0
              text: Bar.badgeLabel(row.number)
              color: "#ffffff"
              font.family: root.widget.fontFamily
              font.pixelSize: Style.font.caption
              font.bold: true
            }
          }

          Words {
            anchors.centerIn: marker
            visible: row.checked > 0
            opacity: Math.min(1, row.checked)
            scale: 0.4 + 0.6 * row.checked
            text: "󰄬"
            color: row.tint
            font.bold: true
          }
        }

        Words {
          visible: text !== ""
          width: parent.width
          text: row.opening
          color: root.dim
          elide: Text.ElideRight
        }

        Repeater {
          model: Bar.list(row.modelData.messages, 5)
          Message {}
        }
      }
    }
  }

  component Reaction: Rectangle {
    id: reacted

    required property var modelData

    width: column.width
    height: reactedWords.implicitHeight + Style.space(12)
    radius: Math.min(Style.cornerRadius, Style.space(8))
    color: reactedArea.containsMouse ? Qt.rgba(root.fg.r, root.fg.g, root.fg.b, 0.08) : "transparent"

    MouseArea {
      id: reactedArea
      anchors.fill: parent
      hoverEnabled: true
      cursorShape: Qt.PointingHandCursor
      onClicked: root.widget.openLink(reacted.modelData.link)
    }

    readonly property var emoji: reacted.modelData.emoji || ({})
    readonly property bool named: Bar.picture(reacted.emoji.p) === "" && String(reacted.emoji.t || "").length > 8

    Emoji {
      x: Style.space(6) + Math.round((root.faceSize - width) / 2)
      anchors.verticalCenter: parent.verticalCenter
      emoji: reacted.named ? ({ t: "󰞅" }) : reacted.emoji
      size: Math.round(root.faceSize * 0.6)
      color: root.fg
      fontFamily: root.widget.fontFamily
    }

    Column {
      id: reactedWords
      x: Style.space(6) + root.indent
      y: Style.space(6)
      width: parent.width - x - Style.space(6)
      spacing: Style.space(2)

      Item {
        width: parent.width
        height: who.implicitHeight
        Words {
          id: who
          anchors.left: parent.left
          anchors.right: reactedWhen.left
          anchors.rightMargin: Style.space(8)
          text: reacted.named ? root.widget.t("reaction.named").arg(Bar.clip(reacted.modelData.who, 60)).arg(Bar.clip(reacted.emoji.t, 40))
            : root.widget.t("reaction.line").arg(Bar.clip(reacted.modelData.who, 60))
          elide: Text.ElideRight
        }
        Small {
          id: reactedWhen
          anchors.right: parent.right
          anchors.baseline: who.baseline
          text: root.widget.ago(reacted.modelData.at)
        }
      }
      Words {
        visible: text !== ""
        width: parent.width
        text: Bar.clip(reacted.modelData.text, 200)
        color: root.dim
        elide: Text.ElideRight
      }
    }
  }

  component Notice: Column {
    property alias title: noticeTitle.text
    property alias text: noticeText.text
    property alias action: noticeAction.text
    signal activated()
    width: parent ? parent.width : 0
    spacing: Style.space(6)
    Words { id: noticeTitle; font.bold: true }
    Words { id: noticeText; width: parent.width; color: root.dim; wrapMode: Text.Wrap }
    Link { id: noticeAction; visible: text !== ""; onActivated: parent.activated() }
  }

  Flickable {
    anchors.fill: parent
    contentHeight: column.implicitHeight
    interactive: contentHeight > height
    clip: interactive
    boundsBehavior: Flickable.StopAtBounds

    FontMetrics { id: metrics; font.family: root.widget.fontFamily; font.pixelSize: Style.font.bodySmall }

    Column {
      id: column
      width: parent.width
      spacing: Style.space(6)

      Notice {
        visible: !root.widget.online
        title: root.link.missing ? root.widget.t("missing.title") : root.link.refused !== "" ? root.widget.t("refused.title")
          : root.link.starting ? root.widget.t("starting.title") : root.widget.t("closed.title")
        text: root.link.missing ? root.widget.t("missing.text") : root.link.refused !== "" ? root.link.refused
          : root.link.starting ? root.widget.t("starting.text") : root.widget.t("closed.text")
        action: root.link.missing || root.link.starting || root.link.refused !== "" ? "" : root.widget.t("closed.action")
        onActivated: root.widget.toggle()
      }

      Notice {
        visible: root.widget.online && !root.widget.signedIn
        title: root.widget.t("signin.title")
        text: root.widget.t("signin.text")
        action: root.widget.t("signin.action")
        onActivated: { root.widget.close(); root.widget.ask({ op: "dialog", name: "accounts" }) }
      }

      Row {
        visible: root.widget.signedIn
        width: parent.width
        spacing: Style.space(8)

        Image {
          id: mark
          width: Math.round(Style.font.bodySmall * 1.3)
          height: width
          anchors.verticalCenter: parent.verticalCenter
          source: root.widget.colorSource
          sourceSize.width: Math.round(width * Screen.devicePixelRatio)
          sourceSize.height: Math.round(height * Screen.devicePixelRatio)
          smooth: true
        }
        Words {
          width: parent.width - mark.width - parent.spacing
          text: ["Bloody Chat"].concat(root.widget.waiting > 0 ? [root.widget.tn("head.waiting", root.widget.waiting)] : [],
                                       root.widget.facts.connecting === true ? [root.widget.t("head.connecting")] : []).join(" · ")
          font.bold: true
          elide: Text.ElideRight
        }
      }

      Row {
        readonly property string phase: String(root.widget.facts.update || "")
        visible: root.widget.signedIn && (phase === "available" || phase === "updating" || phase === "restart" || phase === "manual")
        spacing: Style.space(6)
        Words {
          color: root.dim
          text: parent.phase === "updating" ? root.widget.t("update.running")
            : root.widget.t(parent.phase === "restart" ? "update.installed" : "update.available").arg(Bar.clip(root.widget.facts.newVersion, 24))
        }
        Link {
          visible: parent.phase !== "updating"
          text: root.widget.t(parent.phase === "restart" ? "update.restart" : "update.do")
          onActivated: { root.widget.close(); root.widget.ask({ op: "update" }) }
        }
      }

      Repeater {
        model: root.widget.pauses
        Row {
          id: pause
          required property var modelData
          spacing: Style.space(6)
          Words { text: "󰂛"; color: root.dim }
          Words { text: root.widget.pauseText(pause.modelData); color: root.dim }
          Link { text: root.widget.t("pause.resume"); onActivated: root.widget.ask({ op: "resume", account: pause.modelData.key }) }
        }
      }

      PanelSeparator { visible: root.widget.signedIn; foreground: root.fg }

      Words {
        visible: root.widget.signedIn && root.rows.length === 0
        color: root.dim
        text: !Array.isArray(root.link.content.rows) ? "…"
          : Bar.count(root.widget.facts.silentChannels) + Bar.count(root.widget.facts.mutedChats) > 0 ? root.widget.t("empty.quiet")
          : root.threads.length > 0 ? root.widget.t("empty.conversations") : root.widget.t("empty.all")
      }

      Repeater { model: root.rows; Conversation {} }

      Small {
        visible: Bar.count(root.link.content.hidden) > 0
        text: root.widget.tn("more.rows", Bar.count(root.link.content.hidden))
      }
      Small {
        readonly property int n: root.widget.previewChannels ? 0 : Bar.count(root.widget.facts.silentChannels)
        visible: root.widget.signedIn && n > 0
        text: root.widget.tn("more.channels", n)
      }
      Small {
        readonly property int n: Bar.count(root.widget.facts.mutedChats)
        visible: root.widget.signedIn && n > 0
        text: root.widget.tn("more.muted", n)
      }

      PanelSeparator { visible: root.threads.length > 0; foreground: root.fg }
      PanelSectionHeader { visible: root.threads.length > 0; text: root.widget.t("threads.title"); foreground: root.fg; fontFamily: root.widget.fontFamily }
      Repeater { model: root.threads; Conversation { thread: true } }
      Small {
        visible: Bar.count(root.link.content.hiddenThreads) > 0
        text: root.widget.tn("more.threads", Bar.count(root.link.content.hiddenThreads))
      }

      PanelSeparator { visible: root.reactions.length > 0; foreground: root.fg }
      PanelSectionHeader { visible: root.reactions.length > 0; text: root.widget.t("reactions.title"); foreground: root.fg; fontFamily: root.widget.fontFamily }
      Repeater { model: root.reactions; Reaction {} }
      Small {
        visible: Bar.count(root.link.content.hiddenReactions) > 0
        text: root.widget.tn("more.reactions", Bar.count(root.link.content.hiddenReactions))
      }
    }
  }
}

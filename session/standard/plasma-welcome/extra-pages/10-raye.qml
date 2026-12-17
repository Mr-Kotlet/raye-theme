import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts

import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCMUtils

Kirigami.Page {
    id: root

    readonly property color rayeAccent: "#7B3CFF"

    title: i18n("Raye Linux")

    ColumnLayout {
        anchors.fill: parent
        spacing: Kirigami.Units.largeSpacing

        Image {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredHeight: Kirigami.Units.gridUnit * 6
            fillMode: Image.PreserveAspectFit
            mipmap: true
            source: "file:/usr/share/raye/raye-logo.png"
        }

        QQC2.Label {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            text: i18n("You are on Raye Linux, in KDE Plasma as KDE ships it. Here is where Raye lives.")
        }

        Repeater {
            model: [
                { label: i18n("Website"), url: "https://rayelinux.com" },
                { label: i18n("Discord"), url: "https://discord.gg/rayelinux" },
                { label: i18n("Raye Community"), url: "https://community.rayelinux.com" }
            ]

            QQC2.Button {
                required property var modelData

                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: Kirigami.Units.gridUnit * 14
                text: modelData.label
                icon.name: "internet-services"
                palette.button: root.rayeAccent
                palette.buttonText: "white"
                onClicked: Qt.openUrlExternally(modelData.url)
            }
        }

        QQC2.Button {
            Layout.alignment: Qt.AlignHCenter
            text: i18n("Open System Settings")
            icon.name: "systemsettings"
            onClicked: KCMUtils.KCMLauncher.openSystemSettings("kcm_about-distro")
        }

        Item { Layout.fillHeight: true }
    }
}

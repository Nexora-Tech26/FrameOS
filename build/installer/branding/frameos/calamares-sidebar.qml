import io.calamares.ui 1.0
import io.calamares.core 1.0
import QtQuick 2.3
import QtQuick.Layouts 1.3
Rectangle {
    color: "#242424"
    anchors.fill: parent
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 5
        Image { Layout.alignment: Qt.AlignHCenter; Layout.preferredWidth: 64; Layout.preferredHeight: 64; Layout.topMargin: 12; source: "file:/" + Branding.imagePath(Branding.ProductLogo); fillMode: Image.PreserveAspectFit }
        Text { Layout.alignment: Qt.AlignHCenter; text: "FrameOS"; color: "#f4f4f4"; font.pixelSize: 22; font.bold: true }
        Text { Layout.alignment: Qt.AlignHCenter; Layout.bottomMargin: 20; text: qsTr("System installation"); color: "#a4a4a4"; font.pixelSize: 12 }
        Repeater {
            model: ViewManager
            Rectangle {
                Layout.fillWidth: true; Layout.preferredHeight: 38
                radius: 10
                color: index == ViewManager.currentStepIndex ? "#484848" : "transparent"
                Behavior on color { ColorAnimation { duration: 180 } }
                RowLayout {
                    anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 8; spacing: 8
                    Rectangle {
                        Layout.preferredWidth: 22; Layout.preferredHeight: 22; radius: 11
                        color: index <= ViewManager.currentStepIndex ? "#dedede" : "#393939"
                        Text { anchors.centerIn: parent; text: index < ViewManager.currentStepIndex ? "✓" : String(index+1); color: index <= ViewManager.currentStepIndex ? "#222222" : "#c8c8c8"; font.pixelSize: 12; font.bold: true }
                    }
                    Text { Layout.fillWidth: true; text: display; elide: Text.ElideRight; color: index == ViewManager.currentStepIndex ? "#ffffff" : "#c4c4c4"; font.pixelSize: 13 }
                }
            }
        }
        Item { Layout.fillHeight: true }
        Text { Layout.alignment: Qt.AlignHCenter; text: "FrameOS 1.0"; color: "#929292"; font.pixelSize: 12 }
    }
}

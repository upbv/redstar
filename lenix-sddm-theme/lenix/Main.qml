import QtQuick 2.15
import QtQuick.Controls 2.15

Rectangle {
    width: 1920; height: 1080
    color: "#4a1512"
    Image { anchors.fill: parent; source: "background.jpg"; fillMode: Image.PreserveAspectCrop }

    // panel.png (706x962) already contains the title, avatar, labels,
    // input-box frames, icons and LOG IN button. QML only overlays the
    // live controls exactly on the baked-in boxes (pixel positions
    // measured from panel.png), so nothing is drawn twice.
    Rectangle {
        width: 706; height: 962
        // 0.75 scales the whole panel down proportionally; the base term
        // keeps it matching the 1920x1080 design on other resolutions.
        // On 2560x1600 this lands at exactly 1.0, so panel.png is drawn 1:1.
        scale: 0.75 * Math.min(parent.width / 1920, parent.height / 1080)
        transformOrigin: Item.Left
        x: parent.width * 0.08
        anchors.verticalCenter: parent.verticalCenter
        anchors.verticalCenterOffset: -36
        color: "transparent"
        Image { anchors.fill: parent; source: "panel.png"; fillMode: Image.Stretch }

        // USER box in panel.png: x 104..604, y 563..610 (icon at left)
        TextField {
            id: username
            x: 148; y: 565; width: 452; height: 43
            text: userModel.lastUser
            font.pixelSize: 17
            color: "#2b2118"
            leftPadding: 8
            verticalAlignment: TextInput.AlignVCenter
            background: Rectangle { color: "#e2caa6" }
            KeyNavigation.tab: password
        }
        // PASSWORD box in panel.png: x 104..604, y 652..700 (key icon at left)
        TextField {
            id: password
            x: 148; y: 654; width: 452; height: 44
            echoMode: TextInput.Password
            font.pixelSize: 17
            color: "#2b2118"
            leftPadding: 8
            verticalAlignment: TextInput.AlignVCenter
            background: Rectangle { color: "#e2caa6" }
            Keys.onReturnPressed: sddm.login(username.text, password.text, session.currentIndex)
        }
        // Session selector over the baked-in session line (y ~708..742)
        Rectangle { x: 368; y: 706; width: 238; height: 36; color: "#edd9b4" }
        Row {
            x: 374; y: 709; spacing: 6
            Text {
                text: "Session:"; font.pixelSize: 14; color: "#33261a"
                anchors.verticalCenter: parent.verticalCenter
            }
            ComboBox {
                id: session
                width: 160; height: 30
                model: sessionModel; textRole: "name"
                currentIndex: sessionModel.lastIndex
                font.pixelSize: 14
                background: Rectangle { color: "#f7efdb"; border.color: "#6b543a"; radius: 3 }
            }
        }
        // LOG IN button in panel.png: x 104..606, y 758..817
        Button {
            x: 104; y: 758; width: 502; height: 59
            background: Rectangle { color: "transparent" }
            contentItem: Item {}
            onClicked: sddm.login(username.text, password.text, session.currentIndex)
        }
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter; y: 822
            width: error.implicitWidth + 16; height: 22
            color: "#edd9b4"; visible: error.text.length > 0
        }
        Text {
            id: error
            anchors.horizontalCenter: parent.horizontalCenter; y: 824
            color: "#8c1f1f"; font.pixelSize: 14; font.bold: true
        }
    }

    Rectangle {
        width: parent.width; height: 72; anchors.bottom: parent.bottom
        color: "#6e1717"; border.color: "#5a1414"; border.width: 1
        Text {
            anchors.left: parent.left; anchors.leftMargin: 20; anchors.verticalCenter: parent.verticalCenter
            text: "★ Lenix  The People's Operating System"
            font.pixelSize: 16; font.bold: true; color: "#efe3c8"
        }
        Row {
            anchors.right: parent.right; anchors.rightMargin: 20; anchors.verticalCenter: parent.verticalCenter
            spacing: 14
            Text {
                text: Qt.formatDateTime(new Date(), "hh:mm AP") + "\nMay Day, Year 1991"
                font.pixelSize: 14; color: "#efe3c8"; horizontalAlignment: Text.AlignRight
            }
            Button {
                text: "↻ Reboot"; font.pixelSize: 15; width: 130; height: 40
                background: Rectangle { color: "#7a1a1a"; border.color: "#efe3c8"; radius: 4 }
                contentItem: Text { text: parent.text; color: "#efe3c8"; font: parent.font; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                onClicked: sddm.reboot()
            }
            Button {
                text: "⏻ Shut Down"; font.pixelSize: 15; width: 150; height: 40
                background: Rectangle { color: "#7a1a1a"; border.color: "#efe3c8"; radius: 4 }
                contentItem: Text { text: parent.text; color: "#efe3c8"; font: parent.font; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                onClicked: sddm.powerOff()
            }
        }
    }
    Connections {
        target: sddm
        function onLoginFailed() { error.text = "Login failed. Try again."; password.text = "" }
    }
    Component.onCompleted: password.forceActiveFocus()
}

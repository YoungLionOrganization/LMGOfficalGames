import QtQuick

UiPanel {
    id: root
    property url cropIcon
    property string cropName
    property string seedInfo
    property string toolsText
    property string actionText
    property string actionInfo
    property url actionIcon
    property string nextDayText
    property bool harvestVisible
    property bool canAct
    property bool warningArmed
    signal catalogue()
    signal tools()
    signal applyAction()
    signal harvest()
    signal nextDay()

    surfaceToken: "surface.control"
    implicitHeight: actions.height + 12
    Grid {
        id: actions
        anchors.centerIn: parent
        width: parent.width - 12
        columns: width >= 548 ? 4 : 2
        spacing: 5
        readonly property real cell: (width - spacing * (columns - 1)) / columns

        IconButton {
            width: actions.cell
            height: 52
            compact: true
            iconSource: root.cropIcon
            text: root.cropName
            subText: root.seedInfo + "  +"
            onActivated: root.catalogue()
        }
        IconButton {
            width: actions.cell
            height: 52
            compact: true
            iconSource: Qt.resolvedUrl("assets/projects/irrigation.svg")
            text: root.toolsText
            onActivated: root.tools()
        }
        IconButton {
            width: actions.cell
            height: 52
            compact: true
            primary: true
            enabled: root.canAct
            iconSource: root.harvestVisible ? Qt.resolvedUrl("assets/tools/basket.svg") : root.actionIcon
            text: root.actionText
            subText: root.actionInfo
            onActivated: root.harvestVisible ? root.harvest() : root.applyAction()
        }
        IconButton {
            width: actions.cell
            height: 52
            compact: true
            primary: root.warningArmed
            iconSource: Qt.resolvedUrl(root.warningArmed ? "assets/ui/warning.svg" : "assets/ui/next_day.svg")
            text: root.nextDayText
            onActivated: root.nextDay()
        }
    }
}

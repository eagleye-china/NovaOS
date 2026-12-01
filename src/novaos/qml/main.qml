// src/novaos/qml/main.qml
// 单窗口 EGLFS Kiosk：三角色页内导航（§7 / ADR D7）。
// 冻结面真实 URI：Nova.Controls / Nova.Services / Nova.Composite.LayoutShell。
// NovaKioskShell 只是文档称谓，不是可导入类型，禁止臆造。
// 资源走 qrc:/nova_kiosk/icons/*（编译进 novaos.resources_rc，不读磁盘）。
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Nova.Controls
import Nova.Services
import Nova.Composite.LayoutShell

ApplicationWindow {
    id: root
    objectName: "novaKioskWindow"
    width: 1920
    height: 1080
    visible: true
    visibility: Window.FullScreen
    color: NovaTheme.page
    title: "Nova Kiosk · Industrial Runtime"

    readonly property string role: kiosk.role
    readonly property string defaultPage: kiosk.defaultPage

    Image {
        id: brand
        objectName: "novaKioskBrand"
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.leftMargin: 20
        anchors.topMargin: 14
        width: 256
        height: 80
        source: "qrc:/nova_kiosk/icons/nova-kiosk-logo.png"
        fillMode: Image.PreserveAspectFit
        asynchronous: false
    }

    StackView {
        id: pages
        anchors.fill: parent
    }

    RowLayout {
        id: roleBar
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: 12
        z: 10
        spacing: NovaTheme.spacingS
        NovaChip {
            text: "角色 · " + root.role
            outlined: true
            a11yLabel: "当前登录角色"
        }
        Button {
            text: "值班长"
            onClicked: pages.replace(overviewPage)
        }
        Button {
            text: "工程师"
            onClicked: pages.replace(analysisPage)
        }
        Button {
            text: "操作员"
            onClicked: pages.replace(touchPage)
        }
    }

    Component.onCompleted: {
        NovaTheme.setDark(true)  // 默认暗色；标题栏由 Python DWM 同步（坑位 86）
        if (root.defaultPage === "analysis") {
            pages.replace(analysisPage)
        } else if (root.defaultPage === "touch") {
            pages.replace(touchPage)
        } else {
            pages.replace(overviewPage)
        }
    }

    Component {
        id: overviewPage
        NovaThreeColumn {
            treeSize: 240
            detailSize: 360
            headerSlot: Text {
                text: "全厂总览 · 值班长 · " + root.role
                color: NovaTheme.primaryText
                font.pixelSize: 28
            }
            listSlot: Text {
                text: "500 槽状态墙（P0 模拟数据源）"
                color: NovaTheme.textColor
                font.pixelSize: 20
            }
            detailSlot: Text {
                text: "报警流 / KPI · 断连时旧值冻结并标记"
                color: NovaTheme.textColor
                font.pixelSize: 20
            }
        }
    }

    Component {
        id: analysisPage
        NovaAIReport {
            // Shell 只托管布局；归因模型与数据由业务槽注入，确认闸门不自动执行。
            reportSlot: Text {
                text: "趋势钻取 / 归因七元组（P0 占位）"
                color: NovaTheme.textColor
                font.pixelSize: 20
            }
            approvalSlot: Text {
                text: "人工确认闸门 · 仅呈现意图，绝不自动下发"
                color: NovaTheme.primaryText
                font.pixelSize: 18
            }
        }
    }

    Component {
        id: touchPage
        Item {
            ColumnLayout {
                anchors.centerIn: parent
                spacing: 24
                Image {
                    objectName: "novaKioskMark"
                    Layout.alignment: Qt.AlignHCenter
                    source: "qrc:/nova_kiosk/icons/nova-kiosk-mark.png"
                    width: 64
                    height: 64
                    fillMode: Image.PreserveAspectFit
                }
                Button {
                    text: "出铝"
                    implicitWidth: 240
                    implicitHeight: 120
                    onClicked: confirmDialog.open()
                }
                Button {
                    text: "打壳"
                    implicitWidth: 240
                    implicitHeight: 120
                    onClicked: confirmDialog.open()
                }
                Text {
                    text: "触控热区 >= 15mm × 15mm；高危操作双人确认"
                    color: NovaTheme.textColor
                    font.pixelSize: 18
                }
            }
            Dialog {
                id: confirmDialog
                title: "双人确认"
                standardButtons: Dialog.Ok | Dialog.Cancel
                RowLayout {
                    Image {
                        source: "qrc:/nova_kiosk/icons/nova-kiosk-mark.png"
                        width: 32
                        height: 32
                        fillMode: Image.PreserveAspectFit
                    }
                    Label {
                        text: "请第二人刷卡 / 口令确认；下位机侧联锁独立校验"
                    }
                }
                onAccepted: kiosk.confirmCommand("TOUCH-001", "出铝", true)
            }
        }
    }
}

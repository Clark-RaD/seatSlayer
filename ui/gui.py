# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'seatSlayer_guarded_drop_touch_v3.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDoubleSpinBox, QFrame, QGridLayout,
    QGroupBox, QHBoxLayout, QLabel, QMainWindow,
    QMenuBar, QPlainTextEdit, QPushButton, QSizePolicy,
    QSpacerItem, QSpinBox, QStatusBar, QTabWidget,
    QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1280, 1024)
        MainWindow.setMinimumSize(QSize(1280, 1024))
        MainWindow.setMaximumSize(QSize(1280, 1024))
        MainWindow.setStyleSheet(u"\n"
"QMainWindow, QWidget#centralWidget { background: #EEF2F7; color: #193047; font-family: \"DejaVu Sans\"; font-size: 12pt; }\n"
"QWidget { font-size: 12pt; }\n"
"QGroupBox { background: #FFFFFF; border: 1px solid #BFCCDC; border-radius: 9px; margin-top: 18px; padding-top: 11px; font-weight: bold; }\n"
"QGroupBox::title { subcontrol-origin: margin; left: 16px; padding: 0 7px; color: #17436B; font-size: 12pt; }\n"
"QGroupBox QGroupBox { background: #FCFDFE; border-color: #D7E0EA; }\n"
"QPushButton { background: #DDEAF7; color: #173B61; border: 2px solid #94AEC9; border-radius: 9px; padding: 10px 14px; min-height: 57px; font-size: 13pt; font-weight: bold; }\n"
"QPushButton:hover { background: #CCE2F5; border-color: #3F6D9A; }\n"
"QPushButton:pressed { background: #ABCFEF; }\n"
"QPushButton:disabled { color: #8593A4; background: #E7EAF0; border-color: #CED6E0; }\n"
"QPushButton#btnStartLoop { background: #176E57; color: #FFFFFF; border-color: #115A47; }\n"
"QPushButton#btnStartLoop:disabled { background: #E7EAF"
                        "0; color: #8593A4; border-color: #CED6E0; }\n"
"QPushButton#btnStopLoop, QPushButton#btnCancelSetup { background: #FFE6E6; color: #9C2525; border-color: #DA9999; }\n"
"QPushButton#btnStopAllMotion { background: #BB2030; color: white; border-color: #871926; font-size: 13pt; }\n"
"QPushButton#btnStopAllMotion:disabled { background: #E7EAF0; color: #8593A4; border-color: #CED6E0; }\n"
"QPushButton#btnResetFaults { background: #FFF0C9; color: #82520E; border-color: #E2BC60; }\n"
"QPushButton#btnResetFaults:disabled { background: #E7EAF0; color: #8593A4; border-color: #CED6E0; }\n"
"QTabWidget::pane { border: 1px solid #ABBBD0; background: #F7FAFC; border-radius: 7px; }\n"
"QTabBar::tab { background: #DBE4F0; color: #183956; border: 1px solid #A8BACF; border-bottom: 0; border-radius: 7px 7px 0 0; min-height: 52px; padding: 6px 17px; font-size: 13pt; font-weight: bold; }\n"
"QTabBar::tab:selected { background: #FFFFFF; border: 2px solid #4E779F; border-bottom: 0; color: #0A3764; }\n"
"QTabBar::tab:disabled { backgro"
                        "und: #E6E9EF; color: #8896A7; }\n"
"QLabel[uiRole=\"status\"] { background: #E7ECF2; color: #526476; border: 1px solid #C0CDDB; border-radius: 6px; padding: 5px 7px; font-size: 12pt; font-weight: bold; }\n"
"QLabel[uiRole=\"status\"][statusLevel=\"active\"] { background: #FFE0E2; color: #9A1022; border: 2px solid #D64553; }\n"
"QLabel[uiRole=\"status\"][statusLevel=\"clear\"] { background: #DCF6E7; color: #116137; border: 1px solid #69BA90; }\n"
"QLabel[uiRole=\"status\"][statusLevel=\"warning\"] { background: #FFF0C8; color: #8E5907; border: 1px solid #E9B950; }\n"
"QLabel[uiRole=\"fieldLabel\"] { font-size: 11pt; font-weight: bold; color: #465C74; }\n"
"QLabel[uiRole=\"hint\"] { font-size: 11pt; color: #405973; }\n"
"QLabel[uiRole=\"sectionTitle\"] { font-size: 14pt; color: #184166; font-weight: bold; }\n"
"QLabel#lblTitle { color: #143B5E; font-size: 18pt; font-weight: bold; }\n"
"QLabel#lblRuntimeState { background: #E5EBF2; border-radius: 6px; padding: 9px; color: #3E5A76; font-weight: bold; }\n"
"QLabel#"
                        "lblGuardSummary { background: #FFF2D5; border: 1px solid #EBC574; border-radius: 6px; padding: 9px; font-size: 11pt; font-weight: bold; }\n"
"QLabel#lblFaultHeadline { background: #FFF1D5; color: #865C18; border: 2px solid #E9C578; border-radius: 8px; padding: 12px; font-weight: bold; }\n"
"QLabel#lblFaultHeadline[statusLevel=\"active\"] { background: #FFE0E2; color: #9A1022; border-color: #D64553; }\n"
"QLabel#lblFaultHeadline[statusLevel=\"clear\"] { background: #DCF6E7; color: #116137; border-color: #69BA90; }\n"
"QSpinBox, QDoubleSpinBox { background: white; border: 2px solid #AEC0D3; border-radius: 8px; padding: 8px; min-height: 50px; font-size: 15pt; }\n"
"QPlainTextEdit { background: #F7FAFD; border: 1px solid #BFCDE0; border-radius: 6px; font-size: 11pt; }\n"
"QGroupBox#groupSystemOverview { background: #FFFFFF; border: 3px solid #537DA3; border-radius: 12px; margin-top: 21px; padding-top: 15px; }\n"
"QPushButton#btnToggleLiveStatus { background: #CBE4F8; border-color: #5E91BA; }\n"
"QPushButton#btnTog"
                        "gleLiveStatus:checked { background: #236D9C; color: white; }\n"
"QPushButton#btnCloseLiveStatus { background: #E2EAF2; }\n"
"QLabel#lblGuardSummary { padding: 6px; }\n"
"QPlainTextEdit#txtFaultHistory { font-size: 12pt; }\n"
"QTabBar::scroller { width: 0px; }\n"
"QStatusBar { font-size: 10pt; }\n"
"QStatusBar { background: #DFE7F0; font-size: 10pt; }\n"
"")
        self.centralWidget = QWidget(MainWindow)
        self.centralWidget.setObjectName(u"centralWidget")
        self.groupSystemOverview = QGroupBox(self.centralWidget)
        self.groupSystemOverview.setObjectName(u"groupSystemOverview")
        self.groupSystemOverview.setGeometry(QRect(65, 220, 1150, 380))
        self.groupSystemOverview.setVisible(False)
        self.gridSystemOverview = QGridLayout(self.groupSystemOverview)
        self.gridSystemOverview.setSpacing(9)
        self.gridSystemOverview.setObjectName(u"gridSystemOverview")
        self.gridSystemOverview.setContentsMargins(17, 17, 17, 17)
        self.lblSystemHeader0 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader0.setObjectName(u"lblSystemHeader0")

        self.gridSystemOverview.addWidget(self.lblSystemHeader0, 0, 0, 1, 1)

        self.lblHalCurrentPos = QLabel(self.groupSystemOverview)
        self.lblHalCurrentPos.setObjectName(u"lblHalCurrentPos")
        self.lblHalCurrentPos.setAlignment(Qt.AlignCenter)
        self.lblHalCurrentPos.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblHalCurrentPos, 1, 0, 1, 1)

        self.lblSystemHeader1 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader1.setObjectName(u"lblSystemHeader1")

        self.gridSystemOverview.addWidget(self.lblSystemHeader1, 0, 1, 1, 1)

        self.lblHal2Pos = QLabel(self.groupSystemOverview)
        self.lblHal2Pos.setObjectName(u"lblHal2Pos")
        self.lblHal2Pos.setAlignment(Qt.AlignCenter)
        self.lblHal2Pos.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblHal2Pos, 1, 1, 1, 1)

        self.lblSystemHeader2 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader2.setObjectName(u"lblSystemHeader2")

        self.gridSystemOverview.addWidget(self.lblSystemHeader2, 0, 2, 1, 1)

        self.lblHalZeroPos = QLabel(self.groupSystemOverview)
        self.lblHalZeroPos.setObjectName(u"lblHalZeroPos")
        self.lblHalZeroPos.setAlignment(Qt.AlignCenter)
        self.lblHalZeroPos.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblHalZeroPos, 1, 2, 1, 1)

        self.lblSystemHeader3 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader3.setObjectName(u"lblSystemHeader3")

        self.gridSystemOverview.addWidget(self.lblSystemHeader3, 2, 0, 1, 1)

        self.lblOffsetStart = QLabel(self.groupSystemOverview)
        self.lblOffsetStart.setObjectName(u"lblOffsetStart")
        self.lblOffsetStart.setAlignment(Qt.AlignCenter)
        self.lblOffsetStart.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblOffsetStart, 3, 0, 1, 1)

        self.lblSystemHeader4 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader4.setObjectName(u"lblSystemHeader4")

        self.gridSystemOverview.addWidget(self.lblSystemHeader4, 2, 1, 1, 1)

        self.lblSw1State = QLabel(self.groupSystemOverview)
        self.lblSw1State.setObjectName(u"lblSw1State")
        self.lblSw1State.setAlignment(Qt.AlignCenter)
        self.lblSw1State.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblSw1State, 3, 1, 1, 1)

        self.lblSystemHeader5 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader5.setObjectName(u"lblSystemHeader5")

        self.gridSystemOverview.addWidget(self.lblSystemHeader5, 2, 2, 1, 1)

        self.lblSw2State = QLabel(self.groupSystemOverview)
        self.lblSw2State.setObjectName(u"lblSw2State")
        self.lblSw2State.setAlignment(Qt.AlignCenter)
        self.lblSw2State.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblSw2State, 3, 2, 1, 1)

        self.lblSystemHeader6 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader6.setObjectName(u"lblSystemHeader6")

        self.gridSystemOverview.addWidget(self.lblSystemHeader6, 4, 0, 1, 1)

        self.lblAct1Motion = QLabel(self.groupSystemOverview)
        self.lblAct1Motion.setObjectName(u"lblAct1Motion")
        self.lblAct1Motion.setAlignment(Qt.AlignCenter)
        self.lblAct1Motion.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblAct1Motion, 5, 0, 1, 1)

        self.lblSystemHeader7 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader7.setObjectName(u"lblSystemHeader7")

        self.gridSystemOverview.addWidget(self.lblSystemHeader7, 4, 1, 1, 1)

        self.lblAct2Motion = QLabel(self.groupSystemOverview)
        self.lblAct2Motion.setObjectName(u"lblAct2Motion")
        self.lblAct2Motion.setAlignment(Qt.AlignCenter)
        self.lblAct2Motion.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblAct2Motion, 5, 1, 1, 1)

        self.lblSystemHeader8 = QLabel(self.groupSystemOverview)
        self.lblSystemHeader8.setObjectName(u"lblSystemHeader8")

        self.gridSystemOverview.addWidget(self.lblSystemHeader8, 4, 2, 1, 1)

        self.lblMagnetState = QLabel(self.groupSystemOverview)
        self.lblMagnetState.setObjectName(u"lblMagnetState")
        self.lblMagnetState.setAlignment(Qt.AlignCenter)
        self.lblMagnetState.setMinimumSize(QSize(120, 41))

        self.gridSystemOverview.addWidget(self.lblMagnetState, 5, 2, 1, 1)

        self.lblLiveOverlayInfo = QLabel(self.groupSystemOverview)
        self.lblLiveOverlayInfo.setObjectName(u"lblLiveOverlayInfo")
        self.lblLiveOverlayInfo.setWordWrap(True)

        self.gridSystemOverview.addWidget(self.lblLiveOverlayInfo, 6, 0, 1, 2)

        self.btnCloseLiveStatus = QPushButton(self.groupSystemOverview)
        self.btnCloseLiveStatus.setObjectName(u"btnCloseLiveStatus")
        self.btnCloseLiveStatus.setEnabled(True)
        self.btnCloseLiveStatus.setMinimumSize(QSize(190, 59))

        self.gridSystemOverview.addWidget(self.btnCloseLiveStatus, 6, 2, 1, 1)

        self.verticalLayoutMain = QVBoxLayout(self.centralWidget)
        self.verticalLayoutMain.setSpacing(7)
        self.verticalLayoutMain.setObjectName(u"verticalLayoutMain")
        self.verticalLayoutMain.setContentsMargins(10, 10, 10, 10)
        self.layoutHeader = QHBoxLayout()
        self.layoutHeader.setSpacing(9)
        self.layoutHeader.setObjectName(u"layoutHeader")
        self.lblTitle = QLabel(self.centralWidget)
        self.lblTitle.setObjectName(u"lblTitle")
        font = QFont()
        font.setPointSize(16)
        font.setBold(True)
        self.lblTitle.setFont(font)
        self.lblTitle.setMinimumSize(QSize(165, 72))
        self.lblTitle.setAlignment(Qt.AlignLeft|Qt.AlignVCenter)

        self.layoutHeader.addWidget(self.lblTitle)

        self.lblSubtitle = QLabel(self.centralWidget)
        self.lblSubtitle.setObjectName(u"lblSubtitle")

        self.layoutHeader.addWidget(self.lblSubtitle)

        self.lblRuntimeState = QLabel(self.centralWidget)
        self.lblRuntimeState.setObjectName(u"lblRuntimeState")
        self.lblRuntimeState.setMinimumSize(QSize(187, 48))

        self.layoutHeader.addWidget(self.lblRuntimeState)

        self.lblGuardSummary = QLabel(self.centralWidget)
        self.lblGuardSummary.setObjectName(u"lblGuardSummary")
        self.lblGuardSummary.setWordWrap(True)
        self.lblGuardSummary.setMinimumSize(QSize(190, 48))

        self.layoutHeader.addWidget(self.lblGuardSummary)

        self.btnToggleLiveStatus = QPushButton(self.centralWidget)
        self.btnToggleLiveStatus.setObjectName(u"btnToggleLiveStatus")
        self.btnToggleLiveStatus.setEnabled(True)
        self.btnToggleLiveStatus.setMinimumSize(QSize(176, 67))
        self.btnToggleLiveStatus.setCheckable(True)
        self.btnToggleLiveStatus.setChecked(False)

        self.layoutHeader.addWidget(self.btnToggleLiveStatus)

        self.btnStopAllMotion = QPushButton(self.centralWidget)
        self.btnStopAllMotion.setObjectName(u"btnStopAllMotion")
        self.btnStopAllMotion.setEnabled(True)
        self.btnStopAllMotion.setMinimumSize(QSize(240, 75))

        self.layoutHeader.addWidget(self.btnStopAllMotion)


        self.verticalLayoutMain.addLayout(self.layoutHeader)

        self.layoutCriticalStatus = QHBoxLayout()
        self.layoutCriticalStatus.setSpacing(8)
        self.layoutCriticalStatus.setObjectName(u"layoutCriticalStatus")
        self.lblCycleStatus = QLabel(self.centralWidget)
        self.lblCycleStatus.setObjectName(u"lblCycleStatus")
        self.lblCycleStatus.setAlignment(Qt.AlignCenter)
        self.lblCycleStatus.setMinimumSize(QSize(120, 43))

        self.layoutCriticalStatus.addWidget(self.lblCycleStatus)

        self.lblZeroPosFlag = QLabel(self.centralWidget)
        self.lblZeroPosFlag.setObjectName(u"lblZeroPosFlag")
        self.lblZeroPosFlag.setAlignment(Qt.AlignCenter)
        self.lblZeroPosFlag.setMinimumSize(QSize(120, 43))

        self.layoutCriticalStatus.addWidget(self.lblZeroPosFlag)

        self.lblPickPosFlag = QLabel(self.centralWidget)
        self.lblPickPosFlag.setObjectName(u"lblPickPosFlag")
        self.lblPickPosFlag.setAlignment(Qt.AlignCenter)
        self.lblPickPosFlag.setMinimumSize(QSize(120, 43))

        self.layoutCriticalStatus.addWidget(self.lblPickPosFlag)

        self.lblActiveFaultCount = QLabel(self.centralWidget)
        self.lblActiveFaultCount.setObjectName(u"lblActiveFaultCount")
        self.lblActiveFaultCount.setAlignment(Qt.AlignCenter)
        self.lblActiveFaultCount.setMinimumSize(QSize(120, 43))

        self.layoutCriticalStatus.addWidget(self.lblActiveFaultCount)

        self.lblGuardCycleReady = QLabel(self.centralWidget)
        self.lblGuardCycleReady.setObjectName(u"lblGuardCycleReady")
        self.lblGuardCycleReady.setAlignment(Qt.AlignCenter)
        self.lblGuardCycleReady.setMinimumSize(QSize(120, 43))

        self.layoutCriticalStatus.addWidget(self.lblGuardCycleReady)

        self.lblCalibrationRequired = QLabel(self.centralWidget)
        self.lblCalibrationRequired.setObjectName(u"lblCalibrationRequired")
        self.lblCalibrationRequired.setAlignment(Qt.AlignCenter)
        self.lblCalibrationRequired.setMinimumSize(QSize(120, 43))

        self.layoutCriticalStatus.addWidget(self.lblCalibrationRequired)


        self.verticalLayoutMain.addLayout(self.layoutCriticalStatus)

        self.tabWidgetMain = QTabWidget(self.centralWidget)
        self.tabWidgetMain.setObjectName(u"tabWidgetMain")
        self.tabWidgetMain.setTabPosition(QTabWidget.North)
        self.tabWidgetMain.setTabShape(QTabWidget.Rounded)
        self.tabWidgetMain.setUsesScrollButtons(False)
        self.tabSequence = QWidget()
        self.tabSequence.setObjectName(u"tabSequence")
        self.layoutTabSequence = QHBoxLayout(self.tabSequence)
        self.layoutTabSequence.setSpacing(13)
        self.layoutTabSequence.setObjectName(u"layoutTabSequence")
        self.layoutTabSequence.setContentsMargins(11, 11, 11, 11)
        self.layoutSequenceLeft = QVBoxLayout()
        self.layoutSequenceLeft.setSpacing(11)
        self.layoutSequenceLeft.setObjectName(u"layoutSequenceLeft")
        self.groupSequenceControl = QGroupBox(self.tabSequence)
        self.groupSequenceControl.setObjectName(u"groupSequenceControl")
        self.horizontalLayoutSequence = QHBoxLayout(self.groupSequenceControl)
        self.horizontalLayoutSequence.setSpacing(15)
        self.horizontalLayoutSequence.setObjectName(u"horizontalLayoutSequence")
        self.horizontalLayoutSequence.setContentsMargins(12, 12, 12, 12)
        self.btnStartLoop = QPushButton(self.groupSequenceControl)
        self.btnStartLoop.setObjectName(u"btnStartLoop")
        font1 = QFont()
        font1.setPointSize(11)
        font1.setBold(True)
        self.btnStartLoop.setFont(font1)
        self.btnStartLoop.setEnabled(False)
        self.btnStartLoop.setMinimumSize(QSize(220, 88))

        self.horizontalLayoutSequence.addWidget(self.btnStartLoop)

        self.btnStopLoop = QPushButton(self.groupSequenceControl)
        self.btnStopLoop.setObjectName(u"btnStopLoop")
        self.btnStopLoop.setFont(font1)
        self.btnStopLoop.setEnabled(False)
        self.btnStopLoop.setMinimumSize(QSize(220, 88))

        self.horizontalLayoutSequence.addWidget(self.btnStopLoop)


        self.layoutSequenceLeft.addWidget(self.groupSequenceControl)

        self.groupSequenceParameters = QGroupBox(self.tabSequence)
        self.groupSequenceParameters.setObjectName(u"groupSequenceParameters")
        self.gridLayoutParameters = QGridLayout(self.groupSequenceParameters)
        self.gridLayoutParameters.setSpacing(8)
        self.gridLayoutParameters.setObjectName(u"gridLayoutParameters")
        self.gridLayoutParameters.setContentsMargins(12, 12, 12, 12)
        self.lblDelay = QLabel(self.groupSequenceParameters)
        self.lblDelay.setObjectName(u"lblDelay")

        self.gridLayoutParameters.addWidget(self.lblDelay, 0, 0, 1, 1)

        self.spinDelay = QDoubleSpinBox(self.groupSequenceParameters)
        self.spinDelay.setObjectName(u"spinDelay")
        self.spinDelay.setDecimals(1)
        self.spinDelay.setMinimum(0.000000000000000)
        self.spinDelay.setMaximum(60.000000000000000)
        self.spinDelay.setSingleStep(0.100000000000000)
        self.spinDelay.setValue(2.000000000000000)
        self.spinDelay.setMinimumSize(QSize(152, 52))

        self.gridLayoutParameters.addWidget(self.spinDelay, 0, 1, 1, 1)

        self.lblCycles = QLabel(self.groupSequenceParameters)
        self.lblCycles.setObjectName(u"lblCycles")

        self.gridLayoutParameters.addWidget(self.lblCycles, 1, 0, 1, 1)

        self.spinCycles = QSpinBox(self.groupSequenceParameters)
        self.spinCycles.setObjectName(u"spinCycles")
        self.spinCycles.setMinimum(1)
        self.spinCycles.setMaximum(100000)
        self.spinCycles.setValue(10)
        self.spinCycles.setMinimumSize(QSize(152, 52))

        self.gridLayoutParameters.addWidget(self.spinCycles, 1, 1, 1, 1)

        self.lblCyclesCompletedText = QLabel(self.groupSequenceParameters)
        self.lblCyclesCompletedText.setObjectName(u"lblCyclesCompletedText")

        self.gridLayoutParameters.addWidget(self.lblCyclesCompletedText, 2, 0, 1, 1)

        self.lblCyclesCompleted = QLabel(self.groupSequenceParameters)
        self.lblCyclesCompleted.setObjectName(u"lblCyclesCompleted")
        self.lblCyclesCompleted.setMinimumSize(QSize(120, 32))
        font2 = QFont()
        font2.setPointSize(13)
        font2.setBold(True)
        self.lblCyclesCompleted.setFont(font2)
        self.lblCyclesCompleted.setAlignment(Qt.AlignCenter)
        self.lblCyclesCompleted.setFrameShape(QFrame.StyledPanel)
        self.lblCyclesCompleted.setFrameShadow(QFrame.Sunken)

        self.gridLayoutParameters.addWidget(self.lblCyclesCompleted, 2, 1, 1, 1)

        self.btnResetCycles = QPushButton(self.groupSequenceParameters)
        self.btnResetCycles.setObjectName(u"btnResetCycles")
        self.btnResetCycles.setMinimumSize(QSize(190, 64))

        self.gridLayoutParameters.addWidget(self.btnResetCycles, 3, 0, 1, 2)

        self.horizontalSpacerParameters = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayoutParameters.addItem(self.horizontalSpacerParameters, 4, 0, 1, 2)


        self.layoutSequenceLeft.addWidget(self.groupSequenceParameters)

        self.groupSequenceFeedback = QGroupBox(self.tabSequence)
        self.groupSequenceFeedback.setObjectName(u"groupSequenceFeedback")
        self.gridSequenceFeedback = QGridLayout(self.groupSequenceFeedback)
        self.gridSequenceFeedback.setSpacing(9)
        self.gridSequenceFeedback.setObjectName(u"gridSequenceFeedback")
        self.gridSequenceFeedback.setContentsMargins(12, 12, 12, 12)
        self.lblSequenceFeedbackTitle0 = QLabel(self.groupSequenceFeedback)
        self.lblSequenceFeedbackTitle0.setObjectName(u"lblSequenceFeedbackTitle0")

        self.gridSequenceFeedback.addWidget(self.lblSequenceFeedbackTitle0, 0, 0, 1, 1)

        self.lblSequenceStage = QLabel(self.groupSequenceFeedback)
        self.lblSequenceStage.setObjectName(u"lblSequenceStage")
        self.lblSequenceStage.setAlignment(Qt.AlignCenter)
        self.lblSequenceStage.setMinimumSize(QSize(120, 37))

        self.gridSequenceFeedback.addWidget(self.lblSequenceStage, 0, 1, 1, 1)

        self.lblSequenceFeedbackTitle1 = QLabel(self.groupSequenceFeedback)
        self.lblSequenceFeedbackTitle1.setObjectName(u"lblSequenceFeedbackTitle1")

        self.gridSequenceFeedback.addWidget(self.lblSequenceFeedbackTitle1, 1, 0, 1, 1)

        self.lblSequenceRetractWatchdog = QLabel(self.groupSequenceFeedback)
        self.lblSequenceRetractWatchdog.setObjectName(u"lblSequenceRetractWatchdog")
        self.lblSequenceRetractWatchdog.setAlignment(Qt.AlignCenter)
        self.lblSequenceRetractWatchdog.setMinimumSize(QSize(120, 37))

        self.gridSequenceFeedback.addWidget(self.lblSequenceRetractWatchdog, 1, 1, 1, 1)

        self.lblSequenceFeedbackTitle2 = QLabel(self.groupSequenceFeedback)
        self.lblSequenceFeedbackTitle2.setObjectName(u"lblSequenceFeedbackTitle2")

        self.gridSequenceFeedback.addWidget(self.lblSequenceFeedbackTitle2, 2, 0, 1, 1)

        self.lblSequenceMagRelease = QLabel(self.groupSequenceFeedback)
        self.lblSequenceMagRelease.setObjectName(u"lblSequenceMagRelease")
        self.lblSequenceMagRelease.setAlignment(Qt.AlignCenter)
        self.lblSequenceMagRelease.setMinimumSize(QSize(120, 37))

        self.gridSequenceFeedback.addWidget(self.lblSequenceMagRelease, 2, 1, 1, 1)

        self.lblSequenceFeedbackTitle3 = QLabel(self.groupSequenceFeedback)
        self.lblSequenceFeedbackTitle3.setObjectName(u"lblSequenceFeedbackTitle3")

        self.gridSequenceFeedback.addWidget(self.lblSequenceFeedbackTitle3, 3, 0, 1, 1)

        self.lblSequenceDelay = QLabel(self.groupSequenceFeedback)
        self.lblSequenceDelay.setObjectName(u"lblSequenceDelay")
        self.lblSequenceDelay.setAlignment(Qt.AlignCenter)
        self.lblSequenceDelay.setMinimumSize(QSize(120, 37))

        self.gridSequenceFeedback.addWidget(self.lblSequenceDelay, 3, 1, 1, 1)


        self.layoutSequenceLeft.addWidget(self.groupSequenceFeedback)

        self.verticalSpacer = QSpacerItem(20, 8, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.layoutSequenceLeft.addItem(self.verticalSpacer)


        self.layoutTabSequence.addLayout(self.layoutSequenceLeft)

        self.layoutSequenceRight = QVBoxLayout()
        self.layoutSequenceRight.setSpacing(11)
        self.layoutSequenceRight.setObjectName(u"layoutSequenceRight")
        self.groupGuardChecks = QGroupBox(self.tabSequence)
        self.groupGuardChecks.setObjectName(u"groupGuardChecks")
        self.gridGuardChecks = QGridLayout(self.groupGuardChecks)
        self.gridGuardChecks.setSpacing(9)
        self.gridGuardChecks.setObjectName(u"gridGuardChecks")
        self.gridGuardChecks.setContentsMargins(12, 12, 12, 12)
        self.lblGuardText0 = QLabel(self.groupGuardChecks)
        self.lblGuardText0.setObjectName(u"lblGuardText0")

        self.gridGuardChecks.addWidget(self.lblGuardText0, 0, 0, 1, 1)

        self.lblGuardNoActiveFault = QLabel(self.groupGuardChecks)
        self.lblGuardNoActiveFault.setObjectName(u"lblGuardNoActiveFault")
        self.lblGuardNoActiveFault.setAlignment(Qt.AlignCenter)
        self.lblGuardNoActiveFault.setMinimumSize(QSize(120, 43))

        self.gridGuardChecks.addWidget(self.lblGuardNoActiveFault, 0, 1, 1, 1)

        self.lblGuardText1 = QLabel(self.groupGuardChecks)
        self.lblGuardText1.setObjectName(u"lblGuardText1")

        self.gridGuardChecks.addWidget(self.lblGuardText1, 1, 0, 1, 1)

        self.lblGuardCalibrationValid = QLabel(self.groupGuardChecks)
        self.lblGuardCalibrationValid.setObjectName(u"lblGuardCalibrationValid")
        self.lblGuardCalibrationValid.setAlignment(Qt.AlignCenter)
        self.lblGuardCalibrationValid.setMinimumSize(QSize(120, 43))

        self.gridGuardChecks.addWidget(self.lblGuardCalibrationValid, 1, 1, 1, 1)

        self.lblGuardText2 = QLabel(self.groupGuardChecks)
        self.lblGuardText2.setObjectName(u"lblGuardText2")

        self.gridGuardChecks.addWidget(self.lblGuardText2, 2, 0, 1, 1)

        self.lblGuardHalFeedback = QLabel(self.groupGuardChecks)
        self.lblGuardHalFeedback.setObjectName(u"lblGuardHalFeedback")
        self.lblGuardHalFeedback.setAlignment(Qt.AlignCenter)
        self.lblGuardHalFeedback.setMinimumSize(QSize(120, 43))

        self.gridGuardChecks.addWidget(self.lblGuardHalFeedback, 2, 1, 1, 1)

        self.lblGuardText3 = QLabel(self.groupGuardChecks)
        self.lblGuardText3.setObjectName(u"lblGuardText3")

        self.gridGuardChecks.addWidget(self.lblGuardText3, 3, 0, 1, 1)

        self.lblGuardMutualExclusion = QLabel(self.groupGuardChecks)
        self.lblGuardMutualExclusion.setObjectName(u"lblGuardMutualExclusion")
        self.lblGuardMutualExclusion.setAlignment(Qt.AlignCenter)
        self.lblGuardMutualExclusion.setMinimumSize(QSize(120, 43))

        self.gridGuardChecks.addWidget(self.lblGuardMutualExclusion, 3, 1, 1, 1)

        self.lblGuardText4 = QLabel(self.groupGuardChecks)
        self.lblGuardText4.setObjectName(u"lblGuardText4")

        self.gridGuardChecks.addWidget(self.lblGuardText4, 4, 0, 1, 1)

        self.lblGuardGlobalBounds = QLabel(self.groupGuardChecks)
        self.lblGuardGlobalBounds.setObjectName(u"lblGuardGlobalBounds")
        self.lblGuardGlobalBounds.setAlignment(Qt.AlignCenter)
        self.lblGuardGlobalBounds.setMinimumSize(QSize(120, 43))

        self.gridGuardChecks.addWidget(self.lblGuardGlobalBounds, 4, 1, 1, 1)

        self.lblGuardText5 = QLabel(self.groupGuardChecks)
        self.lblGuardText5.setObjectName(u"lblGuardText5")

        self.gridGuardChecks.addWidget(self.lblGuardText5, 5, 0, 1, 1)

        self.lblGuardSwitchRelease = QLabel(self.groupGuardChecks)
        self.lblGuardSwitchRelease.setObjectName(u"lblGuardSwitchRelease")
        self.lblGuardSwitchRelease.setAlignment(Qt.AlignCenter)
        self.lblGuardSwitchRelease.setMinimumSize(QSize(120, 43))

        self.gridGuardChecks.addWidget(self.lblGuardSwitchRelease, 5, 1, 1, 1)


        self.layoutSequenceRight.addWidget(self.groupGuardChecks)

        self.groupSequenceChecklist = QGroupBox(self.tabSequence)
        self.groupSequenceChecklist.setObjectName(u"groupSequenceChecklist")
        self.layoutSequenceChecklist = QVBoxLayout(self.groupSequenceChecklist)
        self.layoutSequenceChecklist.setSpacing(8)
        self.layoutSequenceChecklist.setObjectName(u"layoutSequenceChecklist")
        self.layoutSequenceChecklist.setContentsMargins(12, 12, 12, 12)
        self.lblSequenceInstruction1 = QLabel(self.groupSequenceChecklist)
        self.lblSequenceInstruction1.setObjectName(u"lblSequenceInstruction1")
        self.lblSequenceInstruction1.setWordWrap(True)

        self.layoutSequenceChecklist.addWidget(self.lblSequenceInstruction1)

        self.lblSequenceInstruction2 = QLabel(self.groupSequenceChecklist)
        self.lblSequenceInstruction2.setObjectName(u"lblSequenceInstruction2")
        self.lblSequenceInstruction2.setWordWrap(True)

        self.layoutSequenceChecklist.addWidget(self.lblSequenceInstruction2)

        self.lblSequenceInstruction3 = QLabel(self.groupSequenceChecklist)
        self.lblSequenceInstruction3.setObjectName(u"lblSequenceInstruction3")
        self.lblSequenceInstruction3.setWordWrap(True)

        self.layoutSequenceChecklist.addWidget(self.lblSequenceInstruction3)

        self.lblSequenceInstruction4 = QLabel(self.groupSequenceChecklist)
        self.lblSequenceInstruction4.setObjectName(u"lblSequenceInstruction4")
        self.lblSequenceInstruction4.setWordWrap(True)

        self.layoutSequenceChecklist.addWidget(self.lblSequenceInstruction4)

        self.lblGuardEnforcementNote = QLabel(self.groupSequenceChecklist)
        self.lblGuardEnforcementNote.setObjectName(u"lblGuardEnforcementNote")
        self.lblGuardEnforcementNote.setWordWrap(True)

        self.layoutSequenceChecklist.addWidget(self.lblGuardEnforcementNote)


        self.layoutSequenceRight.addWidget(self.groupSequenceChecklist)


        self.layoutTabSequence.addLayout(self.layoutSequenceRight)

        self.tabWidgetMain.addTab(self.tabSequence, "")
        self.tabCalibration = QWidget()
        self.tabCalibration.setObjectName(u"tabCalibration")
        self.layoutTabCalibration = QVBoxLayout(self.tabCalibration)
        self.layoutTabCalibration.setSpacing(5)
        self.layoutTabCalibration.setObjectName(u"layoutTabCalibration")
        self.layoutTabCalibration.setContentsMargins(11, 11, 11, 11)
        self.layoutCalibrationScrollBody = QVBoxLayout()
        self.layoutCalibrationScrollBody.setSpacing(0)
        self.layoutCalibrationScrollBody.setObjectName(u"layoutCalibrationScrollBody")
        self.layoutCalibrationScrollBody.setContentsMargins(0, 0, 0, 0)
        self.groupCalibration = QGroupBox(self.tabCalibration)
        self.groupCalibration.setObjectName(u"groupCalibration")
        self.layoutCalibration = QVBoxLayout(self.groupCalibration)
        self.layoutCalibration.setSpacing(10)
        self.layoutCalibration.setObjectName(u"layoutCalibration")
        self.layoutCalibration.setContentsMargins(10, 10, 10, 10)
        self.lblSetupWarning = QLabel(self.groupCalibration)
        self.lblSetupWarning.setObjectName(u"lblSetupWarning")
        self.lblSetupWarning.setWordWrap(True)

        self.layoutCalibration.addWidget(self.lblSetupWarning)

        self.layoutCalibrationTopRow = QHBoxLayout()
        self.layoutCalibrationTopRow.setSpacing(12)
        self.layoutCalibrationTopRow.setObjectName(u"layoutCalibrationTopRow")
        self.groupHomeAct1 = QGroupBox(self.groupCalibration)
        self.groupHomeAct1.setObjectName(u"groupHomeAct1")
        self.layoutHomeStage = QVBoxLayout(self.groupHomeAct1)
        self.layoutHomeStage.setSpacing(13)
        self.layoutHomeStage.setObjectName(u"layoutHomeStage")
        self.layoutHomeStage.setContentsMargins(10, 10, 10, 10)
        self.lblHomeInstructions = QLabel(self.groupHomeAct1)
        self.lblHomeInstructions.setObjectName(u"lblHomeInstructions")
        self.lblHomeInstructions.setWordWrap(True)

        self.layoutHomeStage.addWidget(self.lblHomeInstructions)

        self.btnHomeAct1 = QPushButton(self.groupHomeAct1)
        self.btnHomeAct1.setObjectName(u"btnHomeAct1")
        self.btnHomeAct1.setEnabled(False)
        self.btnHomeAct1.setMinimumSize(QSize(220, 82))

        self.layoutHomeStage.addWidget(self.btnHomeAct1)

        self.lblHomeStageState = QLabel(self.groupHomeAct1)
        self.lblHomeStageState.setObjectName(u"lblHomeStageState")
        self.lblHomeStageState.setAlignment(Qt.AlignCenter)
        self.lblHomeStageState.setMinimumSize(QSize(120, 50))

        self.layoutHomeStage.addWidget(self.lblHomeStageState)


        self.layoutCalibrationTopRow.addWidget(self.groupHomeAct1)

        self.groupDroppedPosition = QGroupBox(self.groupCalibration)
        self.groupDroppedPosition.setObjectName(u"groupDroppedPosition")
        self.layoutDroppedPosition = QVBoxLayout(self.groupDroppedPosition)
        self.layoutDroppedPosition.setSpacing(10)
        self.layoutDroppedPosition.setObjectName(u"layoutDroppedPosition")
        self.layoutDroppedPosition.setContentsMargins(10, 10, 10, 10)
        self.lblDropInstructions = QLabel(self.groupDroppedPosition)
        self.lblDropInstructions.setObjectName(u"lblDropInstructions")
        self.lblDropInstructions.setWordWrap(True)

        self.layoutDroppedPosition.addWidget(self.lblDropInstructions)

        self.btnBeginDroppedPosition = QPushButton(self.groupDroppedPosition)
        self.btnBeginDroppedPosition.setObjectName(u"btnBeginDroppedPosition")
        self.btnBeginDroppedPosition.setEnabled(False)
        self.btnBeginDroppedPosition.setMinimumSize(QSize(215, 67))

        self.layoutDroppedPosition.addWidget(self.btnBeginDroppedPosition)

        self.layoutCalJogAct2 = QHBoxLayout()
        self.layoutCalJogAct2.setSpacing(7)
        self.layoutCalJogAct2.setObjectName(u"layoutCalJogAct2")
        self.btnCalJogAct2Raise = QPushButton(self.groupDroppedPosition)
        self.btnCalJogAct2Raise.setObjectName(u"btnCalJogAct2Raise")
        self.btnCalJogAct2Raise.setEnabled(False)
        self.btnCalJogAct2Raise.setMinimumSize(QSize(125, 77))

        self.layoutCalJogAct2.addWidget(self.btnCalJogAct2Raise)

        self.btnCalJogAct2Lower = QPushButton(self.groupDroppedPosition)
        self.btnCalJogAct2Lower.setObjectName(u"btnCalJogAct2Lower")
        self.btnCalJogAct2Lower.setEnabled(False)
        self.btnCalJogAct2Lower.setMinimumSize(QSize(125, 77))

        self.layoutCalJogAct2.addWidget(self.btnCalJogAct2Lower)


        self.layoutDroppedPosition.addLayout(self.layoutCalJogAct2)

        self.btnConfirmDroppedPosition = QPushButton(self.groupDroppedPosition)
        self.btnConfirmDroppedPosition.setObjectName(u"btnConfirmDroppedPosition")
        self.btnConfirmDroppedPosition.setEnabled(False)
        self.btnConfirmDroppedPosition.setMinimumSize(QSize(215, 67))

        self.layoutDroppedPosition.addWidget(self.btnConfirmDroppedPosition)

        self.lblDroppedStageState = QLabel(self.groupDroppedPosition)
        self.lblDroppedStageState.setObjectName(u"lblDroppedStageState")
        self.lblDroppedStageState.setAlignment(Qt.AlignCenter)
        self.lblDroppedStageState.setMinimumSize(QSize(120, 50))

        self.layoutDroppedPosition.addWidget(self.lblDroppedStageState)


        self.layoutCalibrationTopRow.addWidget(self.groupDroppedPosition)

        self.groupPickCalibration = QGroupBox(self.groupCalibration)
        self.groupPickCalibration.setObjectName(u"groupPickCalibration")
        self.layoutPickCalibration = QVBoxLayout(self.groupPickCalibration)
        self.layoutPickCalibration.setSpacing(10)
        self.layoutPickCalibration.setObjectName(u"layoutPickCalibration")
        self.layoutPickCalibration.setContentsMargins(10, 10, 10, 10)
        self.lblPickInstructions = QLabel(self.groupPickCalibration)
        self.lblPickInstructions.setObjectName(u"lblPickInstructions")
        self.lblPickInstructions.setWordWrap(True)

        self.layoutPickCalibration.addWidget(self.lblPickInstructions)

        self.layoutPickStart = QHBoxLayout()
        self.layoutPickStart.setSpacing(8)
        self.layoutPickStart.setObjectName(u"layoutPickStart")
        self.btnStartPickCalibration = QPushButton(self.groupPickCalibration)
        self.btnStartPickCalibration.setObjectName(u"btnStartPickCalibration")
        self.btnStartPickCalibration.setEnabled(False)
        self.btnStartPickCalibration.setMinimumSize(QSize(210, 66))

        self.layoutPickStart.addWidget(self.btnStartPickCalibration)


        self.layoutPickCalibration.addLayout(self.layoutPickStart)

        self.lblPickStageState = QLabel(self.groupPickCalibration)
        self.lblPickStageState.setObjectName(u"lblPickStageState")
        self.lblPickStageState.setAlignment(Qt.AlignCenter)
        self.lblPickStageState.setMinimumSize(QSize(120, 50))

        self.layoutPickCalibration.addWidget(self.lblPickStageState)

        self.btnJogUpAct1 = QPushButton(self.groupPickCalibration)
        self.btnJogUpAct1.setObjectName(u"btnJogUpAct1")
        self.btnJogUpAct1.setEnabled(False)
        self.btnJogUpAct1.setMinimumSize(QSize(210, 72))

        self.layoutPickCalibration.addWidget(self.btnJogUpAct1)

        self.layoutPickJog = QHBoxLayout()
        self.layoutPickJog.setSpacing(7)
        self.layoutPickJog.setObjectName(u"layoutPickJog")
        self.lblPickJogIncrement = QLabel(self.groupPickCalibration)
        self.lblPickJogIncrement.setObjectName(u"lblPickJogIncrement")

        self.layoutPickJog.addWidget(self.lblPickJogIncrement)

        self.spinPickJogIncrement = QDoubleSpinBox(self.groupPickCalibration)
        self.spinPickJogIncrement.setObjectName(u"spinPickJogIncrement")
        self.spinPickJogIncrement.setMinimumSize(QSize(150, 56))
        self.spinPickJogIncrement.setDecimals(2)
        self.spinPickJogIncrement.setMinimum(0.010000000000000)
        self.spinPickJogIncrement.setMaximum(1.000000000000000)
        self.spinPickJogIncrement.setSingleStep(0.050000000000000)
        self.spinPickJogIncrement.setValue(0.100000000000000)

        self.layoutPickJog.addWidget(self.spinPickJogIncrement)


        self.layoutPickCalibration.addLayout(self.layoutPickJog)

        self.btnSavePickPosition = QPushButton(self.groupPickCalibration)
        self.btnSavePickPosition.setObjectName(u"btnSavePickPosition")
        self.btnSavePickPosition.setEnabled(False)
        self.btnSavePickPosition.setMinimumSize(QSize(210, 70))

        self.layoutPickCalibration.addWidget(self.btnSavePickPosition)


        self.layoutCalibrationTopRow.addWidget(self.groupPickCalibration)


        self.layoutCalibration.addLayout(self.layoutCalibrationTopRow)

        self.layoutCancelSetup = QHBoxLayout()
        self.layoutCancelSetup.setSpacing(15)
        self.layoutCancelSetup.setObjectName(u"layoutCancelSetup")
        self.btnCancelSetup = QPushButton(self.groupCalibration)
        self.btnCancelSetup.setObjectName(u"btnCancelSetup")
        self.btnCancelSetup.setEnabled(False)
        self.btnCancelSetup.setMinimumSize(QSize(285, 73))

        self.layoutCancelSetup.addWidget(self.btnCancelSetup)

        self.lblSetupCancelHint = QLabel(self.groupCalibration)
        self.lblSetupCancelHint.setObjectName(u"lblSetupCancelHint")
        self.lblSetupCancelHint.setWordWrap(True)

        self.layoutCancelSetup.addWidget(self.lblSetupCancelHint)


        self.layoutCalibration.addLayout(self.layoutCancelSetup)


        self.layoutCalibrationScrollBody.addWidget(self.groupCalibration)


        self.layoutTabCalibration.addLayout(self.layoutCalibrationScrollBody)

        self.tabWidgetMain.addTab(self.tabCalibration, "")
        self.tabManualJog = QWidget()
        self.tabManualJog.setObjectName(u"tabManualJog")
        self.layoutTabManualJog = QVBoxLayout(self.tabManualJog)
        self.layoutTabManualJog.setSpacing(13)
        self.layoutTabManualJog.setObjectName(u"layoutTabManualJog")
        self.layoutTabManualJog.setContentsMargins(14, 14, 14, 14)
        self.groupManualControl = QGroupBox(self.tabManualJog)
        self.groupManualControl.setObjectName(u"groupManualControl")
        self.layoutManualVertical = QVBoxLayout(self.groupManualControl)
        self.layoutManualVertical.setSpacing(12)
        self.layoutManualVertical.setObjectName(u"layoutManualVertical")
        self.layoutManualVertical.setContentsMargins(12, 12, 12, 12)
        self.lblJoggingNote = QLabel(self.groupManualControl)
        self.lblJoggingNote.setObjectName(u"lblJoggingNote")
        self.lblJoggingNote.setWordWrap(True)

        self.layoutManualVertical.addWidget(self.lblJoggingNote)

        self.horizontalLayoutManual = QHBoxLayout()
        self.horizontalLayoutManual.setSpacing(15)
        self.horizontalLayoutManual.setObjectName(u"horizontalLayoutManual")
        self.groupAct1Jog = QGroupBox(self.groupManualControl)
        self.groupAct1Jog.setObjectName(u"groupAct1Jog")
        self.layoutAct1Jog = QVBoxLayout(self.groupAct1Jog)
        self.layoutAct1Jog.setSpacing(12)
        self.layoutAct1Jog.setObjectName(u"layoutAct1Jog")
        self.layoutAct1Jog.setContentsMargins(12, 12, 12, 12)
        self.btnJogRetract = QPushButton(self.groupAct1Jog)
        self.btnJogRetract.setObjectName(u"btnJogRetract")
        self.btnJogRetract.setFont(font2)
        self.btnJogRetract.setEnabled(False)
        self.btnJogRetract.setMinimumSize(QSize(350, 100))

        self.layoutAct1Jog.addWidget(self.btnJogRetract)

        self.btnJogExtend = QPushButton(self.groupAct1Jog)
        self.btnJogExtend.setObjectName(u"btnJogExtend")
        self.btnJogExtend.setFont(font2)
        self.btnJogExtend.setEnabled(False)
        self.btnJogExtend.setMinimumSize(QSize(350, 100))

        self.layoutAct1Jog.addWidget(self.btnJogExtend)


        self.horizontalLayoutManual.addWidget(self.groupAct1Jog)

        self.groupAct2Jog = QGroupBox(self.groupManualControl)
        self.groupAct2Jog.setObjectName(u"groupAct2Jog")
        self.layoutAct2Jog = QVBoxLayout(self.groupAct2Jog)
        self.layoutAct2Jog.setSpacing(12)
        self.layoutAct2Jog.setObjectName(u"layoutAct2Jog")
        self.layoutAct2Jog.setContentsMargins(12, 12, 12, 12)
        self.btnJogAct2Raise = QPushButton(self.groupAct2Jog)
        self.btnJogAct2Raise.setObjectName(u"btnJogAct2Raise")
        self.btnJogAct2Raise.setEnabled(False)
        self.btnJogAct2Raise.setMinimumSize(QSize(150, 100))

        self.layoutAct2Jog.addWidget(self.btnJogAct2Raise)

        self.btnJogAct2Lower = QPushButton(self.groupAct2Jog)
        self.btnJogAct2Lower.setObjectName(u"btnJogAct2Lower")
        self.btnJogAct2Lower.setEnabled(False)
        self.btnJogAct2Lower.setMinimumSize(QSize(150, 100))

        self.layoutAct2Jog.addWidget(self.btnJogAct2Lower)


        self.horizontalLayoutManual.addWidget(self.groupAct2Jog)


        self.layoutManualVertical.addLayout(self.horizontalLayoutManual)

        self.lblManualJogPermission = QLabel(self.groupManualControl)
        self.lblManualJogPermission.setObjectName(u"lblManualJogPermission")
        self.lblManualJogPermission.setAlignment(Qt.AlignCenter)
        self.lblManualJogPermission.setMinimumSize(QSize(120, 45))

        self.layoutManualVertical.addWidget(self.lblManualJogPermission)


        self.layoutTabManualJog.addWidget(self.groupManualControl)

        self.groupLiveIO = QGroupBox(self.tabManualJog)
        self.groupLiveIO.setObjectName(u"groupLiveIO")
        self.gridLiveIO = QGridLayout(self.groupLiveIO)
        self.gridLiveIO.setSpacing(10)
        self.gridLiveIO.setObjectName(u"gridLiveIO")
        self.gridLiveIO.setContentsMargins(12, 12, 12, 12)
        self.lblLiveName0 = QLabel(self.groupLiveIO)
        self.lblLiveName0.setObjectName(u"lblLiveName0")

        self.gridLiveIO.addWidget(self.lblLiveName0, 0, 0, 1, 1)

        self.lblAct1Command = QLabel(self.groupLiveIO)
        self.lblAct1Command.setObjectName(u"lblAct1Command")
        self.lblAct1Command.setAlignment(Qt.AlignCenter)
        self.lblAct1Command.setMinimumSize(QSize(120, 45))

        self.gridLiveIO.addWidget(self.lblAct1Command, 0, 1, 1, 1)

        self.lblLiveName1 = QLabel(self.groupLiveIO)
        self.lblLiveName1.setObjectName(u"lblLiveName1")

        self.gridLiveIO.addWidget(self.lblLiveName1, 1, 0, 1, 1)

        self.lblAct2Command = QLabel(self.groupLiveIO)
        self.lblAct2Command.setObjectName(u"lblAct2Command")
        self.lblAct2Command.setAlignment(Qt.AlignCenter)
        self.lblAct2Command.setMinimumSize(QSize(120, 45))

        self.gridLiveIO.addWidget(self.lblAct2Command, 1, 1, 1, 1)

        self.lblLiveName2 = QLabel(self.groupLiveIO)
        self.lblLiveName2.setObjectName(u"lblLiveName2")

        self.gridLiveIO.addWidget(self.lblLiveName2, 2, 0, 1, 1)

        self.lblMagnetCommand = QLabel(self.groupLiveIO)
        self.lblMagnetCommand.setObjectName(u"lblMagnetCommand")
        self.lblMagnetCommand.setAlignment(Qt.AlignCenter)
        self.lblMagnetCommand.setMinimumSize(QSize(120, 45))

        self.gridLiveIO.addWidget(self.lblMagnetCommand, 2, 1, 1, 1)

        self.lblManualMotionPolicy = QLabel(self.groupLiveIO)
        self.lblManualMotionPolicy.setObjectName(u"lblManualMotionPolicy")
        self.lblManualMotionPolicy.setWordWrap(True)

        self.gridLiveIO.addWidget(self.lblManualMotionPolicy, 3, 0, 1, 2)


        self.layoutTabManualJog.addWidget(self.groupLiveIO)

        self.tabWidgetMain.addTab(self.tabManualJog, "")
        self.tabFaults = QWidget()
        self.tabFaults.setObjectName(u"tabFaults")
        self.layoutTabFaults = QHBoxLayout(self.tabFaults)
        self.layoutTabFaults.setSpacing(13)
        self.layoutTabFaults.setObjectName(u"layoutTabFaults")
        self.layoutTabFaults.setContentsMargins(12, 12, 12, 12)
        self.layoutFaultsLeft = QVBoxLayout()
        self.layoutFaultsLeft.setSpacing(10)
        self.layoutFaultsLeft.setObjectName(u"layoutFaultsLeft")
        self.groupFaultRegister = QGroupBox(self.tabFaults)
        self.groupFaultRegister.setObjectName(u"groupFaultRegister")
        self.layoutFaults = QVBoxLayout(self.groupFaultRegister)
        self.layoutFaults.setSpacing(7)
        self.layoutFaults.setObjectName(u"layoutFaults")
        self.layoutFaults.setContentsMargins(12, 12, 12, 12)
        self.lblFaultHeadline = QLabel(self.groupFaultRegister)
        self.lblFaultHeadline.setObjectName(u"lblFaultHeadline")

        self.layoutFaults.addWidget(self.lblFaultHeadline)

        self.lblFaultMessage = QLabel(self.groupFaultRegister)
        self.lblFaultMessage.setObjectName(u"lblFaultMessage")
        self.lblFaultMessage.setWordWrap(True)

        self.layoutFaults.addWidget(self.lblFaultMessage)

        self.gridFaultRegister = QGridLayout()
        self.gridFaultRegister.setSpacing(7)
        self.gridFaultRegister.setObjectName(u"gridFaultRegister")
        self.lblFaultName00 = QLabel(self.groupFaultRegister)
        self.lblFaultName00.setObjectName(u"lblFaultName00")

        self.gridFaultRegister.addWidget(self.lblFaultName00, 0, 0, 1, 1)

        self.lblFaultZeroPosFlagFalse = QLabel(self.groupFaultRegister)
        self.lblFaultZeroPosFlagFalse.setObjectName(u"lblFaultZeroPosFlagFalse")
        self.lblFaultZeroPosFlagFalse.setAlignment(Qt.AlignCenter)
        self.lblFaultZeroPosFlagFalse.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultZeroPosFlagFalse, 0, 1, 1, 1)

        self.lblFaultName01 = QLabel(self.groupFaultRegister)
        self.lblFaultName01.setObjectName(u"lblFaultName01")

        self.gridFaultRegister.addWidget(self.lblFaultName01, 1, 0, 1, 1)

        self.lblFaultPickPosFlagFalse = QLabel(self.groupFaultRegister)
        self.lblFaultPickPosFlagFalse.setObjectName(u"lblFaultPickPosFlagFalse")
        self.lblFaultPickPosFlagFalse.setAlignment(Qt.AlignCenter)
        self.lblFaultPickPosFlagFalse.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultPickPosFlagFalse, 1, 1, 1, 1)

        self.lblFaultName02 = QLabel(self.groupFaultRegister)
        self.lblFaultName02.setObjectName(u"lblFaultName02")

        self.gridFaultRegister.addWidget(self.lblFaultName02, 2, 0, 1, 1)

        self.lblFaultPickCalibration = QLabel(self.groupFaultRegister)
        self.lblFaultPickCalibration.setObjectName(u"lblFaultPickCalibration")
        self.lblFaultPickCalibration.setAlignment(Qt.AlignCenter)
        self.lblFaultPickCalibration.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultPickCalibration, 2, 1, 1, 1)

        self.lblFaultName03 = QLabel(self.groupFaultRegister)
        self.lblFaultName03.setObjectName(u"lblFaultName03")

        self.gridFaultRegister.addWidget(self.lblFaultName03, 3, 0, 1, 1)

        self.lblFaultAct1RetractTimeout = QLabel(self.groupFaultRegister)
        self.lblFaultAct1RetractTimeout.setObjectName(u"lblFaultAct1RetractTimeout")
        self.lblFaultAct1RetractTimeout.setAlignment(Qt.AlignCenter)
        self.lblFaultAct1RetractTimeout.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultAct1RetractTimeout, 3, 1, 1, 1)

        self.lblFaultName04 = QLabel(self.groupFaultRegister)
        self.lblFaultName04.setObjectName(u"lblFaultName04")

        self.gridFaultRegister.addWidget(self.lblFaultName04, 4, 0, 1, 1)

        self.lblFaultMagRelease = QLabel(self.groupFaultRegister)
        self.lblFaultMagRelease.setObjectName(u"lblFaultMagRelease")
        self.lblFaultMagRelease.setAlignment(Qt.AlignCenter)
        self.lblFaultMagRelease.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultMagRelease, 4, 1, 1, 1)

        self.lblFaultName05 = QLabel(self.groupFaultRegister)
        self.lblFaultName05.setObjectName(u"lblFaultName05")

        self.gridFaultRegister.addWidget(self.lblFaultName05, 5, 0, 1, 1)

        self.lblFaultHalFeedbackCmd = QLabel(self.groupFaultRegister)
        self.lblFaultHalFeedbackCmd.setObjectName(u"lblFaultHalFeedbackCmd")
        self.lblFaultHalFeedbackCmd.setAlignment(Qt.AlignCenter)
        self.lblFaultHalFeedbackCmd.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultHalFeedbackCmd, 5, 1, 1, 1)

        self.lblFaultName06 = QLabel(self.groupFaultRegister)
        self.lblFaultName06.setObjectName(u"lblFaultName06")

        self.gridFaultRegister.addWidget(self.lblFaultName06, 6, 0, 1, 1)

        self.lblFaultMultiAct = QLabel(self.groupFaultRegister)
        self.lblFaultMultiAct.setObjectName(u"lblFaultMultiAct")
        self.lblFaultMultiAct.setAlignment(Qt.AlignCenter)
        self.lblFaultMultiAct.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultMultiAct, 6, 1, 1, 1)

        self.lblFaultName07 = QLabel(self.groupFaultRegister)
        self.lblFaultName07.setObjectName(u"lblFaultName07")

        self.gridFaultRegister.addWidget(self.lblFaultName07, 7, 0, 1, 1)

        self.lblFaultGlobalBoundZero = QLabel(self.groupFaultRegister)
        self.lblFaultGlobalBoundZero.setObjectName(u"lblFaultGlobalBoundZero")
        self.lblFaultGlobalBoundZero.setAlignment(Qt.AlignCenter)
        self.lblFaultGlobalBoundZero.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultGlobalBoundZero, 7, 1, 1, 1)

        self.lblFaultName08 = QLabel(self.groupFaultRegister)
        self.lblFaultName08.setObjectName(u"lblFaultName08")

        self.gridFaultRegister.addWidget(self.lblFaultName08, 8, 0, 1, 1)

        self.lblFaultGlobalBoundOffset = QLabel(self.groupFaultRegister)
        self.lblFaultGlobalBoundOffset.setObjectName(u"lblFaultGlobalBoundOffset")
        self.lblFaultGlobalBoundOffset.setAlignment(Qt.AlignCenter)
        self.lblFaultGlobalBoundOffset.setMinimumSize(QSize(120, 42))

        self.gridFaultRegister.addWidget(self.lblFaultGlobalBoundOffset, 8, 1, 1, 1)


        self.layoutFaults.addLayout(self.gridFaultRegister)


        self.layoutFaultsLeft.addWidget(self.groupFaultRegister)


        self.layoutTabFaults.addLayout(self.layoutFaultsLeft)

        self.layoutFaultsRight = QVBoxLayout()
        self.layoutFaultsRight.setSpacing(10)
        self.layoutFaultsRight.setObjectName(u"layoutFaultsRight")
        self.groupCalibrationFlags = QGroupBox(self.tabFaults)
        self.groupCalibrationFlags.setObjectName(u"groupCalibrationFlags")
        self.gridCalibrationFlags = QGridLayout(self.groupCalibrationFlags)
        self.gridCalibrationFlags.setSpacing(8)
        self.gridCalibrationFlags.setObjectName(u"gridCalibrationFlags")
        self.gridCalibrationFlags.setContentsMargins(12, 12, 12, 12)
        self.lblFlagName0 = QLabel(self.groupCalibrationFlags)
        self.lblFlagName0.setObjectName(u"lblFlagName0")

        self.gridCalibrationFlags.addWidget(self.lblFlagName0, 0, 0, 1, 1)

        self.lblFaultResetPermission = QLabel(self.groupCalibrationFlags)
        self.lblFaultResetPermission.setObjectName(u"lblFaultResetPermission")
        self.lblFaultResetPermission.setAlignment(Qt.AlignCenter)
        self.lblFaultResetPermission.setMinimumSize(QSize(120, 43))

        self.gridCalibrationFlags.addWidget(self.lblFaultResetPermission, 0, 1, 1, 1)

        self.lblFlagName1 = QLabel(self.groupCalibrationFlags)
        self.lblFlagName1.setObjectName(u"lblFlagName1")

        self.gridCalibrationFlags.addWidget(self.lblFlagName1, 1, 0, 1, 1)

        self.lblCalibrationValidityFaultTab = QLabel(self.groupCalibrationFlags)
        self.lblCalibrationValidityFaultTab.setObjectName(u"lblCalibrationValidityFaultTab")
        self.lblCalibrationValidityFaultTab.setAlignment(Qt.AlignCenter)
        self.lblCalibrationValidityFaultTab.setMinimumSize(QSize(120, 43))

        self.gridCalibrationFlags.addWidget(self.lblCalibrationValidityFaultTab, 1, 1, 1, 1)

        self.lblFlagName2 = QLabel(self.groupCalibrationFlags)
        self.lblFlagName2.setObjectName(u"lblFlagName2")

        self.gridCalibrationFlags.addWidget(self.lblFlagName2, 2, 0, 1, 1)

        self.lblGuardFeedbackFreshness = QLabel(self.groupCalibrationFlags)
        self.lblGuardFeedbackFreshness.setObjectName(u"lblGuardFeedbackFreshness")
        self.lblGuardFeedbackFreshness.setAlignment(Qt.AlignCenter)
        self.lblGuardFeedbackFreshness.setMinimumSize(QSize(120, 43))

        self.gridCalibrationFlags.addWidget(self.lblGuardFeedbackFreshness, 2, 1, 1, 1)

        self.lblFlagName3 = QLabel(self.groupCalibrationFlags)
        self.lblFlagName3.setObjectName(u"lblFlagName3")

        self.gridCalibrationFlags.addWidget(self.lblFlagName3, 3, 0, 1, 1)

        self.lblGuardExclusionFaultTab = QLabel(self.groupCalibrationFlags)
        self.lblGuardExclusionFaultTab.setObjectName(u"lblGuardExclusionFaultTab")
        self.lblGuardExclusionFaultTab.setAlignment(Qt.AlignCenter)
        self.lblGuardExclusionFaultTab.setMinimumSize(QSize(120, 43))

        self.gridCalibrationFlags.addWidget(self.lblGuardExclusionFaultTab, 3, 1, 1, 1)

        self.lblFlagNamingWarning = QLabel(self.groupCalibrationFlags)
        self.lblFlagNamingWarning.setObjectName(u"lblFlagNamingWarning")
        self.lblFlagNamingWarning.setWordWrap(True)

        self.gridCalibrationFlags.addWidget(self.lblFlagNamingWarning, 4, 0, 1, 2)


        self.layoutFaultsRight.addWidget(self.groupCalibrationFlags)

        self.groupFaultHistory = QGroupBox(self.tabFaults)
        self.groupFaultHistory.setObjectName(u"groupFaultHistory")
        self.layoutFaultHistory = QVBoxLayout(self.groupFaultHistory)
        self.layoutFaultHistory.setSpacing(8)
        self.layoutFaultHistory.setObjectName(u"layoutFaultHistory")
        self.layoutFaultHistory.setContentsMargins(12, 12, 12, 12)
        self.lblFaultHistoryHeading = QLabel(self.groupFaultHistory)
        self.lblFaultHistoryHeading.setObjectName(u"lblFaultHistoryHeading")

        self.layoutFaultHistory.addWidget(self.lblFaultHistoryHeading)

        self.txtFaultHistory = QPlainTextEdit(self.groupFaultHistory)
        self.txtFaultHistory.setObjectName(u"txtFaultHistory")
        self.txtFaultHistory.setReadOnly(True)
        self.txtFaultHistory.setMinimumSize(QSize(320, 145))
        self.txtFaultHistory.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.txtFaultHistory.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.txtFaultHistory.setLineWrapMode(QPlainTextEdit.WidgetWidth)

        self.layoutFaultHistory.addWidget(self.txtFaultHistory)

        self.layoutFaultHistoryPager = QHBoxLayout()
        self.layoutFaultHistoryPager.setSpacing(8)
        self.layoutFaultHistoryPager.setObjectName(u"layoutFaultHistoryPager")
        self.btnFaultHistoryOlder = QPushButton(self.groupFaultHistory)
        self.btnFaultHistoryOlder.setObjectName(u"btnFaultHistoryOlder")
        self.btnFaultHistoryOlder.setEnabled(False)
        self.btnFaultHistoryOlder.setMinimumSize(QSize(110, 62))

        self.layoutFaultHistoryPager.addWidget(self.btnFaultHistoryOlder)

        self.lblFaultHistoryPage = QLabel(self.groupFaultHistory)
        self.lblFaultHistoryPage.setObjectName(u"lblFaultHistoryPage")

        self.layoutFaultHistoryPager.addWidget(self.lblFaultHistoryPage)

        self.btnFaultHistoryNewer = QPushButton(self.groupFaultHistory)
        self.btnFaultHistoryNewer.setObjectName(u"btnFaultHistoryNewer")
        self.btnFaultHistoryNewer.setEnabled(False)
        self.btnFaultHistoryNewer.setMinimumSize(QSize(110, 62))

        self.layoutFaultHistoryPager.addWidget(self.btnFaultHistoryNewer)


        self.layoutFaultHistory.addLayout(self.layoutFaultHistoryPager)


        self.layoutFaultsRight.addWidget(self.groupFaultHistory)

        self.btnResetFaults = QPushButton(self.tabFaults)
        self.btnResetFaults.setObjectName(u"btnResetFaults")
        self.btnResetFaults.setEnabled(False)
        self.btnResetFaults.setMinimumSize(QSize(230, 74))

        self.layoutFaultsRight.addWidget(self.btnResetFaults)

        self.lblFaultResetNote = QLabel(self.tabFaults)
        self.lblFaultResetNote.setObjectName(u"lblFaultResetNote")
        self.lblFaultResetNote.setWordWrap(True)

        self.layoutFaultsRight.addWidget(self.lblFaultResetNote)


        self.layoutTabFaults.addLayout(self.layoutFaultsRight)

        self.tabWidgetMain.addTab(self.tabFaults, "")

        self.verticalLayoutMain.addWidget(self.tabWidgetMain)

        MainWindow.setCentralWidget(self.centralWidget)
        self.tabWidgetMain.raise_()
        self.groupSystemOverview.raise_()
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 720, 22))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        self.btnToggleLiveStatus.toggled.connect(self.groupSystemOverview.setVisible)
        self.btnCloseLiveStatus.clicked["bool"].connect(self.btnToggleLiveStatus.setChecked)

        self.tabWidgetMain.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"SeatSlayer | Guarded Drop - Touch Panel", None))
        self.groupSystemOverview.setTitle(QCoreApplication.translate("MainWindow", u"LIVE STATUS / SENSORS / COMMANDS", None))
        self.lblSystemHeader0.setText(QCoreApplication.translate("MainWindow", u"ACT1 CURRENT HAL", None))
        self.lblSystemHeader0.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblHalCurrentPos.setText(QCoreApplication.translate("MainWindow", u"--", None))
#if QT_CONFIG(tooltip)
        self.lblHalCurrentPos.setToolTip(QCoreApplication.translate("MainWindow", u"hal_current_pos; inches", None))
#endif // QT_CONFIG(tooltip)
        self.lblHalCurrentPos.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblHalCurrentPos.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSystemHeader1.setText(QCoreApplication.translate("MainWindow", u"ACT2 HAL", None))
        self.lblSystemHeader1.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblHal2Pos.setText(QCoreApplication.translate("MainWindow", u"--", None))
#if QT_CONFIG(tooltip)
        self.lblHal2Pos.setToolTip(QCoreApplication.translate("MainWindow", u"ACT2 Hall position", None))
#endif // QT_CONFIG(tooltip)
        self.lblHal2Pos.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblHal2Pos.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSystemHeader2.setText(QCoreApplication.translate("MainWindow", u"ACT1 ZERO HAL", None))
        self.lblSystemHeader2.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblHalZeroPos.setText(QCoreApplication.translate("MainWindow", u"--", None))
#if QT_CONFIG(tooltip)
        self.lblHalZeroPos.setToolTip(QCoreApplication.translate("MainWindow", u"hal_zero_pos; inches", None))
#endif // QT_CONFIG(tooltip)
        self.lblHalZeroPos.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblHalZeroPos.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSystemHeader3.setText(QCoreApplication.translate("MainWindow", u"PICK OFFSET", None))
        self.lblSystemHeader3.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblOffsetStart.setText(QCoreApplication.translate("MainWindow", u"--", None))
#if QT_CONFIG(tooltip)
        self.lblOffsetStart.setToolTip(QCoreApplication.translate("MainWindow", u"offset_start; inches", None))
#endif // QT_CONFIG(tooltip)
        self.lblOffsetStart.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblOffsetStart.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSystemHeader4.setText(QCoreApplication.translate("MainWindow", u"SW1 / BOTTOM", None))
        self.lblSystemHeader4.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblSw1State.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblSw1State.setToolTip(QCoreApplication.translate("MainWindow", u"SW1 closed/open", None))
#endif // QT_CONFIG(tooltip)
        self.lblSw1State.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblSw1State.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSystemHeader5.setText(QCoreApplication.translate("MainWindow", u"SW2 / TOP", None))
        self.lblSystemHeader5.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblSw2State.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblSw2State.setToolTip(QCoreApplication.translate("MainWindow", u"SW2 closed/open", None))
#endif // QT_CONFIG(tooltip)
        self.lblSw2State.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblSw2State.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSystemHeader6.setText(QCoreApplication.translate("MainWindow", u"ACT1 OUTPUT", None))
        self.lblSystemHeader6.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblAct1Motion.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblAct1Motion.setToolTip(QCoreApplication.translate("MainWindow", u"ACT1 motion command", None))
#endif // QT_CONFIG(tooltip)
        self.lblAct1Motion.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblAct1Motion.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSystemHeader7.setText(QCoreApplication.translate("MainWindow", u"ACT2 OUTPUT", None))
        self.lblSystemHeader7.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblAct2Motion.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblAct2Motion.setToolTip(QCoreApplication.translate("MainWindow", u"ACT2 motion command", None))
#endif // QT_CONFIG(tooltip)
        self.lblAct2Motion.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblAct2Motion.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSystemHeader8.setText(QCoreApplication.translate("MainWindow", u"MAGNET OUTPUT", None))
        self.lblSystemHeader8.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblMagnetState.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblMagnetState.setToolTip(QCoreApplication.translate("MainWindow", u"Magnet energized feedback/command", None))
#endif // QT_CONFIG(tooltip)
        self.lblMagnetState.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblMagnetState.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblLiveOverlayInfo.setText(QCoreApplication.translate("MainWindow", u"Touch LIVE STATUS again to close. The top STOP button remains unobstructed.", None))
        self.lblLiveOverlayInfo.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.btnCloseLiveStatus.setText(QCoreApplication.translate("MainWindow", u"CLOSE STATUS", None))
#if QT_CONFIG(tooltip)
        self.btnCloseLiveStatus.setToolTip(QCoreApplication.translate("MainWindow", u"Collapse overlay.", None))
#endif // QT_CONFIG(tooltip)
        self.lblTitle.setText(QCoreApplication.translate("MainWindow", u"SEATSLAYER", None))
        self.lblSubtitle.setText(QCoreApplication.translate("MainWindow", u"GUARDED DROP", None))
        self.lblSubtitle.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"sectionTitle", None))
        self.lblRuntimeState.setText(QCoreApplication.translate("MainWindow", u"CONTROLLER: UNKNOWN", None))
        self.lblRuntimeState.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardSummary.setText(QCoreApplication.translate("MainWindow", u"GUARDS: UNVERIFIED", None))
        self.lblGuardSummary.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.btnToggleLiveStatus.setText(QCoreApplication.translate("MainWindow", u"LIVE STATUS  \u25be", None))
#if QT_CONFIG(tooltip)
        self.btnToggleLiveStatus.setToolTip(QCoreApplication.translate("MainWindow", u"Show/hide live status and flags overlay. STOP remains accessible.", None))
#endif // QT_CONFIG(tooltip)
        self.btnStopAllMotion.setText(QCoreApplication.translate("MainWindow", u"STOP ALL MOTION", None))
#if QT_CONFIG(tooltip)
        self.btnStopAllMotion.setToolTip(QCoreApplication.translate("MainWindow", u"Always available software stop request; MUST be wired to controller-safe stop.", None))
#endif // QT_CONFIG(tooltip)
        self.lblCycleStatus.setText(QCoreApplication.translate("MainWindow", u"CYCLE: UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblCycleStatus.setToolTip(QCoreApplication.translate("MainWindow", u"cycle_status", None))
#endif // QT_CONFIG(tooltip)
        self.lblCycleStatus.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblCycleStatus.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblZeroPosFlag.setText(QCoreApplication.translate("MainWindow", u"zero_pos_flag: ?", None))
#if QT_CONFIG(tooltip)
        self.lblZeroPosFlag.setToolTip(QCoreApplication.translate("MainWindow", u"Volatile zero reference flag", None))
#endif // QT_CONFIG(tooltip)
        self.lblZeroPosFlag.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblZeroPosFlag.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblPickPosFlag.setText(QCoreApplication.translate("MainWindow", u"pick_pos_flag: ?", None))
#if QT_CONFIG(tooltip)
        self.lblPickPosFlag.setToolTip(QCoreApplication.translate("MainWindow", u"Volatile pick position flag", None))
#endif // QT_CONFIG(tooltip)
        self.lblPickPosFlag.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblPickPosFlag.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblActiveFaultCount.setText(QCoreApplication.translate("MainWindow", u"FAULTS: UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblActiveFaultCount.setToolTip(QCoreApplication.translate("MainWindow", u"Active or latched fault count", None))
#endif // QT_CONFIG(tooltip)
        self.lblActiveFaultCount.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblActiveFaultCount.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblGuardCycleReady.setText(QCoreApplication.translate("MainWindow", u"READY: UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblGuardCycleReady.setToolTip(QCoreApplication.translate("MainWindow", u"Sequence motion permission", None))
#endif // QT_CONFIG(tooltip)
        self.lblGuardCycleReady.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardCycleReady.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblCalibrationRequired.setText(QCoreApplication.translate("MainWindow", u"CAL: UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblCalibrationRequired.setToolTip(QCoreApplication.translate("MainWindow", u"Whether calibration is required", None))
#endif // QT_CONFIG(tooltip)
        self.lblCalibrationRequired.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblCalibrationRequired.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.groupSequenceControl.setTitle(QCoreApplication.translate("MainWindow", u"GUARDED DROP - CONTROL", None))
        self.btnStartLoop.setText(QCoreApplication.translate("MainWindow", u"START GUARDED CYCLE", None))
#if QT_CONFIG(tooltip)
        self.btnStartLoop.setToolTip(QCoreApplication.translate("MainWindow", u"Enabled only when calibrated, no faults, and not already running.", None))
#endif // QT_CONFIG(tooltip)
        self.btnStopLoop.setText(QCoreApplication.translate("MainWindow", u"STOP SEQUENCE", None))
#if QT_CONFIG(tooltip)
        self.btnStopLoop.setToolTip(QCoreApplication.translate("MainWindow", u"Terminate automated cycling safely; global STOP remains available on all tabs.", None))
#endif // QT_CONFIG(tooltip)
        self.groupSequenceParameters.setTitle(QCoreApplication.translate("MainWindow", u"SEQUENCE PARAMETERS", None))
        self.lblDelay.setText(QCoreApplication.translate("MainWindow", u"Cycle delay:", None))
        self.spinDelay.setSuffix(QCoreApplication.translate("MainWindow", u" s", None))
        self.lblCycles.setText(QCoreApplication.translate("MainWindow", u"Target cycles:", None))
        self.lblCyclesCompletedText.setText(QCoreApplication.translate("MainWindow", u"Cycles complete:", None))
        self.lblCyclesCompleted.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.btnResetCycles.setText(QCoreApplication.translate("MainWindow", u"RESET COUNT", None))
        self.groupSequenceFeedback.setTitle(QCoreApplication.translate("MainWindow", u"LIVE DROP CYCLE EXECUTION", None))
        self.lblSequenceFeedbackTitle0.setText(QCoreApplication.translate("MainWindow", u"CURRENT STEP", None))
        self.lblSequenceFeedbackTitle0.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblSequenceStage.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblSequenceStage.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblSequenceStage.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSequenceFeedbackTitle1.setText(QCoreApplication.translate("MainWindow", u"RETRACT TIMEOUT", None))
        self.lblSequenceFeedbackTitle1.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblSequenceRetractWatchdog.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblSequenceRetractWatchdog.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblSequenceRetractWatchdog.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSequenceFeedbackTitle2.setText(QCoreApplication.translate("MainWindow", u"MAGNET RELEASE", None))
        self.lblSequenceFeedbackTitle2.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblSequenceMagRelease.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblSequenceMagRelease.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblSequenceMagRelease.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblSequenceFeedbackTitle3.setText(QCoreApplication.translate("MainWindow", u"CYCLE DELAY", None))
        self.lblSequenceFeedbackTitle3.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblSequenceDelay.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblSequenceDelay.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblSequenceDelay.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.groupGuardChecks.setTitle(QCoreApplication.translate("MainWindow", u"CYCLE PERMISSION / GLOBAL GUARDS", None))
        self.lblGuardText0.setText(QCoreApplication.translate("MainWindow", u"No active faults", None))
        self.lblGuardText0.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardNoActiveFault.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblGuardNoActiveFault.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardNoActiveFault.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblGuardText1.setText(QCoreApplication.translate("MainWindow", u"zero_pos_flag and pick_pos_flag TRUE", None))
        self.lblGuardText1.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardCalibrationValid.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblGuardCalibrationValid.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardCalibrationValid.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblGuardText2.setText(QCoreApplication.translate("MainWindow", u"ACT1 HAL feedback follows commanded motion", None))
        self.lblGuardText2.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardHalFeedback.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblGuardHalFeedback.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardHalFeedback.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblGuardText3.setText(QCoreApplication.translate("MainWindow", u"ACT1 / ACT2 mutual exclusion", None))
        self.lblGuardText3.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardMutualExclusion.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblGuardMutualExclusion.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardMutualExclusion.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblGuardText4.setText(QCoreApplication.translate("MainWindow", u"ACT1 inside recorded zero / pick bounds", None))
        self.lblGuardText4.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardGlobalBounds.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblGuardGlobalBounds.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardGlobalBounds.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblGuardText5.setText(QCoreApplication.translate("MainWindow", u"SW1 opened after magnet release", None))
        self.lblGuardText5.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardSwitchRelease.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
        self.lblGuardSwitchRelease.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardSwitchRelease.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.groupSequenceChecklist.setTitle(QCoreApplication.translate("MainWindow", u"GUARDED CYCLE STEPS", None))
        self.lblSequenceInstruction1.setText(QCoreApplication.translate("MainWindow", u"1. Confirm both calibration flags are TRUE.", None))
        self.lblSequenceInstruction1.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.lblSequenceInstruction2.setText(QCoreApplication.translate("MainWindow", u"2. Check fault, HAL bounds and actuator interlocks.", None))
        self.lblSequenceInstruction2.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.lblSequenceInstruction3.setText(QCoreApplication.translate("MainWindow", u"3. Extend ACT1, pick, retract, release, verify SW1.", None))
        self.lblSequenceInstruction3.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.lblSequenceInstruction4.setText(QCoreApplication.translate("MainWindow", u"4. Repeat until complete, failure or operator STOP.", None))
        self.lblSequenceInstruction4.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.lblGuardEnforcementNote.setText(QCoreApplication.translate("MainWindow", u"Motion interlocks must be enforced by the controller; GUI disabling is not a safety interlock.", None))
        self.lblGuardEnforcementNote.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.tabWidgetMain.setTabText(self.tabWidgetMain.indexOf(self.tabSequence), QCoreApplication.translate("MainWindow", u"DROP CYCLE", None))
        self.groupCalibration.setTitle(QCoreApplication.translate("MainWindow", u"ZERO / DROPPED / PICK - COMPLETE LEFT TO RIGHT", None))
        self.lblSetupWarning.setText(QCoreApplication.translate("MainWindow", u"Zero and pick flags are volatile. Any ACT2 movement invalidates pick_pos_flag. A fault must stop all motion; re-calibrate after reset as required.", None))
        self.lblSetupWarning.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.groupHomeAct1.setTitle(QCoreApplication.translate("MainWindow", u"01  HOME ACT1 / ZERO", None))
        self.lblHomeInstructions.setText(QCoreApplication.translate("MainWindow", u"Confirm the plate can rise safely. Retract ACT1 until SW2 closes. Record HAL1 as hal_zero_pos.", None))
        self.lblHomeInstructions.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.btnHomeAct1.setText(QCoreApplication.translate("MainWindow", u"HOME ACT1 / ZERO", None))
#if QT_CONFIG(tooltip)
        self.btnHomeAct1.setToolTip(QCoreApplication.translate("MainWindow", u"Confirm before motion; enforce SW2 feedback and timeout.", None))
#endif // QT_CONFIG(tooltip)
        self.lblHomeStageState.setText(QCoreApplication.translate("MainWindow", u"NOT STARTED", None))
        self.lblHomeStageState.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblHomeStageState.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.groupDroppedPosition.setTitle(QCoreApplication.translate("MainWindow", u"02  DROPPED POSITION", None))
        self.lblDropInstructions.setText(QCoreApplication.translate("MainWindow", u"Jog ACT2 until bag touches the seat. Pick plate must float; spring must not be compressed.", None))
        self.lblDropInstructions.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.btnBeginDroppedPosition.setText(QCoreApplication.translate("MainWindow", u"BEGIN POSITIONING", None))
#if QT_CONFIG(tooltip)
        self.btnBeginDroppedPosition.setToolTip(QCoreApplication.translate("MainWindow", u"Enable ACT2 dropped-position stage; invalidate pick_pos_flag on any ACT2 move.", None))
#endif // QT_CONFIG(tooltip)
        self.btnCalJogAct2Raise.setText(QCoreApplication.translate("MainWindow", u"ACT2 UP", None))
#if QT_CONFIG(tooltip)
        self.btnCalJogAct2Raise.setToolTip(QCoreApplication.translate("MainWindow", u"Hold to raise ACT2.", None))
#endif // QT_CONFIG(tooltip)
        self.btnCalJogAct2Lower.setText(QCoreApplication.translate("MainWindow", u"ACT2 DOWN", None))
#if QT_CONFIG(tooltip)
        self.btnCalJogAct2Lower.setToolTip(QCoreApplication.translate("MainWindow", u"Hold to lower ACT2.", None))
#endif // QT_CONFIG(tooltip)
        self.btnConfirmDroppedPosition.setText(QCoreApplication.translate("MainWindow", u"CONFIRM POSITION", None))
#if QT_CONFIG(tooltip)
        self.btnConfirmDroppedPosition.setToolTip(QCoreApplication.translate("MainWindow", u"Operator confirms plate floats with uncompressed spring.", None))
#endif // QT_CONFIG(tooltip)
        self.lblDroppedStageState.setText(QCoreApplication.translate("MainWindow", u"NOT STARTED", None))
        self.lblDroppedStageState.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblDroppedStageState.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.groupPickCalibration.setTitle(QCoreApplication.translate("MainWindow", u"03  PICK POSITION", None))
        self.lblPickInstructions.setText(QCoreApplication.translate("MainWindow", u"Lower ACT1 slowly to SW1, energize magnet; retract in steps until no slack remains.", None))
        self.lblPickInstructions.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.btnStartPickCalibration.setText(QCoreApplication.translate("MainWindow", u"START PICK", None))
#if QT_CONFIG(tooltip)
        self.btnStartPickCalibration.setToolTip(QCoreApplication.translate("MainWindow", u"Slowly extend to SW1; require feedback and timeout.", None))
#endif // QT_CONFIG(tooltip)
        self.lblPickStageState.setText(QCoreApplication.translate("MainWindow", u"NOT STARTED", None))
        self.lblPickStageState.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblPickStageState.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.btnJogUpAct1.setText(QCoreApplication.translate("MainWindow", u"ACT1 RETRACT STEP", None))
#if QT_CONFIG(tooltip)
        self.btnJogUpAct1.setToolTip(QCoreApplication.translate("MainWindow", u"One guarded incremental retract.", None))
#endif // QT_CONFIG(tooltip)
        self.lblPickJogIncrement.setText(QCoreApplication.translate("MainWindow", u"STEP:", None))
        self.lblPickJogIncrement.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
#if QT_CONFIG(tooltip)
        self.spinPickJogIncrement.setToolTip(QCoreApplication.translate("MainWindow", u"Suggested increment only. All bounds enforced by controller.", None))
#endif // QT_CONFIG(tooltip)
        self.spinPickJogIncrement.setSuffix(QCoreApplication.translate("MainWindow", u" in", None))
        self.btnSavePickPosition.setText(QCoreApplication.translate("MainWindow", u"NO SLACK / SAVE PICK", None))
#if QT_CONFIG(tooltip)
        self.btnSavePickPosition.setToolTip(QCoreApplication.translate("MainWindow", u"Confirm no slack; save offset_start and set pick_pos_flag.", None))
#endif // QT_CONFIG(tooltip)
        self.btnCancelSetup.setText(QCoreApplication.translate("MainWindow", u"CANCEL CALIBRATION / ESC", None))
#if QT_CONFIG(tooltip)
        self.btnCancelSetup.setToolTip(QCoreApplication.translate("MainWindow", u"Safely abort setup; do not enable motion after fault.", None))
#endif // QT_CONFIG(tooltip)
        self.lblSetupCancelHint.setText(QCoreApplication.translate("MainWindow", u"Controller must reject out-of-order steps, invalid feedback, overlapping motion, or a stale calibration.", None))
        self.lblSetupCancelHint.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.tabWidgetMain.setTabText(self.tabWidgetMain.indexOf(self.tabCalibration), QCoreApplication.translate("MainWindow", u"CALIBRATION", None))
        self.groupManualControl.setTitle(QCoreApplication.translate("MainWindow", u"MANUAL ACTUATOR JOG - HOLD TO MOVE", None))
        self.lblJoggingNote.setText(QCoreApplication.translate("MainWindow", u"Hold to move; release to stop. Manual motion is blocked during cycles or faults. Never command ACT1 and ACT2 together.", None))
        self.lblJoggingNote.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.groupAct1Jog.setTitle(QCoreApplication.translate("MainWindow", u"ACT1 - PICK PLATE (10 in)", None))
        self.btnJogRetract.setText(QCoreApplication.translate("MainWindow", u"ACT1 RETRACT  /  UP", None))
#if QT_CONFIG(tooltip)
        self.btnJogRetract.setToolTip(QCoreApplication.translate("MainWindow", u"Legacy ACT1 jog: command on pressed, stop on released or focus loss.", None))
#endif // QT_CONFIG(tooltip)
        self.btnJogExtend.setText(QCoreApplication.translate("MainWindow", u"ACT1 EXTEND  /  DOWN", None))
#if QT_CONFIG(tooltip)
        self.btnJogExtend.setToolTip(QCoreApplication.translate("MainWindow", u"Legacy ACT1 jog: command on pressed, stop on released or focus loss.", None))
#endif // QT_CONFIG(tooltip)
        self.groupAct2Jog.setTitle(QCoreApplication.translate("MainWindow", u"ACT2 - MAIN FIXTURE (24 in)", None))
        self.btnJogAct2Raise.setText(QCoreApplication.translate("MainWindow", u"ACT2 RAISE  /  UP", None))
#if QT_CONFIG(tooltip)
        self.btnJogAct2Raise.setToolTip(QCoreApplication.translate("MainWindow", u"Hold to jog ACT2 only if ACT1 command is inactive.", None))
#endif // QT_CONFIG(tooltip)
        self.btnJogAct2Lower.setText(QCoreApplication.translate("MainWindow", u"ACT2 LOWER  /  DOWN", None))
#if QT_CONFIG(tooltip)
        self.btnJogAct2Lower.setToolTip(QCoreApplication.translate("MainWindow", u"Hold to jog ACT2 only if ACT1 command is inactive.", None))
#endif // QT_CONFIG(tooltip)
        self.lblManualJogPermission.setText(QCoreApplication.translate("MainWindow", u"JOG PERMISSION UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblManualJogPermission.setToolTip(QCoreApplication.translate("MainWindow", u"May jog only when all guards true", None))
#endif // QT_CONFIG(tooltip)
        self.lblManualJogPermission.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblManualJogPermission.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.groupLiveIO.setTitle(QCoreApplication.translate("MainWindow", u"LIVE MANUAL JOG FEEDBACK", None))
        self.lblLiveName0.setText(QCoreApplication.translate("MainWindow", u"ACT1 driver command", None))
        self.lblLiveName0.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblAct1Command.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblAct1Command.setToolTip(QCoreApplication.translate("MainWindow", u"Controller output ACT1", None))
#endif // QT_CONFIG(tooltip)
        self.lblAct1Command.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblAct1Command.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblLiveName1.setText(QCoreApplication.translate("MainWindow", u"ACT2 driver command", None))
        self.lblLiveName1.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblAct2Command.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblAct2Command.setToolTip(QCoreApplication.translate("MainWindow", u"Controller output ACT2", None))
#endif // QT_CONFIG(tooltip)
        self.lblAct2Command.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblAct2Command.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblLiveName2.setText(QCoreApplication.translate("MainWindow", u"Magnet output command", None))
        self.lblLiveName2.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblMagnetCommand.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblMagnetCommand.setToolTip(QCoreApplication.translate("MainWindow", u"Controller output magnet", None))
#endif // QT_CONFIG(tooltip)
        self.lblMagnetCommand.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblMagnetCommand.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblManualMotionPolicy.setText(QCoreApplication.translate("MainWindow", u"Stop on release, focus/tab change, feedback timeout, disconnect or fault. Controller must enforce.", None))
        self.lblManualMotionPolicy.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.tabWidgetMain.setTabText(self.tabWidgetMain.indexOf(self.tabManualJog), QCoreApplication.translate("MainWindow", u"MANUAL JOG", None))
        self.groupFaultRegister.setTitle(QCoreApplication.translate("MainWindow", u"ACTIVE / LATCHED FAULT REGISTER", None))
        self.lblFaultHeadline.setText(QCoreApplication.translate("MainWindow", u"FAULT DATA NOT CONNECTED", None))
        self.lblFaultHeadline.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"sectionTitle", None))
        self.lblFaultHeadline.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultMessage.setText(QCoreApplication.translate("MainWindow", u"Active faults illuminate RED. Faults must latch and remain visible until cleared by guarded reset.", None))
        self.lblFaultMessage.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.lblFaultName00.setText(QCoreApplication.translate("MainWindow", u"Zero calibration missing", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName00.setToolTip(QCoreApplication.translate("MainWindow", u"zero_pos_flag_false", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName00.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultZeroPosFlagFalse.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultZeroPosFlagFalse.setToolTip(QCoreApplication.translate("MainWindow", u"zero_pos_flag_false", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultZeroPosFlagFalse.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultZeroPosFlagFalse.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultName01.setText(QCoreApplication.translate("MainWindow", u"Pick calibration missing", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName01.setToolTip(QCoreApplication.translate("MainWindow", u"pick_pos_flag_false", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName01.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultPickPosFlagFalse.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultPickPosFlagFalse.setToolTip(QCoreApplication.translate("MainWindow", u"pick_pos_flag_false", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultPickPosFlagFalse.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultPickPosFlagFalse.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultName02.setText(QCoreApplication.translate("MainWindow", u"Pick calibration error", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName02.setToolTip(QCoreApplication.translate("MainWindow", u"pick calibration (identifier TBD)", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName02.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultPickCalibration.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultPickCalibration.setToolTip(QCoreApplication.translate("MainWindow", u"pick calibration (identifier TBD)", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultPickCalibration.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultPickCalibration.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultName03.setText(QCoreApplication.translate("MainWindow", u"ACT1 retract timeout", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName03.setToolTip(QCoreApplication.translate("MainWindow", u"ACT1_retract_timeout", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName03.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultAct1RetractTimeout.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultAct1RetractTimeout.setToolTip(QCoreApplication.translate("MainWindow", u"ACT1_retract_timeout", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultAct1RetractTimeout.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultAct1RetractTimeout.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultName04.setText(QCoreApplication.translate("MainWindow", u"Magnet release fault", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName04.setToolTip(QCoreApplication.translate("MainWindow", u"mag_release_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName04.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultMagRelease.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultMagRelease.setToolTip(QCoreApplication.translate("MainWindow", u"mag_release_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultMagRelease.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultMagRelease.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultName05.setText(QCoreApplication.translate("MainWindow", u"HAL command/feedback mismatch", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName05.setToolTip(QCoreApplication.translate("MainWindow", u"hal_feedback_cmd_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName05.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultHalFeedbackCmd.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultHalFeedbackCmd.setToolTip(QCoreApplication.translate("MainWindow", u"hal_feedback_cmd_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultHalFeedbackCmd.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultHalFeedbackCmd.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultName06.setText(QCoreApplication.translate("MainWindow", u"Two actuators commanded", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName06.setToolTip(QCoreApplication.translate("MainWindow", u"multi_ACT_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName06.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultMultiAct.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultMultiAct.setToolTip(QCoreApplication.translate("MainWindow", u"multi_ACT_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultMultiAct.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultMultiAct.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultName07.setText(QCoreApplication.translate("MainWindow", u"Past ACT1 zero limit", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName07.setToolTip(QCoreApplication.translate("MainWindow", u"global_bound_zero_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName07.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultGlobalBoundZero.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultGlobalBoundZero.setToolTip(QCoreApplication.translate("MainWindow", u"global_bound_zero_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultGlobalBoundZero.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultGlobalBoundZero.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFaultName08.setText(QCoreApplication.translate("MainWindow", u"Past ACT1 pick offset limit", None))
#if QT_CONFIG(tooltip)
        self.lblFaultName08.setToolTip(QCoreApplication.translate("MainWindow", u"global_bound_offset_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultName08.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultGlobalBoundOffset.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultGlobalBoundOffset.setToolTip(QCoreApplication.translate("MainWindow", u"global_bound_offset_fault", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultGlobalBoundOffset.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultGlobalBoundOffset.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.groupCalibrationFlags.setTitle(QCoreApplication.translate("MainWindow", u"CALIBRATION / INTERLOCK DIAGNOSTICS", None))
        self.lblFlagName0.setText(QCoreApplication.translate("MainWindow", u"Fault-clear permission", None))
        self.lblFlagName0.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblFaultResetPermission.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblFaultResetPermission.setToolTip(QCoreApplication.translate("MainWindow", u"Fault-clear permission", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultResetPermission.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblFaultResetPermission.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFlagName1.setText(QCoreApplication.translate("MainWindow", u"Calibration known valid", None))
        self.lblFlagName1.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblCalibrationValidityFaultTab.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblCalibrationValidityFaultTab.setToolTip(QCoreApplication.translate("MainWindow", u"Calibration known valid", None))
#endif // QT_CONFIG(tooltip)
        self.lblCalibrationValidityFaultTab.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblCalibrationValidityFaultTab.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFlagName2.setText(QCoreApplication.translate("MainWindow", u"Communications / feedback fresh", None))
        self.lblFlagName2.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardFeedbackFreshness.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblGuardFeedbackFreshness.setToolTip(QCoreApplication.translate("MainWindow", u"Communications / feedback fresh", None))
#endif // QT_CONFIG(tooltip)
        self.lblGuardFeedbackFreshness.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardFeedbackFreshness.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFlagName3.setText(QCoreApplication.translate("MainWindow", u"ACT1 / ACT2 exclusion", None))
        self.lblFlagName3.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.lblGuardExclusionFaultTab.setText(QCoreApplication.translate("MainWindow", u"UNKNOWN", None))
#if QT_CONFIG(tooltip)
        self.lblGuardExclusionFaultTab.setToolTip(QCoreApplication.translate("MainWindow", u"ACT1 / ACT2 exclusion", None))
#endif // QT_CONFIG(tooltip)
        self.lblGuardExclusionFaultTab.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"status", None))
        self.lblGuardExclusionFaultTab.setProperty(u"statusLevel", QCoreApplication.translate("MainWindow", u"unknown", None))
        self.lblFlagNamingWarning.setText(QCoreApplication.translate("MainWindow", u"Calibration uses only zero_pos_flag and pick_pos_flag. Missing calibration blocks cycle start; controller decides whether to latch a fault.", None))
        self.lblFlagNamingWarning.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.groupFaultHistory.setTitle(QCoreApplication.translate("MainWindow", u"FAULT HISTORY (NVM - READ ONLY)", None))
        self.lblFaultHistoryHeading.setText(QCoreApplication.translate("MainWindow", u"NVM history: paged view (no scrolling)", None))
        self.lblFaultHistoryHeading.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
#if QT_CONFIG(tooltip)
        self.txtFaultHistory.setToolTip(QCoreApplication.translate("MainWindow", u"Display retained fault events from NVM; no NVM storage is implemented in this UI.", None))
#endif // QT_CONFIG(tooltip)
        self.txtFaultHistory.setPlainText(QCoreApplication.translate("MainWindow", u"Fault history unavailable until controller integration.", None))
        self.btnFaultHistoryOlder.setText(QCoreApplication.translate("MainWindow", u"OLDER", None))
#if QT_CONFIG(tooltip)
        self.btnFaultHistoryOlder.setToolTip(QCoreApplication.translate("MainWindow", u"Show an older page of NVM faults (GUI_funct).", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultHistoryPage.setText(QCoreApplication.translate("MainWindow", u"PAGE --", None))
        self.lblFaultHistoryPage.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"fieldLabel", None))
        self.btnFaultHistoryNewer.setText(QCoreApplication.translate("MainWindow", u"NEWER", None))
#if QT_CONFIG(tooltip)
        self.btnFaultHistoryNewer.setToolTip(QCoreApplication.translate("MainWindow", u"Show a newer page of NVM faults (GUI_funct).", None))
#endif // QT_CONFIG(tooltip)
        self.btnResetFaults.setText(QCoreApplication.translate("MainWindow", u"RESET FAULTS", None))
#if QT_CONFIG(tooltip)
        self.btnResetFaults.setToolTip(QCoreApplication.translate("MainWindow", u"Clear VM latch only after fault cause resolved; retain NVM history.", None))
#endif // QT_CONFIG(tooltip)
        self.lblFaultResetNote.setText(QCoreApplication.translate("MainWindow", u"Fault: stop motion, block other tabs; never restart automatically.", None))
        self.lblFaultResetNote.setProperty(u"uiRole", QCoreApplication.translate("MainWindow", u"hint", None))
        self.tabWidgetMain.setTabText(self.tabWidgetMain.indexOf(self.tabFaults), QCoreApplication.translate("MainWindow", u"FAULTS", None))
    # retranslateUi


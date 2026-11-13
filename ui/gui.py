# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'seatSlayer_proto0.ui'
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
    QMenuBar, QPushButton, QSizePolicy, QSpacerItem,
    QSpinBox, QStatusBar, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(720, 520)
        MainWindow.setMinimumSize(QSize(640, 440))
        self.centralWidget = QWidget(MainWindow)
        self.centralWidget.setObjectName(u"centralWidget")
        self.verticalLayoutMain = QVBoxLayout(self.centralWidget)
        self.verticalLayoutMain.setSpacing(12)
        self.verticalLayoutMain.setObjectName(u"verticalLayoutMain")
        self.verticalLayoutMain.setContentsMargins(16, 16, 16, 16)
        self.lblTitle = QLabel(self.centralWidget)
        self.lblTitle.setObjectName(u"lblTitle")
        font = QFont()
        font.setPointSize(16)
        font.setBold(True)
        self.lblTitle.setFont(font)
        self.lblTitle.setAlignment(Qt.AlignCenter)

        self.verticalLayoutMain.addWidget(self.lblTitle)

        self.groupSequenceControl = QGroupBox(self.centralWidget)
        self.groupSequenceControl.setObjectName(u"groupSequenceControl")
        self.horizontalLayoutSequence = QHBoxLayout(self.groupSequenceControl)
        self.horizontalLayoutSequence.setSpacing(12)
        self.horizontalLayoutSequence.setObjectName(u"horizontalLayoutSequence")
        self.btnStartLoop = QPushButton(self.groupSequenceControl)
        self.btnStartLoop.setObjectName(u"btnStartLoop")
        self.btnStartLoop.setMinimumSize(QSize(0, 48))
        font1 = QFont()
        font1.setPointSize(11)
        font1.setBold(True)
        self.btnStartLoop.setFont(font1)

        self.horizontalLayoutSequence.addWidget(self.btnStartLoop)

        self.btnStopLoop = QPushButton(self.groupSequenceControl)
        self.btnStopLoop.setObjectName(u"btnStopLoop")
        self.btnStopLoop.setEnabled(False)
        self.btnStopLoop.setMinimumSize(QSize(0, 48))
        self.btnStopLoop.setFont(font1)

        self.horizontalLayoutSequence.addWidget(self.btnStopLoop)


        self.verticalLayoutMain.addWidget(self.groupSequenceControl)

        self.groupSequenceParameters = QGroupBox(self.centralWidget)
        self.groupSequenceParameters.setObjectName(u"groupSequenceParameters")
        self.gridLayoutParameters = QGridLayout(self.groupSequenceParameters)
        self.gridLayoutParameters.setObjectName(u"gridLayoutParameters")
        self.gridLayoutParameters.setHorizontalSpacing(12)
        self.gridLayoutParameters.setVerticalSpacing(10)
        self.lblDelay = QLabel(self.groupSequenceParameters)
        self.lblDelay.setObjectName(u"lblDelay")

        self.gridLayoutParameters.addWidget(self.lblDelay, 0, 0, 1, 1)

        self.spinDelay = QDoubleSpinBox(self.groupSequenceParameters)
        self.spinDelay.setObjectName(u"spinDelay")
        self.spinDelay.setMinimumSize(QSize(120, 0))
        self.spinDelay.setDecimals(1)
        self.spinDelay.setMinimum(0.000000000000000)
        self.spinDelay.setMaximum(60.000000000000000)
        self.spinDelay.setSingleStep(0.100000000000000)
        self.spinDelay.setValue(2.000000000000000)

        self.gridLayoutParameters.addWidget(self.spinDelay, 0, 1, 1, 1)

        self.lblCycles = QLabel(self.groupSequenceParameters)
        self.lblCycles.setObjectName(u"lblCycles")

        self.gridLayoutParameters.addWidget(self.lblCycles, 1, 0, 1, 1)

        self.spinCycles = QSpinBox(self.groupSequenceParameters)
        self.spinCycles.setObjectName(u"spinCycles")
        self.spinCycles.setMinimumSize(QSize(120, 0))
        self.spinCycles.setMinimum(1)
        self.spinCycles.setMaximum(100000)
        self.spinCycles.setValue(10)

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
        self.btnResetCycles.setMinimumSize(QSize(140, 32))

        self.gridLayoutParameters.addWidget(self.btnResetCycles, 2, 2, 1, 1)

        self.horizontalSpacerParameters = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayoutParameters.addItem(self.horizontalSpacerParameters, 0, 3, 3, 1)


        self.verticalLayoutMain.addWidget(self.groupSequenceParameters)

        self.groupManualControl = QGroupBox(self.centralWidget)
        self.groupManualControl.setObjectName(u"groupManualControl")
        self.horizontalLayoutManual = QHBoxLayout(self.groupManualControl)
        self.horizontalLayoutManual.setSpacing(16)
        self.horizontalLayoutManual.setObjectName(u"horizontalLayoutManual")
        self.btnJogRetract = QPushButton(self.groupManualControl)
        self.btnJogRetract.setObjectName(u"btnJogRetract")
        self.btnJogRetract.setMinimumSize(QSize(0, 80))
        self.btnJogRetract.setFont(font2)

        self.horizontalLayoutManual.addWidget(self.btnJogRetract)

        self.btnJogExtend = QPushButton(self.groupManualControl)
        self.btnJogExtend.setObjectName(u"btnJogExtend")
        self.btnJogExtend.setMinimumSize(QSize(0, 80))
        self.btnJogExtend.setFont(font2)

        self.horizontalLayoutManual.addWidget(self.btnJogExtend)


        self.verticalLayoutMain.addWidget(self.groupManualControl)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayoutMain.addItem(self.verticalSpacer)

        MainWindow.setCentralWidget(self.centralWidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 720, 22))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"SeatSlayer - Actuator Prototype 0", None))
        self.lblTitle.setText(QCoreApplication.translate("MainWindow", u"SeatSlayer Actuator Prototype 0", None))
        self.groupSequenceControl.setTitle(QCoreApplication.translate("MainWindow", u"Sequence Control", None))
        self.btnStartLoop.setText(QCoreApplication.translate("MainWindow", u"START LOOP", None))
        self.btnStopLoop.setText(QCoreApplication.translate("MainWindow", u"STOP LOOP", None))
        self.groupSequenceParameters.setTitle(QCoreApplication.translate("MainWindow", u"Sequence Parameters", None))
        self.lblDelay.setText(QCoreApplication.translate("MainWindow", u"Delay Between Motions:", None))
        self.spinDelay.setSuffix(QCoreApplication.translate("MainWindow", u" s", None))
        self.lblCycles.setText(QCoreApplication.translate("MainWindow", u"Number of Cycles:", None))
        self.lblCyclesCompletedText.setText(QCoreApplication.translate("MainWindow", u"Cycles Completed:", None))
        self.lblCyclesCompleted.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.btnResetCycles.setText(QCoreApplication.translate("MainWindow", u"RESET CYCLES", None))
        self.groupManualControl.setTitle(QCoreApplication.translate("MainWindow", u"Manual Control / Motion Status", None))
        self.btnJogRetract.setText(QCoreApplication.translate("MainWindow", u"\u25c0  RETRACT", None))
        self.btnJogExtend.setText(QCoreApplication.translate("MainWindow", u"EXTEND  \u25b6", None))
    # retranslateUi


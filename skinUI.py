import os
from collections import defaultdict
import maya.cmds as mc
import re

from code_projects import skinWeightIO
from maya import OpenMayaUI as omui
from shiboken6 import wrapInstance

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QSplitter, QMainWindow, QLabel, QFrame,
                               QHBoxLayout, QGroupBox, QRadioButton, QLineEdit, QPushButton, QScrollArea, QCheckBox,
                               QSlider, QToolButton, QButtonGroup, QTableWidget, QHeaderView, QAbstractItemView,
                               QAbstractScrollArea, QTableWidgetItem, QSizePolicy, QComboBox, QListWidgetItem, QMenu,
                               QInputDialog, QMessageBox,  QFileDialog)
from PySide6.QtCore import Qt, QSize, QSettings, QPoint
from PySide6.QtGui import QIcon

import skinTools as skin

import importlib

importlib.reload(skin)

def maya_main_window():
    main_window_ptr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(main_window_ptr), QWidget)

class MyWindow(QMainWindow):
    def __init__(self):
        super(MyWindow, self).__init__(parent=maya_main_window())
        self.setWindowTitle('Skin import/export UI')
        self.initData()
        self.initUI()
        self.connect_UI_events()

    def initData(self):
        pass

    def initUI(self):
        # create central widget
        self.centralWidget = QWidget()
        # set central widget
        self.setCentralWidget(self.centralWidget)

        self.mainSplitter = QSplitter()
        self.mainSplitter.setOrientation(Qt.Vertical)

        self.mainlayout = QVBoxLayout()

        self.mainlayout.addWidget(self.mainSplitter)

        self.MeshNameWidget = QWidget(self.mainSplitter)
        self.MeshNameSectionLayout = QVBoxLayout()
        self.MeshNameWidget.setLayout(self.MeshNameSectionLayout)
        self.MeshNameLabel = QLabel("Mesh Info")
        self.MeshNameLabel.setFrameStyle(QFrame.Shape.StyledPanel)
        self.MeshNameLabel.setAlignment(Qt.AlignCenter)
        self.meshName = QLabel('Mesh Name:')

        self.MeshNameSectionLayout.addWidget(self.MeshNameLabel)
        self.MeshNameSectionLayout.addWidget(self.meshName)

        def createLineEdit():

            horizontalLayout = QHBoxLayout()
            LineEdit = QLineEdit()
            loadButton = QPushButton('Load in')

            horizontalLayout.addWidget(LineEdit)
            horizontalLayout.addWidget(loadButton)

            return horizontalLayout, LineEdit, loadButton

        self.meshLayout, self.meshLineEdit, self.meshLoadBtn = createLineEdit()
        self.meshLineEdit.setClearButtonEnabled(True)

        # export section


        self.MeshNameSectionLayout.addLayout(self.meshLayout)

        self.exportWidget = QWidget(self.mainSplitter)
        self.exportSectionLayout = QVBoxLayout()
        self.exportWidget.setLayout(self.exportSectionLayout)

        self.exportLabel = QLabel('Export')
        self.exportLabel.setFrameStyle(QFrame.Shape.StyledPanel)
        self.exportLabel.setAlignment(Qt.AlignCenter)
        self.exportSectionLayout.addWidget(self.exportLabel)



        self.exportdirectory = QLabel("export directory:")
        self.exportSectionLayout.addWidget(self.exportdirectory)

        self.dirLineEdit = QLineEdit(self)
        self.dirLineEdit.setClearButtonEnabled(True)
        self.exportSectionLayout.addWidget(self.dirLineEdit)

        self.dir_browse_button = QPushButton("Browse export Directory")
        self.exportSectionLayout.addWidget(self.dir_browse_button)

        self.export_button = QPushButton("Export Skin weight")
        self.exportSectionLayout.addWidget(self.export_button)


        # import section
        self.importWidget = QWidget(self.mainSplitter)
        self.importSectionLayout = QVBoxLayout()
        self.importWidget.setLayout(self.importSectionLayout)

        self.importLabel = QLabel("Import")
        self.importLabel.setFrameStyle(QFrame.Shape.StyledPanel)
        self.importLabel.setAlignment(Qt.AlignCenter)
        self.importSectionLayout.addWidget(self.importLabel)

        self.doAncesterSwapCheckbox = QCheckBox("Ancestor Swap")
        self.doAncesterSwapCheckbox.setChecked(False)
        self.importSectionLayout.addWidget(self.doAncesterSwapCheckbox)

        self.replaceLabel = QLabel('Replace Name:')
        self.importSectionLayout.addWidget(self.replaceLabel)

        self.replaceLayout = QHBoxLayout()
        self.replace = QLabel('Replace')
        self.into = QLabel('Into')

        self.replaceLineEdit = QLineEdit()
        self.replaceLineEdit.setClearButtonEnabled(True)
        self.intoLineEdit = QLineEdit()
        self.replaceLineEdit.setClearButtonEnabled(True)

        self.replaceLayout.addWidget(self.replace)
        self.replaceLayout.addWidget(self.replaceLineEdit)
        self.replaceLayout.addWidget(self.into)
        self.replaceLayout.addWidget(self.intoLineEdit)

        self.importSectionLayout.addWidget(self.replaceLabel)
        self.importSectionLayout.addLayout(self.replaceLayout)

        self.targetLabel = QLabel('Target Names:')
        self.importSectionLayout.addWidget(self.targetLabel)

        self.targetLayout, self.targetLineEdit, self.targetLoadBtn = createLineEdit()
        self.targetLineEdit.setClearButtonEnabled(True)

        self.importSectionLayout.addLayout(self.targetLayout)

        self.importfile = QLabel("import file:")
        self.importSectionLayout.addWidget(self.importfile)

        self.fileLineEdit = QLineEdit(self)
        self.fileLineEdit.setClearButtonEnabled(True)
        self.importSectionLayout.addWidget(self.fileLineEdit)

        self.file_browse_button = QPushButton("Browse import file")
        self.importSectionLayout.addWidget(self.file_browse_button)

        self.importfileButton = QPushButton("Import file")
        self.importSectionLayout.addWidget(self.importfileButton)

        self.centralWidget.setLayout(self.mainlayout)


    def connect_UI_events(self):
        self.dir_browse_button.clicked.connect(self.open_directory_dialog)
        self.export_button.clicked.connect(self.export_skinweight)
        self.file_browse_button.clicked.connect(self.open_file_dialog)
        self.meshLoadBtn.clicked.connect(self.mesh_loadin_selection)
        self.targetLoadBtn.clicked.connect(self.target_loadin_selection)
        self.importfileButton.clicked.connect(self.import_skinweight)


    def export_skinweight(self):
        text = self.meshLineEdit.text()
        if text and text != "please select meshes":
            mesh_list = [m.strip() for m in text.split(",") if m.strip()]

        for mesh in mesh_list:
            outputdir = self.dirLineEdit.text()
            outputdir = re.sub(r"/", r"\\", outputdir)

            skin.importExportSkinWeights(meshes=mesh, doImport=False, outputDir=outputdir)
            print(f"{mesh} exported to {outputdir}")

    def import_skinweight(self):
        text = self.meshLineEdit.text()
        if text and text != "please select meshes":
            mesh_list = [m.strip() for m in text.split(",") if m.strip()]


        outputdir = self.fileLineEdit.text()
        outputdir = re.sub(r"/", r"\\", outputdir)
        #print(outputdir)


        doAncestorSwap = self.doAncesterSwapCheckbox.isChecked()
        replaceList = []
        targetList = []
        if self.replaceLineEdit.text() != "":
            replacelist = [self.replaceLineEdit.text(), self.intoLineEdit.text()]
        if self.targetLineEdit.text() != "":
            targetlist = [m.strip() for m in self.targetLianeEdit.text().split(",") if m.strip()]

        skin.importExportSkinWeights(meshes=mesh_list[0], doImport=True, outputDir=outputdir,
                                     doAncestorSwap=doAncestorSwap, replace=replaceList, target=targetList)
        print(f"{outputdir} imported to {mesh_list[0]}")

    def mesh_loadin_selection(self):
        selected = mc.ls(sl=True, type='transform')
        if selected:
            self.meshLineEdit.setText(", ".join(selected))
        else:
            self.meshLineEdit.setText("please select meshes")

    def target_loadin_selection(self):
        selected = mc.ls(sl=True, type='joint')
        if selected:
            self.targetLineEdit.setText(", ".join(selected))
        else:
            self.targetLineEdit.setText("please select joints")


    def open_directory_dialog(self):
        # Open a directory selection dialog
        # parent: The parent widget (self in this case)
        # caption: The title of the dialog
        # directory: The initial directory to open (e.g., current working directory)
        # options: Optional flags like QFileDialog.Option.ShowDirsOnly to only show directories
        dir_path = QFileDialog.getExistingDirectory(
            self,
            "Select Export Directory",
            "",  # Start in current working directory
        )

        if dir_path:
            self.dirLineEdit.setText(dir_path)
            # You can now use the 'dir_path' string for further operations

    def open_file_dialog(self):
        # Open a directory selection dialog
        # parent: The parent widget (self in this case)
        # caption: The title of the dialog
        # directory: The initial directory to open (e.g., current working directory)
        # options: Optional flags like QFileDialog.Option.ShowDirsOnly to only show directories
        dir_path = QFileDialog.getOpenFileName(
            self,
            "Select Import Directory",
            "",  # Start in current working directory
        )

        if dir_path:
            self.fileLineEdit.setText(dir_path[0])
            # You can now use the 'dir_path' string for further operations


def openUI():
    global win
    try:
        win.close()
    except Exception:
        pass

    win = MyWindow()
    win.show()
    return win


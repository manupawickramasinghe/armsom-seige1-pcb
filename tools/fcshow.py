import FreeCAD as App, FreeCADGui as Gui, os
from PySide import QtCore, QtWidgets
def go():
    d=App.openDocument('/root/w/fcout/banana_pi_m1s.FCStd'); mw=Gui.getMainWindow(); mw.showMaximized(); v=Gui.ActiveDocument.ActiveView
    m=os.environ.get('MODE','iso')
    if m=='pcb':
        for n in('ICs','Passives','Connectors','Mechanical'): d.getObject(n).ViewObject.Visibility=False
    v.setCameraType('Orthographic'); v.viewIsometric(); v.fitAll()
    if m=='bottom': v.viewBottom(); v.fitAll()
    if m=='detail':
        v.setCameraType('Perspective'); v.viewIsometric(); v.fitAll(); v.zoomIn(); v.zoomIn(); v.zoomIn()
    Gui.Selection.clearSelection(); t=[w for w in mw.findChildren(QtWidgets.QTreeWidget) if w.topLevelItemCount()]
    for w in t:
        w.expandToDepth(1)
        for i in w.findItems('ICs' if m!='pcb' else 'PCB',QtCore.Qt.MatchRecursive|QtCore.Qt.MatchExactly): i.setExpanded(True); w.scrollToItem(i,QtWidgets.QAbstractItemView.PositionAtTop)
QtCore.QTimer.singleShot(1500,go)

import pcbnew
b=pcbnew.LoadBoard('/p/base.kicad_pcb'); f=b.FindFootprintByReference('FID1').Duplicate(False); f=f.Cast() if hasattr(f,'Cast') else f
f.SetReference('REF**'); f.SetPosition(pcbnew.VECTOR2I(0,0)); f.SetOrientationDegrees(0)
if f.IsFlipped(): f.Flip(pcbnew.VECTOR2I(0,0),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXP).FootprintSave('/p/footprints/sige1.pretty',f)

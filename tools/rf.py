import pcbnew
b=pcbnew.LoadBoard('/p/banana_pi_m1s.kicad_pcb'); print(b.GetDesignSettings().m_MaxError if hasattr(b.GetDesignSettings(),'m_MaxError') else ''); f=pcbnew.ZONE_FILLER(b); print(f.Fill(b.Zones()))

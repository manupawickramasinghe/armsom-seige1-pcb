import json,re,sys,base64
K=sys.argv[1]
N=[l.split() for l in open('/root/w/rt_in.txt') if l.startswith('N ')]; name={int(q[1]):(q[2],q[3].replace('~',' ')) for q in N}
pairs=[l.split() for l in open('/root/w/pairs.txt')]
esc=lambda s:s
def cl(n,**k):
    d=dict(name=n,clearance=.09,track_width=.1,via_diameter=.3,via_drill=.15,microvia_diameter=.3,microvia_drill=.1,diff_pair_width=.1,diff_pair_gap=.1,diff_pair_via_gap=.25,bus_width=12,wire_width=6,line_style=0,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',priority=2147483647,tuning_profile=''); d.update(k); return d
classes=[cl('Default'),cl('Power',track_width=.25,via_diameter=.45,via_drill=.2,priority=0),cl('GND',via_diameter=.45,via_drill=.2,priority=1),cl('LPDDR4X',priority=2),cl('DiffPairs',priority=3)]
pat=[]
for i,(c,n) in name.items():
    if c=='P': pat.append(dict(netclass='Power',pattern=n))
    elif c=='G': pat.append(dict(netclass='GND',pattern=n))
    elif n.startswith('LPDDR4_'): pat.append(dict(netclass='LPDDR4X',pattern=n))
for a,b in pairs:
    for n in(a,b):
        n=n.replace('~',' ')
        if not n.startswith('LPDDR4_'): pat.append(dict(netclass='DiffPairs',pattern=n))
sev={k:'error' for k in('clearance','unconnected_items','shorting_items','tracks_crossing','copper_edge_clearance','hole_clearance','hole_to_hole','track_width','via_diameter','annular_width','drill_out_of_range','net_conflict','missing_footprint','extra_footprint','footprint_symbol_mismatch','items_not_allowed','courtyards_overlap','malformed_courtyard','invalid_outline')}
sev.update(silk_overlap='warning',silk_over_copper='warning',silk_edge_clearance='warning',text_height='warning',lib_footprint_issues='warning',lib_footprint_mismatch='warning',npth_inside_courtyard='warning',pth_inside_courtyard='warning',track_dangling='warning',via_dangling='warning',isolated_copper='warning',starved_thermal='warning',solder_mask_bridge='error')
pro={"board":{"3dviewports":[],"design_settings":{"defaults":{"board_outline_line_width":.05,"copper_line_width":.1,"silk_line_width":.12,"silk_text_size_h":.8,"silk_text_size_v":.8,"silk_text_thickness":.1},"diff_pair_dimensions":[],"drc_exclusions":[],"meta":{"version":2},"rule_severities":sev,"rules":{"max_error":.005,"min_clearance":.08,"min_connection":0,"min_copper_edge_clearance":.3,"min_hole_clearance":.15,"min_hole_to_hole":.2,"min_microvia_diameter":.2,"min_microvia_drill":.1,"min_resolved_spokes":1,"min_silk_clearance":0,"min_text_height":.6,"min_text_thickness":.06,"min_through_hole_diameter":.15,"min_track_width":.08,"min_via_annular_width":.07,"min_via_diameter":.3,"solder_mask_to_copper_clearance":0,"use_height_for_length_calcs":True},"track_widths":[0,.1,.15,.25,.5],"via_dimensions":[{"diameter":0,"drill":0},{"diameter":.45,"drill":.2}],"zones_allow_external_fillets":False},"ipc2581":{},"layer_pairs":[],"layer_presets":[],"viewports":[]},
"boards":[],"cvpcb":{"equivalence_files":[]},"libraries":{"pinned_footprint_libs":[],"pinned_symbol_libs":[]},"meta":{"filename":"banana_pi_m1s.kicad_pro","version":3},"net_settings":{"classes":classes,"meta":{"version":5},"net_colors":None,"netclass_assignments":None,"netclass_patterns":pat},"schematic":{"legacy_lib_dir":"","legacy_lib_list":[]},"sheets":[],"text_variables":{}}
json.dump(pro,open(K+'/banana_pi_m1s.kicad_pro','w'),indent=1)
open(K+'/banana_pi_m1s.kicad_dru','w').write('''(version 1)
# Fine escape between the 0.5 mm pitch eMMC balls: 0.08 mm tracks and gaps, only here
(rule "eMMC ball escape"
  (condition "A.insideCourtyard('U2000') || B.insideCourtyard('U2000')")
  (constraint clearance (min 0.08mm)))
# The RJ45 shell slots sit next to the board cut-outs in the original footprint
(rule "RJ45 shell pads at the cut-out"
  (condition "A.memberOfFootprint('J2700') || A.memberOfFootprint('J2800') || B.memberOfFootprint('J2700') || B.memberOfFootprint('J2800')")
  (constraint edge_clearance (min 0.1mm)))
# The microSD socket has one shell pad next to the edge, at the maker's own position
(rule "microSD shell pad at the edge"
  (condition "A.memberOfFootprint('J2100') || B.memberOfFootprint('J2100')")
  (constraint edge_clearance (min 0.05mm)))
''')
print(len(pat),'patterns')

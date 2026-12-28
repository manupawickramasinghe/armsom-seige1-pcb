# KiCad board against FreeCAD assembly

Both files were opened and read; nothing here is copied from the scripts that made them.

| Check | KiCad | FreeCAD | Result |
|---|---|---|---|
| Board width x depth, mm | 92.000 x 62.000 | 92.000 x 62.000 | pass |
| Board thickness, mm | 1.60 | 1.60 | pass |
| Mounting holes, 2.2 mm | 4 | 4, largest offset 0.0000 mm | pass |
| Parts in both files | 727 footprints | 672 fitted parts, 672 matched by name | pass |
| Largest position difference | | 0.0000 mm (R1602) | pass |
| Board side | | 0 differ [] | pass |
| Pad positions by pin number (proves the orientation) | 2569 pads | largest offset 0.0001 mm (U3000) | pass |
| Footprints without a 3D part | 55 | 45 are marked not fitted; the rest are holes, test points and fiducials | info |
| Overall height, mm | maker states 14.6 | 14.64 | pass |

## Heights of the main parts above their board face

| Part | Height, mm | Side |
|---|---|---|
| J2502_USB_C_data_port_OTG | 3.20 | top |
| J2700_1_GbE_RJ45_socket | 6.90 | top |
| J2800_2_5_GbE_RJ45_socket | 6.90 | top |
| J2900_HDMI_type_A_socket | 6.20 | top |
| J2100_microSD_socket | 1.85 | bottom |
| CON3100_40_pin_GPIO_header | 8.54 | top |
| U1000_Main_SoC | 1.25 | top |
| U3000_2_GB_LPDDR4X_memory | 0.90 | top |
| U2000_8_GB_eMMC_storage | 0.90 | top |
| L2700_1_GbE_transformer | 4.50 | bottom |
| L2800_2_5_GbE_transformer | 4.50 | bottom |

# Routed length report

Lengths are centre-line track lengths in mm, without via barrels or package lengths. The layout is a reconstruction: these are the numbers of our own routing, not of the factory board.

## LPDDR4X groups

| Group | Nets | Shortest | Longest | Spread | Spread as time, ps (6.6 ps/mm) |
|---|---|---|---|---|---|
| Channel A, byte 0 (DQ, DM, DQS) | 11 | 7.20 | 12.27 | 5.07 | 33 |
| Channel A, byte 1 (DQ, DM, DQS) | 11 | 15.54 | 21.24 | 5.70 | 38 |
| Channel A, address, CS and clock | 10 | 6.87 | 21.28 | 14.41 | 95 |
| Channel B, byte 0 (DQ, DM, DQS) | 11 | 7.73 | 10.14 | 2.42 | 16 |
| Channel B, byte 1 (DQ, DM, DQS) | 11 | 14.21 | 14.58 | 0.37 | 2 |
| Channel B, address, CS and clock | 10 | 21.61 | 29.36 | 7.75 | 51 |

## Differential pairs

Coupled = share of the first track that runs next to the second one on the same layer (centre distance up to 0.36 mm).

| Pair | Length P | Length N | Skew | Vias P / N | Coupled |
|---|---|---|---|---|---|
| USB_OTG_DP_CON | 3.31 | 3.18 | 0.12 | 2 / 0 | 23% |
| LPDDR4_DQS0P_A | 7.39 | 7.32 | 0.07 | 0 / 2 | 47% |
| LPDDR4_DQS1P_A | 15.78 | 15.63 | 0.15 | 3 / 3 | 58% |
| LPDDR4_CLKP_A | 17.25 | 17.84 | 0.59 | 2 / 2 | 64% |
| LPDDR4_CLKP_B | 21.61 | 21.87 | 0.26 | 2 / 2 | 79% |
| LPDDR4_DQS0P_B | 9.74 | 9.97 | 0.23 | 2 / 2 | 4% |
| LPDDR4_DQS1P_B | 14.38 | 14.38 | 0.00 | 2 / 4 | 1% |
| HDMI_TX2P | 8.84 | 8.96 | 0.12 | 2 / 0 | 68% |
| USB2_DP_CON | 5.06 | 5.29 | 0.23 | 0 / 0 | 7% |
| HDMI_TX1P | 8.31 | 8.45 | 0.14 | 2 / 0 | 69% |
| USB20_OTG0_DP | 34.20 | 34.37 | 0.18 | 4 / 5 | 71% |
| HDMI_TX0P | 7.61 | 7.67 | 0.06 | 0 / 0 | 75% |
| PHY2_MD0P | 9.12 | 9.27 | 0.15 | 0 / 0 | 94% |
| PHY2_MD1P | 9.15 | 9.37 | 0.23 | 1 / 1 | 68% |
| PHY2_MD2P | 6.39 | 6.60 | 0.21 | 0 / 0 | 68% |
| PHY2_MD3P | 6.41 | 6.25 | 0.16 | 0 / 0 | 78% |
| USB2_HOST1_DP# | 2.04 | 2.91 | 0.86 | 0 / 0 | 0% |
| USB20_HOST1_DP | 31.92 | 32.10 | 0.18 | 6 / 4 | 70% |
| USB1_DP_CON | 2.05 | 2.27 | 0.22 | 0 / 0 | 0% |
| USB1_DP | 2.98 | 3.15 | 0.17 | 0 / 0 | 89% |
| HDMI_CLKP_PORT | 12.12 | 11.34 | 0.78 | 2 / 0 | 55% |
| HDMI_TXCLKP | 6.65 | 5.87 | 0.77 | 0 / 0 | 94% |
| PCIE20_RXDP | 45.30 | 45.28 | 0.02 | 5 / 3 | 80% |
| PCIE_REFCLKP_100M | 40.91 | 40.79 | 0.13 | 4 / 5 | 89% |
| PCIE20_TXDP | 44.28 | 44.11 | 0.17 | 3 / 3 | 71% |
| PHY1_MD0P | 8.57 | 8.74 | 0.17 | 0 / 0 | 94% |
| PHY1_MD1P | 8.51 | 8.68 | 0.17 | 1 / 1 | 65% |
| PHY1_MD2P | 6.43 | 6.62 | 0.18 | 0 / 0 | 73% |
| PHY1_MD3P | 5.92 | 5.79 | 0.13 | 0 / 0 | 77% |
| USB2_DP | 14.26 | 14.07 | 0.19 | 2 / 2 | 97% |
| PHY2_MDI3+ | 1.97 | 1.95 | 0.02 | 0 / 0 | 0% |
| PHY2_MDI2+ | 1.85 | 1.85 | 0.00 | 0 / 0 | 0% |
| PHY2_MDI1+ | 1.99 | 1.87 | 0.11 | 0 / 0 | 61% |
| PHY2_MDI0+ | 1.80 | 1.84 | 0.04 | 0 / 0 | 0% |
| PHY_MDI1+ | 4.48 | 4.26 | 0.22 | 0 / 0 | 79% |
| PHY1_MDI1+ | 1.82 | 1.96 | 0.13 | 0 / 0 | 67% |
| PHY_MDI0+ | 5.13 | 4.93 | 0.20 | 0 / 0 | 71% |
| PHY1_MDI0+ | 1.95 | 1.97 | 0.02 | 0 / 0 | 0% |
| PHY_MDI3+ | 4.82 | 4.96 | 0.13 | 0 / 0 | 91% |
| PHY1_MDI3+ | 1.97 | 1.95 | 0.02 | 0 / 0 | 0% |
| PHY2_MDI1P | 4.89 | 4.85 | 0.04 | 0 / 0 | 97% |
| PCIE20_RXP | 2.21 | 2.14 | 0.07 | 0 / 0 | 98% |
| PHY2_MDI2P | 5.25 | 5.20 | 0.05 | 0 / 0 | 97% |
| PHY_MDI2+ | 3.44 | 3.31 | 0.13 | 0 / 0 | 96% |
| PHY2_MDI0P | 5.97 | 5.81 | 0.16 | 0 / 0 | 90% |
| REFCLKP_100M_RJ45 | 2.38 | 2.34 | 0.04 | 0 / 0 | 98% |
| PHY1_MDI2+ | 1.85 | 1.85 | 0.00 | 0 / 0 | 0% |
| PCIE20_TXP | 2.03 | 1.99 | 0.04 | 0 / 0 | 98% |
| PHY2_MDI3P | 6.14 | 6.22 | 0.08 | 0 / 0 | 100% |

44 of 49 pairs are within 0.25 mm; the largest skew is 0.86 mm (USB2_HOST1_DP#). 13 pairs are coupled over less than half of their length.

Total track length 7448 mm, 1424 vias, 517 routed nets.

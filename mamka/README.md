<div align="center">

# Mamka

**The base board:** she lies beside Baťa in the flat Mrazík and carries the clock for the whole
suit, the drivers for the eight lines, the suit's power and the Ethernet to Baťa.

↑ [NIC-Crazy_Ivan](../README.md)

</div>

---

Russian slang calls a motherboard *mamka*, and so does this one. She runs the suit and feeds her
own children, its modules, and the computers too, and [Baťa](../bata/README.md), the
computer, does the thinking.

Mamka rides in the backpack with [Babuška](../babuska/CONSTRUCTION.md#the-backpack), the
battery, in the flat Mrazík beside Baťa's Radxa ROCK 5T, and feeds him and Borovičok, if he is
fitted, through an eFuse each.

**One processor, one board.** An STM32H5F4ZJT6 runs all eight lines and the household:

| | |
|---|---|
| to the suit | eight lines, a piece of the suit a line by default (the arms with their shoulders, the legs, the head, the chest, the back), the map says which; line 8 a reserve; a U(S)ART a line, its sender, its receiver and its DE |
| to Baťa | **Ethernet**, 100 Mbit/s on a short UTP: a datagram a cycle up, the whole suit's frames, her own registers (the battery, the power, the GPS, the events); the settings and the firmware down |
| on his header | a flat cable: an SPI as a second way and for a firmware's update, two SPIs more wired but not used, "data ready", the I2S for sound, his 3.3 V, Terem's EN and PGOOD |
| the power | one 4 V converter for every line behind eight eFuses, the 6 V for the suit, her own 3.3 V, the fan's 5 V; the computers' fuses and eFuses; the BMS and its *Shutdown* |
| the rest | the fan, the GPS if fitted |
| DMA | 24 of 24: the lines 16, the SAI 2, the three SPIs 6 |

What is on the board, pin by pin, is under [hardware](HARDWARE.md); what the processor does
under [software](SOFTWARE.md); how the board lies beside the computer under
[construction](CONSTRUCTION.md); and what was tried and dropped under [why not](WHY.md).

| file | what is in it |
|---|---|
| [HARDWARE.md](HARDWARE.md) | the parts, the processor's pins, the Ethernet and Baťa's header, the lines, the clock, the helper functions, Mamka's own supply, the converters and the branches, the filtering |
| [SOFTWARE.md](SOFTWARE.md) | the Ethernet to Baťa, the SPI on his header, the first *start*, Mamka's own registers, the sound and the clock on Baťa's side, the BMS's protocol, the memory, the clocks, the DMA, the interrupts, the firmware and its update |
| [CONSTRUCTION.md](CONSTRUCTION.md) | the flat Mrazík, the ROCK and Terem beside Mamka, the SoC's boss, the connectors and the cables between them |
| [WHY.md](WHY.md) | what is not used, and why |

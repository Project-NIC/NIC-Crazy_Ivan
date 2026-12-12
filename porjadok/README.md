<div align="center">

# Porjadok

**What holds for every module: processor, firmware and the links between boards.**

↑ [NIC-Crazy_Ivan](../README.md)

</div>

---

*Porjadok* is the rules every unit of the suit keeps.

## Processor

The units in the suit each have an **STM32H523** processor: the sensing modules and the glove's
and the sock's Staršaja. [Mamka](../mamka/README.md) has one of the more capable, an
**STM32H5F4**, for all eight lines and the household, next to Baťa, the computer in the backpack, a
Radxa ROCK 5T, to whom she hands the suit over Ethernet. The packages: UFQFPN48 on a module and on
the glove's and the sock's Staršaja, LQFP144 on Mamka.

## Firmware

Every module: C, hard-coded, with no operating system.

## Files

The rules themselves are in two files: what every module shares in copper and what it shares in
firmware. The graveyard holds what was considered and dropped.

| file | what is in it |
|---|---|
| [HARDWARE.md](HARDWARE.md) | the power rails and the budget, the lines, the cable and its connectors, the drivers on a unit, the boards |
| [SOFTWARE.md](SOFTWARE.md) | the modes, the frames and their slots, the commands and the registers, the bring-up, the start, the errors, the way into Baťa, the firmware, the output of the whole suit |
| [WHY.md](WHY.md) | what is not used, and why |

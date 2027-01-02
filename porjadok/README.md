<div align="center">

# Porjadok

**What holds for every module: processor, firmware and the links between boards.**

↑ [NIC-Crazy_Ivan](../README.md)

</div>

---

*Porjadok* is the rules every unit of the suit keeps.

> **Have you run RS-485 at about 20 Mbaud over a flat cable with taps?** What failed first?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/13) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Porjadok%3A%20Have%20you%20run%20RS-485%20at%20about%2020%20Mbaud%20over%20a%20flat%20cable%20with%20taps%3F&body=Have%20you%20run%20RS-485%20at%20about%2020%20Mbaud%20over%20a%20flat%20cable%20with%20taps%3F%20What%20failed%20first%3F%0A%0AAnswer%3A%20)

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

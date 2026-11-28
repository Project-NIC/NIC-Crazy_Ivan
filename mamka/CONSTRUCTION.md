<div align="center">

# Mamka: construction

**Beside the ROCK:** the flat Mrazík with the ROCK 5T and Terem on one side and Mamka on the
other, the SoC's boss, where her connectors and parts go, and the cables between them.

↑ [Mamka](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## The stack

**Mrazík is flat** (the owner): the boards side by side in it, the cables leaving at the bottom
through a rubber strip, pressed into it and screwed down, held against pulling and moving, closed to
dust and damp to about IP44 (see [Babuška](../babuska/CONSTRUCTION.md#mrazík)). Its size and its
layout are set once everything is made and put together (the owner). On it lie **the ROCK 5T with
Terem under him**, a pair, since the Umnicas sit in his M.2 slots, or a plain plate in Terem's place
where there are no Hailos, and **Mamka beside them**.

The ROCK's heights come from Radxa's 3D model of the ROCK 5T V1.2 (read for the bounds of every
face): the ports along the board's far edge stand up to 16.4 mm over its top, the 40-pin header
7.5 mm, the SoC 1.75 mm, the tallest other part 8.5 mm; under the board the M.2 sockets reach
4.225 mm and nothing over Terem more than ~2 mm but two inductors of 2.8 mm, under windows in
Terem; Terem with the Hailos ~10 mm under it, the modules on pads against the plate (see
[Terem](../terem/CONSTRUCTION.md#the-board)).

- **The SoC is cooled by a boss** of the lid straight on it, over a pad: with no Mamka over him it
  is short, the lid ~18 mm over the ROCK's board, clear of his ports; at 25 × 25 mm of aluminium
  (~200 W/m·K) well under the ~0.3 K/W of the ~36 mm boss through Mamka's window it replaces, an
  estimate before the pads.
- **Mamka lies beside him,** her own outline, not bound to his: her converters, the LM62460 and
  its inductor first, and her eFuses face the lid, bosses of it over pads taking their heat; her
  tall parts, the hybrid polymers' 10.2 mm, where no boss goes.
- **Between them,** inside the block, held so that they do not move: the short UTP from her RJ45
  to his port; the 40-way flat cable from his header to her 2 × 20 box header, ~20 cm at most;
  the DC cable from her eFuse to his jack (see [hardware](HARDWARE.md#the-computers-supply));
  Terem's flat cable to her.
- **Screws:** four M2.5 through the stack at the ROCK's four corner holes, Ø2.7 mm, which are not
  a rectangle: 57 mm apart on the left, 49 mm on the right (Radxa's 2D drawing V1.2); the ROCK
  and Terem held to the plate by them. Under the ROCK each screw ends in a nut; at the corner past
  the slots' standoffs on the side away from the header, Terem passes 2.5 mm under the board, so
  that nut is at most 2 mm thick, the screw cut flush with it.
- **Mamka's screws:** her own standoffs on the plate, at her corners and by her heavy parts.
- **The lines' connectors:** eight 2 × 5 IDC box headers, ~20 mm each, and Terem's, along her edges
  toward the bottom, where the cables leave; their places decided when she is drawn. Inside the
  backpack a short harness joins them to the connectors in the shell, one a piece of the suit (see
  [Babuška](../babuska/CONSTRUCTION.md#the-backpack)).
- **The processor,** one STM32H5F4VJT6 in LQFP100, 14 × 14 mm, by her RJ45 and the LAN8742A, the
  RMII's nine traces short.
- **The converters** sit on one side of the board with copper poured under them, away from the
  clock and the processor (see [hardware](HARDWARE.md#filtering)).
- **The eFuses** sit beside the battery input and its bank, in the path battery → fuse → input bank
  → eFuse → DC cable, by TI's rules (SLVSFC9C 8.4.1): 100 nF or more from IN to GND at the pins, the
  loop as small as a converter's input loop; R(ILM), C(dVdt), C(ITIMER), EN/UVLO's RC and the
  dividers on OVLO and PGTH each at its pin, the other end straight to the eFuse's GND; the ILM
  trace short, under 50 pF and away from the converters' SW nodes, since it sets the breaker; the
  eFuse's ground an island of its own, joined to the power ground at one point; IN and OUT, which
  carry its heat, on wide copper on both outer layers with thermal vias; at least 1 µF at OUT. The
  power path, IN to OUT, carries at least twice the full load: the ROCK's 17 W at the pack's 10 V
  end is 1.7 A, so 3.4 A, at least 2 mm wide at 2 oz (IPC-2221's chart gives ~3 A for 1.5 mm at 1 oz
  and 10 K of rise; an estimate).
- **The fan header,** the battery's terminals and the cables come off her edges, toward the
  bottom.

## Open questions

- the plate's size against Kommunalka's insert and the shell, and where in the backpack it lies;
- the lid's bosses over the SoC, the LM62460 and her eFuses: their places from the boards once
  drawn, the SoC's temperature through its boss at full load, measured;
- the flat cable's and the UTP's paths inside the block, and how they are held;
- Mrazík, its plate, lid and strip: drawn at home from Radxa's 3D model V1.2 and Mamka's and
  Terem's boards once they are drawn in EasyEDA (see
  [Babuška](../babuska/CONSTRUCTION.md#open-questions)).

<div align="center">

# Status

**Concept 0.65:** Mamka one processor, the suit to Baťa over Ethernet;
two ADS1298 on every module, up to 288 channels at 1,920 SPS on twenty units and 100 IMUs, the sock
on a bare foot and the foot's IMUs on the calf in a boot; Nataša the headband with radars and
cameras, on her own or with the suit, her functions her cubs; still all on paper, nothing built.

↑ [NIC-Crazy_Ivan](README.md)

</div>

---

This is a concept at the design stage. Every part has its pages, every frame, message and register
is written down, and the protocols run as Python code with tests; no board has been drawn and no
part has been bought. What is here is of four kinds, and each page says which:

| kind | what it means | where it shows |
|---|---|---|
| **from a datasheet** | a figure read in the part's own document, cited by document, table or section | most numbers; the citation stands beside them |
| **computed on paper** | a figure derived from datasheet values: budgets, rates, dividers, corners, timing | the tables of currents, clocks and filters; the Python codecs check the byte layouts |
| **an estimate** | a figure with no source yet, marked as such | board stacks, cable capacitances, the ROCK 5T's consumption, the headband's draw, the heat |
| **awaiting measurement** | what only a sample or a board can tell | the open questions at the end of every page |

How the suit works, block by block, is in [`PRINCIPLE.md`](PRINCIPLE.md).

## What is closed

- the family of parts and what each does ([README](README.md), [NAMES](NAMES.md)),
- the suit's clock and every rate derived from it ([Mamka](mamka/HARDWARE.md#clock)),
- the lines, the frames, the registers, the errors and the firmware updates
  ([Porjadok](porjadok/SOFTWARE.md)), and the output stream, CI-BTP, packet by packet
  ([Porjadok](porjadok/SOFTWARE.md#output)),
- the sensing module, the IMU board and the glove, pin by pin ([Rubaška](rubaska/HARDWARE.md)), and
  their analog side: the gain, the input filter, the noise, the right-leg drive, the strip's ground
  layer,
- how the units start, their clocks, their DMA and their interrupts
  ([Porjadok](porjadok/SOFTWARE.md#bring-up)),
- the headband, Nataša, its parts and its behaviour ([Nataša](natasa/README.md)),
- the power chain from the battery to every branch ([Babuška](babuska/README.md),
  [Mamka](mamka/HARDWARE.md#the-computers-supply), [Terem](terem/README.md)),
- what Baťa does with the data ([signals](bata/SIGNALS.md)) and how he halts
  ([Storož](bata/SOFTWARE.md#storož)).

## What is open

Each page ends with its open questions. The largest:

- a frame's time in Mamka's cycle and her core's load, her pins being checked against the
  STM32H5F4's datasheet ([Mamka](mamka/HARDWARE.md)); her eight line headers, two rows or a
  smaller IDC,
- the electrodes' places on the body, asked of professionals, then checked by the first recordings,
  the first arm first; the bands' sizes ([Bogatyr](bogatyr/CONSTRUCTION.md#open-questions)); first
  the hand, asked before any glove is made; the foot's four IMU places, the sock's trials and a bare
  hand's four; the steel discs against Ag/AgCl, titanium and conductive silicone; the polyimide
  strips, washed and worn,
- the model itself: its window and features are a first guess.

## Awaiting measurement

What only a built suit can tell:

- every figure marked *to be measured*: the pack's voltage at 20 and 80%, the ROCK 5T's
  consumption, the cable at 20 Mbaud, the electrodes' contact; the headband's draw with its radars,
  its cameras and its cubs, which sets its cell,
- the clock trees and the DMA tables of the processor designs, written on paper, checked on the
  first board,
- the strip's own artifact, its copper layer and its film on ground and driven, on the first arm;
  on the first glove the IMU's SDA pin and drive on a scope, which set the bus's clock, the
  switches' change of channel, and the branches switched away staying quiet,
- the backpack's heat with the *brutal* fitting, up to ~40 W; Mrazík, flat or closed all round,
  drawn once everything is made ([Babuška](babuska/CONSTRUCTION.md#mrazík)).

## What anyone can check

The pages cite their sources, so a reader with the datasheets can check any number; the Python
codecs under [software](software/README.md) run with no dependencies and show the frames byte by
byte. A wrong number, a misread datasheet or a broken link goes into
[Issues](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues); a question, an alternative or "we
tried that and it failed" goes into
[Discussions](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions), where the graveyards, the
`WHY.md` pages, grow from. The design is published as it is, the software under the MIT licence and
the hardware under the CERN-OHL-P v2, for whoever finds it useful; it takes no side in anything but
the engineering.

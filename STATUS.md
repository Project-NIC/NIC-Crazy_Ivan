<div align="center">

# Status

**Beta 0.65:** Mamka one processor, the suit to Baťa over Ethernet;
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

## In 0.65

- **twenty units at most:** sixteen sensing modules, two ADS1298 on every one, the head and the neck
  too, 16 channels on 32 electrodes, the two gloves and the two socks; 288 channels, 596 electrodes;
  every channel differential, no reference electrode; the bias electrode straight on the first
  chip's RLDOUT ([Rubaška](rubaska/HARDWARE.md#sensing-module)),
- **the suit's IMU, the LSM6DSV16X,** held to the suit's clock by a reference on INT2, 24 or 15 Hz
  from the suit clock, its 800 Hz setting at 960 Hz, eight samples a step; two a bus by their
  addresses; four on a module, eight with the **extension**, the glove's switch, fitted on every
  module and used on the forearms and the calves: the foot's four on its calf in a boot, a hand's
  without the glove on its forearm; 100 IMUs on a suit with two gloves and two socks, 44 on the
  modules ([Rubaška](rubaska/HARDWARE.md#the-extension)),
- **the glove, Vešč, one board on the back of the hand:** the hand's ADS1298, 16 electrodes on 8
  channels, its Staršaja alone with 24 IMUs in six zones, two IMUs a branch, each I3C's SDA switched
  among its branches by three TS3USB3031, each zone with its own SCL; the finger strips passive;
  **the sock, Kurja nožka,** the same board for the foot on a bare foot or in slippers, four IMUs to
  start, up to eight ([Rubaška](rubaska/HARDWARE.md#the-glove)),
- **the modules' analog supply on the LP2985,** and an RC at every input where a cable arrives
  ([Rubaška](rubaska/HARDWARE.md#power)); the inputs one 4.99 kΩ a lead and one 220 pF C0G a
  channel, no TVS,
- **the strips polyimide everywhere:** at most two short strips a module; two layers, the leads
  between a copper layer and a shielding film, both driven at the body's common mode by a TLV9001S,
  a follower's place at every stud under a 0 Ω part
  ([Rubaška](rubaska/HARDWARE.md#the-strips-ground-layer)),
- **connectors for assembly and repair only:** the units potted whole in a gel on Kaščej, which is
  rinsed while the clothes are washed, Strejda Al the compression overall over it; the line on
  Picoflex in tin, a tap anywhere on the cable
  ([Porjadok](porjadok/HARDWARE.md#cable-and-connectors-in-the-suit),
  [Rubaška](rubaska/CONSTRUCTION.md#harness-and-washing)),
- **two bias drivers at once caught by software,** 100 kΩ on the bias lead
  ([Rubaška](rubaska/HARDWARE.md#right-leg-drive)),
- **Mamka, one STM32H5F4** for the eight lines and the household; the suit to Baťa over Ethernet,
  one UDP datagram a cycle, 1,446 B with the whole suit and seven places more, ~23 Mbit/s, a ring of
  ~0.38 s for a cycle asked again; the header's SPI and I2S kept as another way, chosen in
  software; her USB for service only; the lines' 4 V from an LM62460 behind
  eight TPS259474 branches ([Mamka](mamka/README.md)),
- **eight lines, each a port,** all on Mamka's one processor at 19.66 Mbaud, four slots of 128 B:
  by default a piece of the suit a line, the limbs on lines 1–4, the head and the trunk on lines
  5–7, and the map says which piece is on which line, by hand too; line 8 a reserve, open for a
  simple headband ([Porjadok](porjadok/HARDWARE.md#links-between-boards)),
- **1,920 SPS the rate,** the professionals', 3,840 the setting to try; the step 16 samples,
  120 Hz; one frame of data a unit, 60 B, a module's 0x24 with 6 B of IMU steps, the glove's and the
  sock's 0x25;
  frames of 34 B and 8 B for everything else, 519 B for firmware
  ([Porjadok](porjadok/SOFTWARE.md#a-units-data)),
- two modes: the service mode from power-on, *discover* and *assign* by the whole UID, then the
  bus test, *get ready* and *start*; the suit clock on every line from the start
  ([Porjadok](porjadok/SOFTWARE.md#the-modes)),
- every processor watching itself alike, nothing added to the boards; Baťa on the RK3588's
  watchdog, starting halted after an unclean stop
  ([Porjadok](porjadok/SOFTWARE.md#watchdogs), [Storož](bata/SOFTWARE.md#storož)),
- nothing kept in a unit's flash but its firmware and its boot log, NIC-SDK's record of each of
  its last 64 starts, Mamka's too ([Porjadok](porjadok/SOFTWARE.md#the-boot-log),
  [Mamka](mamka/SOFTWARE.md#the-boot-log)); the map and every setting on Baťa, keyed by the
  unit's UID ([Baťa](bata/SOFTWARE.md#the-map)); firmware broadcast in blocks of 512 B
  ([updating](porjadok/SOFTWARE.md#updating-firmware)),
- **Nataša, the headband,** a unit of her own on a Boardcon RV1126B module with Linux, the LGA1126B
  the aim: four 60 GHz radars at 45°, two global-shutter cameras toed out on a stiff arc, an
  infrared and a white light, two microphones, two open speakers, four motors and buttons; on her
  own the phone's Bluetooth headset, with no app in the phone; with the suit Baťa's USB device; her
  cubs on her board, Míša who watches, Soňa who listens, Nikita with the rhythm and Taťána who
  reads, level 1 (the small family); level 2 (the big family) the suit ([Nataša](natasa/README.md)),
- **Bogatyr,** the layout on the body: the rules any layout keeps (near the heart short, across the
  spine only diagonally, nothing in the hair, nothing where the body is pressed); **the electrodes'
  places not laid out,** asked of professionals ([Bogatyr](bogatyr/README.md)),
- CI-BTP in three classes and four rates, its meta packets by the map; recordings only when asked,
  in BDF ([output](porjadok/SOFTWARE.md#ci-btp)),
- the units' cores at 49.152 MHz, the lines on a PLL of their own
  ([Porjadok](porjadok/SOFTWARE.md#the-clock-tree)); three THVD1450 on every unit
  ([Porjadok](porjadok/HARDWARE.md#drivers-on-a-unit)),
- **Mrazík,** the cooling: flat for now, Mamka beside Baťa on a flat cable; its form, size,
  layout and class of protection set once everything is made and put together
  ([Babuška](babuska/CONSTRUCTION.md#mrazík)),
- the battery on LiFePO4, the EVE C40 in 4S1P the first candidate ([Babuška](babuska/HARDWARE.md)),
- **Terem** for two 2280 cards, the Hailo-10H with 8 GB or a card such as Axelera's Metis M.2, a
  supply each from an LM62460 ([Terem](terem/README.md)),
- the codecs and the simulator for all of it ([software](software/protocol/README.md)), and
  Baťa's software on recordings: the recorder into BDF+, the signal chain, the map
  ([software](software/README.md)).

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

- every figure marked *to be measured*: the pack's voltage at 20 and 80%, the ROCK 5T's
  consumption, the cable at 20 Mbaud, the electrodes' contact; the headband's draw with its radars,
  its cameras and its cubs, which sets its cell,
- a frame's time in Mamka's cycle and her core's load, her pins being checked against the
  STM32H5F4's datasheet ([Mamka](mamka/HARDWARE.md)); her eight line headers, two rows or a
  smaller IDC,
- the clock trees and the DMA tables of the processor designs, written on paper, checked on the
  first board,
- the electrodes' places on the body, asked of professionals, then checked by the first recordings,
  the first arm first; the bands' sizes ([Bogatyr](bogatyr/CONSTRUCTION.md#open-questions)); first
  the hand, asked before any glove is made; the foot's four IMU places, the sock's trials and a bare
  hand's four; the steel discs against Ag/AgCl, titanium and conductive silicone; the polyimide
  strips, washed and worn,
- the strip's own artifact, its copper layer and its film on ground and driven, on the first arm;
  on the first glove the IMU's SDA pin and drive on a scope, which set the bus's clock, the
  switches' change of channel, and the branches switched away staying quiet,
- the backpack's heat with the *brutal* fitting, up to ~40 W; Mrazík, flat or closed all round,
  drawn once everything is made ([Babuška](babuska/CONSTRUCTION.md#mrazík)),
- the model itself: its window and features are a first guess.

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

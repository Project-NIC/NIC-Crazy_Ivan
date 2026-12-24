<div align="center">

# Porjadok: software

**What every unit shares in firmware: the modes, the frames, the commands, the registers.**

↑ [Porjadok](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

Every unit is C, hard-coded, with no operating system. The lines these frames travel on are
under [hardware](HARDWARE.md#links-between-boards). Two protocols live here:

- **CI-STP,** the Small Crazy Ivan Transport Protocol, inside the suit: four frames of fixed
  lengths, 34 B and 8 B for everything, 60 B for a module's data and for the glove's and the sock's,
  519 B for firmware, on the lines and in Mamka's datagrams to Baťa;
- **CI-BTP,** the Big one, out of Baťa to any computer (see [Output](#output)).

The lines go by the body's pieces by default (see [hardware](HARDWARE.md#links-between-boards)), at
most four units a line, all eight on Mamka's one processor: lines 1–4 carry the limbs, an arm's line
its shoulder, upper arm, forearm and glove, a leg's its hip, thigh, calf and sock, or without the
sock the foot's IMUs on the calf's module; lines 5–7 the head, the chest and the back; line 8 is a
reserve, open for a simple headband. Which piece sits on which line the map says, set by hand where
the default is not wanted. The headband with the Rockchip module is no unit of the lines: it talks
to Baťa over USB. **The map** is the suit's table of what is fitted: what sits on which line and in
which slot, what each unit has and where on the body. It lives on Baťa, keyed by each unit's UID,
and from it Mamka and Baťa agree at the start on a table of what each unit's number is and how its
frames run.

## The modes

Two modes for the whole system:

1. **service,** from power-on to the first *start*: there is no DRDY, so everything on lines
   1–7 goes as question and answer, with no slots (see [Bring-up](#bring-up)). Discover and
   assign, the units' tables, the settings, firmware; last the bus test and *get ready* to each
   unit (see [Before the first start](#before-the-first-start)); nothing else runs but tests by
   hand.
2. **active,** from the first *start*: *start* on lines 1–7 at once takes START high on every
   ADS1298. From then on DRDY is always there and **the slots always count from it.**

**One rule:** on lines 1–7, no DRDY, question and answer; DRDY, the slots, each DRDY correcting the
cycle anew. **The clock switches nothing:** Mamka raises it with the lines and stops it only while
they are off or asleep, every unit takes it straight after its reset, with a number or without one,
and every line runs at 19.66 Mbaud (see [the clock tree](#the-clock-tree)). A unit with no number
stays silent but for *discover*.

**The ADS1298 run on idle through the whole active mode.** The active mode has two states,
*stopped* and *measuring*, and a later *stop* or *start* leaves START alone: it only says from
which cycle the data count. Idle costs what a chip costs converting, 17.5 mW typical in its
high-resolution mode at 5 V (SBAS459K, Electrical Characteristics), ~0.63 W for the suit's 36;
what START low would save the datasheet does not give. Only the lines' power off and on ends the
sync,
Mamka's power command 3 (see [Mamka](../mamka/SOFTWARE.md#mamkas-own-registers)): every unit starts
again as after power-on, in the service mode. The bring-up that follows takes a few seconds (see
[Bring-up](#bring-up)).

**The master's heartbeat:** while measuring Mamka speaks only when she has something to say, and
otherwise sends *heartbeat* (0x14) every **1 s**, as soon as she has closed a cycle, with that
cycle's number: the units are in the same cycle still, with ~270 µs to their next DRDY. Sent
earlier, before a cycle's first frame has come in, it would carry the number before. A unit that has
heard nothing for **3 s** asks *Mamka?* (0x15) in its slot, which every unit on the line hears on
the return pair; with no frame from Mamka within **1 s** more, all of them stop: *stopped*, the
ADS1298 on idle and still in step. Stopped, a unit goes on sending its frames, which do not count,
until Mamka's next *start*; a heartbeat whose cycle's number differs from the unit's own sets the
unit's count to it and counts an error in its diagnostics. It is done in software, in the interrupt
that takes Mamka's frames anyway.

## The frames

Four frames, each of one length, and **every kind of frame has one length:** zeros fill what is
not used, and a frame of another length is an error before anything in it is read. There is no
length byte: Mamka knows each kind's length, and the CRC on every frame catches a byte too many
or too few.

| frame | B | what | where |
|---|---|---|---|
| the frame of 34 B | the unit's number 1, the kind 1, the frame's number 2, 28 B by the kind, CRC-16 2 | the data, the diagnostics, the answers with values, the writes of several registers | every line, both ways, in every mode |
| the frame of 60 B | the unit's number 1, the kind 1, the frame's number 2, 54 B by the kind, CRC-16 2 | the data of a module, 0x24, and of the glove and the sock, 0x25 | lines 1–7 and the datagrams to Baťa, up, in the active mode |
| the frame of 8 B | the unit's number 1, the kind 1, the command's number 1, 3 B by the kind, CRC-16 2 | the questions and the short answers | every line, both ways, in every mode |
| the firmware's frame, 519 B | the unit's number 1 (0 every unit), the kind 1, the kind of unit it is for 1, the block's number 2, 512 B of the image, CRC-16 2 | a block of firmware | down only, in the service mode |

- **The unit's number** alone says what the unit is: its type in bits 7–5 and its number of that
  type, 1–31, in bits 4–0. Type 2 is Mamka, 0x41; 3 a module of two ADS1298 and its four to eight
  IMUs, frames of 60 B (0x24), 0x61–0x7F; 7 a unit of one ADS1298 and the Bratiški's IMUs, up to 24,
  the glove and the sock, 60 B (0x25), 0xE1–0xFF; types 1, 4, 5 and 6 are free. Number 0 of a type
  is every unit of it, 0x00 every unit. A sensing unit's number is the map's, given at every start
  by its UID (*discover*, then *assign*), whichever line it sits on; Mamka's is fixed.
- **The frame's number is the cycle's number,** the same for every unit in a cycle: Mamka gives
  the first in *start*, and every unit counts its cycles from then by the suit clock. A frame
  lost, a frame late or old, and a unit out of step show by it, and Baťa pairs one cycle's frames
  by it. 2 B, wrapping after 34 s; the full count is kept by Mamka and Baťa. In the commands and
  their answers the same place carries the command's number, in the firmware's frame the
  block's.
- **Little-endian,** every field of 16 and 32 bits, the CRC too, and an IMU's temperature, its
  OUT_TEMP low byte first, as the chip gives it; the ADS1298's samples go most significant first,
  as the chips send them.
- **The CRC-16** of every frame is CRC-16/CCITT-FALSE: polynomial 0x1021, initial value 0xFFFF,
  no reflection, no final XOR, over the bytes in the order they are sent, stored little-endian.
  The STM32H5's CRC unit computes it in hardware: its polynomial and its size, 7, 8, 16 or 32
  bits, are programmable (RM0481 Rev 5, 19.2 and 19.5.5).

### A unit's data

The frame of data, sent 1 920 times a second, one a unit: kind 0x24, 60 B, from a module with its
two chips, and kind 0x25, 60 B too, from the glove and the sock, one chip and many IMUs:

| field | 0x24, 60 B | 0x25, 60 B |
|---|---|---|
| the unit's number | 0 | 0 |
| the kind | 1 | 1 |
| the frame's number, the cycle's | 2–3 | 2–3 |
| the first ADS1298's 8 channels, 3 B each, as the chip sends them; its 3 B of status are not in the frame | 4–27 | 4–27 |
| the second ADS1298's 8 channels, the same way | 28–51 | — |
| the IMUs' steps | 6 B, 52–57 | 30 B, 28–57 |
| CRC-16 | 58–59 | 58–59 |

- **One frame a unit, its length by its kind,** as with every frame: a module with two ADS1298 (see
  [Rubaška](../rubaska/HARDWARE.md#sensing-module)), every module, sends 0x24; the glove and the
  sock, with one ADS1298 and their IMUs, 0x25. Six bytes of header and CRC on 54 B of data, where
  two frames of 34 B would have taken twelve and 68 B on the line (see
  [WHY](WHY.md#the-frames-and-the-modes)).
- **The IMUs' steps:** a step is 16 ADS samples, 1/120 s: the IMU's turn and mean force over it,
  summed by the unit from eight samples at 960 Hz, or the chip's own 120 Hz sample (see
  [Rubaška](../rubaska/SOFTWARE.md#the-imus-settings)), 12 B an IMU. The unit lays its IMUs'
  steps one after another in the order of its table and sends them at once after the step, 6 B a
  frame, the frame whose number mod 16 is k carrying the bytes 6k to 6k + 5: a module's four IMUs
  in the frames 0–7 of the 16, six in 0–11, eight in all 16, zeros after them until the next
  step. At the 3 840 SPS to try a
  step is 32 samples and the frames count mod 32, the bytes in the same places.
- **The glove's and the sock's** frame, 0x25, carries its ADS1298's eight channels as a module's
  first chip's and then 30 B of its steps: its 24 IMUs, 288 B, in the frames 0–9 of the 16, then
  zeros (see [Rubaška](../rubaska/SOFTWARE.md#the-glove)); a sock's four in 2, eight in 4; the 30 B
  would hold up to 40 IMUs in the 16 frames.
- **No lead-off byte and no health byte in it:** a dead sensor is sent as zeros, which a working
  one never gives in full, an IMU's step or the 24 B of EMG; Mamka watches the places that should
  carry data, and zeros there many times running mean the sensor is gone. The rest of a unit's
  health goes in its diagnostics.

### The diagnostics

A frame of 34 B of its own kind, 0x21, from every unit on a line once every 32 cycles, all in the
same cycle, the one whose number mod 32 is 31, in the free part of each unit's slot; Mamka passes
them on in her datagrams from a queue in the next cycles. **Its bits are 1 while all is well** and
stay 0 once anything went wrong in those 32 samples, so a scan of the words for all ones is enough,
and a zero is looked into only when found; one bit alone is no fault, byte 16's bit 3, which says
who drives the bias.

| B | the diagnostics |
|---|---|
| 0–3 | the unit's number, 0x21, the frame's number |
| 4–7 | the sensors alive, a bit a chip in the order of the unit's table; unused bits 1 |
| 8–11 | the sensors without an error over the 32 samples, the same bits: an ADS1298 with every DRDY on time and its status word's fixed bits as figure 61 draws them (SBAS459K, 9.4.1.3.1), an IMU answering every read with no NACK and a new sample each time |
| 12–13 | the electrodes P1–P16 on the skin, a bit each, the second chip's eight in byte 13 |
| 14–15 | the electrodes N1–N16 on the skin, the same way |
| 16 | bit 0 the bias electrode on the skin, bit 1 the frames from Mamka without an error, bit 2 the first chip's PD_RLD as its setting asks (on the driving module alone), bit 3 the first chip's bias driver, 1 off, 0 on, as PD_RLD reads back; the rest 1 |
| 17 | the processor's temperature, signed, in °C |
| 18 | the lowest 3.3 V since the last diagnostics, in 10 mV above 2.00 V |
| 19–30 | the IMUs' temperatures, the LSM6DSV16X's OUT_TEMP, 2 B each as the chip gives them, OUT_TEMP_L first, six at most |
| 31 | the last reset's cause (see [Watchdogs](#watchdogs)) |
| 32–33 | CRC-16 |

- **The electrodes:** from the chips' AC lead-off check, its tone at fDR / 4 (SBAS459K, 9.3.1.7.4.2;
  see [Rubaška](../rubaska/SOFTWARE.md#an-electrode-coming-off)), run in the active mode when Baťa
  asks (register 0x04 below), never while recording, every P and N input together for one period of
  32 cycles: the unit sums each channel's samples against the tone's pattern, and an amplitude over
  the threshold or a channel at a rail marks the pair off; bytes 12–13 and 14–15 carry the same
  bits, a pair's in both, as the last check left them, 1 on the skin, the second chip's in the high
  byte; all ones before the first check. **The bias electrode** is the first chip's RLD_STAT,
  CONFIG3 bit 0 (9.6.1.4), 1 for off, turned over the same way. A unit with no ADS1298 sends ones,
  the glove and the sock, with one chip, ones for the second's eight.
- **Who drives the bias:** bit 3 of byte 16 is PD_RLD read back from CONFIG3 (bit 2, 9.6.1.4) and
  turned over, so in the whole suit exactly one unit shows a 0 there. Two are two drivers working
  against each other through the body (see [Rubaška](../rubaska/HARDWARE.md#sensing-module)), and
  [Storož](../bata/SOFTWARE.md#storož) halts the suit. Units without a driver send 1.
- **The processor's temperature** stands for the board's: the ADS1298 has no temperature
  register, its sensor being read only by switching a channel's MUX to it.
- **An IMU's temperature** is the LSM6DSV16X's OUT_TEMP (20h and 21h), a 16-bit word in two's
  complement, 256 LSB/°C and 0 at 25 °C, typical, so °C = value / 256 + 25, the offset within
  ±15 °C (DS13510 Rev 4, table 6 and its note 3; 9.29).
- **The lowest 3.3 V** is measured by the processor's own ADC against its VREFINT, no part added:
  VDDA = 3.3 V × VREFINT_CAL / the reading, VREFINT 1.180–1.216–1.255 V sampled for at least 4.3 µs,
  VREFINT_CAL at 0x08FF F810–11, taken at 30 °C and VDDA 3.3 V (DS14540 Rev 3, tables 24 and 25).
- **More than six IMUs** go by turns, which six told by the frame's number: the diagnostics of
  cycle c carry the IMUs from 6 × ((c div 32) mod ⌈n / 6⌉) on, the glove's 24 in four
  diagnostics, ~67 ms, a module's 8 in two. A temperature once a minute would do.

### How a unit builds the frame

A chip's read is 216 bits: the status word of 24 bits, then 8 channels of 24. The STM32H523's SPI
takes frames of 4 to 32 bits (DS14540, table 10), so it reads in frames of 8 bits and the GPDMA
moves the 27 bytes as they come, by a linked list of two nodes (RM0481 Rev 5, 16.4.13): the status
word's three bytes to the side, and the channels
straight into bytes 4–27 of the frame. A module of two chips reads its second the same way after
the first, the two in cascade on one SPI, each with a chip select of its own (see
[Rubaška](../rubaska/SOFTWARE.md#the-ads129xs-settings)), into bytes 28–51 of its frame 0x24. The
processor adds the number, the kind, the frame's number and the IMU bytes, starts the hardware CRC
and the DMA to the USART. On the receiving side a channel
is `v = (int32_t)(b0 << 24 | b1 << 16 | b2 << 8) >> 8`.

## Timing of one cycle

520.8 µs at 1 920 SPS, every line at 19.66 Mbaud, 196.608 MHz ÷ 10: a byte in 0.51 µs, 1 024 B a
cycle, a frame of 34 B in 17.3 µs. **Four slots of 128 B a line,** one a unit, the same on every
line of the body. A unit sends its frame of data at its slot's start; the rest of the slot, 68 B
behind the 60 B of data, is its own, for the diagnostics and an answer. The
slots take the cycle's first half; its second half is quiet.

| µs from DRDY | four slots |
|---|---|
| 0 | DRDY, every ADS1298 at once |
| 0–24.0 | each unit reads its two chips, 216 bits each on SPI at 19.66 MHz, the first's CS held 4 tCLK, 2.03 µs, after its last SCLK (tSCCS, SBAS459K 7.6) before the second's falls; the glove's one chip in 11.0; nothing on the line |
| slot 1 | 24.0–89.1, the frame of data 24.0–54.5 |
| slot 2 | 89.1–154.2, the frame 89.1–119.6 |
| slot 3 | 154.2–219.3, the frame 154.2–184.7 |
| slot 4 | 219.3–284.4, the frame 219.3–249.8 |
| free in a slot after the frame of data | 34.6 µs, 68 B behind 60 B |
| the line busy | an arm's, or a leg's with the sock, four units, 23 %, 37 % in the diagnostics' cycle; a leg's without it, three, 18 % and 28 % |

- **Four units a line:** an arm's line is full, its shoulder, upper arm, forearm and glove, and a
  leg's with its hip, thigh, calf and sock; without the sock its fourth slot is free, and the
  trunk's and the head's have slots free.
  One rule for every line, one firmware.
- **The last slot's end** falls at 284 µs, in the cycle's quiet half; at the 3 840 SPS to try, a
  cycle of 260.4 µs, it falls 24 µs into the next cycle, while the units read their chips, which
  needs no line.
- **The guard,** the last 1 µs of every slot, is twenty times what the drivers need: a THVD145x
  lets go of the pair within 25 ns of DE falling and drives it within 50 ns of DE rising, with its
  receiver on (SLLSEY3E, 7.8), and the slots are placed by the suit clock to within the ~0.2 µs
  the START spread allows.
- **The time to build a frame** after the read is not counted; it is measured on the first board.
- **At 3 840 SPS,** the setting to try (see
  [Rubaška](../rubaska/SOFTWARE.md#the-ads129xs-settings)), the cycle is 260.4 µs: the same
  slots, filling the cycle, the IMU step and the envelope counted in 32 samples instead of 16, at
  120 Hz as before; a full line at 47 %, Mamka's Ethernet at ~46 % (see [Into Baťa](#into-baťa)).

The ADS1298 takes SCLK at most at 20 MHz (a 50 ns period, SBAS459K, 7.6), and the STM32H523's SPI
kernel clock at most 100 MHz in VOS1 (DS14540, table 20), so the line's 196.608 MHz cannot feed it.
PLL1's second output does: the suit clock straight in, × 40 = a 393.216 MHz VCO, which gives the SPI
78.6432 MHz ÷ 5; the SPI divides that by 4 to 19.66 MHz (50.9 ns). The input and the VCO lie in the
PLL's wide range of 2–16 MHz and 128–560 MHz (DS14540, table 46); a read takes 11.0 µs, a module's
two 24.0 with the first's tSCCS between them (4 tCLK, SBAS459K 7.6).

### Line 8

**Line 8 is a reserve:** its drivers, its branch and its connector are on Mamka, and nothing is
planned on it, but a simple headband may sit there. A unit put on it runs as on lines 1–7, by the
same slots and rules.

## The commands

Mamka's pair down is hers alone: she sends a frame whenever she has one, for the whole system, a
line, one unit or one chip, in the service mode and the active mode alike; the heartbeat alone waits
for a cycle's end (see [the modes](#the-modes)). **Every line has a sender of its own,** a U(S)ART
with its own DE on Mamka, 1 024 B a cycle, 29 frames of 34 B, and every unit takes what its number
names and drops the rest. Little goes down: the heartbeat once a second, commands and the settings
at the start; firmware goes to all at once anyway.

A question goes down in 8 B; the answer comes in 8 B, a result, or in 34 B, registers' values,
with the command's number back. One register is written in 8 B, more in 34 B.

| B | the frame of 8 B | the frame of 34 B with a command |
|---|---|---|
| 0 | the unit's number, 0 every unit | the same |
| 1 | the kind | the same |
| 2 | the command's number | 2–3: the command's number, the high byte zero |
| 3–5 / 4–31 | by the kind | 28 B by the kind |
| 6–7 / 32–33 | CRC-16 | CRC-16 |

**The kinds,** bit 7 set in an answer:

| code | kind | B | way | by the kind |
|---|---|---|---|---|
| 0x01 | *discover* | 8 | down | zeros |
| 0x81 | *discover*'s answer | 34 | up | the UID, 12 B (RM0481, 67.1), the line, written by Mamka, the unit's kind as its table gives it, then zeros |
| 0x02 | *assign* | 34 | down | the UID, 12 B, the new number and the slot on its line, 1–4, written by Mamka, 0 from Baťa |
| 0x82 | *assign*'s answer | 8 | up | the result, the slot taken |
| 0x03 | read | 8 | down | the chip, the first register, the count, 25 at most |
| 0x83 | its answer | 34 | up | the chip, the register, the count and 25 B of values |
| 0x04 | write one register | 8 | down | the chip, the register, the value |
| 0x06 | write several registers | 34 | down | the chip, the first register, the count and 25 B of values |
| 0x84, 0x86 | the answer to a write | 8 | up | the result |
| 0x05 | direct write into a chip, for debugging | 34 | down | the chip, the count and 26 B at most |
| 0x10 | *get ready*; its answer 0x90 | 8 | down, up | zeros; the answer the result |
| 0x11 | *start* | 8 | down | the first cycle's number, 2 B |
| 0x12 | *stop* | 8 | down | the cycle from which the data no longer count, 2 B |
| 0x13 | *send cycles again*, to Mamka | 8 | down | the first cycle's number, 2 B, and how many, 1 B (see [Into Baťa](#into-baťa)) |
| 0x14 | *heartbeat* | 8 | down | Mamka's cycle's number, 2 B |
| 0x15 | *Mamka?*, after 3 s without a heartbeat | 8 | up | zeros |
| 0x16 | the bus test | 34 | both | a pattern of 28 B |
| 0x21 | diagnostics | 34 | up | see [The diagnostics](#the-diagnostics) |
| 0x24 | data, a module | 60 | up | see [A unit's data](#a-units-data) |
| 0x25 | data, the glove and the sock | 60 | up | see [A unit's data](#a-units-data) |
| 0x30 | a block of firmware | 519 | down | see [Updating firmware](#updating-firmware) |

- **The result** in the answers: 0 done; otherwise an error's code, 1 the chip did not answer, 2 no
  such chip, 3 no such register, 4 the unit refuses for its state, as a write of CONFIG1 or RESP in
  the active mode, which would reset the chip's digital filter (SBAS459K, 9.3.2.3). A read that
  fails answers in its 34 B with the count 0 and the result's code in the first value byte. *Get
  ready*'s answer: 0 ready, 1 an ADS1298 does not answer, 2 an IMU missing against its table, 3
  settings missing, 4 refused, in the active mode already.
- **The chips:** 0x00 the unit itself, 0x01 the first ADS1298, 0x04 the BMS and 0x05 the boot log
  (both Mamka's), 0x06 a module's second ADS1298, 0x0F every IMU, 0x10… one IMU. An LSM6DSV16X's
  registers have an address of one byte, as a frame's register address is, and are read and written
  as any chip's (DS13510 Rev 4, 8); its pages of the embedded functions and of the sensor hub open
  by a write of FUNC_CFG_ACCESS (01h, 9.1) like any register.
- **Each unit takes only what it has:** a write to the chip 0x01 for the whole system reaches the 16
  modules, the gloves and the socks, one to 0x06 the sixteen modules; a write to every IMU
  reaches them all. The ADS1298's registers 01h–19h, 25 B, go in one frame; the unit skips
  LOFF_STATP and LOFF_STATN (12h and 13h, read only, SBAS459K, table 16), since what writing them
  does is not given. A unit's channels and its bias are its own (see
  [Rubaška](../rubaska/SOFTWARE.md#the-ads129xs-settings)), so the settings go to each unit by
  itself, Baťa's by its UID. Starting one unit alone is safe, the chips running on idle.
- **Direct write:** up to 26 B that the unit passes to the chip as they are, a chip's own
  commands (WREG, RREG, SDATAC) or an IMU's register and data. It goes past the unit's knowledge
  of the chip, so it is a tool for debugging, with no answer: in RDATAC the ADS1298 takes another
  command only after SDATAC (SBAS459K, 9.5.2.6).
- **The ADS1298 while running:** the commands go on the pair down, Mamka's alone, and take
  nothing from the slots up; between two reads the unit sends SDATAC, WREG and RDATAC again.
  Conversions go on and START stays high. The bytes of a multi-byte command must be 4 CLK periods
  apart (~2.0 µs), so writing one register takes an estimated ~16 µs.
- **Kept free for what comes later:** the kinds 0x07–0x0F, 0x17–0x1F, 0x22, 0x23, 0x26–0x2F and
  0x31–0x7F, the chips 0x02, 0x03 and 0x07–0x0E. A new sensor takes a chip's number and a map of
  registers and needs no kind of its own; its slow data are read, its steady data come in the free
  part of its unit's slot.

**The answer to a write is its result,** no registers read back: whoever wants to check reads them
(0x03). In the active mode the answer goes in the free part of the unit's slot, a cycle later at the
earliest, and never in the diagnostics' cycle: data, diagnostics and an answer with the idle between
them would fill a module's slot to its last character, so the answer waits a cycle. In the service
mode it follows the question at once. To a write for the whole system each unit answers in its own
slot; in the service mode, with no slots, a write to more than one unit gets no answer, and Mamka
asks each unit by itself. What a unit sends by itself is an answer to a read sent unasked.

## The registers

**The unit itself is one more chip,** 0x00, one space of registers:

| registers | what |
|---|---|
| 0x00–0x3F | the unit's settings, held in RAM and sent at every start: 0x00 the bias, 0 off and 1 on, whether this unit's first chip drives the bias electrode (PD_RLD, see [Rubaška](../rubaska/SOFTWARE.md#the-ads129xs-settings)); 0x01 the IMU mode, 0 eight samples at 960 Hz summed into the step, the main mode, 1 the chip's own 120 Hz, the fallback; 0x02 a module's status LED, 1 blinking for the map's application to find it (see [Baťa](../bata/SOFTWARE.md#the-map)), 0 back to the firmware's own, neither kept by Baťa nor sent at the start; 0x03 the strip's ground layer, 0 on ground and 1 driven at the body's common mode (see [Rubaška](../rubaska/HARDWARE.md#the-strips-ground-layer)); 0x04 the lead-off check, 1 one check in the next diagnostics period of 32 cycles, its bits in that period's diagnostics, 0 again once done, not kept (see [Rubaška](../rubaska/SOFTWARE.md#an-electrode-coming-off)); 0x30–0x33 the bus test's counters, read only, not settings (see [the bus test](#before-the-first-start)); on Mamka her state and her commands instead |
| 0x40–0x7F | the unit's table, read only (below) |
| 0x80–0xBF | the firmware's update (see [Updating firmware](#updating-firmware)) |
| 0xC0–0xFF | on Mamka her events, the GPS and the UTC label (see [Mamka](../mamka/SOFTWARE.md#mamkas-own-registers)); on a sensing unit its boot log: a write to 0xC0 the record asked, 0xC0–0xFF its 64 B (see [The boot log](#the-boot-log)), Mamka's own the same on her chip 0x05 |

Everything else is a chip's own register, the gain, the lead-off, the channels on, or no setting
at all: the timings, the heartbeat's 1, 3 and 1 s and the sleep after ~10 s, are fixed in
the firmware, the number is given by *assign*, the IMU bytes' places by the frame's number.
Mamka, 0x41, is a unit of this kind too (see [Mamka](../mamka/SOFTWARE.md#mamkas-own-registers)).

**The unit's table,** from register 0x40 of chip 0x00, read only, read 25 B at a time, within
0x40–0x7F, 64 B at most: its layout is fixed in the firmware, and the unit fills it in RAM at
every start.

| B | field |
|---|---|
| 0 | the table's length, so Baťa knows how many reads it takes |
| 1 | the unit's kind: 1 a module, 2 the glove and the sock; 3 and 4 free |
| 2 | the firmware's kind: 1 a module's Staršaja, 2 the glove's and the sock's Staršaja, 6 Mamka; 3–5 free |
| 3–4 | the firmware's version |
| 5–16 | the UID, 12 B |
| 17 | how many chips follow by their number, the IMUs aside |
| 18… | 2 B a chip: its number (0x01, 0x06) and its part: 1 the ADS1298, 2 the LSM6DSV16X; 3–5 free |
| then | how many IMUs, and 1 B an IMU, its part; the IMUs numbered from 0x10 on in this order |

- **Two kinds of sensing unit:** *a module*, two ADS1298 and four to eight IMUs; *the glove and the
  sock*, one ADS1298 and their IMUs on one board, read by Staršaja herself. A chip's part says which
  map of registers applies, so another kind of chip may sit at 0x01 or another kind of IMU at 0x1n
  with nothing else changed.
- **The chips' order:** the ADS1298 first, 0x01 and then 0x06; the IMUs from 0x10, a module's
  0x10–0x13, two on I3C1 and two on I3C2, up to 0x17 with the extension, the foot's or a bare
  hand's four on its switched branches; the glove's 24 from 0x10 to 0x27 in the order of its
  branches, I3C1's first; a sock's from 0x10 to 0x13, up to 0x17.
- A module's table is 27 B with two chips and four IMUs, two reads, 31 B with eight; the glove's
  45 B with its ADS1298 and 24 IMUs, two; a sock's 25 B with four, one read, 29 B with eight, two.
  An IMU takes 1 B, its number following from its place, so the glove's fits below the update's
  registers at 0x80.
- **Not in the table:** where the unit sits (Baťa holds it by the UID), its number (given by
  *assign*), its settings (sent at every start). **A unit keeps nothing in flash but its
  firmware and its [boot log](#the-boot-log):** the map and every setting live on Baťa, keyed by
  the UID.

## The glove and the sock

**The glove,** Vešč, is a unit of its own on its arm's line, in the fourth slot, with its own
drivers and number, part of every suit with arms: one board on the back of the hand with an
ADS1298 for the hand's eight channels and its Staršaja, who reads all its IMUs herself on her two
I3Cs, each I3C's SDA switched among six branches of two IMUs, 24 IMUs (see
[Rubaška](../rubaska/HARDWARE.md#the-glove)). To Mamka she is one unit, an ADS1298 and its IMUs
as chips 0x10 on; a write to an IMU Staršaja makes on the branch it hangs on. **The sock,** Kurja
nožka, is her board and her firmware in a leg's fourth slot, on the calf above the ankle, the
foot's eight channels and four IMUs to start, up to eight, for bare feet or slippers (see
[Rubaška](../rubaska/HARDWARE.md#the-sock)). In a boot there is no sock: the foot's four IMUs hang
on the calf's module, on the extension's switched branches, chips 0x14–0x17 (see
[Rubaška](../rubaska/HARDWARE.md#the-extension)); a hand without the glove the same on its
forearm's.

## Bring-up

Before anything is measured Mamka learns who is on each line and gives each unit its number.
Until the first *start* there are no slots on lines 1–7, and a unit without a number stays silent
but for *discover*, so it cannot talk into anyone else's answer. All of it is question and
answer, a question of 8 B and its answer of 34 B in ~22 µs.

- **The clock from the start.** Mamka raises the lines' clock drivers' DE with the lines and lowers
  it only while they are off or asleep (see [hardware](HARDWARE.md#clock-a-one-way-rs-485-channel)).
  Every unit takes the clock straight after its reset and only then sets its peripherals (see [the
  clock tree](#the-clock-tree)). A unit whose pair is quiet sees its receiver hold the clock input
  high (the receiver's fail-safe, SLLSEY3E) and waits, silent. Mamka runs from her oscillator.
- ***Discover*** (0x01) to every unit (0), down every line at once: a unit with no
  number knows no line yet. Every unit with no number answers it once, 0x81 with its whole UID and
  its kind, on its own line's return pair, so the receiver it comes in on tells Mamka the line; she
  writes it into the byte after the UID and makes the CRC again, so Baťa has it too. It waits first
  by CRC-16/CCITT-FALSE over its 96-bit UID × 10 µs, 0–655 ms, and listens before it talks: its
  echo hears the return pair, so an edge while it waits starts the wait again, and a collision
  shows as a bad CRC, after which it waits anew, after its n-th collision by its UID's n-th
  half-word × 10 µs, the six in turn. A CRC over the UID and the attempt's number would not do: the
  CRC being linear, two UIDs whose CRCs are the same keep the same CRC with anything after them,
  where two UIDs differ in some half-word and part by the sixth attempt at the latest. 700 ms of
  silence closes the round; Mamka asks once more, every unit with no number answers again, so an
  answer lost in the first round comes in the second, and another silence of 700 ms says the lines
  are complete, all at once, in a few seconds. A unit that holds a number stays silent. Mamka passes
  each UID up to Baťa once, as it comes, and at the second silence event 3 with how many different
  units answered (see [Mamka](../mamka/SOFTWARE.md#mamkas-own-registers)).
- ***Assign*** (0x02), the UID, the new number and the slot: a unit with no number knows no
  line, so the UID alone decides, and the unit with it takes the number and the slot and answers
  from them. The number is the map's (see [Baťa](../bata/SOFTWARE.md#the-map)): Baťa sends
  *assign* with the slot 0, and Mamka sends it down the line its UID answered on with the slot she
  deals there written in, in any order, a slot being only a time. The unit answers from its new
  number with the result and the slot it took, so Baťa knows the order of the cycle's places. The
  whole UID cannot clash, where a tag of 16 bits could.
- **The table** is then read from each unit, from register 0x40 of its chip 0x00, one or two
  reads, then its boot log's two newest records (see [The boot log](#the-boot-log)), and the unit is
  sent its settings from the map.
- **The order:** Mamka runs *discover* herself, on every line at once; Baťa runs the rest by
  question and answer through her, in datagrams of kind 3: *assign* unit by unit, the tables, the
  boot logs, the settings. It is how a CANopen master gives node numbers by each node's identity
  (LSS, CiA 305), the product code among it as the kind is here, and configures each node from
  its stored settings at every boot (the configuration manager, CiA 302-3). An *assign* given
  again with the same UID and number changes nothing and answers again.
- **Where a unit sits** the line it answers on tells only the port it is plugged into; the piece of
  the suit that line carries is the map's, by default a piece a line (see
  [Mamka](../mamka/HARDWARE.md#lines)), and a glove or a sock found on a line tells it is a limb;
  the order on a line no unit can tell. For that and the map Baťa has an application (see
  [Baťa](../bata/SOFTWARE.md#the-map)), which blinks a module's LED and asks; a module replaced
  takes the place of the one missing on its line.
- **Asleep:** a unit in the service mode sleeps after ~10 s of silence, in Stop mode, its ADS1298 in
  standby by the STANDBY command (04h, 4 mW at 5 V; WAKEUP, 02h, on waking; SBAS459K, 9.5.2.1–2 and
  Electrical Characteristics), its IMUs asleep. A byte on its line wakes it, every USART and UART of
  the STM32H5 waking from Stop (RM0481 Rev 5, table 625): Mamka raises the clock's DE again, sends a
  byte and waits ~10 ms. It wakes on its HSI and takes the clock again as after a reset (see
  [the clock tree](#the-clock-tree)); how the byte at the line's rate wakes it is open (see
  [Open questions](#open-questions)). A suit left hanging long is switched off whole, the
  BMS shut down (see [on and off](../mamka/HARDWARE.md#on-and-off)).
- **A unit reset while the suit runs,** or one plugged in, forgets its number and joins at the
  next bring-up: it takes the clock, stays silent with no number, and Mamka sees its slot empty;
  Baťa tells the wearer on the headband, and the lines are restarted (power command 3) from the
  map's page when the wearer allows. In the service mode *discover* alone (power command 2) finds
  it, with nothing powered off and every other unit keeping its number.
- **Mamka brings up each line** once its branch shows its PG: she raises the 4 V and the branches
  one after another when Baťa asks for the suit (her power command 6), and reads every PG (see
  [Mamka](../mamka/HARDWARE.md#on-and-off)).
- **Again:** Baťa asks Mamka for the lines' power off and on (her power command 3); the PGs fall and
  rise, she runs *discover* again by herself and Baťa the rest, as at the first bring-up, each unit
  taking its number of before from the map. After a reset of her own she does the same unasked (see
  [Mamka](../mamka/HARDWARE.md#on-and-off)), so Baťa does his part at every event 3, whoever began
  the bring-up.

## Before the first start

Before the first *start* there is no DRDY, so everything on lines 1–7 goes as question and
answer, the lines' answers coming in side by side.

**The bus test** (0x16) runs first, started from the map's page for a time chosen (see
[Baťa](../bata/SOFTWARE.md#the-map)), and may be left running for minutes while the wearer moves,
bends and jumps, a tool for the prototype, for trying cables and connectors. Its frame of 34 B
carries the test's running number in bytes 2–3 and 28 B of PRBS-9 in bytes 4–31: frame n of a test
carries the sequence's bytes 28n to 28n + 27, running on from frame to frame and repeating every 511
B. Baťa sends frame n to every unit, and the next once they have all come back or 50 ms have passed.
While measuring, the diagnostics watch the cables, so no test runs then.

- **Down,** the unit takes the test's frame as it came, its CRC not asked, a damaged frame being
  what the test looks for, and counts the bytes that differ from the frame of that number. Its
  counters are chip 0x00's registers 0x30–0x33: the test's frames received (u16) and the bytes in
  error (u16), cleared by the test's frame 0. The number may be what was damaged, so it is the
  frame's own or the one after the last, whichever leaves fewer bytes in error.
- **Up,** the unit sends the frame of that number made anew; one damaged on this way fails its CRC
  at Mamka and is not passed on, as any frame. Of the frames a unit received, those that did not
  come back to Baťa were lost on the way up.

The PRBS is PRBS-9 of ITU-T O.150 (05/96, 5.1), x⁹ + x⁵ + 1: nine stages, the fifth's and the
ninth's outputs added and fed back to the first, 511 bits. Our `stp.prbs9`, seeded 0x1FF, gives the
same sequence rotated by nine bits, its nine ONEs at bit 502 where the Recommendation starts with
them; one code makes and checks it, so the rotation is harmless.

***Get ready*** (0x10) goes to each unit by itself, well under a millisecond for the whole body.
The unit sets its ADS1298, holds START low, turns off its other interrupts and waits only for
*start*; it answers 0x90 with its result: with 0 and with 2, an IMU missing, whose steps then go as
zeros, it waits, with 1 and 3 it does not and stays out of the measurement. With no *start* within 1
s it gives up waiting. When a unit has not answered, Baťa sends *get ready* to all of them once
more, so that each one's 1 s begins anew and *start* comes while they all wait. The waiting loop
feeds the IWDG itself, the one task due while it waits, so the 1 s outlasts the watchdog's ~100 ms
(see [Watchdogs](#watchdogs)). In the active mode, where START is high already, a unit refuses it
with 4: a suit stopped and to be brought up anew has its lines switched off and on first (power
command 3).

### Starting a measurement

Every ADS1298 in the suit should start converting at the same moment. Baťa does the steps
through Mamka: the map's bring-up the settings, Mamka's reader *get ready* and *start* (see
[Baťa](../bata/SOFTWARE.md#storož)).

1. Baťa sends each unit its settings, and the unit writes them into its ADS1298 and the IMUs,
   even if the chips should still remember them; the chips are reset and prepared with their
   START pin held low. The rate, 1 920 SPS or the 3 840 to try, is set here only: a write of
   CONFIG1 resets a chip's digital filter (SBAS459K, 9.3.2.3), which while running would break the
   sync.
2. *Get ready* to each unit, as above.
3. **The first *start*** (0x11) goes down every line on its own sender at the same moment: one
   timer's trigger starts the senders' DMA channels (see
   [Mamka](../mamka/SOFTWARE.md#the-first-start)). Each unit takes the START pin of its chips high
   after a fixed number of suit-clock ticks (below) and leaves it there. Mamka's event 6 or the
   first cycle tells Baťa that it was taken; with neither within 1 s he sends *get ready* and
   *start* again.

**START stays high for the whole active mode.** According to the ADS1298's datasheet (SBAS459K,
9.4.1.1 and 9.4.1.5), conversions begin once START has been high for at least 2 CLK periods and
go on until START goes low; a short pulse would stop them after the first conversion. The delay
from START to the first DRDY is fixed for a given data rate: in the high-resolution mode 4 616 CLK
periods at the 2 kSPS setting, 1 920 SPS here, 2.35 ms, and 2 312 at 4 kSPS (SBAS459K, table 12).
**So every chip's first DRDY falls together:** 23 080 ticks of the suit clock after the body's
START, then every 5 120 ticks, 1 024 CLK.

The spread between units, an estimate:

| cause | estimate |
|---|---|
| a unit's reaction | a few cycles, 20.3 ns a cycle at 49.152 MHz |
| the lines' senders | a U(S)ART and its DMA channel a line, all started by one timer's trigger, a few of Mamka's cycles of 5.1 ns |
| difference between the drivers and the receivers | 20–30 ns |
| difference in cable length | under 10 ns |
| path from the processor pin to the ADS pin | the same on every unit, same boards |
| **total** | **~100 ns** |

An ADS1298 reads START on its own clock (1.96608 MHz, a 509 ns period). If the dividers that
make it on the units are not in the same phase, conversions can drift apart by up to one ADS
clock period, about 0.5 µs. That is still 0.1 % of the sample period (521 µs); for a 1 kHz signal,
a phase error of ~0.2°.

**Aligning to the ADS clock edge.** Every line takes its clock from one source through the same
buffers (three SN74LVC126A on Mamka, straight from the oscillator), so the suit clock is the same on
every unit apart from the drivers' and the cable's spread. The ADS clock's dividers, though, come up
in a different phase on each unit, so they are cleared at the start: on the start command the unit
clears its divider and starts a timer counting suit-clock ticks. After 9 830 ticks, 1.0 ms counted
from the frame's last stop bit, time enough to check the frame and its CRC, the timer takes START
high in the middle of the ADS clock's next low half; the same count restarts REF's timer, so the
IMUs' samples share one phase too (see [Rubaška](../rubaska/SOFTWARE.md#the-imus-settings)). The
datasheet does not say which CLK edge reads START, nor give any setup time. In the middle of the low
half START is about a quarter period (~130 ns) from both edges, so every ADS reads it on the same
edge, whichever it is. What remains is the spread in the command's arrival rounded to suit-clock
ticks, on the order of 100–200 ns. The timer is only needed at the start and is free the rest of the
time.

**Later,** *stop* (0x12) and *start* leave START alone: they only mark, by the cycle's number
they carry, from which cycle the data count.

## Errors

Every frame has a CRC, and every unit's echo watches its own sending. **The data have no repeat:** a
frame that fails its CRC at Mamka's input is not passed on, its place in the datagram stays zeros,
its kind 0 marking it, and the cycle has a gap there: Baťa holds the unit's last sample before any
filter and, past ~2 cycles running, marks its envelopes absent (see
[Baťa](../bata/SIGNALS.md#the-emg-channel)); the frames' numbers show it. The diagnostics count what
goes wrong: a sensor's error, a frame from Mamka with a bad CRC, once every 32 cycles; an electrode
off shows in its own channel. **Between Mamka and Baťa** a cycle lost is sent again from her ring
(0x13, see [Into Baťa](#into-baťa)).

## Watchdogs

Every processor of the suit watches itself the same way, the modules', the glove's and
Mamka's, with what the STM32H5 has and nothing added to the boards; Baťa watches
himself under [Storož](../bata/SOFTWARE.md#storož). **A reset never leaves a unit half in:** it
falls silent and comes back at the next bring-up, as any unit that has reset (see
[the modes](#the-modes)), and Mamka sees its place empty. The window watchdog is left out: it
also resets on a feed that comes too early, which interrupts on several levels would make a
source of false resets.

| what | how | source |
|---|---|---|
| the independent watchdog, IWDG | started by hardware (IWDG_SW = 0, see [Updating firmware](#updating-firmware)), set to ~100 ms first thing after the start, ten times the longest erase of a flash sector, 10 ms; frozen in Stop (IWDG_STOP = 0), where a unit sleeps | RM0481 Rev 5, 7.4.4; DS14540 Rev 3, table 49 |
| the supply's floor | the brownout reset at level 3 (BOR_LEV = 10, BORH_EN = 1): a reset below 2.54–2.68 V, so the processor never runs where its flash could misread | RM0481, 7.11.20; DS14540, table 23 |
| the supply's warning | the PVD at level 6 (PVDE, PLS = 110): an interrupt below 2.69–2.83 V, after which no flash write starts until the supply is back, so a block not written stays missing in the update's map | RM0481, 10.6.3 and 10.11.12; DS14540, table 23 |
| the memory | the flash's ECC always on, a double error an NMI; the SRAM's switched on in the option bytes, off as delivered: SRAM2 on the STM32H523, SRAM2 and SRAM3 on Mamka's STM32H5F4; the stacks and the state in it, a double error an NMI (ECCNMI) | RM0481, 6.3.2, 7.9.10 and 7.11.24 |
| the stack | MSPLIM at the stack's end: an overflow is a UsageFault (STKOF), not a silent overwrite | PM0264 Rev 8, 2.1.3.3 and 4.3.12.3 |
| the clock | the clock security, as under [the clock tree](#the-clock-tree): the clock lost, the unit falls silent and resets | RM0481, 11.4.10 |

The same thresholds stand in Mamka's DS14972 Rev 1 (tables 25 and 51); her SRAM2 and SRAM3 have
their ECC bits in the user options (DS14972, 3.x memories).

- **The inner loop:** each task a unit must run, in the active mode the ADS1298's reads, the IMUs'
  samples, the slot's frame and Mamka's frames read, sets its bit as it runs; the main loop feeds
  the IWDG only when every bit due since the last feed is set, and clears them. A task marks that
  it ran, not that its sensor answered: a sensor that fails is the diagnostics', never a reason
  to reset.
- **A fault,** HardFault, UsageFault, BusFault, MemManage or the NMI of the ECC or the clock,
  writes its cause into a backup register beside the update's note, under the same check
  pattern, and resets the processor (SYSRESETREQ).
- **The last reset's cause** goes in byte 31 of the diagnostics, and on Mamka in
  her chip 0x00 (see [Mamka](../mamka/SOFTWARE.md#mamkas-own-registers)). It is read at the
  start from RCC_RSR, whose PINRSTF every reset sets (RM0481, 11.3.4, table 118), with the fault's
  note, and the flags are then cleared (RMVF):

| code | the last reset |
|---|---|
| 0 | the supply: a power-on or a brownout, BORRSTF, which a power-on sets too |
| 1 | the IWDG, IWDGRSTF |
| 2 | a fault of the core: HardFault, UsageFault, the stack's limit among them, BusFault, MemManage |
| 3 | an ECC double error, in the flash or the SRAM |
| 4 | the clock lost |
| 5 | asked: the firmware's own reset, after an update or a command |
| 6 | the reset pin alone, SWD's programmer |

- **What it tells and what not:** the cause outlives a reset but not the supply. It reaches Baťa
  after a reset in the service mode, an update swapped back, a unit back without its line's
  power going off, and Mamka's. A unit that resets while measuring is out until its
  line's power goes off and on, which clears the cause, so it shows only as its place empty from
  that cycle on; its boot log keeps the cause past the power (see [The boot log](#the-boot-log)).

## The boot log

Every sensing unit keeps **a record of each of its last 64 starts** in flash that the power going
off leaves: why it reset, its firmware, each step of the start with its time and result, and how
the run before ended, with its last words. **The record of 64 B and its line of text are
NIC-SDK's, the same in every unit,**
[`BOOTLOG.md`](https://github.com/Project-NIC/NIC-SDK/blob/main/BOOTLOG.md): its bytes, its
CRC-32 and the text are written there and nowhere else; a sensing unit gives only its names,
below. Baťa reads every unit's two newest records at the bring-up, after its table: this start,
and the run before it with its end, and shows them with the map as two lines; the rest is read
on the line when wanted.

**What a sensing unit puts in the record:**

| the record's field | a sensing unit's |
|---|---|
| the start's number | counted over the unit's life |
| the reset's flags | RCC_RSR's PINRSTF, BORRSTF, SFTRSTF, IWDGRSTF, WWDGRSTF and LPWRRSTF, bits 26–31 (ST's `stm32h523xx.h`), as bits 0–5: `pin`, `bor`, `soft`, `iwdg`, `wwdg`, `low_power` |
| the firmware | the version as in the unit's table, its two bytes and 0 |
| the image | `confirmed`, or `first_run` while on trial (see [Updating firmware](#updating-firmware)) |
| the steps | seven of the twelve, below, each with its time in ms and its result |
| the start's whole time | from the reset to the last step, in 10 ms |
| its own two bytes | `imus`, the IMUs found: on a module bits 0–3 on its own branches, 4–7 on the far ones, on the glove and the sock their count; `tasks`, the watchdog's tasks due and not done at the last feed, a bit a task |
| the end | from the last reset, as the diagnostics' byte 31 codes it (see [Watchdogs](#watchdogs)): the supply `unknown`, the IWDG `watchdog`, a fault of the core, an ECC double error or the clock lost `fault`, a reset asked or the pin alone `restart` |
| the fatal reason | at a fault its kind: `hard`, `memmanage`, `bus`, `usage`, `ecc`, `clock` |
| the PC | a fault's address |
| the run's length | in seconds, from the note the run left |

- **Not filled,** and so absent from the line: the power chip's cause, the cell and the UTC, of
  which a sensing unit has none at its start; the errno, the commit and the temperature.
- **The steps** of a module: `clock` the suit clock taken, `ads_reset` the ADS1298s' power-up
  and reset, `chip01_id` chip 0x01's ID, `chip06_id` chip 0x06's, `i3c1_imus` I3C1's IMUs,
  `i3c2_imus` I3C2's, `extension` the extension's branches; of the glove and the sock: `clock`,
  `ads_reset`, `chip01_id`, then `imus_a`, `imus_b` and `imus_c`, the IMUs behind chips A, B and
  C. The longest step waits the ADS1298's tPOR, 2^18 tCLK (SBAS459K, table 38), 133 ms on the
  suit's 1.966 MHz.
- **Two starts as Baťa shows them,** a module's start, and a run of it that a bus fault ended,
  each one line, broken here to fit the page:

```log
start=41 reset=pin+bor fw=1.0.0 image=confirmed
  steps=clock:1,ads_reset:133,chip01_id:1,chip06_id:1,i3c1_imus:12,i3c2_imus:12,extension:0
  took=160ms
start=40 reset=pin+iwdg fw=1.0.0 image=confirmed
  steps=clock:1,ads_reset:133,chip01_id:1,chip06_id:1,i3c1_imus:12,i3c2_imus:400:error,
  extension:0 took=550ms end=fault fatal=bus pc=08003A5C imus=3 tasks=0 ran=2520s
```

- **In the flash a start takes 64 B, each half-word written once:** the record's bytes 0–23 as
  the start begins, each step's word as the step is done, so a start that hangs shows the step it
  hung in, the whole time and the IMUs found as the start ends; and at the next start **the
  run's part,** the last 12 B, from the backup registers where a fault or the watchdog left its
  note (see [Watchdogs](#watchdogs)):

| B of the 64 in the flash | |
|---|---|
| 0–49 | the record's bytes 0–49, as the start writes them |
| 50–51 | the IMUs found; 0xFF |
| 52 | how the run ended, NIC-SDK's code |
| 53 | the fatal reason; 0xFF none |
| 54 | the watchdog's tasks |
| 55 | 0xFF |
| 56–59 | a fault's address, the PC; 0 none |
| 60–63 | the run's length in seconds; 0xFFFFFFFF not known |

- **When it is read,** the unit puts the run's part into the record's own places and adds the
  CRC, so what goes over the line is NIC-SDK's record whole. A step never written reads as not
  reached, which the erased flash's 0xFFFF says in the record's own code.
- **A start that did not end** never wrote its whole time: the unit then gives it as 0, the start
  not whole, and, where the run's part tells an end, gives the first step never written as
  `timeout`, the step the start stopped in. Where the power went there is no such part, and that
  step stays not reached.
- **When the power goes,** the flash keeps the start but nothing of the run: its part stays
  erased, and the record then says the end is not known and the length not known. The suit's
  runs are in Mamka's log, so a unit writes nothing to flash while it runs.
- **Where it lives:** two sectors of the flash's high-cycle data area, "up to 96 Kbytes
  supporting high cycling capability (100 K cycles), to use for data" (DS14540 Rev 3, 3.4), kept
  10 years at 100 k cycles (table 50), written by the half-word or the word (ST's HAL); 6 KB a
  sector by our reading of ST's header (96 KB over 16 sectors), 96 records, the other sector
  erased when one fills, so the last 64 are always there. **Open:** whether the STM32H523CC, with
  its 256 KB, has that area, whether an update's bank erase or SWAP_BANK touches it, and how a
  half-word cut by the power reads back (RM0481 Rev 5, chapter 7).
- **Read on the line,** chip 0x00: one byte written to 0xC0 says which record, 0 the newest, as
  after a start, to 63; 0xC0–0xFF then read as that record's 64 B, in three reads, 25 B, 25 B
  and 14 B. A record not kept reads 0xFF throughout, and its CRC fails. The unit's names, what
  its start and its end put in a record, and its reads are in `ci.stp`
  ([software](../software/protocol/README.md)), which takes the record and the line from
  NIC-SDK's `tools/bootlog.py`.
- **Mamka's own** boot log is the same record with her own names and steps, read on her chip 0x05
  (see [Mamka](../mamka/SOFTWARE.md#the-boot-log)).

## Into Baťa

**One Ethernet:** Mamka hands Baťa the whole suit at 100 Mbit/s, UDP over IPv4 on a short UTP
inside Mrazík, on fixed addresses of a network of their own, one datagram a cycle up and his
datagrams down (see [Mamka](../mamka/SOFTWARE.md#the-ethernet-to-baťa)). A second way, slower, is
the SPI on Baťa's header, for the service mode should the Ethernet fail (see
[Mamka](../mamka/SOFTWARE.md#the-spi-on-baťas-header)).

**The frames go to Baťa as they came,** their CRC kept, which guards the way to him too; a frame
that failed its CRC on the line is not passed on. **A datagram** is a header of 8 B and the frames:

| B | the header |
|---|---|
| 0 | the datagram's kind: 1 a cycle, 2 a cycle sent again, 3 frames one after another |
| 1 | reserved, 0 |
| 2–5 | the cycle's full number (u32), as Mamka counts it from the first *start*; 0 before it |
| 6–7 | the length of what follows (u16) |

- **A cycle,** kind 1, while measuring, **in places of 60 B,** a module's, the glove's and the
  sock's: the data frames in the table's order, by line and on each line by slot, so Baťa knows
  whose is where; an empty place is zeros, the kind 0 being none. Then **seven places of 34 B** for
  the diagnostics, the answers and Mamka's own frames, the BMS, the GPS, the power; a frame of 8 B
  takes a place with zeros after it, its kind giving its length. One cycle's twenty diagnostics are
  let out of a queue over the next three cycles.
- **Fully populated:** 20 places of 60 B, the 16 modules', the two gloves' and the two socks',
  1 200 B; with the seven, 1 438 B, with the header 1 446 B, one datagram under the 1 472 B an
  Ethernet frame holds; eight places would have made it 1 480 B. On the wire, with UDP's, IP's and
  Ethernet's own, ~1 512 B in ~121 µs at 100 Mbit/s: ~23 Mbit/s, 23 % of the link, ~46 % at the
  3 840 SPS to try.
- **A sample reaches Baťa** ~0.37 ms after DRDY: the last frame of data in at 250 µs, the cycle
  closed, ~121 µs on the wire; the rest is Linux's (see [Baťa](../bata/SOFTWARE.md#latency)).
- **A cycle lost** on the way: Mamka keeps the last cycles in a ring, ~0.38 s (see
  [Mamka](../mamka/SOFTWARE.md#the-ethernet-to-baťa)). Baťa, seeing a jump in the full numbers,
  sends her *send cycles again* (0x13) with the first one's number and how many, and she sends
  them as kind 2 beside the live ones; a cycle already gone from the ring stays a jump.
- **Frames one after another,** kind 3, each of its kind's length: Mamka's answers in the service
  mode, and everything Baťa sends down, to a line, to the whole system or to Mamka herself, 0x41,
  whose she keeps instead of sending them on; firmware frames of 519 B two to a datagram. A frame
  for the whole system she sends down all eight lines, the first *start* at the moment her timer
  gives (see [Mamka](../mamka/SOFTWARE.md#the-first-start)).

## Updating firmware

Firmware goes in the service mode only, broadcast to every unit of a kind on all lines at once,
overnight, the suit on a hanger, by a script on Baťa. One image for each kind of unit; the
firmware is split into parts only in its source, the communication one library for every kind.
The way is made so that no unit is ever lost and a bad version returns to the old by itself.

**Two banks.** Every STM32H5 here has its flash in two banks and reads one while writing the other
(DS14540 Rev 3, 3.4; DS14972 Rev 1), so a failed update never leaves a unit without a firmware. An
image is at most one bank: 128 KB on a module's STM32H523CC (two equal banks of its 256 KB, RM0481
Rev 5, table 53), the glove's Staršaja's too, 2 MB on Mamka's STM32H5F4ZJT6. The map of the blocks
received shows 256 at a time, 128 KB, through a window: a module's image in one, Mamka's in as many
as it takes, sixteen at most. A module's bank is erased in 64 ms, 320 ms at most, and 16 B are
written in 31 µs, 100 µs at most, so a block of 512 B in ~1 ms, 3.2 ms at most, against the 0.26 ms
it takes to come at 19.66 Mbaud: the flash sets the pace. The program flash takes 10 000 cycles
(DS14540 Rev 3, tables 49 and 50). Mamka's bank of 2 MB takes 0.51 s to erase, 2.6 s at most, and is
written as fast (DS14972 Rev 1, table 51).

| register (chip 0x00) | what |
|---|---|
| 0x80 | the command: 1 *begin* (erases the other bank), 2 *check and restart*, 3 *confirm*, 4 *abort* |
| 0x81 | the firmware's kind (see [the unit's table](#the-registers)) |
| 0x82–0x85 | the image's length, the CRC-32 at its end included |
| 0x86–0x87 | the version |
| 0x88 | the state, read only: 0 idle, 1 erasing, 2 receiving, 3 the CRC wrong, 4 on trial, 5 the last update failed |
| 0x89 | the map's window: which 256 blocks 0x90–0xAF show, 0 the blocks 0–255, 1 the blocks 256–511, and on; 0 after *begin* |
| 0x90–0xAF | the map of the blocks received in the window, read only, a bit a block |

**The firmware's frame,** 519 B, carries one block: the unit's number, 0 to every unit, the kind
0x30, the kind of unit it is for, the block's number, 512 B of the image, padded by its sender to
a multiple of 16 B for the flash, and the CRC-16. It goes down all eight lines at
once, to every unit of a kind; no unit answers a block.

**The way:**

1. ***Begin:*** Mamka writes every unit (0), chip 0x00: the firmware's kind, the image's length
   and version, and the command 1. The units of that kind erase their other bank and clear their map
   of the blocks received, which takes a module up to 320 ms and Mamka up to 2.6 s, with no answer
   to wait for: Mamka reads each unit's 0x88 until it shows 2, receiving, before the blocks go. An
   explicit *begin*, not "the first block erases the bank": a
   first block lost in the broadcast would leave the bank unerased, and sent again it would erase
   all that came meanwhile.
2. **The blocks,** each with its number and 512 B of the image, written into the other bank and
   marked in the map: 256 blocks for 128 KB, one every 3.2 ms, the flash's longest write,
   ~0.8 s; Mamka's own comes over the Ethernet at her flash's pace. Smaller images to load would
   gain nothing.
3. **The missing blocks:** Mamka reads each unit's map window by window, the window written at
   0x89 and its 32 B read in two reads, as many windows as the image has blocks, and sends again
   only what someone lacks.
4. ***Check and restart:*** the unit computes the CRC-32 over the image and compares it with the
   CRC-32 at the image's end, and checks that the image's first sector is byte for byte its own
   (below). If both hold it writes a note into its backup registers, programs the option bit
   SWAP_BANK (RM0481, 7.3.11, the sequence in seven steps) and restarts; if not it stays on the
   old and shows the state 3.
5. **On trial:** the new version runs on trial, and **Mamka confirms** it by writing the command
   3 once the unit reports its new version, so a script on Baťa can test it first and a version
   that talks but measures wrongly is never confirmed. Unconfirmed within **30 s**, or reset
   before it got its confirm, the unit goes back to the old one by itself, and its state at 0x88
   shows 5, the last update failed. After its restart the unit has no number: Baťa asks Mamka for
   *discover* alone (power command 2) and gives it its number again (*assign*); nothing is powered
   off before the confirm, which comes in the service mode only. *Abort* (4) forgets the update.

- **The CRC-32** is the one zlib computes: polynomial 0x04C11DB7, reflected input and output,
  initial value and final XOR 0xFFFFFFFF. The CRC unit does it with its default polynomial and
  the reversal of its input and output set (RM0481, 19.4.3 and 19.5.3).
- **The note** in the backup registers, which no system reset clears (RM0481, 52.4.10): a check
  pattern, a phase and a count of starts. *Check and restart* writes the phase *trying* with the
  count 0 before the swap. Every firmware, old or new, reads the note first thing after a start,
  and only when the pattern matches, since the registers can come up with random contents after
  a brownout (ES0565 Rev 8, 2.2.20): in *trying* it adds one to the count; a count of 1 is the
  first start of the new image, which runs with a 30 s timer waiting for *confirm*; a count of 2
  or more is a start after a reset nobody asked for, so the firmware writes the phase *failed*,
  swaps the banks back and resets, and the old image comes up and shows the failure. The timer
  running out does the same. The independent watchdog starts by hardware, the option bit IWDG_SW
  cleared (RM0481, 7.4.4; see [Watchdogs](#watchdogs)), so a new image that hangs
  before it feeds the watchdog still ends in a reset and the swap back; the option bytes are not
  swapped with the banks.
- **The zero stage.** MCUboot, the usual bootloader of this class, keeps the test-and-revert
  decision in a bootloader of its own that no update touches (its design, *Flash map* and *Image
  trailers*). Here the first sector of every image, 8 KB, is that stage: the same bytes in every
  image, built once and linked in at offset 0. It does one thing: reads the note, adds the start,
  swaps back when the count says so, and jumps to the application in the rest of the bank. A unit
  refuses an image whose first sector is not its own, so the stage never changes by an update;
  a new stage, should one ever be needed, goes in over SWD.
- **Mamka's own images** are under [Mamka](../mamka/SOFTWARE.md#firmware).

## Output

The suit puts out up to 127 values for the whole body, one byte each. A joint has one, two or
three axes, each with its own range from a table: 0 and 255 are the ends of that joint's range,
for example 0–140° for the knee.

- One byte is plenty. Over 120° a step is 0.47° and the rounding error 0.14° RMS; over 180° the
  step is 0.7°. Published work typically puts joint angles from IMUs a few degrees off, and EMG
  adds its own error, so more bits would only carry noise.
- More bits would not make the model heavier either: its cost comes from its size, not from the
  precision of its output. The Hailo, where one is fitted, computes in integers and can hand its
  output straight out as `UINT8` (HailoRT also offers `UINT16` and `FLOAT32`).
- The axes follow anatomy: flexion and extension, abduction and adduction, rotation.
- Three angles in a row always have a pose where the first and third axes line up and both
  describe the same movement (a singularity, gimbal lock). For the shoulder in the usual ISB
  convention it is the arm hanging at the side. Joints with one or two axes and a limited range
  keep it outside their range. The shoulder and the hip cannot, so they go out as a swing and a
  twist, still 3 B: two numbers tilt the bone from its rest direction in one go, forward and
  out to the side, and the third turns it about its own axis. Unreal's physics constraints
  limit a joint the same way, as Swing 1, Swing 2 and Twist.
- The swing has one pose it cannot describe: the bone pointing straight away from rest, 180°
  off. Rest is chosen to put that pose out of reach. For the arm it is raised 45° in the plane
  halfway between forward and sideways, which leaves the bad pose up behind the head over the
  other shoulder; for the leg it is down and a little forward, which leaves it up behind the
  back. Over ±150° a step of the swing is 1.2°, and over ±90° a step of the twist 0.7°.
- **Contact points:** 32 bits, 4 B in every snapshot, for where the body rests on something: a
  wall, the floor, a chair, the hands and feet in a push-up. Each bit is one area of the body,
  and a pose is only a combination of them: sitting on the floor is the buttocks, the heels and
  the balls of the feet; a chair with a back and arms adds the backs of the thighs, the back and
  the forearms. The model sees it in the EMG and the IMUs: a limb that neither hangs nor is held
  by its muscles must rest on something, on the side gravity pulls towards. The same rule marks
  the contacts in the recordings, so nobody labels them by hand. A game engine keeps a foot on
  the ground planted instead of sliding, and the steps give the path walked. Which area each bit
  stands for is set by a table, like the joints; these are the basic 32, and more can come in
  time.

  | part of the body | areas | bits |
  |---|---|---|
  | the head | the front, the back, the left, the right | 4 |
  | the shoulders | each from the front, the side and the back | 6 |
  | the trunk | the chest, the belly, the upper back, the lower back | 4 |
  | the trunk's sides | left, right | 2 |
  | the hips, from the side | left, right | 2 |
  | the buttocks | left, right | 2 |
  | the backs of the thighs | left, right | 2 |
  | the elbows and forearms | left, right | 2 |
  | the palms | left, right | 2 |
  | the knees and shins | left, right | 2 |
  | the heels | left, right | 2 |
  | the balls of the feet and the toes | left, right | 2 |
  | **all** | | **32** |

- At 120 snapshots a second, the joints' 127 B and the contacts' 4 B make ~16 kB/s.
- Neural networks learn rotations better in a six-number form than as angles or quaternions
  (Zhou et al., *On the Continuity of Rotation Representations in Neural Networks*, CVPR 2019).
  The model can put that out and the output core converts it at the end.

### CI-BTP

**Out of the suit: CI-BTP,** the Big Crazy Ivan Transport Protocol, a transport and nothing more.
Baťa sends over UDP frames in three classes, **128, 256 or 512 B**, and **32, 64, 128 or 256
frames a second**; the client picks both. The frame of 512 B in blocks of 8 B is the project's
own design; CI-BTP keeps packet types of its own, apart from the frames inside the suit.

| B | the frame |
|---|---|
| 0–3 | the sample number, u32: the frames' 16-bit number widened by Mamka and Baťa, so a recording carries its time in samples from the start, 621 hours before it wraps at 1 920 SPS |
| 4 | bits 7–6 the class: 0 128 B, 1 256 B, 2 512 B, 3 free; bits 5–0 the kind: 0 alive and empty, 1 packets |
| 5 | the count of packets |
| 6… | the packets, each from an 8 B boundary counted from byte 6: 120, 248 or 504 B |
| last 2 | CRC-16/CCITT-FALSE over all before it, the same CRC as on the lines |

**Packets** fill the data: a header of 4 B and its data, the next packet on the next 8 B
boundary: `type` (u8), `sub` (u8, by type), `len` (u16, the data's length in bytes). **A packet
never splits:** the class must hold the largest packet a client asks for, and Baťa says the
class in his answer to *subscribe*. The snapshot is a packet like any other, sent with each step,
120 Hz at most; whatever else is due in that moment, an event or a few bytes of ECG, is
packed in behind it in the same frame. The frames beyond the snapshots carry the meta packets and
bulk. Every value has a fixed place in its packet, set by a table, so a converter into another
format is a table too. A frame of the kind 0, alive and empty, goes once a second when nothing
else does, so that a listener knows the suit is still there.

| `type` | packet | data | `sub` |
|---|---|---|---|
| 1 | snapshot | the joints' 127 B and the contacts' 4 B | the 120 Hz step's number from the first *start*, mod 256, so a lost or doubled snapshot shows |
| 2 | meta | one of the eight meta packets below | which of the eight, 1–8 |
| 3 | ECG | the ECG separated from the EMG, **2 B a sample** a channel, i16 little-endian, 1 µV a step (±32.8 mV), as the profession's systems keep 16 bits or more: the first sample's number (2 B), the count (1 B), the channels (1 B), then the bytes, channel by channel; 480 SPS by default (see [Baťa](../bata/SIGNALS.md#the-ecg-and-the-breath)) | the decimation, 1–32 |
| 4 | free | kept for the headband's results, laid out with her software (see [Nataša](../natasa/SOFTWARE.md#the-cameras-work)) | |
| 5 | event | 8 B: a running count of events (1 B), what (1 B: 1 a button pressed, 2 released, 3 a BMS alarm, 4 an electrode off, 5 start, 6 stop, 7 a sound Soňa heard, 8 *halted* by [Storož](../bata/SOFTWARE.md#storož), 9 running again, 10 the battery low), which (1 B: the button 0–15, the alarm's bit, the place 1–20, Storož's reason, the battery's charge in %, else 0), 5 B by kind (3 and 10 the pack's voltage, u16 in 10 mV, and its current, i16 in 10 mA; 4 the pairs' mask, u16; 5 and 6 the cycle, u32; 7 YAMNet's class, u16, and its confidence, u8; else zeros); the event's time is the frame's sample | |
| 6 | vitals | 8 B once a second: the heart rate (bpm), its variability (RMSSD, ms), the breathing rate, the module temperature (°C, the trunk modules' processors, not the skin), the ECG's quality in bits 7–4, 0–15, and the breath's source in bits 3–0 (0 none, 1 the EMG, 2 the trunk IMUs, 3 both agreeing, 4 unsure), 3 B zeros (see [Baťa](../bata/SIGNALS.md#the-ecg-and-the-breath)) | |
| 7–255 | reserved | | |

**The meta packets,** one in each frame beyond the snapshots, so at 128 frames a second the set
comes once a second. All numbers little-endian; a temperature is an i16 in 0.1 °C, 0x7FFF for
none. The meta packets 3, 4, 5 and 7 want the class of 512 B.

| `sub` | packet | data | B |
|---|---|---|---|
| 1 | the suit, the run and the map | the suit's serial (8 B), the run's number (u32) and its start (u32, Unix time), Baťa's software version (u16), Mamka's firmware (u16), the snapshot rate's code (u8), the numbers of joint values, contacts and ECG channels in use (3 × u8), the units in the map (u8, up to 20, on the lines), then 6 B a unit: its number, the kind (1 a module, 2 the glove and the sock), the place on the body (from the place list), the IMUs (how many), the firmware's version (u16); then the units present (u32, a bit a unit in the map's order) | ~149 |
| 2 | the bones | the wearer's height (u16, mm) and mass (u16, 0.1 kg), then the lengths in mm (u16 each): the neck, the torso from the shoulders to the hips, the shoulder width, the pelvis width, and left then right the upper arm, the forearm, the hand, the thigh, the shin and the foot | 36 |
| 3 | the joint table, values 0–63 | 4 B a value: the joint (u8, from the joint list), the axis (u8: 1 flexion, 2 abduction, 3 rotation, 4 swing forward, 5 swing out, 6 twist), the range's low and high ends (2 × i8, in 2°); the value's place in the snapshot is its index | 256 |
| 4 | the joint table, values 64–126, and the contacts | 63 values as above, then the 32 contact areas (u8 each, from the area list) | 284 |
| 5 | the electrodes | the EMG units' channels in the map's order, 16 a module, the glove's and the sock's 8, 288 × 1 B, zeros beyond the last: bit 0 P off, bit 1 N off (from the diagnostics), bit 2 the channel is on, bit 3 reserved (0), bits 4–7 the signal's quality 0–15 as Baťa rates it; then the unit driving the bias as its place in the map (u8), the bias electrodes found connected at start (u32, a bit a unit, from the diagnostics) and the driving unit's bias electrode now (u8, 1 off) | 294 |
| 6 | temperatures and the battery | the units' processors in the map's order (20 × i16), the IMUs in the map's order, unit by unit, as many as meta 1 says (i8, °C, 0x7F none), up to 160: the IMUs fitted, the modules', the gloves' and the socks', or on the extensions; Mamka's processor and Baťa's CPU (2 × i16); the battery as the BMS gives it (25 B, see [Mamka](../mamka/SOFTWARE.md#mamkas-own-registers)); the power's bits (u16) and the fan (u16, rpm) | 233 |
| 7 | the muscles' fatigue | the muscle group of each of the 288 channels in the map's order (u8 each, 0 none), then the fatigue of groups 1–64 (u8 each, 0 fresh to 255) | 352 |
| 8 | time and place | the UTC label: the suit's sample (u32) at which a UTC second began and that second (u32, Unix time), 0 while no PPS has come; the position (2 × i32, 10⁻⁷ °), the height (i16, m), the fix's quality (u8), the satellites (u8), 4 B zeros | 24 |

The joint list, the area list and the place list (under [Baťa](../bata/SOFTWARE.md#the-map)),
the names behind the numbers, are tables in Baťa's software and a client's reader, not in the
stream.

**Subscribe.** A client that wants the native stream sends Baťa *subscribe* on his UDP port
61001, from the range IANA never assigns (RFC 6335, section 6), 8 B, and
repeats it every second; Baťa stops sending five seconds after the last one. He answers with the
same 8 B, saying what he sends: the class raised, when need be, to hold the largest packet asked
for, the snapshot wanting 256, the meta packets 3, 4, 5 and 7 512.

| B | *subscribe*, and Baťa's answer |
|---|---|
| 0–1 | 0xC1A1, C1 first |
| 2–5 | the packet types as a mask, u32, bit n type n |
| 6 | the rate: 0 32, 1 64, 2 128, 3 256 frames a second |
| 7 | the class: 0 128, 1 256, 2 512 B |

| frames a second | snapshots | the rest | the whole set of meta packets every |
|---|---|---|---|
| 256 | 120 Hz | 136: meta packets and bulk, the ECG of the trunk's three channels at 480 SPS, say | 1 s |
| 128 | 120 Hz | 8: meta packets | 1 s |
| 64 | 60 Hz | 4 | 2 s |
| 32 | 30 Hz | 2 | 4 s |

- **The flow** is at most 256 × 512 B = 128 kB/s, which Wi-Fi carries with room; the full set of
  128 frames of 512 B is 64 kB/s.
- **The snapshots are the suit's own:** the IMUs give a step every 16 ADS samples, 32 at the
  3 840 SPS to try, so every snapshot at 120 Hz is a measured one, 60 Hz takes every other and
  30 Hz every fourth. UDP needs no common clock with the suit, and every snapshot carries its
  number.
- **Ties to time.** The frame's sample is the suit's clock, so the snapshot, the ECG and an event
  in one frame share one time; the meta packets carry the UTC label for it. A lost frame shows as
  a jump in the sample; a lost event would not, so the event packet counts its events. The events 8
  and 10 say what holds, so each comes once a second while it does, the same packet with the same
  count.
- **The ECG at two bytes a sample,** 1 µV a step, as the profession's systems keep 16 bits or
  more, and a doctor reads a rhythm from it. What matters is the sample number: every ADS1298 in
  the suit samples in the same instant on the same clock, so the ECG samples of the trunk's
  electrodes line up to the sample, and a picture of how the current passes through the chest
  can be put together later from a recording with all channels.
- **Recordings** are made only when asked, and then perhaps only parts: the EMG of a few
  channels, the IMUs, the snapshots. Nothing is compressed and no format of our own is made:
  Perevodčica writes them like any other output, into a file, in the simplest format someone
  already uses, **BDF** for the signals, 24 bits a sample as the chips give them and a rate a
  channel, which EDFbrowser, MNE and EEGLAB read, and CSV for small parts.
- **Converters run on Baťa,** not on the computer that listens: **Perevodčica**, the interpreter,
  is the set of programs on Baťa, Live Link, VMC over OSC, LSL, HID and the rest, that read the
  native stream and send out the format the other side knows (see
  [Baťa](../bata/SOFTWARE.md#output-modes)).
- **Formats a converter can feed:** Unreal Engine's Live Link; VMC over OSC for Unity, VRChat and
  VTubing; SteamVR trackers; OSC or MIDI for music; LSL with XDF for research; BDF or EDF+ for
  the EMG and the ECG; BVH, FBX or glTF for animation; C3D and OpenSim for biomechanics; ROS 2
  for robots; and USB HID for anything with a USB port.

## The GPDMA

Every processor on the suit clock has two GPDMAs, of eight channels on the units' STM32H523s and
of twelve on Mamka's STM32H5F4 (DS14972), and any request goes to any channel by REQSEL in
GPDMA_CxTR2 (RM0481 Rev 5, 16.3.4, table 142; Mamka's in RM0517). The channels differ (table 140):
0–3 have a FIFO of 8 B and are meant for a peripheral and SRAM, 4–5 one of 32 B, 6–7 one of 32 B
with 2D addressing; Mamka's further four as RM0517 gives. Each processor's table is on its own page
([the module and the glove](../rubaska/SOFTWARE.md#dma), [Mamka](../mamka/SOFTWARE.md#dma)); they
share these rules:

- **A fast link splits:** a line's or an SPI's receiving on GPDMA1, its sending on GPDMA2, so the
  two directions have a controller and its master ports each. The slow ones fill what is left.
- **The peripherals on channels 0–3,** the next ones on 4–5; 6 and 7 stay free on a unit, for a
  memory copy should one be needed, and take Mamka's last two lines (see
  [Mamka](../mamka/SOFTWARE.md#dma)).
- **Priority,** GPDMA_CxCR.PRIO (16.4.11): 3, the time-sensitive class with a fixed precedence
  over the rest, for the lines, the ADS1298's reads and the SPI on Baťa's header; 2 for the sound to
  Baťa; 1 for the IMUs; 0 for settings. The slow UARTs, the BMS's and the GPS's, take no channel:
  their FIFO of 8 B and an interrupt are enough; the Ethernet's MAC has a DMA of its own.
- **Receiving is circular:** a linked list whose last node points back to its first (16.4.13),
  so a channel runs from the start on and the core reads behind it. **Sending** is one block a
  frame or a message, made ready before it is due.
- **The I3C** takes two channels a bus with two IMUs: its control words, which its C-FIFO of two
  words cannot hold for a frame of two reads, and its RX-FIFO of 8 B, which a read of 2 × 12 B
  overfills (55.3.4, table 611). The two register addresses go into its TX-FIFO beforehand, by
  the core. With one IMU on the bus, two control words fit the C-FIFO and the RX alone is DMA.
- **The CRC unit** is fed by the core, its data register taking words and bytes alike: for a frame
  of 34 B the 32 B before its CRC as eight words, for one of 60 B the 58 as fourteen words and a
  half-word, for a frame of 8 B the six as a word and two bytes.
- **Counted per processor:** Mamka takes 24 of her 24 channels: the eight lines receiving and
  sending, the SAI's two and the three SPIs' six; a module and the glove's Staršaja nine of 16.

## The clock tree

Every processor of the suit runs from the suit clock, 9.8304 MHz, as a digital clock into the HSE in
bypass, and all set their clocks the same way (RM0481 Rev 5, 11.8, and RM0517 on Mamka; DS14540 Rev
3 and DS14972 Rev 1, tables 20 and 48, for the limits, the same on both). **The units' cores run at
49.152 MHz,** a quarter of Mamka's, their lines' USARTs on a PLL of their own at 196.608 MHz: there
is no constraint between a USART's bus clock and its kernel clock (RM0481 Rev 5, 56.5.3), a USART
takes pclk, PLL2 Q or PLL3 Q (RCC_CCIPR1, 11.8.40), and its kernel clock of 157–200 MHz needs VOS1
(DS14540 Rev 3, table 20). Each processor's own outputs and dividers are on its page ([the module
and the glove](../rubaska/SOFTWARE.md#clocks), [Mamka](../mamka/SOFTWARE.md#clocks)).

| what | setting | why |
|---|---|---|
| the HSE | HSEON, HSEBYP and HSEEXT = 1: a digital clock in bypass (RCC_CR, 11.8.1) | the suit clock is a square wave, 4–50 MHz allowed (DS14540, table 38) |
| PLL1's input | PLL1SRC = 11 (HSE), PLL1M = 1 (÷ 1), PLL1RGE = 11 (8–16 MHz), PLL1VCOSEL = 0 (wide), PLL1FRACEN = 0 (RCC_PLL1CFGR, 11.8.7) | 9.8304 MHz straight in |
| PLL1's VCO | PLL1N = 40 (field 0x027): 393.216 MHz (RCC_PLL1DIVR, 11.8.10) | in the wide range of 128–560 MHz (DS14540, table 46); a whole multiplier, no fractional mode |
| the system clock | PLL1P ÷ 2 (field 1): 196.608 MHz on Mamka; ÷ 8 (field 7): 49.152 MHz on a unit; SW = 11 (PLL1); VOS1 on both | VOS1 allows 200 MHz (DS14540, table 20) and the units' USART kernel wants it; P takes even dividers only |
| the buses | HPRE, PPRE1, PPRE2, PPRE3 ÷ 1: AHB and APB at the system clock; TIMPRE = 0, so the timers too (RCC_CFGR1 and CFGR2, 11.8.5–6) | APB to 200 MHz in VOS1 (table 20) |
| the flash | on Mamka from RM0517; LATENCY = 1, WRHIGHFREQ = 00 on a unit (FLASH_ACR) | 34–68 MHz in VOS1 (RM0481, table 48) |
| the lines, 19 660 800 Bd | on Mamka the APB clock (USARTxSEL = 000); on a unit PLL3 Q, PLL3 from the HSE as PLL1, ÷ 1 and × 40, Q ÷ 2: 196.608 MHz (USARTxSEL = 010); OVER8 = 1, BRR = 0x0012 | USARTDIV = 20 at 8×, BRR[2:0] its low four bits shifted right (56.5.8); 200 MHz allowed (table 20) |
| the ADC | 49.152 MHz: CKMODE = 11, the AHB clock ÷ 4, on Mamka; = 01, ÷ 1, on a unit (ADC_CCR, 28.7.2) | at most 75 MHz (DS14540, table 89) |

- **The other outputs:** PLL1 Q makes the SPI's clock (÷ 5, 78.6432 MHz) on the module, and the
  sound's (÷ 32, 12.288 MHz, 256 × 48 kHz) on Mamka; R is off everywhere; PLL3 Q the lines' on a
  unit, off on Mamka; PLL2 off.
- **The timers** count at the system clock, so a divider "÷ 5 of the suit clock" is ÷ 25 in a
  unit's timer and ÷ 100 in Mamka's; the pages give both.
- **The IMUs' REF,** 24 or 15 Hz, is the suit clock ÷ 409 600 or ÷ 655 360, a timer's output on
  every unit with IMUs, ÷ 2 048 000 or ÷ 3 276 800 in a unit's timer: on it the LSM6DSV16X's
  800 Hz setting runs at 960 Hz, +20 % of the ±33 % allowed, 40 or 64 samples a period, where at
  least 32 and 40 ms are asked (its ODR-triggered mode, DS13510 Rev 4, 6.6; AN5763 Rev 4, 3.3,
  table 15).
- **After a reset** every processor runs on its HSI, 32 MHz in VOS3 (RM0481 Rev 5, 10.7.2 and
  11.8.1), and takes the suit clock before anything else: VOS1, waiting for VOSRDY; the flash's
  latency; the HSE, waiting for HSERDY; the PLLs, waiting for their lock, 45 µs and 100 µs at most
  (DS14540, table 46); the system clock on PLL1; the HSE's clock security on (HSECSSON). Only then
  does it set its peripherals, one setting each and none for the HSI. With no clock it waits for
  HSERDY, silent (see [Bring-up](#bring-up)).
- **After Stop** it wakes on its HSI (STOPWUCK = 0, RCC_CFGR1, 11.8.5), its peripherals keeping
  their settings, and takes the suit clock again the same way before it goes on.
- **The clock lost while running:** the clock security switches the processor to its HSI by
  itself, turns off the HSE and the PLLs and raises an NMI (RM0481 Rev 5, 11.4.10). The unit
  cannot keep its line's rate on the HSI, so it falls silent and resets, waits for the clock and
  joins at the next bring-up; Mamka sees its slot empty.
- **Current:** a core at 49.152 MHz saves an estimated ~15 mA a processor against 196.608 MHz:
  DS14540's table 26 gives VOS1 down to 150 MHz only, 16.2 mA there against 21.3 mA at 200 MHz, and
  below it a straight line is assumed; for the modules and the gloves' and the socks' Staršaja ~0.30
  A in all. Mamka stays at 196.608 MHz.
- **Checked on the first board:** the suit clock at the buffers' output against a counter, the
  line at its rate, the ADS1298's CLK and the IMUs' REF at their pins.

## Interrupts

The STM32H5's NVIC has 16 levels, four bits of priority (RM0481 Rev 5, 17.1); all four bits
preempt, with no subpriorities. The suit's levels are the same on every processor, and each
processor's table is on its page ([the module and the glove](../rubaska/SOFTWARE.md#interrupts),
[Mamka](../mamka/SOFTWARE.md#interrupts)):

| level | for |
|---|---|
| 0 | the measurement's moment: the ADS1298's DRDY |
| 1 | the frame out: the read done, a slot's start |
| 2 | the lines in: Mamka's frames and the echo; on Mamka the frames in, the cycle's end and the Ethernet |
| 4 | the header's way and the sound: the SPI on Baťa's header, the SAI |
| 6 | the sensors: the I3C |
| 8 | the slow ones: the ADC, the flash, the BMS, the GPS, the fan |

- **At 0 and 1 a handler only starts a transfer or sets a register;** the work runs lower or in
  the main loop.
- **A received frame is one interrupt,** the USART's idle line once the frame has ended; the DMA
  puts the bytes into memory by itself and takes no interrupt. So **a sender leaves at least one
  character of idle between two frames,** 0.51 µs at 19.66 MBd, on every pair: two frames back to
  back would arrive as one of the wrong length and be dropped. A sending channel that ends a block
  takes one.
- **During *get ready*** every interrupt is masked (PRIMASK) and the start is polled, as above,
  the polling loop feeding the IWDG.
- **Mamka keeps no cycle of her own:** the units keep it from DRDY, and she follows the frames
  coming in, her TIM5 closing each cycle for the datagram.

## Open questions

- the two chips' reads at 19.66 MHz, 24 µs for the pair, which the ADS1298's DVDD of 3.3 V allows
  (SCLK period at least 50 ns at 2.7–3.6 V, SBAS459K, 7.6), DOUT's tDOPD of 17 ns against the half
  period's 25.4 ns and tsu(MI)'s 3.5 ns leaving ~4.9 ns for the path, read as the reads' errors at
  the board's hot end, the slots' 1 µs guards and the time a
  unit takes to build its frame after the reads, seen on the first board,
- the ADS1298: its datasheet does not say which CLK edge reads START, asking only START high for at
  least 2 tCLK and the delay from START to DRDY fixed for a data rate (SBAS459K, 9.4.1.1 and the
  multiple-device section); confirm by measurement, and every chip's first DRDY together,
- how a byte at the line's rate wakes a unit from Stop: an edge on RX through the EXTI, or the
  USART's kernel clock on the HSI for the sleep alone, which the wake-up from Stop needs
  (RM0481 Rev 5, 11.4.9 and 56.5.22); tried on the first board,
- whether a unit's number is split into a line and a unit on it,
- the contact points: how well the model learns them, tried on recordings,
- a cycle's time to Baťa over the Ethernet, Linux's part with it, measured on the first ROCK (see
  [Mamka](../mamka/SOFTWARE.md#the-ethernet-to-baťa)),
- the first *start* on the eight senders: the head's and the trunk's first DRDY against a limb's, on
  a scope.

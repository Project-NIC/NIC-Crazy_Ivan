<div align="center">

# Mamka: software

**What the processor does: the Ethernet to Baťa, the registers, the clocks and the firmware.**

↑ [Mamka](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

The processor is in C with no operating system, like every unit; Baťa's software is under
[Baťa](../bata/SOFTWARE.md). She bridges all eight lines to Baťa over Ethernet, as
[Porjadok](../porjadok/SOFTWARE.md#into-baťa) describes, and runs the household. Her pins are
under [hardware](HARDWARE.md#what-is-on-it). What travels, the frames, their commands and the
registers, is under [Porjadok](../porjadok/SOFTWARE.md).

**Every flow has a way of its own:** the suit's data on the Ethernet, a second way on the SPI of
Baťa's header, the sound on the I2S. A firmware update, a button or the sound never stands in
another flow's way.

## The Ethernet to Baťa

The processor's MAC on RMII to a LAN8742A, 100 Mbit/s full duplex, on a short UTP to Baťa's port J6
(see [Baťa](../bata/HARDWARE.md#which-computer)). **UDP over IPv4,** on fixed addresses with no
DHCP, one datagram a cycle up, his datagrams down; the layout is
[Porjadok](../porjadok/SOFTWARE.md#into-baťa)'s.

- **The addresses:** Mamka 172.31.255.2, Baťa's port to her 172.31.255.1, a network
  172.31.255.0/30 of their own, from the private addresses (RFC 1918, 3); should a wider network
  on Baťa's other port hold it, the longest prefix decides the route and her /30 stays hers.
- **The port:** 61000 on both ends, from the range IANA never assigns (RFC 6335, 6) and above the
  ports Linux gives its own sockets, 32768–60999 by default (`ip_local_port_range`).
- **Her MAC:** 02:00:00:00:00:02, locally administered (bit 1 of its first byte set), the cable
  having two ends only; she answers ARP, so Baťa needs no entry of his own for her.

- **A cycle** is closed by TIM5 once slot 4's frame is due on every line: each frame checked by its
  CRC as it came and put in its place by the table's order, 60 B for a module, the glove and the
  sock, a bad or a missing one leaving its place zeros, then seven places of 34 B for the
  diagnostics, the answers and her own frames, behind a header of 8 B — 1 446 B fully populated, one
  datagram under the 1 472 B a frame holds; ~23 Mbit/s on the wire, at 3 840 SPS ~46.
- **Its time:** the datagram leaves as the cycle closes, ~121 µs on the wire, against the 227 µs
  of the SPI at 37.5 MHz it replaces; the rest is Linux's (see
  [Baťa](../bata/SOFTWARE.md#latency)).
- **The ring:** 1 MB of SRAM in cycles of ~1.45 kB holds ~725 cycles, ~0.38 s, so a cycle Baťa
  missed can be asked for again by its number (*send cycles again*, 0x13); when the ring fills, the
  oldest goes, and the jump in the frames' numbers shows it.
- **Down:** Baťa's datagrams carry the frames for the lines, for her own unit, 0x41, and the
  firmware's frames. She puts a frame down the sender of its unit's line, the line she learned
  from the *assign* the unit took, a frame for every unit down every line, at the next free
  moment, each as it came but *assign*: that one she sends down the line its UID answered
  *discover* on, with the slot she deals there written in (see
  [Porjadok](../porjadok/SOFTWARE.md#bring-up)). She builds none but the heartbeat and
  *discover*, whose answers she passes up with their line written in, then event 3.
- **The link:** its state from the PHY over MDIO; a link lost is an event, the cycles meanwhile in
  the ring.

## The SPI on Baťa's header

SPI4 is the slave of the ROCK 5T's SPI1_M1 on the flat cable, mode 0 (CPOL 0, CPHA 0), MSB first,
8-bit words, NSS low for a transfer, **at ~10 MHz** (see
[hardware](HARDWARE.md#on-baťas-header)). It carries the same frames as the Ethernet, in the
service mode: a second way straight to her and a firmware's update when the Ethernet cannot.
"Data ready" (PB1, header pin 36) stays high while she has anything for him on it.

## The first *start*

The first *start* for the whole system Baťa sends once every unit has answered *get ready*. TIM12
counts the suit clock (PSC = 19); its TRGO at a tick T triggers the eight lines' sending GPDMA
channels, each holding the *start* frame, so the frame leaves on all eight lines together, the
channels' starts apart, within what the start allows (see
[Porjadok](../porjadok/SOFTWARE.md#starting-a-measurement)); TIM12_TRGO is a hardware trigger of
both GPDMAs, trigger 36, which each channel picks in its own CTR2.TRIGSEL (ST's LL driver,
`stm32h5xx_ll_dma.h`), so all eight take it. No wire and no second processor take
part. Later *stop* and *start* only mark the cycle.

## The header's ways, switched on by use

Every way on the header stays off, its pins high-impedance and no DMA channel armed, until it is
used: an SPI's channels are armed when its NSS first falls, caught on its pin's interrupt, and stay
so; the I2S and UART8 come on when Baťa asks for them over the Ethernet, in her settings table.
Nothing waits on a timer or tries again: a computer that starts later than she does finds the ways
as she left them, and a way nobody uses costs nothing. The bits that switch the I2S and UART8 get
their places in her registers when those are next shown and agreed.

## Mamka's own registers

Mamka is one unit, **0x41**, with a chip 0x00 of her own: no new kinds, the reads and the writes as
for any unit (see [Porjadok](../porjadok/SOFTWARE.md#the-commands)), the answer to a write its
result, and what comes by itself an answer to a read sent unasked. The address 0x21 is free.

| 0x41, chip 0x00, registers | what | |
|---|---|---|
| 0x00–0x01 | the firmware's version | read |
| 0x02 | the state: bit 0 the firmware on trial, 1 the last update failed, 2 the Ethernet's link up | read |
| 0x03–0x04 | the power (u16): bits 0–7 the eight branches' PG, 8 the 6 V's, 9 the 4 V's; 11 the branches' EN (all, or none), 12 the 6 V's, 13 the 4 V's | read |
| 0x05–0x06 | the fan, rpm | read |
| 0x07–0x08 | her temperature, 0.1 °C | read |
| 0x09 | the last reset's cause, as a unit's (see [Porjadok](../porjadok/SOFTWARE.md#watchdogs)) | read |
| 0x0A–0x0B | the ring's fill, in cycles | read |
| 0x10 | the power's command: 1 the suit shut down in order and the BMS shut down (see [on and off](HARDWARE.md#on-and-off)), 2 *discover* alone, for a unit that lost its number, as after its firmware's update: nothing powered off, every unit that holds a number silent, event 3 at its end; in the service mode only, refused (4) in the active mode, 3 the branches, the 6 V and the 4 V off and on again in the order of the start, every unit starting again in the service mode, and then the lines brought up (see [Porjadok](../porjadok/SOFTWARE.md#bring-up)), 4 Baťa halted by [Storož](../bata/SOFTWARE.md#storož): she notes it — the headband, on Baťa's USB, tells the wearer "unit disconnected" by itself when he falls silent, 5 Baťa running again, 6 the suit on: the 4 V, the 6 V and the branches raised in the order of the start and the lines brought up as for 3; with the suit on already, the same as 3 | write |
| 0x11 | Storož's reason, 1–11 | write |
| 0x12 | the fan's duty, % | write |
| 0x13 | the pack's voltage, in 0.1 V, under which she shuts the computers down in order, as command 1; 0 never; the BMS cuts at 10 V below it | write |
| 0x40… | her table, as for every unit | read |
| 0x80… | the firmware, as for every unit | |
| 0xC0–0xC5 | an event: what (u8), which (u8), the cycle's number (u32) | unasked |
| 0xD0–0xDB | the GPS, sent at a fix: the latitude and longitude (2 × i32, 10⁻⁷ °), the height (i16, m), the fix's quality (u8), the satellites (u8) | unasked |
| 0xE0–0xE7 | the UTC label, sent at every PPS: the suit's cycle (u32) at which a UTC second began, and that second (u32, Unix time) | unasked |

| event, what | which |
|---|---|
| 1 a button pressed, 2 released, of a simple headband should one sit on line 8 | the button, 0–15 |
| 3 *discover*'s second round closed on every line (see [Porjadok](../porjadok/SOFTWARE.md#bring-up)) | how many different units answered |
| 4 a BMS alarm that was not on at her reading before, one event an alarm; those on already are in her chip 0x04, for whoever starts later | the alarm's bit |
| 5 the power's command 1, 3 or 6 taken, sent before she carries it out: the cycles stop until measuring starts again, so Baťa tells them from cycles lost; at 1 Storož then switches the computers off (see [Storož](../bata/SOFTWARE.md#storož)) | the command |
| 6 measuring started: the first *start* or a later one, sent as it goes down the lines, the cycle its first (see [Porjadok](../porjadok/SOFTWARE.md#starting-a-measurement)) | 0 |
| 7 measuring stopped: *stop*, the cycle the one from which the data no longer count; the cycles stop | 0 |
| 8 the processor reset while the suit ran: the computers kept up, the lines raised again (see [on and off](HARDWARE.md#on-and-off)) | the reset's cause, as at 0x09 |
| 9 the Ethernet's link lost, 10 back | 0 |
| 11 a line's branch tripped while the suit ran, its PG fallen | the line, 1–8 |
| 12 the pack's voltage under the threshold in register 0x13: Storož switches the computers off, as at 5 with 1 | 0 |

- **The BMS is her chip 0x04,** from register 0x00, read only: its live block as she last read it,
  once a second (see [the battery](#the-battery)): the cells (4 × u16, mV), the pack (u16, mV), the
  current (i16, mA), three temperatures (3 × i16, 0.1 °C), the alarms (u32), the state of charge
  (u8, %), the remaining capacity (u16, mAh); 25 B, one read; all zeros until her first reading.
- **Her boot log is her chip 0x05,** registers 0xC0–0xFF, read as a sensing unit's (see
  [the boot log](#the-boot-log)).
- A unit gone shows as zeros in its place, the ring overflowed as a jump in the frames' numbers.

## Baťa and the suit's clock

Baťa takes no outside clock: the RK3588 runs from its own 24 MHz crystal (`xin24m` in its device
tree). That need not matter:

- The samples are taken in the units on the suit's clock; Baťa need not share it, and the
  Ethernet carries them with their cycle's number.
- The RK3588's I2S can run as a slave and take BCLK from outside, through an overlay of our own
  with a dummy codec as the clock master (Radxa's I2S2-M1 overlay with a dummy codec is the
  starting point). With her SAI as the I2S master, sound on the I2S runs from the suit's clock, in
  the standard format of 48 kHz, 16 bits, stereo, and Baťa needs no conversion of the sample rate.

## The battery

The BMS of the battery sits in the same backpack and talks over RS485. The processor reads it
on UART9 through the CA-IS3092W, an isolated half-duplex driver (see [hardware](HARDWARE.md)):
the cells' voltages, the current, the temperatures and the state of charge (see
[Babuška](../babuska/HARDWARE.md#the-bms)). JK's BMS speak their RS485 Modbus protocol (V1.1,
115 200 Bd, 8N1, its section 1), so this is Modbus RTU.

- **The BMS as a slave:** its address on its switches is 1 to 15. Address 0x00 would make it a
  Modbus master that polls other packs.
- **Protocol 001** in JK's app: JK BMS RS485 Modbus at 115 200 Bd; 013 is the same at
  9 600 Bd. It knows only function 0x03 (read) and 0x10 (write multiple registers).
- **Registers:** JK numbers each one as a base plus the field's byte offset: the settings from
  0x1000, the live data from 0x1200, the device from 0x1400, the commands from 0x1600 (JK BMS
  RS485 Modbus general protocol V1.0 and V1.1).
- **About once a second** the processor reads the live block from 0x1200 in one request and
  takes the fields by their offsets: the cells from 0x1200 (mV), the pack 0x1290 (mV), the
  current 0x1298 (mA, signed), the temperatures 0x129C and 0x129E and the MOSFETs' 0x128A
  (0.1 °C), the alarms 0x12A0 (32 bits, one each: over- and under-voltage, over-current, short
  circuit, temperatures, the MOSFETs), the state of charge in 0x12A6 and the remaining capacity
  0x12A8 (mAh). At 115 200 Bd the ~0.18 kB take ~16 ms.
- **A 32-bit value comes high word first,** a register's high byte first within it: the protocol's
  own example writes 149 000 mA, 0x00024608, to 0x1038 as `00 02 46 08` (V1.1, its examples of the
  settings), and a working configuration of syssi's `esphome-jk-bms` (its Modbus example) reads it
  so.

She keeps what she read as her chip 0x04 (see [her registers](#mamkas-own-registers)), which
Baťa reads over [the Ethernet](#the-ethernet-to-baťa). Baťa tells the wearer of a low battery, by
voice or vibration through the headband, and at the BMS's 0 %, the pack's 20 % (see
[Babuška](../babuska/HARDWARE.md#the-battery)), shuts the suit down in order (see
[Storož](../bata/SOFTWARE.md#storož)).

## Memory

The STM32H5F4ZJT6 has 1 536 KB of contiguous SRAM, 384 KB of it with ECC, and 4 KB of backup SRAM
(DS14972 Rev 1, its features), two GPDMAs of twelve channels and the Ethernet's own DMA on the bus.

- **The bus is no limit.** She moves ~1.45 kB every 521 µs, ~2.8 MB/s in from the lines and as much
  out over the Ethernet, the eight lines together at most ~16 MB/s for the first half of a cycle,
  well under the bus's capacity at 197 MHz.
- **The reserve for Baťa.** Linux is not real time; the ring of 1 MB holds ~0.38 s of cycles (see
  [the Ethernet](#the-ethernet-to-baťa)) and leaves ~0.5 MB for the rest.
- **The rest is small:** the lines' receive buffers, a cycle's 1 024 B each at 19.66 Mbaud, the
  Ethernet's descriptors and buffers, the SAI's buffers.
- **While firmware goes down the lines** nothing is measured; she passes the blocks on and holds no
  image.

## Clocks

By the suit's clock tree (see [Porjadok](../porjadok/SOFTWARE.md#the-clock-tree)); the voltage
scale and the flash's wait states from the H5F's reference manual (see [firmware](#firmware)):

| what | setting |
|---|---|
| lines 1–8, 19 660 800 Bd | the lines' setting: OVER8 = 1, BRR = 0x0012; each line's U(S)ART receives and sends, its DE raised by the U(S)ART itself (DEM, its timing in DEAT and DEDT); USART11, the reserve, the same |
| SAI1, the I2S to Baťa | PLL1Q ÷ 32: 12.288 MHz; the SAI's ÷ 4 to a bit clock of 3.072 MHz |
| SPI4, the slave on the header | a slave in the Motorola mode shifts on Baťa's SCK, ~10 MHz |
| the Ethernet | the 50 MHz reference from the LAN8742A on REF_CLK |
| UART9 to the BMS | the APB clock, 16×, BRR = 1 707: 196.608 MHz ÷ 1 707 = 115 178 Bd, 0.02 % off |
| LPUART1 to the GPS | the APB3 clock ÷ 8, BRR = 0xA0000: 9 600 Bd, as before |
| TIM12, the first *start* | PSC = 19: a tick of the suit clock; its TRGO at a tick T |
| TIM5, the cycle's end | PSC = 19: a tick of the suit clock; started by a cycle's first frame, it closes the cycle once slot 4's frame is due |
| TIM2, the GPS's PPS | PSC = 19: a tick of the suit clock, 101.7 ns |
| TIM4, the fan | PSC = 0, ARR = 7 863: 25.0 kHz |
| TIM3, the fan's speed | input capture |
| OTG_FS, the USB for service | the HSI48, trimmed by the CRS on the PC's SOF |

She raises the lines' clock drivers' DE with the lines, on PG7 and PB7, lines 1–4 and lines 5–8, and
lowers them while they are off or asleep; a line's data driver's DE only while she sends to it,
raised by its U(S)ART, every line's for a broadcast (see [hardware](HARDWARE.md#clock) and
[lines](HARDWARE.md#lines)).

## DMA

By the suit's rules (see [Porjadok](../porjadok/SOFTWARE.md#the-gpdma)); the request numbers from
the H5F's reference manual. **24 of 24 channels:**

| channel | what | priority | how |
|---|---|---|---|
| GPDMA1 0–7 | the eight lines' RX: USART3, USART6, UART4, UART5, USART2, USART10, UART7, UART12 | 3 | circular, into the receive buffers |
| GPDMA2 0–7 | the eight lines' TX, the same U(S)ARTs: the frames down, the first *start* on TIM12's TRGO | 3 | one block a frame |
| GPDMA1 8, 9 | SAI1 block A, the master, transmitting, and block B, synchronous, receiving: the sound both ways | 2 | circular |
| GPDMA1 10, 11 | SPI4 RX and TX: the header's way, both directions | 3 | a block a transfer |
| GPDMA2 8–11 | SPI1 and SPI2, RX and TX: the header's other two SPIs, wired, not used | 3 | a block a transfer |

The Ethernet's MAC has a DMA of its own and takes no GPDMA channel. None is free. The slow UARTs, to
the BMS and the GPS, and the reserve take no channel: their FIFO and an interrupt are enough. The
places are laid by the core.

## Interrupts

By the suit's levels (see [Porjadok](../porjadok/SOFTWARE.md#interrupts)); the vectors' numbers
from the H5F's reference manual.

| level | interrupt | what it does |
|---|---|---|
| 2 | the eight lines' U(S)ARTs | a frame in, on the idle line; a cycle's first frame starts TIM5 |
| 2 | TIM5 | the cycle's end: its places laid, the datagram handed to the Ethernet; once a second the heartbeat with its number sent down (see [Porjadok](../porjadok/SOFTWARE.md#the-modes)) |
| 2 | ETH | a datagram from Baťa; a send done |
| 4 | SPI4 | a transfer on the header's way: the next one made ready |
| 4 | GPDMA1 channels 8 and 9 | the sound's halves, both ways |
| 8 | UART9, LPUART1, TIM2, TIM3, ADC1, FLASH | the BMS, the GPS and its PPS, the fan's speed, her temperature, the update |

The first *start* takes no interrupt: TIM12's TRGO starts the eight senders' DMA (see
[the first *start*](#the-first-start)).

## The core's load

The suit's 20 units, however its pieces are spread over the eight lines, 20 frames of data a
cycle: estimates, the cost of a frame in her core measured on the
first board.

| | 1 920 SPS, 520.8 µs | 3 840 SPS, 260.4 µs |
|---|---|---|
| a cycle, lean: ~300 core cycles a frame | 36 µs, 7 % | 14 % |
| a cycle, pessimistic: ~1 000 a frame | 117 µs, 22 % | 45 % |
| the diagnostics' cycle, a frame of 34 B more a unit, lean / pessimistic | 12 % / 38 % | 23 % / 76 % |

- **Each slot's burst,** a frame at once on every line that has a unit in that slot, at most eight,
  takes 12–41 µs against the 65.1 µs to the next slot.
- **The bound,** all eight lines of four units, 32: 34 % of a cycle pessimistic at 1 920 SPS, and a
  pessimistic diagnostics' cycle past its cycle at 3 840; the suit has no such count.
- **One datagram:** the 20 units' places fit the 1 472 B of an Ethernet frame (see
  [Porjadok](../porjadok/SOFTWARE.md#into-baťa)).

## Firmware

- **Booting:** she starts by herself from her own flash, with BOOT0 pulled low on the board; Baťa
  takes no part in it.
- **The silicon:** revisions A and Z (REV_ID 0x1000 and 0x1001, ES0639 Rev 1). No flash erratum
  in VOS1, as the H56x's ES0565 has, so she runs at 196.608 MHz in VOS1 (up to 200 MHz, DS14972
  Rev 1, table 20), the flash's wait states from RM0517. The first flash erase or program after
  power-on freezes the core for ~240 µs (ES0639, 2.2.10), which the service mode does not mind;
  VDDCORE stands up to 40 mV high, a little more current (2.2.11). Nothing in ES0639 touches the
  Ethernet, the GPDMA, the SAI or the U(S)ARTs as she uses them (2.13: auto baud rate and ONEBIT,
  neither used).
- **Updates:** the way is one for the whole suit, under
  [Porjadok](../porjadok/SOFTWARE.md#updating-firmware): *begin*, the blocks of 512 B into the other
  bank, the missing ones again by the map's windows, sixteen at most, the CRC-32 checked, SWAP_BANK,
  and the confirm within 30 s, written by Mamka once Baťa has tried the new version, or the unit
  swaps back by itself. Here the two banks are 2 MB each (4 MB in two banks, read while write,
  DS14972); her image comes over the Ethernet, or the header's SPI should the Ethernet fail; the
  kind 6, chip 0x00 of 0x41. Her restart on SWAP_BANK leaves her own supply and the computers up, so
  the confirm can come; her lines fall and rise again (see [on and off](HARDWARE.md#on-and-off)).
- **The units' firmware** goes down the lines in the service mode, in the firmware's frames, all
  eight lines from her, out of the Ethernet's way down: a module's 128 KB in ~1 s, all lines at
  once, the flash's write setting the pace. She does not look inside; Baťa drives the update and
  reads the answers.
- **A hang** without an update is the independent watchdog's: it restarts the processor, which
  watches herself as every unit does (see [Porjadok](../porjadok/SOFTWARE.md#watchdogs)). She writes
  a backup register at every change of the power's state, running or stopping; on any reset she
  reads it first: running, she raises the lines again in order and sends event 8 with the cause;
  stopping, she finishes the stop and writes the BMS its *Shutdown*; empty, she waits for Baťa. She
  leaves the Ethernet's PHY as it is when it answers with its link up, no pin of hers resetting it,
  so the link need not be made anew and she speaks again within milliseconds, under the 3 s after
  which Storož would halt the suit.
- **The programmer's connector** takes a programmer on the bench, should the update itself ever go
  wrong. It costs no header pin, so nothing on the header resets her.
- **The USB** (OTG_FS, 12 Mbit/s) is for service only, from a PC without Baťa: her settings and
  her firmware. The suit's ~23 Mbit/s do not fit it and stay on the Ethernet.

## The boot log

Mamka keeps **a record of each of her last 64 starts,** NIC-SDK's record of 64 B and its line of
text, as every sensing unit does (see [Porjadok](../porjadok/SOFTWARE.md#the-boot-log)); here are
her own names and what differs. A start is a reset of her processor — the pack switched on, the
watchdog, a fault, her own update; the suit's lines going off and on at Baťa's word are none.

| the record's field | Mamka's |
|---|---|
| the reset's flags | RCC_RSR's PINRSTF, BORRSTF, SFTRSTF, IWDGRSTF, WWDGRSTF and LPWRRSTF, bits 26–31 (ST's `stm32h5f4xx.h`), as bits 0–5: `pin`, `bor`, `soft`, `iwdg`, `wwdg`, `low_power`, a sensing unit's names |
| the firmware | her registers 0x00–0x01, the two bytes and 0 |
| the image | `confirmed`, or `first_run` while on trial (see [firmware](#firmware)) |
| the UTC | the second the GPS first gave in the run; none where it had no fix |
| the cell | the pack's voltage in mV, from the BMS's first block |
| the steps | four of the twelve, below, each with its time in ms and its result |
| her own two bytes | `units`, how many units answered the run's last *discover*, event 3's count; `tasks`, the watchdog's tasks due and not done at the last feed, a bit a task |
| the end | `command`, the suit shut down in order at the power's command 1; `cell`, shut down at the pack's threshold (register 0x13); `watchdog`; `fault`, with its kind and the PC as a sensing unit's; `restart`, her update's SWAP_BANK or a reset asked; `unknown`, the pack switched off under her: the button held, or the BMS's own cut |
| the run's length | in seconds |

- **Not filled,** and so absent from the line: the power chip's cause, the errno, the commit and the
  temperature.
- **Her steps:** `clock`, the suit clock on OSC_IN and the PLL locked; `lines`, taken only where her
  backup register says the suit was running: the 4 V, the 6 V and the branches raised again in
  order, each PG up (see [on and off](HARDWARE.md#on-and-off)), else it stays not reached; `phy`,
  the LAN8742A's ID read; `bms`, the BMS's first block on UART9. A step that fails is written with
  its result and she goes on, so Baťa reads which.
- **Two starts as Baťa shows them,** the pack switched on, and before it a run that began with the
  watchdog's reset while the suit ran and was stopped in order, each one line, broken here to fit
  the page:

```log
start=212 reset=pin+bor fw=1.0.0 image=confirmed cell=13200mV
  steps=clock:1,lines:-,phy:1,bms:17
  took=20ms
start=211 reset=pin+iwdg fw=1.0.0 image=confirmed utc=2026-12-09T10:00:00Z cell=13300mV
  steps=clock:1,lines:41,phy:1,bms:17
  took=60ms end=command units=20 tasks=0 ran=5400s
```

- **In the flash** as a sensing unit's start, 64 B with each half-word written once, a step's word
  as the step is done. Hers differs in three places: the pack's voltage is written after the step
  `bms`; the UTC's place and her own two bytes' stay erased at the start and are written with the
  run's part; and **at a stop in order she writes the run's part herself,** before the BMS's
  *Shutdown*, so that record is whole without the next start. After a reset the next start writes it
  from her note in the backup registers, as a unit's; the pack switched off under her leaves no
  note, and the record says the end and the length are not known. The pack's voltage and the UTC
  never written she gives as 0, not known, as a start's whole time. **While the suit measures she
  writes nothing to the flash.**
- **Where it lives:** two sectors of the flash's high-cycle data area, 192 KB of it on the STM32H5F4
  (ST's `stm32h5f4xx.h`), 6 KB a sector by the same reading as a sensing unit's (the area's start a
  field of four bits a bank, sixteen sectors a bank), 96 records a sector, the other erased when one
  fills, so the last 64 are always there. **Open,** as a sensing unit's: whether an update's bank
  erase or SWAP_BANK touches the area, and how a half-word cut by the power reads back (RM0517).
- **Read on her chip 0x05,** her chip 0x00's 0xC0–0xFF being her events: one byte written to 0xC0
  says which record, 0 the newest, to 63; 0xC0–0xFF then read as its 64 B in three reads, as a
  sensing unit's. Baťa reads her two newest at the bring-up with the units', and the map prints
  them; her names and what her start and her end put in a record are in `ci.stp`
  ([software](../software/protocol/README.md)).

## Open questions

- the cost of a frame in her core, measured on the first board (see [the core's
  load](#the-cores-load)),
- the ring's size against Baťa's real gaps, measured under load,
- RM0517, the H5F's reference manual: the GPDMA's request numbers, the vectors, the flash's wait
  states; for the boot log, whether a bank's erase or SWAP_BANK touches the high-cycle data area
  and how a half-word cut by the power reads back,
- the I2S slave with a dummy codec, tried on the board,
- the first *start* on the eight senders at once, tried: lines 1 and 5's first DRDY on a scope,
- the SPI on the flat cable at ~10 MHz, tried,
- the BMS's SOC registers, and how long it keeps an alarm's bit up after the cause has gone, on a
  sample,
- the value of register 0x13, the pack's voltage at which she has the computers shut down: under the
  pack's at the BMS's 0 % with the suit's full draw and above the BMS's 10 V, from a sample's
  discharge; no program of Baťa's writes it yet,
- what she shows on the USB: her bootloader's DFU alone, or a small web page of her settings as a
  USB network card.

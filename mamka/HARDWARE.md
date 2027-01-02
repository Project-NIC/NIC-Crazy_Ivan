<div align="center">

# Mamka: hardware

**The board: the processor's pins, the Ethernet, the lines, the clock and the suit's power.**

↑ [Mamka](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## What is on it

| part | package | count | what it does |
|---|---|---|---|
| STM32H5F4ZJT6 | LQFP144, 20 × 20 mm | 1 | the processor: every line, the Ethernet to Baťa, the sound, the battery and the power |
| JST SM08B-GHS-TB(LF)(SN), JLCPCB C265111 | GH, 8 pins, 1.25 mm | 1 | the programmer's connector, see [below](#the-programmers-connector) |
| USB-C receptacle, USB 2.0 only | | 1 | the service way from a PC: her settings and her firmware without Baťa; CC1 and CC2 each 5.1 kΩ to ground, so the PC takes her as a device; VBUS feeds nothing |
| ST USBLC6-2SC6 | SOT-23-6 | 1 | the USB's ESD protection beside the receptacle |
| SCTF SX7M9.8304M20F30TNN | 7.0 × 5.0 mm | 1 | the suit's clock, 9.8304 MHz: a quartz oscillator, CMOS, 1.62–3.63 V, 10 mA at most, duty 45–55 %, edges ≤ 5 ns, ±20 ppm at 25 °C, ±30 ppm over −40…+85 °C, ±3 ppm the first year (SCTF's sheet, revision 05/12/2026); pin 1 its tri-state, on at 1 or open, tied to its 3.3 V; 0.1 µF at its VDD; JLCPCB C21547509, the cheapest. For whoever wants ±20 ppm in all: SiTime's SiT8008 MEMS oscillator in the same 7.0 × 5.0 mm, pins alike: SiT8008BI-81-33N-9.830400Y, a reel of 1 000, or in bulk without the Y (8 the 7.0 × 5.0 mm, 1 ±20 ppm in all, N pin 1 without function at any level or open; SiTime's SiT8008B sheet 1.08, tables 1 and 2, the ordering information) |
| SN74LVC126A | quad buffer, 14 pins | 3 | the suit clock from the oscillator to the processor's OSC_IN and the eight lines' clock drivers, three spare gates |
| THVD1452 | VSSOP-10 | 8 | a line's data: drives the pair to the units only while Mamka sends, its DE a pin of its own, and receives the return pair; each line its own U(S)ART, its TX and the U(S)ART's own DE |
| THVD1450 | SOIC-8, VSSOP-8 or VSON-8 | 8 | drive the lines' clock, their DE on one pin for lines 1–4 and one for lines 5–8 |
| Microchip LAN8742A | QFN-24, 4 × 4 mm | 1 | the Ethernet's PHY, 10/100 Mbit/s on RMII, its 25 MHz crystal beside it, the 50 MHz reference to the processor's REF_CLK, chosen by nINTSEL (LED2) pulled to ground, which gives up its nINT (DS00001989, 3.7.4) |
| RJ45 with magnetics inside | | 1 | the Ethernet to Baťa's port, a short UTP inside Mrazík (see [construction](CONSTRUCTION.md#the-stack)) |
| Chipanalog CA-IS3092W | SOIC-16, wide | 1 | the BMS's RS-485, half-duplex, isolated with its own DC/DC (5 kVrms, 500 kbps): JK switches the pack's negative side (P− and B−, the JK-B1A8S10P specification V19.3.1, 6.2), so with its MOSFETs open Mamka's ground stands up to the pack's 14.6 V off the BMS's; its SEL on the isolated ground for 3.3 V, VCC and VISO each 100 nF and at least 10 µF (CA-IS309x Version 1.11, table 6-1); A and B to the BMS's P6 (A1254WF-4A) pins 3 RS485_A and 4 RS485_B, the isolated ground to its P2 pin 3 GND, P6 having none (JK-B1A8S10P product specification V19.3.1, the interfaces' table); JLCPCB C2890051 |
| TI LM62460, LM62460RPHR | VQFN-HR 16, 4.5 × 3.5 mm | 1 | the 4 V for all eight lines, 6 A for their ~2.3 A at worst: Terem's part, its FB on a divider for 4.24 V, the shared π filter's drop made up (SNVSBZ4A) |
| TPS259474LRPWR | QFN-10, 2 × 2 mm | 8 | a line's branch behind the 4 V: a circuit breaker with its limit set by a resistor, EN and PG to the processor (SLVSFC9C) |
| LMR43610MB3RPER | VQFN-HR, 2 × 2 mm | 3 | Mamka's own 3.3 V, 1 A; 6 V for the suit; 5 V for the fan |
| the converters' inductors | | 4 | the LM62460's 0.68 µH saturating at 12.6 A or more, as Terem's (SNVSBZ4A); the LMR43610s' SWPA6045S100MT, 10 µH, 6 × 6 × 4.5 mm |
| π filters | | — | behind the 4 V and the 6 V, two chokes and two beads each, sized for their current; beads behind each line's branch and the processor's; chosen when she is drawn |
| EEHZA1H470P | SMD 8 × 10.2 mm | 2 | the bulk on the battery input: 47 µF 50 V hybrid polymer, the house part |
| 2 × 15 box header, IDC | 2.54 mm grid | 1 | a cable to the computer's header, made for it: her 24 signals and 6 grounds (see [On Baťa's header](#on-baťas-header)) |
| the lines' connectors, a 2 × 5 IDC box header the candidate | 2.54 mm grid | 9 | one per line, for the harness to the shell: three pairs and the supply; one for Terem's flat cable; chosen when she is drawn |
| Noctua NF-A4x10 5V PWM | 40 × 40 × 10 mm | 1 | the backpack's fan: 4 wires, 5 V, 0.07 A, its own driver inside |
| 4-pin PC fan header | 2.54 mm grid | 1 | the fan's +5 V, ground, PWM in and speed out |
| Amass XT60 | | 1 | the battery in, from the pack's 2.5 mm² wire (see [Babuška](../babuska/HARDWARE.md#power-variants)) |
| fuse, 5 × 20 mm, and its holder | Schurter OGN-SMD with the 0853 cover | 1 | on the battery input, before everything on the board: fast-acting, ceramic, sand-filled, as the pack's; its value from the measured starts (see [Babuška](../babuska/HARDWARE.md#power-variants)) |
| Amass XT30 | | 0–1 | the battery out to Terem, behind the fuse, when Terem is fitted (see [Terem](../terem/HARDWARE.md#the-converters)) |
| TPS259474LRPWR | QFN-10, 2 × 2 mm | 1–2 | the eFuse for each ROCK 5T, Baťa's and Borovičok's if he is fitted: the battery to its DC jack, a circuit breaker, a soft start, under- and overvoltage lockouts, EN and PG, reverse current blocked (SLVSFC9C) |
| a fuse of 10 A in an SMD holder | | 1–2 | before each computer's eFuse: a piece of wire that burns whatever happens |
| DC cable with a 5.5 × 2.1 mm plug | | 1–2 | from each eFuse to its ROCK's jack |

The STM32H5F4ZJT6 (datasheet DS14972 Rev 1) in LQFP144 has 112 I/Os, 1.5 MB of SRAM, 4 MB of
flash, two GPDMA controllers of twelve channels each (section 3.16), an Ethernet MAC with its own
DMA, six USARTs, six UARTs and an LPUART reaching 20 Mbaud by DMA, up to six SPIs and two SAIs
(table 2); the T6 is its LDO version, −40 to 85 °C (chapter 7). One processor holds all eight
lines: **each line has a U(S)ART of its own,** its RX, its TX and the U(S)ART's own DE, so a line
needs no pin switched by the firmware; the Ethernet carries the whole suit's data to Baťa, ~1.45 kB
a cycle, ~23 Mbit/s of its 100. Line 8 is a reserve: its driver, its branch and its connector stay.

**The processor's pins**

| what | pins | where |
|---|---|---|
| the suit clock in | 1 | PH0-OSC_IN (23), the HSE in bypass, from the clock buffer |
| lines 1–8 | 24 | at 19.66 Mbaud, each its RX, its TX into its THVD1452 and its DE from the U(S)ART: 1 USART3 (AF7) RX PD9, TX PD8, DE PD12; 2 USART6 (AF7) RX PC7, TX PC6, DE PG8; 3 UART4 (AF8) RX PC11, TX PC10, DE PA15; 4 UART5 (AF8) RX PD2, TX PC12, DE PC8; 5 USART2 (AF7) RX PD6, TX PD5, DE PD4; 6 USART10 (AF6) RX PG9, TX PG12, DE PG14; 7 UART7 (AF7) RX PF6, TX PF7, DE PF8; 8 UART12 (AF6) RX PE9, TX PE10, DE PE7 |
| a U(S)ART in reserve | 3 | USART11 (AF7): RX PF4, TX PF3, DE PG11 |
| EN and PG of the eight branches | 16 | plain GPIOs beside each line's pins: 1 PD10, PD11; 2 PC9, PA8; 3 PD0, PD3; 4 PD1, PG15; 5 PG10, PB5; 6 PG13, PB6; 7 PF9, PF5; 8 PE8, PG1; every EN with 100 kΩ to ground (see [on and off](#on-and-off)) |
| the lines' clock drivers' DE | 2 | PG7 for lines 1–4, PB7 for lines 5–8 |
| EN and PG of the 4 V and of the 6 V | 4 | 4 V: EN PH1, PG PF10; 6 V: EN PF2, PG PF1 |
| the Ethernet's RMII to the LAN8742A | 9 | AF11: REF_CLK on PA1, MDIO on PA2, MDC on PC1, CRS_DV on PA7, RXD0 on PC4, RXD1 on PC5, TX_EN on PA5, TXD0 on PB12, TXD1 on PB15 |
| the SAI to Baťa, as the I2S master | 4 | SAI1 (AF6): SD_B on PE3, FS_A on PE4, SCK_A on PE5, SD_A on PE6; block A the master and transmitting, SD_A to header pin 38 (I2S2_SDI_M1); block B synchronous to it and receiving, SD_B from pin 40 (I2S2_SDO_M1) |
| the SPI to Baťa, as the slave | 4 | SPI4 (AF5): NSS on PE11, SCK on PE12, MISO on PE13, MOSI on PE14 — on the flat cable, a way straight to her and a firmware's update |
| the header's two other SPIs, as slaves | 8 | kept on the flat cable, not used: SPI1 (AF5) to SPI0_M2, SCK PB3, MISO PA6, MOSI PD7, NSS PA4; SPI2 (AF5) to SPI3_M0, SCK PB10, MISO PC2, MOSI PC3, NSS PA3 (see [On Baťa's header](#on-baťas-header)) |
| a spare UART on the header | 2 | UART8 (AF8): TX on PE2 (1), RX on PE0 (141), to her connector's 24 and 25, high-impedance until her firmware is told |
| "data ready" to Baťa | 1 | PB1 |
| Baťa's 3.3 V from header pin 1 | 1 | PC0, read as "Baťa is up" |
| the BMS | 3 | UART9 (AF11) at 115 200 Bd: RX on PD14, TX on PD15, DE on PD13 from the UART, through the CA-IS3092W |
| the GPS, if fitted: UART and PPS | 0–3 | LPUART1 at 9 600 Bd (AF3): TX on PA9, RX on PA10; the PPS on PA0 into TIM2_CH1 (AF1), a 32-bit timer |
| the backpack's fan | 2 | the PWM at 25 kHz on PB8, TIM4_CH3 (AF2), open-drain on a 5 V-tolerant pin (FT); the speed on PB4 into TIM3_CH1 (AF2), pulled up to 3.3 V |
| SWD | 2 | PA13 SWDIO, PA14 SWCLK, on [the programmer's connector](#the-programmers-connector) |
| the USB for service | 2 | OTG_FS at 12 Mbit/s: DM on PA11, DP on PA12 (pins 103 and 104); its 48 MHz from the HSI48, trimmed by the CRS on the PC's SOF (DS14972, 3.13), nothing from the suit's clock |
| status LED | 1 | PB0 |
| **total** | **89–92** | of 112, 20–23 free, PC13–PC15 among them |

- **Checked against DS14972 Rev 1** for the STM32H5F4ZJT6, the LDO part: every pin by table 14's
  LQFP144 column, every AF by tables 15 and 16, no pin twice; the USB's DM and DP are additional
  functions, with no AF. **PB11 is not a pin of
  this package** (pin 70 is VCAP), so TX_EN is on PA5.
- **The sides:** lines 1 and 2, the BMS, the GPS, the USB and SWD on the right; lines 3–6, the
  fan and the clock drivers' DE on the top; lines 7 and 8, the SAI, the suit clock and the 4 V's
  and 6 V's EN and PG on the left; the RMII, the SPIs and Baťa's pins on the bottom and the left.
  Each line's RX, TX and DE lie together, its EN and PG beside them where a pin was left.
- **A second life for the header's wires,** by firmware alone, the connector the same: SPI4's SCK
  and MISO (PE12, PE13) carry FDCAN3's TX and RX as well, and SPI1's and SPI2's SCK (PB3, PB10)
  I2C2's or I3C2's SDA and SCL; the I2S's pins have no free bus, and no free UART shares a pin with
  an SPI or the SAI, so UART8 has two pins of its own. **Which header pin meets which pin of the
  computer the cable decides:** her box header is hers, a cable made for a computer wires it to his.
- **No DE through the firmware:** every line's driver and the BMS's take their DE from their
  U(S)ART, which raises it for a frame and drops it after, by its own timing (DEAT and DEDT).
- **PB13 and PB14 stay free:** they are FT_c pins with slow outputs (DS14972, table 67; table 14
  calls them FT_h, with UCPD1_CC1 and CC2).
- **The suit clock** comes into PH0-OSC_IN in the HSE's digital bypass: 4–50 MHz, VIH at least
  0.7 VDD (DS14972, table 40); the SN74LVC126A drives it from her 3.3 V.
- PC13 to PC15 hang on the backup domain's power switch and stay free.
- **The USB Type-C dead-battery behaviour** is on after reset and may pull CC1 and CC2 down, so ST's
  HAL advises switching it off in every case (`stm32h5xx_hal_pwr_ex.c`, its note to
  HAL_PWREx_DisableUCPDDeadBattery): the firmware sets PWR_UCPDR.UCPD_DBDIS first. CC1 and CC2 are
  PB13 and PB14 (DS14972, table 14), free on her; PA9 and PC9, UCPD1_DB1 and DB2, are the GPS's TX
  and line 2's EN, which its 100 kΩ holds low, so neither minds a pull before that.
- PB8 drives the fan's PWM at 5 V: an FT pin takes at most min(VDD + 4.0 V, 6.0 V), and above 4 V
  its internal pull-up and pull-down must stay off (DS14972, table 17, notes 2 and 4). So the fan's
  5 V never stands while her 3.3 V is down: both converters start with the pack.
- VDDUSB (pin 106), the USB transceiver's supply, on her 3.3 V (3.0–3.6 V, DS14972).
- The slow UARTs, to the BMS and the GPS, run on interrupts with their FIFOs and no DMA channel
  (see [software](SOFTWARE.md#dma)).

The DMA channels are laid out under [software](SOFTWARE.md#dma). The processor keeps BOOT0 pulled
low on the board; nothing on the header resets her (see [firmware](SOFTWARE.md#firmware)).

### The programmer's connector

For the first firmware and the bench, by NIC-SDK's Universal Programmer:

| pin | net | to |
|---|---|---|
| 1 | NRST | the processor's NRST |
| 2, 5 | the two resistors | 10 kΩ 1 % to ground from each |
| 3 | the processor's 3.3 V | its VDD |
| 4 | SWCLK | PA14 |
| 6 | SWO | open: PB3 goes to Baťa's header |
| 7 | ground | ground |
| 8 | SWDIO | PA13 |

10 kΩ tell it never to feed her: a voltage on the output of an LMR43610 without one on its input
lifts SW over VIN + 0.3 V, its absolute maximum (SNVSBY5B). There are two of them, so that a bad
contact shows: the programmer reads both and they have to agree. She runs from the pack meanwhile,
or from a bench supply of 9 to 14.6 V on its connector.

## On Baťa's header

Mamka lies beside Baťa in the flat Mrazík (see [construction](CONSTRUCTION.md#the-stack)), and his
data come over **Ethernet**: a short UTP from her RJ45 to one of his ports, the whole suit's data in
one frame a cycle (see [Porjadok](../porjadok/SOFTWARE.md#into-baťa)). His 40-pin header is reached
as well, by **a cable from her 2 × 15 box header**, 30 pins: her 24 signals and 6 grounds, a ground
beside every clock and no pin she does not use. The cable is made for the computer and wires her
pins to his, so her connector follows no computer's layout. It carries the SPIs and the I2S as other
ways straight to her processor and a firmware's update, a spare UART, "data ready", his 3.3 V, and
Terem's EN and PGOOD. She takes no 5 V and no 3.3 V from it, since she feeds herself.

| her pin | signal | on the cable to the ROCK 5T, his header pin |
|---|---|---|
| 1 | his 3.3 V, read on PC0 as "Baťa is up"; the PGOODs' pull-ups hang on it | 1 |
| 2, 7, 12, 17, 22, 26 | ground | six of his eight grounds, 6, 9, 14, 20, 25, 30, 34, 39 |
| 3, 4, 5, 6 | SPI4: SCK, MOSI, MISO, NSS, the way in use | 11, 13, 15, 7 (SPI1_M1) |
| 8, 9, 10, 11 | SAI1: SCK, FS, SD_A out, SD_B in | 12, 35, 38, 40 (I2S2_M1) |
| 13, 14, 15, 16 | SPI1: SCK, MOSI, MISO, NSS, not used | 23, 19, 21, 24 (SPI0_M2) |
| 18, 19, 20, 21 | SPI2: SCK, MOSI, MISO, NSS, not used | 27, 28, 18, 29 (SPI3_M0, its chip select his GPIO1_A3) |
| 23 | "data ready" | 36 |
| 24, 25 | UART8: TX, RX, high-impedance unless told | 10, 8 (his console, so left off on the ROCK) |
| 27, 28 | Terem's Umnica A and B: EN, traces only | 16, 32 |
| 29, 30 | Terem's Umnica A and B: PGOOD, traces only | two of 3, 5, 26, 33, 37 |

His header in detail:

| header pins | Radxa ROCK 5T | to Mamka |
|---|---|---|
| 11, 13, 15 | SPI1_M1: SCLK, MOSI, MISO, straight from a bank at 3.3 V | her SPI4, as the slave, through 33 Ω |
| 7 | SPI1_M1's chip select 1 | its chip select |
| 12, 35, 38, 40 | I2S2_M1 | her SAI1 |
| 36 | GPIO3_B1, an input | "data ready" |
| 1 | its 3.3 V | read as "Baťa is up" |
| 6, 9, 14, 20, 25, 30, 34, 39 | ground | ground |
| 16, 32 | GPIO3_A4, GPIO3_C2 | EN of Umnica A and B to Terem's cable: traces only, the ROCK's PCIe driver drives them (see [Terem](../terem/HARDWARE.md#the-converters)) |
| two of 3, 5, 26, 33, 37 | chosen when the boards are drawn, each pin's path on the schematic checked: 37 is GPIO1_A7 through a MOSFET shifter with 10 kΩ to 3.3 V, and also goes to pin 3 of the MIPI-DSI display's connector U90074 (schematic v1.24, page 19), 33 GPIO3_A7 | PGOOD of Umnica A and B from Terem's cable: traces only, with 10 kΩ pull-ups from pin 1; no processor pin |
| 8, 10 | UART2_M0, its debug console | her UART8, high-impedance unless told: the console stays the ROCK's |
| 2, 4, 17 | his 5 V and 3.3 V | not taken |
| 19, 21, 23, 24 | SPI0_M2: MOSI, MISO, SCLK, chip select 0, through a UM3204 | her SPI1, as the slave, through 33 Ω; kept on the cable, not used |
| 18, 27, 28, 29 | SPI3_M0: MISO, CLK, MOSI, and GPIO1_A3 as its chip select, through UM3204s; the V1.2 only | her SPI2, as the slave, through 33 Ω; kept on the cable, not used |
| the rest | the GPIOs behind the UM3204s | not taken |

- **The Ethernet carries the data and is the main way;** the SPI on the cable is a second way, at
  a low clock: a cable of ~20 cm with a ground beside every clock takes ~10 MHz well (an estimate,
  to try), not the 37.5 MHz of a board on the header. The I2S's bit clock of 3.072 MHz takes it
  easily. All the ways stay on the cable; which of them a given computer uses is a setting in
  software, found by what the board is connected to.
- **The 33 Ω** in the SPI are the house rule for a line that leaves the board.
- **Pin 1:** Mamka runs from the battery and could feed a switched-off computer through the
  protection diodes of its pins. Until pin 1 shows Baťa's 3.3 V, she keeps her lines to him quiet,
  and every pull-up on the header, the PGOODs' among them, hangs on pin 1, the computer's own 3.3 V,
  never on Mamka's, so it vanishes with him.
- **Every pin's path on the ROCK** is from its schematic V1.2 (sheet 36, CON1) and Radxa Docs'
  Hardware Interface page; the pins in use are straight from his 3.3 V bank, none behind the
  UM3204s. SPI0_M2 and SPI3_M0, behind them, are wired but not used, so the Industrial V2.01, with
  GPIOs where the V1.2 has SPI3_M0, serves as well as the V1.2.
- **Another computer:** the Ethernet is what Mamka needs; the I2S on 12, 35, 38 and 40 sits where
  the Raspberry Pi's layout puts it; the SPI and the PGOODs' pins are the ROCK's.

## Lines

Eight lines leave Mamka, each on a port of its own, at most four units a line. A piece of the suit
a line is the default: line 1 the left arm with its shoulder, upper arm, forearm and glove, 2 the
right arm, 3 the left leg with its hip, thigh, calf and sock (in a boot the foot's IMUs on the
calf), 4 the right leg, 5 the head, 6 the chest, 7 the back and the neck; **line 8 a reserve** for a
piece to come, or for a simple headband, its driver, its branch and its connector fitted. The
wiring does not fix which piece sits on which line: Baťa's map says it, set by hand where the
default is not wanted, and a glove or a sock found on a line already tells that it is a limb (see
[Baťa](../bata/SOFTWARE.md#the-map)). The lines end at Mamka's processor, which hands their
frames to Baťa over Ethernet. Details under
[Porjadok](../porjadok/HARDWARE.md#links-between-boards).

Each line has on Mamka:

- **a THVD1452** for its data: its driver on the pair to the units, where Mamka is the only one that
  sends, enabled by a DE of its own only while she sends, the pair otherwise resting on its
  terminator, which the units' receivers read as a fail-safe high (SLLSEY3E); its receiver takes the
  return pair, RE on ground. The pairs the units drive are terminated here and at the cable's far
  end, the pairs Mamka drives at the far end alone, by Marfuška (see
  [Porjadok](../porjadok/HARDWARE.md#drivers-on-a-unit)). Between the units' frames nobody drives
  the return pair, and the receiver's failsafe then reads high. **Each line's driver and receiver
  take a U(S)ART of their own,** its TX into the driver and its DE from the U(S)ART, its RX from the
  receiver; a broadcast goes down every line at once;
- **a THVD1450** that drives its clock: DE on one pin for lines 1–4 and one for lines 5–8, the
  receiver off;
- **a 2 × 5 IDC box header** for the flat cable, the pairs side by side as the cable has them:

  | position | |
  |---|---|
  | 1, 2 | data to the units |
  | 3, 4 | data from the units |
  | 5, 6 | the clock |
  | 7, 8 | +4 V and its ground |
  | 9, 10 | +6 V and its ground |

The 4 V comes from one converter through the line's own branch, the 6 V from another (see
[Converters](#converters)). Each header is marked with its line's number, as the shell's connector
is; which piece a line carries is the map's to say (see [Lines](#lines)). Eight 2 × 5 box headers,
~20 mm each, ~162 mm and Terem's ~20 mm more, along her edges beside Baťa in the flat Mrazík,
decided when she is drawn (see [construction](CONSTRUCTION.md#the-stack)).
Inside the backpack a short harness, ~10–20 cm (see [Porjadok](../porjadok/HARDWARE.md#end-to-end)),
joins them to the connectors in the shell, one a piece of the suit (see
[Babuška](../babuska/CONSTRUCTION.md#the-backpack)). The harness carries a header's ten wires; the
suit's cable of 16 wires, its supplies and grounds doubled, begins at the shell's Weipu SP21 (see
[Porjadok](../porjadok/HARDWARE.md#cable-and-connectors-in-the-suit)).

## Clock

The suit's clock is *Chodiki*; every unit runs by it.

The board gives the clock, and the clocks of the other parts are derived from it; the cycle the
units keep themselves (see [Porjadok](../porjadok/SOFTWARE.md#the-modes)). The
clock travels over its own one-way RS-485 channel alongside the data bus, through buffers and
eight drivers, one per line.

The base is **9.8304 MHz**, from a quartz oscillator (SCTF's SX7M) into three SN74LVC126A buffers,
and from them to everything: the processor's HSE in bypass and the eight lines. The processor
neither makes nor passes on the clock, so her reset stops nothing but the lines' clock drivers,
her two DE pins falling (below). It is the family of 120: the IMUs'
steps come at 120 Hz, the rate screens run at, so every snapshot on the output is a measured one.
Every rate in the suit is the base multiplied or divided by a whole number, apart from the sound's
48 kHz.

- The PLL makes the lines' 196.608 MHz from it: straight in (÷ 1), × 40 to a 393.216 MHz VCO,
  ÷ 2. The input and the VCO lie in the PLL's wide range of 2–16 MHz and 128–560 MHz, and
  196.608 MHz stays within VOS1's 200 MHz (DS14972, tables 48 and 20). The units' STM32H523 has
  the same ranges (DS14540, tables 46 and 20).
- The buffers' twelve gates: one to the processor's OSC_IN, eight with 33 Ω in series to each
  line's THVD1450, their nine OE tied on, and three spare with their OE on ground. One short trace
  takes the oscillator to the three buffers' inputs.
- **The processor switches the lines' clock drivers on two pins,** lines 1–4 on one and 5–8 on the
  other, PG7 and PB7 (see the pins above): DE up as she raises the lines, before their first branch,
  so a unit finds the clock there as it starts, and down only while they are off or asleep, which
  takes ~20–25 mA a driver off. A unit that sees a quiet pair, its receiver holding the clock input
  high (fail-safe, SLLSEY3E), waits for the clock (see
  [Porjadok](../porjadok/SOFTWARE.md#bring-up)).

| to | clock | from 9.8304 MHz |
|---|---|---|
| ADS1298 | 1.96608 MHz | ÷ 5 |
| ADS1298 samples | 1 920 SPS | ÷ 5 120 |
| LSM6DSV16X, its reference REF on INT2 | 24 Hz or 15 Hz | ÷ 409 600 or ÷ 655 360 |
| LSM6DSV16X samples, the 800 Hz setting | 960 Hz, held to REF, 40 or 64 a period (DS13510 Rev 4, 6.6; AN5763 Rev 4, 3.3; see [Rubaška](../rubaska/HARDWARE.md#the-imu)) | ÷ 10 240 |
| IMU steps | 120 Hz, 960 / 8 | ÷ 81 920 |
| every line | 19 660 800 Bd | × 2 |

The ADS1298 accepts 1.94 to 2.25 MHz (SBAS459K); its sample rates in its high-resolution mode then
come out as 480 to 30 720 SPS.

A 9.8304 MHz clock means roughly 19.7 Mbit/s on the line. Its THVD1450 driver handles up to
50 Mbit/s. The driver's and the unit's receiver's pulse skew, 3.5 ns at most each (SLLSEY3E,
switching characteristics), take ~7 ns from a half period of 50.9 ns; a digital clock on OSC_IN
asks only 7 ns high and low and 0.7 / 0.3 VDD (DS14540 Rev 3, table 38; the 45–55 % there is for
an analog low-swing clock), and the receiver's output swings rail to rail.

## Helper functions

Besides the clock, the board carries helper functions. The first is **the I2S on Baťa's header**,
kept as a way for sound between the suit and him: the processor's SAI the I2S master, stereo both
ways, on the suit's clock. The headband now talks to Baťa by USB itself, so nothing on the lines
uses it yet; it stays wired, as line 8 does.

The SAI's clock comes from the processor's PLL1, the same as her system clock's: the suit clock
straight in (÷ 1), × 40 = a 393.216 MHz VCO, Q ÷ 32 = 12.288 MHz, exactly 256 × 48 kHz (see
[software](SOFTWARE.md#clocks)). The input and the VCO lie in the wide range of 2–16 MHz and 128–560
MHz (DS14972, table 48), and the multiplier is a whole number, so the PLL needs no fractional mode.
The SAI divides 12.288 MHz by 4 to a bit clock of 3.072 MHz, 64 per frame.

The second helper is the **GPS**, an add-on. Its module (a u-blox NEO-M8N) sits on Mamka's
board with a UART to the processor, and its antenna on the backpack's shoulder strap, on a short
coaxial cable. No USB, no box of its own.

- The position, one to ten times a second, is a few bytes. It goes to Baťa over the Ethernet
  with the suit's data, like the battery's state.
- The PPS, a pulse at the start of every second, goes into a timer of the processor, which counts
  the suit clock. Mamka notes "UTC second so-and-so began at sample N" and sends that along. The
  suit's own time is never rewritten, only labelled; the pulse is caught to the timer's tick of
  ~102 ns.

## Mamka's own supply

The suit's power on Mamka, the lines' 4 V with its eight branches (see [converters](#converters))
and the 6 V that she switches for the units, with their [filtering](#filtering), is *Kormilica*.
Mamka's own supply and [the computers' supply](#the-computers-supply) come up with the pack (see [on
and off](#on-and-off)).

Mamka feeds herself and her children from the battery on four converters: the lines' 4 V on a TI
**LM62460**, her own 3.3 V, the 6 V and the fan's 5 V on TI **LMR43610MB3RPER** (see
[Converters](#converters)). Her own 3.3 V uses the fixed version's VOUT/FB straight on the
output, with no divider (SNVSBY5B, device comparison table); pin 1, MODE/SYNC, on ground runs it
in auto mode.

| consumer | current |
|---|---|
| STM32H5F4ZJT6 at 197 MHz with every peripheral clocked | 67.8 mA typical at 200 MHz in VOS1, up to 136 mA in the table's 85 °C column (DS14972, table 28) |
| LAN8742A at 100 Mbit/s | 59 mA typical with traffic, 102 mA with the magnetics' centre taps, REF_CLK out and its own regulator on (its datasheet, DS00001989, table 5.5) |
| 8 × THVD1452, each driver on only while Mamka sends to its line, into the far end's terminator | ~20–25 mA each while it sends, little on average, an estimate |
| 8 × THVD1450 driving the clock, the same load, DE up while the lines run | ~20–25 mA each |
| CA-IS3092W to the BMS | 17 mA typical and 28 mA at most idle; while it sends, ~1 ms a second, 57 and 88 mA into 120 Ω, 94 and 125 mA into 54 Ω (Version 1.11, 7.8, at 3.3 V) |
| the GPS, if fitted | ~30 mA, up to ~70 mA while it looks for a fix, an estimate |
| the receivers, the buffers, the LED | a few mA |
| **total** | **~0.35–0.5 A as a rule; every row at its most, ~0.8 A of the 1 A** |

- Every branch sits behind the house π filter, and the processor's branch has the bead too
  (see [Rubaška](../rubaska/HARDWARE.md#power)).
- **Eight lines' drivers** take ~0.2 A of it, their clocks' the most; the data drivers only while
  Mamka sends. Should a larger Mamka or the first board show it tight, the drivers get a 3.3 V of
  their own.
- **The fan's 5 V:** one more LMR43610 with the divider 30 kΩ over 7.5 kΩ, 5.00 V, for the
  fan's 0.07 A, in forced PWM. Its EN hangs on Baťa's eFuse's EN node, 1.4–2.1 V over 10–14.6 V,
  above its 1.23 V (see [the computers' supply](#the-computers-supply)): the fan runs while he
  does.
- **Nothing runs while the suit is off:** the BMS has the pack off, see [on and off](#on-and-off)
  below.

## On and off

The suit starts like a car with a start button and switches itself off completely when it is done;
nothing draws from the battery in between but the BMS itself. The button and the switch are
[Ključnica](../babuska/HARDWARE.md#the-bms)'s, the BMS's own; Mamka has none.

- **The button** is the BMS's, on its display interface P2 (A1254WF-6A), pins 1 K− and 2 K+, the
  activation signal (JK-B1A8S10P product specification V19.3.1, the interfaces' table), led out to
  the backpack's shell. The BMS has no power switch of its own: the charger, the button or a
  display activates it (6.2), and it wakes from its sleep the same way (3.16). That the button
  wakes it after a *Shutdown* as after its sleep is our reading, tried on the BMS bought.
- **The base comes up with the pack,** held by no processor: Mamka's own 3.3 V, its LMR43610's EN
  on a divider from the input, 100 kΩ over 18 kΩ, on at ~8.1 V and off under ~5.8 V (the 1.23 V
  threshold less its 0.35 V of hysteresis, SNVSBY5B), ~2.2 V at 14.6 V under the pin's 42 V; and
  the computers' eFuses, each EN/UVLO on a divider of its own (see
  [the computers' supply](#the-computers-supply)), so Baťa and Borovičok start with the pack;
  Terem's modules come as the ROCKs switch them.
- **Stopping:** Baťa asks for it (the power's command 1), from the headband's button, from his
  application or at the battery's end, or the pack's voltage falls under Mamka's threshold (register
  0x13). She says so by an event, 5 or 12, and [Storož](../bata/SOFTWARE.md#storož) switches the
  computers off in order, Borovičok first and then Baťa himself. She waits until Baťa's pin 1 has
  fallen, 3 minutes at most, drops the branches, the 6 V and the 4 V, and writes the BMS its
  *Shutdown*, 0x1604 (JK's RS485 Modbus protocol V1.1, the commands from 0x1600): the pack goes off,
  Mamka with it.
- **Baťa off by himself,** by a `poweroff` or by his own protection against heat, ends the same way:
  his pin 1 down for longer than his restart takes, 2 minutes until that is measured on the board,
  and she drops what is hers and writes the *Shutdown*, so that nothing goes on drawing from the
  pack. It counts only once pin 1 has been up since her start, so she runs on the bench without him.
- **The button held** switches the BMS off at once, a choice in JK's settings (from experience with
  an earlier JK BMS; not in the documents read): the emergency stop, the computers unwarned.
- **A reset** of the processor, by the watchdog or by her own update, drops only what she drives,
  the lines and the 6 V; her own 3.3 V and the computers stay up on their dividers. She comes back
  in milliseconds, reads her backup register and, the suit having been running, raises the lines
  again in order, Baťa told by an event with the reset's cause; the units start again in the service
  mode, Baťa brings them up (see [Porjadok](../porjadok/SOFTWARE.md#bring-up)) and the measuring
  begins anew. A second reset within a minute, and Storož halts the suit. A processor that stays
  dead leaves the computers running: they halt as Baťa tells them, and the button held takes the
  pack off.

## Converters

Mamka has four converters: **one TI LM62460 makes the 4 V for all eight lines,** behind it a
branch for each line, a TPS259474 eFuse; **three TI LMR43610MB3RPER** make Mamka's own 3.3 V, the
suit's 6 V and the fan's 5 V. The lines draw ~1.5 A on average and ~2.3 A at worst together, too
little for eight converters of their own; one converter and eight branches keep each line apart as
they did.

**The LMR43610** (1 A, datasheet SNVSBY5B), the MODE/SYNC version fixed at 1 MHz, whose VOUT/FB
pin takes either the output for a fixed 3.3 V or a divider for any other voltage (device
comparison table):

| | |
|---|---|
| input | 3.0–36 V, transients to 42 V |
| output | up to 1 A, set by a divider from 1 V to 95% of the input |
| switching | 1 MHz (0.9–1.1 MHz), fixed (7.5) |
| pin 1, MODE/SYNC | under 1 V auto mode, pulses at light load; over 1.6 V forced PWM; a clock of 0.2–2.5 MHz synchronises it (7.5, 8.3.2) |
| package | VQFN-HR, 9 pins, 2 × 2 mm |

- **The cell,** the house buck cell:

  | position | value |
  |---|---|
  | inductor | 10 µH, shielded, saturation at least the 2.1 A of the LMR43610's highest peak current limit (IPEAKMAX, 7.5): Sunlord SWPA6045S100MT, 6 × 6 × 4.5 mm, 3.5 A saturation, 2.45 A rated, 48 mΩ (JLCPCB C79272) |
  | divider on VOUT/FB, against 1.00 V | the 6 V: bottom 10 kΩ, top 49.9 kΩ → 5.99 V; the fan's 5 V: 30 kΩ over 7.5 kΩ → 5.00 V; all JLCPCB's Basic parts, their parallel 8.3 and 6 kΩ within the 5–10 kΩ TI asks (equation 5) |
  | C_FF across the top resistor | 22 pF C0G |
  | C_IN | 4.7 µF 50 V X7R 1206 + 100 nF |
  | C_OUT | 3 × 10 µF 50 V 1206 + 100 nF |
  | VCC · BOOT | 1 µF · 100 nF |
  | MODE/SYNC | on Mamka's 3.3 V for the 6 V and the fan's 5 V, forced PWM, no bursts at light load; on ground for Mamka's own 3.3 V, auto mode |

- **TI's row at 1 MHz** (table 9-2): C_IN 4.7 µF + 100 nF, C_OUT at least 2 × 10 µF; the cell has
  three. **The inductor** by TI's equation 7 at K = 0.3 and 1 A from 12.8 V is 10.6 µH for 5.99 V
  and 8.2 µH for 3.3 V, so 10 µH serves both.

**The LM62460** (6 A, SNVSBZ4A), Terem's part, the LM62460RPHR, one of a family on one footprint,
the LM61480 for 8 A and the LM61495 for 10 A in its place; at the lines' ~2.3 A at worst it runs at
~38 %. Its cell is Terem's (see [Terem](../terem/HARDWARE.md#the-converters)): RT on ground for 2.2
MHz; the inductor 0.68 µH, TI's for 2.2 MHz (SNVSBZ4A, table 9-4: Würth 744373460068), saturating at
least at the 12.6 A of the short-circuit limit, its rating to read; 5 × 22 µF of ceramic out, TI's
minimum at 2.2 MHz and 6 A (table 9-3), with 15 pF and 4.99 kΩ in series across the divider's top;
C_IN 2 × 10 µF 50 V and 2 × 470 nF, a pair at VIN1 and at VIN2; 100 nF on CBOOT, RBOOT 0 Ω; 1 µF on
VCC; BIAS on the output with 100 nF; SPSP on ground, no spread spectrum; the divider 140 kΩ over
43.2 kΩ, 1.00 V ± 1 % at FB, 4.24 V; SYNC/MODE on Mamka's 3.3 V for forced PWM. Its EN and its
RESET, the power good, on the processor.

The rows take the default fitting, a piece a line. A line with other pieces draws by the same
figures for each unit, and a line of four units, whatever they are, draws at most what an arm's
does, ~0.45 A at worst (see [Porjadok](../porjadok/HARDWARE.md#power)), so every branch is sized
for a full line.

| rail | load | capacitance it charges at start | start |
|---|---|---|---|
| 4 V, an arm's line, 1 or 2: three modules and the glove | ~0.29 A on average, ~0.45 A at worst | ~400 µF, an estimate: four units' inputs, each an RC beside its ceramics (see [Filtering](#filtering)), the π filter | through its branch, the slope set by the branch's dVdt |
| 4 V, a leg's line, 3 or 4: three modules and the sock | ~0.28 A on average, ~0.45 A at worst | ~350 µF, an estimate | the same |
| 4 V, lines 5 and 6, a module each; line 7, two modules | ~0.07 A on average, ~0.14 A at worst; ~0.14 and ~0.23 A | ~140 µF, an estimate; ~230 µF with two | the same |
| 4 V, line 8 | a reserve, nothing yet | — | — |
| 4 V, all the lines | ~1.5 A on average, ~2.3 A at worst | the converter's own C_OUT; the lines come through their branches | the LM62460's soft start, 1.7–2.7 ms (SNVSBZ4A) |
| 6 V, the whole suit | ~0.12 A, ~7 mA a module | ~0.3 mF, an estimate: the units' inputs, ~15 µF each at 6 V, an RC of 10 µF beside the input's ceramics | at the current limit, ~2 ms |

- **A branch a line:** a **TPS259474LRPWR** (SLVSFC9C) from the 4 V to the line's connector — its
  current limit set by a resistor (ILIM, 0.5–6 A) to ~1 A, above a line's worst 0.45 A; its
  output's slope by a capacitor on dVdt, so a line charges its ~400 µF slowly and the 4 V never
  sees it at once; its EN and PG on the processor, the PG's threshold set on PGTH; the reverse
  current blocked. Its values from SLVSFC9C's equations when she is drawn.
- **The lines come up one after another:** the processor raises the 4 V and the 6 V, then the
  branches' ENs one by one, each when the last one's PG is up or after 5 ms, in the order of the
  lines, so the converter takes one line's start at a time.
- **Each line on its own:** a short or a faulty module trips only its own branch, and its PG tells
  the processor which; the others stand, as with a converter a line.
- **The 6 V at the current limit** holds the inductor's current between its high-side peak and
  low-side valley limits, cycle by cycle, at least ~1.13 A on average (SNVSBY5B, 7.5 and 8.3.9),
  so its capacitance only charges more slowly; TI asks for the output capacitance under about ten
  times the design value, 30 µF here, or 1000 µF, whichever is smaller, so ~300 µF, or a study of
  the start and the loop (9.2.2.4), and the 6 V stands at its edge with ~0.3 mF — to be checked by
  simulation and measurement; should it fail, the 6 V gets a TPS259474 branch of its own as well.
- **The battery input** at Mamka's terminals carries the house input bank, doubled: two 47 µF
  50 V hybrid polymers, Panasonic **EEHZA1H470P** (ZA series, SMD 8 × 10.2 mm, 30 mΩ, 1.8 A of
  ripple at 100 kHz, 105 °C / 10 000 h), with 10 µF 50 V 1206 and 100 nF. The bulk holds the
  input up at the end of the cable from the battery; each converter keeps its own C_IN by its
  pins. The 50 V stays although the pack gives at most 14.6 V: a battery plugged into a board
  rings on the cable's inductance above its own voltage, and the hybrid's ESR damps that.

## Filtering

The ripple of the converters is filtered away on its way to the chips, by a chain of cheap
parts:

1. **On Mamka,** right behind each converter: a π filter with the modules' parts, two chokes
   SWPA252012S2R2MT side by side (2.2 µH, 0.17 Ω and 1.85 A each, so 1.1 µH and 0.085 Ω) with 10 µF
   and 100 nF on both sides — behind the 4 V one for all the lines, ~0.2 V lost at their worst
   ~2.3 A together, the converter set to 4.24 V to make it up (see
   [Porjadok](../porjadok/HARDWARE.md#end-to-end)); then, behind
   each line's branch, two ferrite beads GZ2012D301TF side by side (300 Ω at 100 MHz, at most
   0.2 Ω and 500 mA each), ~0.05 V at an arm's line's worst ~0.45 A. No bulk
   sits at the board's outputs: the lines' inputs are damped at the units, and one here would only
   add to what the converter charges at start. The converters sit on one side of the board with
   copper poured under them, away from the clock and the processor.
2. **The cable:** a flat one, untwisted, the supply's wires beside its grounds (see
   [Porjadok](../porjadok/HARDWARE.md#cable-and-connectors-in-the-suit)), so plus and minus lie
   against each other. Mamka is up to about a metre from the modules.
3. **On the module:** capacitors at the input, the LDO, and behind it a π filter with a choke
   whose self-resonance lies at 69 MHz (see [Rubaška](../rubaska/HARDWARE.md#power)). The digital
   branch has the same.
4. **Inside the ADS1298:** its own supply circuits behind AVDD.

**Polymers and ceramics.** A ceramic capacitor loses capacitance under DC voltage. The house
rule's 50 V parts lose little at 3.3–6 V, which is why it takes them, but the loss grows at the
battery's 10–14.6 V.

- **An RC at every input where a cable arrives:** a 22 µF 25 V X5R 1206 behind 0.5 Ω, two 1 Ω 0603
  side by side, beside the input's 10 µF, at the modules', the glove's and the sock's inputs (see
  [Rubaška](../rubaska/HARDWARE.md#power)); on the 6 V a 10 µF in its place, so that the one 6 V
  converter stays under the ~300 µF TI's guidance allows; the 22 µF keeps ~16 µF at 4 V, the 10 µF
  ~7 µF at 6 V (Samsung's DC-bias curves). A module plugged into a live line then peaks at ≤ 4.52 V
  on 4 V, ~4.79 V at the 4.24 V set, under the TPS7A2033's 6.5 V (SBVS338H, 5.1), and at ≤ 7.18 V on
  6 V, under the LP2985's 16 V (SNVS018AB), computed for a line of 0.2–1.0 µH and 0.08–0.35 Ω (the
  3M 3811 ~0.44 µH/m, an estimate). Each input leaves ~26 µF for its line's branch to charge at
  start. Mamka's outputs carry no bulk, to keep that small (see [Converters](#converters)).
- **Polymers stay where a ceramic cannot do it:** Mamka's two hybrids at the battery input
  (above).
- **Ceramics stay where a datasheet puts them:** at a converter's VIN pins, its hot loop, and on
  its output, its control loop; at the LDOs; the 100 nF at every pin; the charge pumps.
- **The π filters' 10 µF stay ceramic.** At 3.3–6 V on 50 V their loss is small, and at the
  converters' 1–2.2 MHz a ceramic filters better than a polymer with its ESR and ESL.

One LC stage, 2.2 µH into 10 µF with its corner at ~34 kHz, takes the LMR43610s' 1 MHz down by
~59 dB on paper, the pair's 1.1 µH ~53 dB, and the LM62460's 2.2 MHz more; the chain has
several. The LDOs reject best at
low frequencies, where the EMG lies.

- **Forced PWM on the 4 V, the 6 V and the fan's converters,** MODE/SYNC on Mamka's 3.3 V: a light
  load stays at the converter's frequency, out of the EMG's band, with no bursts. Mamka's own 3.3 V
  runs in auto mode, pin 1 on ground.
- **No clock synchronises them.** At 983.04 kHz, the suit clock ÷ 10, a converter would switch
  at twice the ADS1298's modulator (f_CLK / 4 = 491.52 kHz, SBAS459K 9.3.1.5.3), and its ripple
  would fold to DC; free running near 1 MHz it lands ~17 kHz away, and the LM62460's 2.2 MHz
  ~234 kHz from the modulator's fourth harmonic, which the filters and the ADS1298's decimation
  take.

## The computers' supply

The ROCK 5T takes 9–20 V on its DC jack, and Radxa recommends 12 V; its USB-C does not power it
(Radxa's FAQ). The pack gives 10–14.6 V at its limits, 12.8 V nominal, a narrow band between 20
and 80% to be measured (see [Babuška](../babuska/HARDWARE.md#the-battery)), so each ROCK runs
straight from the battery, with no converter, through a fuse and an eFuse on Mamka: one for Baťa,
and a second for Borovičok if he is fitted. Each comes on with the pack and runs by itself, with no
wire to the processor: the computers start with the pack and end with it (see
[on and off](#on-and-off)). The Umnicas have their own converters on [Terem](../terem/README.md),
which takes the battery from Mamka, behind her fuse, on a cable of its own; a suit without them
has no Terem. The battery comes to Mamka alone: pack → fuse → BMS → 2.5 mm² cable → Mamka's
fuse → the computers' fuses and eFuses, Terem's cable and Mamka's own converters.

- **TI TPS259474LRPWR** (SLVSFC9C): 2.7–23 V, 28 V absolute maximum, 5.5 A through its own
  back-to-back FETs of 28 mΩ, reverse current blocked; an undervoltage lockout on EN/UVLO and an
  overvoltage lockout on OVLO, each set by a divider against 1.20 V; a circuit breaker set by a
  resistor on ILM, 0.5–6 A, with a transient blanking time on ITIMER; the output's rise by a
  capacitor on dVdt; PG, an open drain, its threshold on PGTH; the L version latches off after a
  fault, and EN pulled under 0.45 V starts it again (sections 4, 6.5 and 7.3.9); QFN-10, 2 × 2 mm.
  The protection chain of the suit is then the pack's fuse, the BMS, Mamka's fuse, and in every
  branch its own limit: Mamka's converters have theirs, Terem a chip fuse at its input and its
  converters' limits, and each ROCK, which has no converter and no fuse of its own (the
  schematic V1.2 has a bead and a TVS at its jack), gets a fuse of 10 A in an SMD holder, a
  piece of wire that burns whatever happens, and its eFuse.
- **Its values:** R(ILM) 1.10 kΩ for a breaker at ~3.0 A (R = 3 334 Ω·A / I, equation 5, ±10 %
  above 1 A); C(dVdt) 1 nF for a rise of ~2 V/ms (C = 2 000 pF / SR in V/ms, equation 4), ~5–7.3
  ms over 10–14.6 V with the typical 2.21 µA on the pin, so the ROCK's input capacitors charge
  gently and the cable does not ring, the capacitor a 50 V C0G (rated VIN + 5 V, 6.3, note 3,
  the plug-in ring reaching ~24 V); OVLO takes a divider of its own from IN, 330 kΩ over 24 kΩ,
  the overvoltage lockout at ~17.7 V (equation 11), its ~41 µA more than twenty times the pin's
  0.1 µA of leakage, as TI asks (8.2.2.2). PGTH takes a divider from OUT (equation 16), its
  threshold under the pack's 10 V end, its values when drawn; ITIMER's capacitor (equation 6) is
  chosen from the ROCK's measured peaks.
- **EN and PG:** EN/UVLO on a divider from IN,
  200 kΩ over 33 kΩ: on at ~8.5 V and off under ~7.7 V (the 1.20 V threshold and VUVLO(F) 1.09 V),
  ~2.1 V at 14.6 V and ~3.4 V at a plug-in's 23.8 V, under the pin's 5 V (6.3; 6.5 V absolute, 6.1),
  so each ROCK starts with the pack, Mamka's own 3.3 V with it, and a ROCK drives its header only
  once booted. No processor touches it, and PG is left unused: Baťa shows on header pin 1. The BMS
  cuts the pack at 10 V, and the processor, reading the pack, has the suit shut down in order at a
  threshold of her own above it (see [software](SOFTWARE.md#mamkas-own-registers)). **After a
  trip** the L version stays off until EN falls under 0.45 V (7.3.9), so until the suit is
  switched off and on again.
- **Its loss** at 3 A is ~0.25 W in its 28 mΩ (45 mΩ at most, ~0.4 W); the ROCK's 17 W at
  12.8 V is 1.3 A, ~0.05 W.
- **Its 28 V against the pack plugged in:** 14.6 V through 20–60 mΩ and 0.3–1.2 µH into Mamka's
  30–45 µF of ceramics and her two EEHZA1H470P rings to 15.1–23.8 V, the worst a long cable and
  little resistance; the hybrids' 15 mΩ together damp little, the path's resistance does. The
  cells' ≤ 3 mΩ are EVE's figure, the rest estimates.
- Under 9 V, 2.25 V a cell, below LiFePO4's 2.5 V end, the ROCK 5T would go out; the suit shuts down
  at the pack's 20 % long before, and the BMS's 10 V is the backstop.
- **TI's Schottky from OUT to ground** at each eFuse, for the DC cable's negative spike when the
  breaker opens (SLVSFC9C, 8.3.1); the battery's connector keyed against a reversal; a TVS at
  Mamka's input only if the plug-in's ring, measured, asks for one.
- **The DC cable:** from the eFuse's OUT, with 10 µF and 100 nF at the pads, to the ROCK's jack,
  Baťa's ~10 cm across the flat Mrazík, Borovičok's as long as the backpack needs. The plug is
  **5.5 × 2.1 mm**: the schematic V1.2 names the jack a DC091-5521, and its centre pin in
  Radxa's 3D model V1.2 is a cylinder of 2.000 mm. Radxa's product brief (rev. 1.4) says
  "5525", 5.5 × 2.5 mm, which a later board may have; a 2.5 mm plug on a 2.0 mm pin makes a
  poor contact, so the pin is measured on the board bought.
- **Terem's cable** has ten wires, six of them grounds; the Umnicas' EN and PGOOD only cross Mamka
  as traces to the flat cable from the header, where the ROCK's PCIe driver drives the ENs and the
  ROCK reads the PGOODs (see [Terem](../terem/HARDWARE.md#the-converters)).

## Open questions

- the clock tree (see [software](SOFTWARE.md#clocks)) and the DMA table, 24 of 24 channels (see
  [software](SOFTWARE.md#dma)), to check on the first board,
- the flat cable from the header: the SPI's clock it takes, tried,
- the USB for service: how her bootloader is entered over it (a pad for BOOT0, or her firmware's
  jump to the system memory) and whether it needs an HSE there, from AN2606; where the receptacle
  sits, inside the lid or through Mrazík's wall,
- the eFuse's breaker at ~3 A against the ROCK 5T's real peaks with the glasses on its USB-C,
  measured, and ITIMER's capacitor from them; the jack's pin, 2.0 mm by the model, checked with a
  calliper on the board,
- the branches' ILIM and dVdt against each line's load and capacitance, from SLVSFC9C's equations,
  the 4 V rising at 1–2 V/ms (C(dVdt) 1–2 nF by equation 4): at least 1 V/ms because a unit's LDO
  follows a slower rise and its TS3USB3031s want their 3.3 V within 100–1000 µs/V (SCDS348D, 5.3),
  at most ~2 V/ms because ~400 µF then takes 0.8 A of the ~1 A limit,
- the converters' ripple in the ADS1298 data: confirm by measurement; a converter running near
  983.04 kHz, inside its 0.9–1.1 MHz, would fold its ripple close to DC,
- the 6 V converter's start into ~0.3 mF, at the edge of TI's ~300 µF, and its loop's stability:
  simulation and measurement. Its hiccup comes only in the current limit, with FB under ~0.4 V (the
  sibling LMR43606-Q1's sheet, SNVSCM5A, 8.3.x; SNVSBY5B gives tHICCUP 30–75 ms without the
  condition); a start to 90 % of 6 V in 2–4.6 ms takes ~0.35–0.81 A and ~0.11 A of load, under the
  lowest limit of ~1.12 A, so no hiccup at the start by the sheets' own numbers,
- the BMS's button after a *Shutdown*, and held as an off, tried on the BMS bought,
- no other helper function is planned; the clock, the I2S, the BMS's link and the GPS are all the
  board carries.

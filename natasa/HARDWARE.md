<div align="center">

# Nataša: hardware

**The board in the headband:** the module, the radars, the cameras, the light, Bluetooth and
Wi-Fi, the microphones, the speakers, the buttons, the motors, the IMU, the USB and the power.

↑ [Nataša](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## The module

A **Boardcon RV1126B module**, the module bought and the board ours. The **Tiny1126B** is the one
drawn so far; the board is meant for the **LGA1126B**, the same chip and memory soldered flat,
smaller and lower, once its pins are mapped (see [WHY](WHY.md)). Boardcon's *Tiny1126B Reference
User Manual* V2.202606 and *LGA1126B Reference User Manual* V1.202605; Rockchip's RV1126B datasheet
Rev 1.3.

**The Tiny1126B:**

| | |
|---|---|
| chip | RV1126B: four Cortex-A53 at 1.6 GHz, an NPU of 3 TOPS, an ISP of up to 12 Mpx at 30 frames a second for two cameras at most |
| memory | 2 GB of LPDDR4 (up to 4 GB), 8 GB of eMMC (up to 256 GB) |
| size, mounting | 34 × 30 mm, two board-to-board connectors, DF40 of 2 × 100 |
| USB | USB 3.0 dual-role (pins 79–87) and a USB 2.0 host (91, 93) |
| cameras | MIPI CSI, two of 4 lanes or four of 2 |
| sound | I2S, three channels |
| Wi-Fi and Bluetooth | pins made ready: SDIO 64–76 at 1.8 V, UART2 for Bluetooth, BT_WAKE 84, BT_WAKE_HOST 86, WIFI_REG_ON 90, WIFI_WAKE_HOST 92, BT_RST 94 |
| supply | VCC5V_SYS 4.5–14.2 V, 5 V typical, 620 mA typical (the manual, 3.1) |

The ISP takes two cameras at most, which is what she has. The CamThink NE300-MB01, an STM32N6
board bought, stays the fallback, its code out of our repository.

**The LGA1126B** has the same chip and memory, two groups of MIPI CSI, a USB 3.0 dual-role and a USB
2.0 host (its manual); against the Tiny1126B:

| | Tiny1126B | LGA1126B |
|---|---|---|
| size, mounting | 34 × 30 mm, two board-to-board connectors | 30 × 28.75 mm, soldered flat on pads under the module |
| supply | VCC5V_SYS 4.5–14.2 V, 5 V typical, 620 mA typical; RK801 on the module | VCC5V_SYS 3.1–5.5 V, 5 V typical, 310 mA typical; discrete power parts on the module |
| the rail it gives out | VCC3V3_SYS, 3.3 V, 400 mA (pin 100) | VCC_1V8, 1.8 V, 400 mA (K1) |
| the power key | PMIC_PWRON (pin 19), 22 kΩ up to 5 V | PWR_EN (AC9), 10 kΩ up, 5 V |
| the RTC | VBAT_RTC (pin 38) | VBAT_RTC (J2) |
| bank GPIO3 | 1.8 V: the Wi-Fi SDIO, the Bluetooth UART, PCM | 3.3 V |

- **The pins' voltage** (the two manuals' pin tables): of the 103 GPIOs both bring out, 87 have the
  same voltage on both and the 16 that differ are the whole bank GPIO3. The bank GPIO4, the cameras'
  I2C3 and I2C4 and their clocks, SPI0, UART5 and the PWM channels 4–7, is 1.8 V on both; the rest
  3.3 V; six SDMMC0 pins 3.3 or 1.8 V; MIPI and USB a swing of 0.6 V. The LGA has 16 digital pins at
  1.8 V: the six FSPI pins, which carry SAI1, and ten of GPIO4.
- **The two typical currents** are Boardcon's, the conditions not given, so they are not set against
  each other; VCC_RTC is 1.8–3.6 V and 1.2 µA typical on both. The LGA manual's electrical table
  gives its 1.8 V output as 3.3 V, against its own pin table (K1, 1.8 V), a slip to ask Boardcon
  about.

## The radars

Four **Infineon BGT60CUTR13AIP** radars on their SMD modules, round the head. The chip is an FMCW
radar of 57–64 GHz with one transmitting and three receiving antennas in its package, ±60°, its
SPI of mode 0 up to 50 MHz, a frame started over the SPI (datasheet V1.10, 2026-09-14). The module
is 17.7 × 12 mm, certified for FCC and CE, fed with 2.6–4.7 V (UG105041 Revision 1.10):

| what | the module's figure (UG105041) |
|---|---|
| field of view | 120° in the E-plane, 90° in the H-plane |
| range and draw | configuration 0: 10 m, 78 mW; configuration 1: 20 m, 5.1–44 mW; configuration 2: 2.0 mW |
| out | a detection on DIO4, the power state on DIO5; in the enhanced mode 3–4 targets over the SPI, each with its range, speed and angles |

- **Laid at 45°:** front left, front right, back left, back right, the 120° laid level, so two
  neighbours overlap by ~30° straight ahead, at each side and behind, where a target is seen
  twice; the front two tilted ~15° down, for an obstacle at the head's height and below it.
- **On the module's SPI,** a chip select each; each DIO4 on a GPIO, so that a detection wakes the
  sleeping module.
- **From the cell's rail,** the charger's SYS, 3.5–4.4 V, inside the module's 2.6–4.7 V.
- **Logic at 1.8 V:** the chip's I/O supply is 1.71–1.89 V (datasheet V1.10, operating conditions),
  and the module's Vref is that 1.8 V, to hold RST_N up through 1 kΩ and to reference a level
  shifter if one is used; LDO_EN follows Vin (UG105041, table 5).
- **What a radar does not see:** a smooth surface, glass, a wall, met aslant, its wave reflected
  away. That is left to the cameras and the cane.

## The cameras

Two colour cameras with a **global shutter**, so that the picture does not skew while the head
bobs. The candidate is the **onsemi AR0234**: 1920 × 1200, pixels of 3.0 µm, 120 frames a second,
MIPI of 1, 2 or 4 lanes (onsemi's product page), in modules with an M12 lens.

- **The resolution is set over I2C** on the camera's own cable: lower for the detector, whose
  input is 320–640 px in any case, full for reading a text.
- **A dual-band filter** in place of the infrared cut, passing the visible and a narrow band at
  850 nm: colour by day, the infrared light seen at night (Commonlands CDB851, MidOpt DB850).
- **Toed out,** each 22.5° to its side, 45° between them. With lenses of ~90° they see 135°
  together and in stereo the middle 45°, from ~12 cm ahead; the toe is a pure rotation, which the
  calibration takes out. Over 640 px with a base of 10 cm the depth is good to ~3 cm at 2 m,
  ~7 cm at 3 m and ~20 cm at 5 m, a quarter of a pixel matched.
- **On a stiff arc** across the forehead (see [construction](CONSTRUCTION.md#on-the-head)): a turn
  of 0.1° between the two moves the depth by ~15 cm at 3 m, so the band must not bend them, and
  the software checks the calibration while walking.
- **Exposed together** by one trigger wire, where the chosen module brings it out; on flat cables
  of ~30 cm to the board at the back; each on its own I2C, or on one with different addresses.
- **Measured first,** on a board of the chosen chip: the draw with two cameras and the detector,
  YOLOv8n in INT8 at 320 × 320 to start.

## The light

**The star on the forehead,** between the cameras and away from both lenses, so that rain and snow
right before them light up less:

| light | what for | draw |
|---|---|---|
| infrared, 850 nm, ~120° | the cameras at night; on by itself when the picture is dark and she walks | ~0.3–0.5 W |
| white, ~120° | a torch to see by, ~70 lm: ~20 lx at 1 m, ~5 lx at 2 m; and to be seen at night | ~0.5 W, on by hand |

- **Both from SYS** through a constant-current driver of two channels, chosen when drawn; their
  heat spread by the board's copper.
- **The infrared's estimate:** a security camera lights ~20–25 m at ~60° with 2–3 W; 4–5 m at
  120° asks ~0.15 of that. Measured on a sample. 850 nm glows a faint red; 940 nm does not, but
  the cameras see it less.

## Bluetooth and Wi-Fi

A **Murata Type 1YN** (LBEE5KL1YN, the Infineon CYW43439 inside), 6.95 × 5.15 mm: Bluetooth with
the classic BR/EDR and LE, Wi-Fi 802.11 b/g/n; the Wi-Fi on SDIO, the Bluetooth on a UART, on the
module's pins made ready for them. One chip for the headset and the internet: the classic
Bluetooth for the phone's sound, calls and network, the Wi-Fi at home (see
[software](SOFTWARE.md#on-her-own-the-phone)).

- **Its levels** (Murata Type 1YN datasheet Rev. E, tables 11–13): at VDDIO = 3.3 V the SDIO pins
  take VIH 0.625 × VDDIO and VIL 0.25 × VDDIO, and every other digital pin, which should include the
  control and wake lines though the table names no pin, VIH 2.0 V, VIL 0.8 V and drives VOH of VDDIO
  − 0.4 V. **The sleep clock** LPO_IN is 32.768 kHz, ±200 ppm, duty 30–70 %, 200–3,300 mV peak to
  peak, square or sine, 100 kΩ ∥ 5 pF, and comes from the module's CLK_32K_OUT (AB8, 3.3 V, at the
  top of that amplitude).
- **What the host needs** (Infineon's community answers; Murata's repositories could not be fetched
  from here): `hci_bcm` on the UART with a device-tree node `compatible = "infineon,cyw43439-bt",
  "brcm,bcm43438-bt"`, `max-speed = <3000000>`, `shutdown-gpios` (BT_REG_ON), `device-wakeup-gpios`
  (BT_DEV_WAKE) and `host-wakeup-gpios` (BT_HOST_WAKE); the Bluetooth patch (`.hcd`), module
  specific, loaded over the UART, from the module's maker (Murata's cyw-bt-patch); `brcmfmac` on the
  SDIO with `cyfmac43439-sdio.bin`, `.clm_blob` and `.txt` in `/lib/firmware/cypress/`, the 1YN's
  NVRAM `cyfmac43439-sdio.1YN.txt` (Murata's cyw-fmac-nvram) renamed `cyfmac43439-sdio.txt`; without
  them the log says "HT Avail timeout".
- **The sound:** A2DP over the HCI and the call's voice over the PCM2 pins, a plan to settle on the
  first board. A Bluetooth scan during A2DP streaming glitches the sound: no scan while it streams,
  and the vendor HCI command Write_A2DP_Connection (OGF 0x3F, OCF 0x11A, priority A2DP) before the
  stream (an Infineon knowledge-base article for the CYW43xxx).

## Microphones

Two, one behind each ear on the ear's board with that side's four buttons (see
[buttons](#buttons)), for stereo, where hearing aids sit:

| part | package | what it does |
|---|---|---|
| ICS-43434 (TDK InvenSense) | 3.50 × 2.65 × 0.98 mm, port at the bottom | MEMS microphone with a 24-bit I2S output (DS-000069 Rev 1.2): SNR 65 dBA in high-performance mode, EIN 29 dBA SPL, sensitivity −26 dBFS ±1 dB, overload at 120 dB SPL; 1.65–3.63 V, 490 µA typical at 1.8 V (tables 1 and 2) |

- **TDK marks the ICS-43434 EOL:** DigiKey's last-time-buy date has passed, LCSC holds 9,312 at
  $3.4–4.3; a successor is chosen, TDK listing the MMICT5837-00-012 as similar (not read), or the
  stock is bought for the first boards.
- **Both on one data wire:** one has its LR pin on ground and takes the left channel, the other on
  3.3 V and the right; a 100 kΩ pull-down on the wire, as the sheet asks (table 8, figure 8).
- **The clock:** 64 SCK a frame at 48 kHz, 3.072 MHz, inside the sheet's 303–2,500 ns (table 5);
  the clocks come from the board's own 3.3 V, so they never run into an unpowered microphone.
- **0.1 µF X7R** at each VDD, closest to the ground pin (figure 12); the port at the bottom, the
  sound through a hole in the board under the microphone.
- **16 bits are enough:** the microphone spans ~91 dB, 120 dB SPL down to its 29 dBA of noise.

## Speakers

Two small speakers at the ears, **open, beside the ear and not over it,** so that the wearer
hears the street; each behind a **MAX98357A**, an I2S amplifier of class D, mono, its channel and
its gain set by its pins, on the module's I2S beside the microphones. The speakers' size and the
gain are chosen with the ear piece; the amplifier's figures from Maxim's datasheet, read when
drawn.

## Buttons

Eight buttons, four behind each ear (see [construction](CONSTRUCTION.md#on-the-head)). A blind
wearer finds them by where they sit; each press is confirmed by a short vibration pattern of its
own, for a deaf wearer too. Two serve every day; the rest are for whoever wants them (see
[software](SOFTWARE.md#buttons-and-vibration)).

| part | package | count | what it does |
|---|---|---|---|
| C&K KSC2 | SMD, 6.2 × 6.2 × 3.5 mm, soft actuator | 8 | sealed tactile switch, IP67 against sweat; the stiffer KSC241J (3 N) so that a cap or a headrest does not press it |
| TPD4E05U06 | | 2 | ESD, one four-channel array for each side's four lines, at the connector |

- **Each button between a GPIO of the module and ground,** on the pin's pull-up, with 33 Ω at the
  module, the house rule for a line that leaves the board. Eight pins.
- **The ear's board,** one behind each ear: the four buttons and the microphone on one small
  board, one lead to the main board: 3.3 V, ground, the I2S's SCK, WS and SD, the four buttons, nine
  ways; the same board left and right, a 0 Ω choosing the microphone's channel.

## Vibration

Four vibration motors in the headband give the signals: a warning, Soňa's sound, Nikita's beat.
They need no looking, and their patterns can differ: long and short pulses, different repeat
rates.

| part | package | count | what it does |
|---|---|---|---|
| KOTL C1027B603F (LCSC C2836604) | Ø10 × 2.7 mm | 4 | coin motor, ERM: 3.0 V rated, 2.7–3.3 V, 90 mA, 9,000 rpm |
| DRV2603 | WQFN-10, 2 × 2 mm | 4 | the driver, one per motor: PWM in, an ERM or an LRA out, 2.5–5.2 V (SLOS754C) |

- **One on each side of the head:** left, right, the forehead (on the cameras' arc, off the skin)
  and the nape, so that a warning buzzes on the side it comes from; with two microphones Soňa can
  tell the side a sound came from, and Nikita's beat can take all of them, the "one" stronger.
- **PWM from four of the module's PWM channels** (the driver takes 10–250 kHz) and one EN shared
  by all four, with 100 kΩ to ground, so the drivers stay off while the pins float from reset;
  LRA/ERM tied low for ERM.
- **The duty sets the drive:** 100 % full forward, 50 % nothing, 0 % full reverse; the motor
  runs at ~94 % for its 3.0 V, 100 % only for the 20–50 ms of overdrive at a start; braked at 0 %
  with EN high, so short pulses stay crisp.
- **From the cell's rail,** SYS, 3.5–4.4 V (see [power](#power)), not through a regulator, so the
  motors' current stays off the sound and the module. The driver asks for the motor's highest
  voltage plus 250 mV: 3.25 V for the 3.0 V, 3.55 V for the overdrive, which is weaker while the
  cell is near its bottom.
- **One 100 nF** right at each driver's VDD, the only capacitor it asks for.
- **Starts are spread,** 50 ms apart when more than two start (see
  [software](SOFTWARE.md#buttons-and-vibration)); an LRA fits the same board, LRA/ERM high.

## The IMU

An **LSM6DSV16X** (ST DS13510 Rev 4) on the module's I2C: the head's tilt from gravity, its turns
from the gyroscope (see [software](SOFTWARE.md#the-heads-tilt)), the radars' targets set in the
head's frame by it, and a fall. Its rate noise is 2.8 mdps/√Hz and its acceleration noise
60 µg/√Hz in the high-performance mode (DS13510, its mechanical characteristics).

## The USB

A **USB-C socket** on the headband, the device's side: CC1 and CC2 each 5.1 kΩ to ground, an ESD
array at the socket. With the suit an ordinary cable runs from it to one of Baťa's USB 3 ports,
through the backpack's grommet with the glasses' cable (see
[Baťa](../bata/HARDWARE.md#which-computer)), USB 3.0 on the module's dual-role port. On her own
the socket charges her, and a computer reaches her through it for service. With a USB-C she is not
watertight (the owner); a magnetic adapter is the wearer's choice.

## Power

Her own cell, so that she runs with no cable, charged from the USB's 5 V:

| part | what it does |
|---|---|
| TI BQ25895 | the charger, 3.9–14 V in, its input limit set to the port's (900 mA on USB 3.0), the cell's peaks covering the rest; its SYS the board's rail, 3.5–4.4 V (SLUSC88C) |
| ADI MAX17055 | the fuel gauge: the cell's charge and its voltage, on I2C |
| a Li-ion cell | its size set by the measured draw, below |

- **The module's supply** straight from SYS: the LGA1126B takes 3.1–5.5 V, so no boost. The
  Tiny1126B's 4.5 V minimum lies above SYS and would take a boost of her own on SYS; the charger's
  boost (OTG) is not used, its output being on VBUS, which she never drives.

- **SYS against 3.1 V:** on the cell alone SYS follows the cell, and a nearly empty cell under the
  lights, the motors and Wi-Fi may dip below the module's minimum; measured, and a buck-boost on the
  module's supply if it does.

- **The cell's window:** the gauge shuts her down by its state of charge at ~8 %, about 3.57 V at
  rest (an assumed curve; the chosen cell's decides), not at a fixed voltage. A cold cell has three
  times the resistance and sags ~0.3 V under a peak of 3.4 W, so a cut at 3.4 V at rest, ~2 %, would
  drop SYS to 3.05 V, under the module's 3.1 V, and the module would restart over and over; at 8 %
  the cold peak leaves SYS at 3.24 V. What it costs is the last ~8 % of the charge. In that last
  tenth the vibration is weaker, the motors' drivers wanting 3.25 V of VDD for the 3.0 V motor and
  3.55 V for the overdrive. The 1YN's operating VBAT is 3.0–4.8 V and its specification 3.2–4.2 V
  (Murata, Rev. E), SYS reaching 4.4 V while it charges. `calc/power_check.py` runs the curve.

- **On a USB host port** the BQ25895's detection leaves 500 mA, an SDP or an unknown adapter
  (section 8.2.3.3 of SLUSC88C): 2.5 W. The firmware raises IINLIM to 900 mA over I2C; the lower of
  IINLIM and the ILIM pin's limit counts, so the ILIM resistor is set for 900 mA or more (the pin
  does not support under 500 mA). With a flat cell the LGA's typical 1.55 W boots from the 2.5 W;
  the Tiny's 3.1 W would not. SYS carries at least 20 µF at the charger (SLUSC88C, the SYS pin) and
  more at the module for its boot peaks, measured; PMID 8.2 µF, the OTG unused.

- **The charger's pins** (SLUSC88C): OTG tied low, since the boost runs when OTG_CONFIG is 1 and OTG
  is high with no source on VBUS, and would put 5 V on the socket; CE pulled low, it must not float;
  STAT and INT 10 kΩ up to the 3.3 V; ILIM a resistor for 900 mA or more; TS the cell's thermistor
  (103AT-2) in its divider from REGN; QON, which resets SYS on a long press with no VBUS, a
  candidate for the hard off.

- **The module's housekeeping pins:** VBAT_RTC from the 3.3 V rail through 100 kΩ with 10 µF and 100
  nF, as the LGA1126B manual's reference carrier does (its schematic, to check; 1.2 µA typical);
  RESETn, pulled up inside by 1 kΩ, open or on a button; Recover and Mask-rom, 1.8 V, open.

- **The logic's levels,** read in the sheets: the radars 1.8 V only (the chip's VDDIO 1.71–1.89 V);
  the IMU (VDDIO 1.08–3.6 V, DS13510), the microphones (1.65–3.63 V), the motors' drivers (inputs
  1.8 V compatible, 5 V tolerant, VIH 1.2 V, SLOS754C), the charger (I2C and logic pins to 7 V, VIH
  1.3 V, SLUSC88C), the speakers' amplifiers (MAX98357A: VDD 2.5–5.5 V, inputs VIH 1.3 V and VIL 0.6
  V, to VDD + 0.3 V) and the gauge (MAX17055: 2.3–4.9 V from the cell, SDA and SCL VIH 1.5 V, to 6
  V, rev 0) all take 3.3 V as well as 1.8 V.

- **Two rails of logic.** 1.8 V from the module's VCC_1V8 (400 mA, a few mA of load) for the
  cameras' control. **3.3 V** from a **TPS7A2033** on SYS (300 mA, 1.6–6.0 V in, 145 mV dropout at
  300 mA in the SOT-23, 7 µVrms noise, 95 dB PSRR at 1 kHz, SBVS338H; EN tied to its input, since
  its smart pulldown holds it off when EN floats) for the rest: the 1YN's VDDIO (1.71–3.63 V, Murata
  Type 1YN datasheet), the microphones, the IMU, the charger's and the gauge's I2C, the amplifiers'
  logic, the ear boards, the module's RTC. The LGA gives no 3.3 V and the 1YN's SDIO bank is 3.3 V,
  so the rail is needed. **A linear regulator, not a buck-boost:** the load is some tens of mA, the
  dropout a fraction of its 145 mV at that load, and the shutdown at 8 % keeps SYS at 3.2 V or more,
  so the rail holds 3.3 V over nearly the whole window (to be measured); with no switch there is no
  ripple on the microphones. A buck-boost (the TPS63031 or the TPS63051, $1.0–1.3 against $0.21, and
  an inductor) stands in reserve if the load grows.

- **The regulator's ripple cut needs headroom:** the TPS7A20's PSRR (65 dB at 100 Hz, 92 dB at 1
  kHz, 60 dB at 100 kHz, SBVS338H) is given for VIN = VOUT + 1.0 V, which SYS gives only near 4.3 V
  and above; at 3.8 V of SYS the headroom is 0.5 V, at 3.5 V 0.2 V, and the cut shrinks with it, to
  nothing in dropout. The only analog part on the rail is the pair of microphones, whose own supply
  rejection is −100 dBFS (TDK's feature list), and the rest is digital, so the rail's cleanliness
  does not drive the design; should the recordings show the supply's noise, a boost to ~4.5 V ahead
  of the regulator gives it 1.2 V of headroom at every charge, as the suit's modules have behind
  Mamka's converters (the LP2985 from 6 V, the TPS7A2033 from 4 V).

- **The radars, the motors and the light** straight from SYS.

- The nPM1300 takes 5.5 V at most on its input and stays out (see [WHY](WHY.md)).

- **The cell on the head** carries 12–23 Wh for 8 h, the class of a headset (Meta Quest 2 14 Wh,
  Quest 3
  about 19 Wh; UploadVR, GSMArena), so it is bought and mounted as one:
  - a cell certified to IEC 62133-2 (external short circuit, crush, thermal abuse, over-charge and
    forced discharge) with a protection circuit against over-charge, over-discharge, over-current
    and short circuit; a certificate for the bare cell may not cover the circuit,
  - a thermistor on the cell, to the charger's TS pin: the BQ25895 suspends charging outside its
    temperature window, and its safety timer is 12 h (SLUSC88C),
  - a fuse in the cell's path, and the gauge's alert on a low voltage,
  - a hard case round the cell, with room to swell, at the nape and not over skin or ear,
  - LiFePO4 is not used: the BQ25895 charges only to 3.84–4.608 V (see [WHY](WHY.md)).

| what | draw |
|---|---|
| the module | Boardcon's typical: 620 mA at 5 V on the Tiny1126B (~3.1 W), 310 mA on the LGA1126B (~1.55 W), the conditions not given; Forlinx's FET1126B-S, another module of the chip, 0.5–1.97 W |
| four radars | 4 × 5.1–44 mW in configuration 1 |
| two cameras and the detector | 0.4–0.8 W for the pair, an estimate, to be measured |
| the light | infrared ~0.3–0.5 W at night; white ~0.5 W |
| the 1YN | 0.1–0.3 W, an estimate |
| **the cell** | **8 h of walking by day takes 1.5–2.9 W: ~12–23 Wh used, so ~13–25 Wh of cell with the last 8 % kept back, ~65–125 g; 8 Wh lasts ~3–5 h; colder, less; sized when measured (`calc/power_check.py` in the desk)** |

## The pins and their voltages

The radars and the cameras' control are the only parts fixed at 1.8 V; everything else takes 3.3 V.
Each bus then sits on pins of its own voltage and no level shifter stands anywhere (the LGA1126B's
pin table and the parts' sheets):

| bus | voltage | pins of the LGA1126B |
|---|---|---|
| radars, SPI0 | 1.8 V | GPIO4_A7 CLK (AA20), A4 MOSI (W22), A5 MISO (V22), A6 CS0 (Y20), A3 CS1 (W20) |
| radars, CS2, CS3 and the four DIO4 | 1.8 V | the six FSPI pins as GPIO: G2, H1, H2, J1, K3, L3 |
| cameras' control, one I2C for both | 1.8 V | I2C1_M2: GPIO4_A0 SDA (Y21), A1 SCL (V21); the clocks on B0 and B1 (AA21, Y22), the trigger on A2 (W21) |
| Wi-Fi and Bluetooth, the 1YN | 3.3 V | SDIO B17, A17, B15, B16, C16, C18; WIFI_REG_ON AA6, BT_RST AA7, BT_WAKE_HOST AA8, BT_WAKE AB5; UART2 A13, B13, A15, B14; PCM2 A7, A8, B8, C9; the sleep clock from CLK_32K_OUT AB8 |
| microphones and amplifiers, I2S | 3.3 V | SAI0 on the GPIO7 pins |
| the IMU, the charger, the gauge, I2C | 3.3 V | I2C2: D1 SCL, F3 SDA |
| the motors' PWM | 3.3 V | D2 (PWM0_CH2), E3 (PWM0_CH3), H22 (PWM0_CH1), J22 (PWM2_CH4), pins of the display bus, unused |
| the buttons, the charger's control, the interrupts | 3.3 V | GPIO pins of the 3.3 V banks, the buttons on the chip's pull-ups |

- **The three devices on I2C2 must not clash:** the BQ25895 answers at 0x6A (SLUSC88C); the IMU at
  0x6A or 0x6B by its SA0 pin (DS13510), so SA0 goes to VDDIO and it sits at 0x6B; the MAX17055's
  address is in neither sheet we hold, to be read. The pull-ups of I2C2 go to the 3.3 V rail, those
  of the cameras' I2C1_M2 to VCC_1V8.
- **The cameras' I2C is not on I2C3 and I2C4:** their pins are also SPI0's, which the radars take;
  both cameras share I2C1_M2 and need different addresses.
- **All 16 digital pins of the 1.8 V banks are used;** the six SDMMC0 pins, 3.3 V or 1.8 V, are a
  reserve if the module switches them by software.
- **The radars' RST_N** is held up through 1 kΩ to the module's own Vref and their LDO_EN tied to
  Vin, so neither takes a pin (UG105041, table 5).

- **The 1YN's start:** VBAT up before or with VDDIO, VDDIO never held high before VBAT, and
  BT_REG_ON and WL_REG_ON pulled down inside by 200 kΩ (Murata Type 1YN datasheet, pins 14 and 28,
  section 10, Power-On Sequences). The 3.3 V rail takes SYS as its input, so it follows VBAT, and
  the module stays off until the module's pins raise the REG_ONs.

## Open questions

- the draw, measured: the module, the radars, the cameras with the detector; then the cell,
- the pin plan above, checked when the board is drawn: the AR0234 modules' I2C level and whether two
  share a bus (their addresses, their clock), the FSPI pins at the boot ROM's look, the SDMMC0 pins'
  switch to 1.8 V, the CLK_32K_OUT's amplitude and accuracy against the 1YN's sleep clock,
- SYS under the load against the module's 3.1 V, measured,
- the microphone's successor to the ICS-43434, an I2S part of 1.65–3.63 V with a bottom port,
- the cameras' AR0234 modules: their I2C level, their addresses, their clock,
- the cameras' supply: the AR0234 modules' rails and current, which are not on the 3.3 V regulator,
- the BQ25895's D+ and D− on the USB socket: on the socket's data pair, so that its detection at
  plug-in must not trouble the module's USB, with the DSEL pin and a multiplexer, or left open as an
  unknown adapter at 500 mA,
- the MAX17055's I2C address, against the charger's 0x6A and the IMU's 0x6B,
- the 1YN as the phone's headset and a source for the wearer's own headphones at once, Infineon
  stating it neither way: tried on a board with BlueZ and PipeWire,
- Boardcon: the LGA1126B's availability in small numbers, its price and height, a reference carrier,
  and the slip in its manual,
- the power key (PWR_EN, or PMIC_PWRON on the Tiny1126B), what holds her off, and whether QON serves
  as the hard off,
- the radars: the four frames staggered so that they do not blind each other,
- the cameras: AR0234 modules with a dual-band filter and a trigger wire, the cables of ~30 cm,
- the light's driver, and the infrared's reach measured,
- the 1YN's Bluetooth driver on the module's kernel (`hci_bcm`, "infineon,cyw43439-bt", 2024),
- the speakers: their size, the MAX98357A's gain, and their place at the ear with the glasses,
- the motors' PWM pins and the buttons' GPIOs on the module,
- a transmitter for the Czech beacons for the blind (VPN, 86.79 and 433 MHz): a thought, waiting
  for the commands' coding.

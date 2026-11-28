<div align="center">

# Nataša: hardware

**The board in the headband:** the module, the radars, the cameras, the light, Bluetooth and
Wi-Fi, the microphones, the speakers, the buttons, the motors, the IMU, the USB and the power.

↑ [Nataša](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## The module

A **Boardcon Tiny1126B**, the module bought and the board ours (Boardcon's *Tiny1126B Reference
User Manual* V2.202606; Rockchip's RV1126B datasheet Rev 1.3):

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

## Microphones

Two, one behind each ear on the ear's board with that side's four buttons (see
[buttons](#buttons)), for stereo, where hearing aids sit:

| part | package | what it does |
|---|---|---|
| ICS-43434 (TDK InvenSense) | 3.50 × 2.65 × 0.98 mm, port at the bottom | MEMS microphone with a 24-bit I2S output (DS-000069 Rev 1.2): SNR 65 dBA in high-performance mode, EIN 29 dBA SPL, sensitivity −26 dBFS ±1 dB, overload at 120 dB SPL; 1.65–3.63 V, 490 µA typical at 1.8 V (tables 1 and 2) |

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
| TI BQ25895 | the charger, 3.9–14 V in, its input limit set to the port's (900 mA on USB 3.0), the cell's peaks covering the rest; its SYS the board's rail, 3.5–4.4 V; its boost, OTG, 4.5–5.5 V up to 3.1 A |
| ADI MAX17055 | the fuel gauge: the cell's charge and its voltage, on I2C |
| a Li-ion cell | its size set by the measured draw, below |

- **The module's 5 V,** VCC5V_SYS 4.5–14.2 V: from the charger's boost or from a small boost of
  its own on SYS, settled when drawn; the USB-C's VBUS never driven by her.
- **The 3.3 V** for the microphones, the buttons and the IMU from the module's VCC3V3_SYS, or a
  regulator of hers.
- **The radars, the motors and the light** straight from SYS.
- The nPM1300 takes 5.5 V at most on its input and stays out (see [WHY](WHY.md)).

| what | draw |
|---|---|
| the module | 0.5–1.97 W for Forlinx's RV1126B module (FET1126B-S); Boardcon gives 620 mA at 5 V, ~3 W, as typical |
| four radars | 4 × 5.1–44 mW in configuration 1 |
| two cameras and the detector | measured |
| the light | infrared ~0.3–0.5 W at night; white ~0.5 W |
| **the cell** | **~8 Wh for 8 h at ~1 W, ~40 g; ~16 Wh at ~2 W, ~80 g: sized when measured** |

## Open questions

- the draw, measured: the module, the radars, the cameras with the detector; then the cell,
- the module's 5 V: the charger's boost or a boost of its own,
- the radars: their logic's voltage against the module's banks, the SPI's chip selects and the
  DIO4 lines on the module's pins, the four frames staggered so that they do not blind each other,
- the cameras: AR0234 modules with a dual-band filter and a trigger wire, the cables of ~30 cm,
- the light's driver, and the infrared's reach measured,
- the 1YN's Bluetooth driver on the module's kernel (`hci_bcm`, "infineon,cyw43439-bt", 2024),
- the speakers: their size, the MAX98357A's gain, and their place at the ear with the glasses,
- the motors' PWM pins and the buttons' GPIOs on the module,
- a transmitter for the Czech beacons for the blind (VPN, 86.79 and 433 MHz): a thought, waiting
  for the commands' coding.

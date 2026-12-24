<div align="center">

# Nataša: why not

**The graveyard: what was weighed and set aside, and why.**

↑ [Nataša](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

Each entry says what it was and why it went, so that nobody digs it up without knowing. Where a
thing waits in reserve, it says so.

- **Nataša on line 8 with an STM32H562**: the sound in packets of 198 B a
  millisecond, her buttons in her frame of data, the motors as her chip 0x03, all through Mamka.
  The headband's cameras want a picture, far more than line 8's slot of 256 B a cycle carries; on
  a Rockchip module with Linux she talks to Baťa over USB, the sound with it.
- **Míša, a unit of his own on the forehead**: a 60 GHz radar, an ultrasonic
  sensor and an IMU on an STM32 of his own on a tap of line 8, a sphere of distances round the head
  in every frame. A unit and a line for one sensor's work; a narrow beam needs an antenna of
  ~25 mm for 10° at 60 GHz, and a radar of zones and angles was big, hungry and dear.
  His IMU and his eyes went into Nataša, and the radar came back in her as four
  small modules with their antennas in the package.
- **The Luckfox Core1106** as the module: a Cortex-A7 and an NPU of 1 TOPS, one USB 2.0. The
  Tiny1126B has four A53, 3 TOPS, a USB 3.0 and its pins made ready for Wi-Fi and Bluetooth.
- **The Tiny1126B as the final module:** two board-to-board connectors, 34 × 30 mm and
  thick, and a supply of 4.5–14.2 V that needs a boost on a rail of 3.2–4.4 V. The headband must be
  small and low; the LGA1126B of the same chip is 30 × 28.75 mm, soldered flat, and
  takes 3.1–5.5 V straight from the cell's rail. The Tiny1126B stays for the first trials.
- **RV1126B modules with half-holes:** Graperain's GR1126B, 42 × 42 mm with 160 holes
  at 1 mm, and Forlinx's FET1126Bx-S, 40 × 40 mm with 140 holes and 97 LGA pads. They solder by hand
  and show their joints, but they take twice the area of the LGA1126B and both want 5 V (Forlinx
  4.75–5.25 V), a boost again; neither gives its price or height.
- **A stronger module, Boardcon's LGA3576:** an RK3576, four Cortex-A72 and four A53, an NPU of
  6 TOPS, 45 × 30 mm, 3.4–5.5 V. Its typical input is 1720 mA, ~6.9 W at 4 V, the conditions not
  given (its hardware manual V1.202610, 3.1), and a whole board of the chip idles at 2.7 W
  (LinuxLinks, the Radxa ROCK 4D), against 1.5–2.9 W for the whole headband; each watt more is
  ~8 Wh of cell for a day, ~40 g, and heat on the skin. It wants 3.4 V, which SYS undershoots at
  the cold peak, and the other RK3576, RK3588S and Genio 510 modules are bigger still. The work
  beyond the RV1126B goes to Baťa with the suit.
- **A helper board beside the module,** such as the NanoPi NEO Core2 (Allwinner H5): the same
  Cortex-A53 without an NPU, its only camera input an 8-bit parallel YUV422 one that the board does
  not bring out (H5 datasheet V1.0, 2.1.7.1), and a supply of 5 V. A second Linux and a board on the
  head for no gain.
- **The charger's own boost for the module's 5 V:** the BQ25895's OTG boost puts its
  output on VBUS, which she never drives; a boost of her own would be a part for a supply the
  LGA1126B does not need.
- **A LiFePO4 cell in the headband:** the safer chemistry, but the BQ25895 charges only to
  3.84–4.608 V, so it would want another charger, and the same energy takes a heavier cell. A
  certified lithium-ion cell with a protection circuit, a thermistor and a hard case is the choice
  (see [hardware](HARDWARE.md#power)).
- **GNSS in the headband,** with its antenna: a draw and a part on the head for what the phone
  already has. The phone keeps the navigation and its maps, and she is its headset; a fix in a
  street is metres off anyway, which no navigation for the blind trusts at a crossing.
- **An app of our own in the phone.** The phone's navigation and assistant answer her as any
  headset; her settings are a web page, her service SSH.
- **A chip of Bluetooth LE alone,** Nordic's nRF or Espressif's ESP32-H2, and **Zigbee:** a
  headset needs the classic Bluetooth. One module, the 1YN, is the headset and the internet.
- **The TI IWRL6432** radar: scarce in stock, its firmware fixed, no SYNC_IN, its pinout under NDA.
- **The other radars looked at:** Acconeer's A121 on the XM125, narrower; Ai-Thinker's Rd-60 and
  Rd-61, a UART and ~8 m; Socionext's SC1240AR3, no distributor; NJR4652, a GPIO only; Calterah's
  Rhine-Mini, ~0.8 W; KaiKuTek's K60168, made for gestures.
- **The onsemi AR0234,** the first sensor: onsemi lists it as Last Shipments, its variants
  lifetime buys (its product page). The AR0235 keeps its format, resolution, rate and wiring, and is
  in production.
- **Cameras of 4K or 5–6 Mpx.** Small sensors of that size have a rolling shutter, which skews
  while the head bobs, and small pixels, weak at night; the detector takes 320–640 px anyway.
- **Four cameras round the head, like a fly's eyes.** The ISP takes two at most; cameras need
  light, give no speed straight and film everyone round, and the radars already watch the sides
  and behind, in the dark and fog too. A thought, kept.
- **A light under each camera.** Rain and snow right before a lens light up; one star sits between
  them.
- **A white light of 1–2 W,** a wide mobility light for the night-blind (retinitis pigmentosa;
  PubMed 16320143): it wants an aluminium arc for its heat and a bigger cell. Waits as a thought,
  for a version of its own; the white of ~0.5 W is fitted.
- **The jack, the DAC and the amplifier** for wired headphones, a TAD5142 and a TPA6132A2 on
  request. The speakers at the ears take their place, Bluetooth headphones beside
  them.
- **The nPM1300** as the charger: it takes 5.5 V at most on its input; the BQ25895 takes 3.9–14 V.
- **I2S extenders** between Baťa and the headband. Overpriced; the sound rides on the USB.
- **A DAC with registers** over I2C or SPI, when she had one: the TAD5142 and the TPA6132A2 were
  set by their pins, so nothing had to be written after a reset; the MAX98357A is set by its pins
  the same way.
- **Three-colour LEDs at eye level,** which Nataša started with. Vibration does their job better:
  it needs no looking, and it works for the deaf and the blind alike.
- **A linear actuator (LRA)** instead of the coin motors. It starts faster and fits the same
  board, LRA/ERM high and the driver finds its resonance itself; it waits in reserve.
- **Bluetooth as the only sound with the suit.** It adds 150–220 ms through SBC; her speakers
  stay, and headphones are for whoever wants them, paired with Baťa.
- **Four motors started at once.** Their starting currents add up on the cell's rail; they start
  50 ms apart.
- **The microphone and the buttons on leads of their own**, a microphone's small
  board and a cable of its own to each side. Both sit behind the same ear, so one
  board carries them, on one lead of eight ways.
- **A dot projector** beside the cameras. The sun washes it out outdoors, and two cameras are a
  stereo pair on their own; two projectors' dots would not spoil each other, only coded light and
  time-of-flight cameras do.
- **The charger's D+ and D− in parallel with the module's data pair:** its detection is active, and
  after a DCP it offers a handshake for 9 or 12 V on those pins, both bits on by default; a
  quick-charge adapter would put up to 12 V on a socket drawn for 5 V before Linux runs. Left
  unconnected, the charger takes any source for an unknown adapter at 500 mA and the firmware writes
  the limit.
- **A linear regulator for the 3.3 V rail (the TPS7A2033):** SYS reaches 3.24 V at the cold peak of
  the 8 % cut, under 3.3 V and the dropout, and the regulator's ripple cut, given for 1.0 V of
  headroom, is gone there. A buck-boost holds 3.3 V over the whole window.
- **The microphones and the cameras on one converter:** the cameras' current steps lie in the audio
  band, where the microphone's only margin is its own supply rejection, and a filter with its corner
  at 1.6 kHz does not take them out. The microphones have the logic's converter, which is steady.
- **Debian on the module:** packages, loadable modules and services for a computer whose use
  changes; she does one work, on 2 GB of memory and a cell on the head. **Yocto** builds the same
  small system as Buildroot with far more to learn and to keep. **The mainline kernel** does not
  have the RV1126B's pins, its device tree or its NPU.
- **The detector and the pictures' sums in the kernel:** the NPU already reads the memory the camera
  writes, so nothing would be faster, and a mistake there would stop the whole headband.
- **The whole system as one file in the memory:** right for a unit with one small program; hers
  carries the NPU's library, the models, the Bluetooth and the sound, which would fill the memory.

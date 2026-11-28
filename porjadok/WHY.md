<div align="center">

# Porjadok: why not

**The graveyard:** what was considered for the household's rules and why it is not used.

↑ [Porjadok](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

Each entry says what it was and why it went, so that nobody digs it up without knowing. Where a
thing waits in reserve, it says so.

## The lines

- **M-LVDS** for the lines. Considered for its speed; classic RS-422/485 stayed because of what
  the drivers and the parts around them consume, and the THVD145x reach 50 Mbit/s anyway.
- **The RP1's UARTs for the lines,** on the Raspberry Pi. They reach 6.25 Mbit/s at most,
  without DMA; the lines end at Mamka's STM32H562s at up to 19.66 Mbaud, and Baťa gets whole
  cycles over SPI.
- **The Raspberry Pi as the SPI slave.** The Linux driver did not support it; the
  computer is the master and Mamka raises "data ready" when a cycle waits.
- **Category 5e or 6 Ethernet cable** for the lines, with 100 Ω terminations. It would do; a
  flat cable takes IDC sockets along it, so a unit taps in without a connector of its own. The
  Ethernet cable stays as the fallback.
- **The 3M 1785, twisted pairs in a shielded flat cable** (to 28 Oct 2026), with the shielded
  but untwisted 3M 3517 as a variant to try. Both are 28 AWG and sold by the roll of 30 m, the
  1785/14 ~$450 by estimate for a metre or two an arm. The unshielded 3811/16 has 26 AWG, ~37 %
  less resistance, and is sold by the metre (€7.12 at Farnell, 28 Oct 2026); the twist and the
  shield are given up for it, held to the same two tests (see
  [hardware](HARDWARE.md#cable-and-connectors-in-the-suit)).
- **Four long lines** (to 24 Oct 2026), up to four modules a line and a glove behind a forearm's
  module, wherever the units sat on the body, all at 19.66 Mbaud. A line then crossed the
  suit's pieces, so a suit in pieces would have needed connectors along it; eight short lines, a
  line a piece, go straight to the backpack.
- **The body's six lines on processor 1, the head alone on processor 2** (24 Oct 2026, the same
  day). The limbs are processor 1's and the head and the trunk processor 2's, a suit for the head
  and the trunk needing processor 2 alone.
- **The shoulders on the trunk's line in front** (24 Oct 2026). They go with the arms now, the
  arm's cable running from the backpack over the shoulder and down the arm, which chains the
  units along it and eases processor 2, whose work is the most varied (25 Oct 2026).
- **Three units a line at 9.83 Mbaud** (24 Oct 2026), the half rate for margin on the cable. A
  driver draws its ~37 mA only while it sends, so a frame in half the time costs half: every
  line is at 19.66 Mbaud again, four slots of 128 B, ~75 % of a line free in a usual cycle.
- **The glove behind the forearm's module** (to 24 Oct 2026), on the module's
  UART, the module sending it in the line's fifth slot. The glove is now a unit on its arm's
  line with its own drivers: the module carries nothing for it.
- **One connector for the whole suit, the Amphenol PT 24-61, or one a processor** (to 24 Oct
  2026). A connector a branch, eight in the backpack's shell, lets the suit come apart in its
  pieces; the Weipu SP21 of 12 pins is the part, the GX16 for the trials.
- **The Amphenol PT 12-10 a branch** (24 Oct 2026), a bayonet and IP67: over 10,000 CZK for eight
  pairs against ~2,500 CZK for the SP21, which is IP68 and screws on.
- **IDC sockets of 2 × 8 at the taps** (to 30 Oct 2026), pressed onto the cable where each unit
  plugged in, every unit coming off for the wash. The units are potted, stay on the harness and
  are rinsed with it, so a connector opens only at assembly and repair and the smallest part does:
  the Picoflex PF-50, 1.27 mm, the cable's own pitch, feed-through. A unit's board edge in a 3M
  card-edge IDC on the line, weighed on 29–30 Oct 2026, stood 18 mm tall.
- **The Picoflex in gold** (30–31 Oct 2026), 90327-3316 on the cable and 90814-3816 on the unit,
  100 cycles, $2.81 a tap against $1.05 in tin at one to nine (JLCPCB, 31 Oct 2026). Thirty
  cycles in tin do for assembly and repair, the joint under the gel, and tin mates with tin
  (Molex catalogue MX10).
- **Six grounds in the cable** (the 3M 1785/16, 16 wires). Ten pins a branch take two wires into
  each supply pin, so the cable has 14 wires and four grounds: on a metre at ~0.38 A the drop is
  ~57 mV against 51 mV, and a unit sits ≤ ~30 mV off Mamka's ground at the worst line. Taken
  again on 28 Oct 2026 with the 3811/16: a ground between the pairs and two in the supply.
- **The clock drivers' DE on a pin a line** (24 Oct 2026, morning, and once more on 7 Nov) **or tied
  on** (24 Oct, the afternoon): one pin a processor switches her lines' clocks together, which is
  enough (the owner, 7 Nov 2026).
- **Mamka's data drivers with no DE,** always on (to 7 Nov 2026): ~20–25 mA a line into the far
  terminator whatever was sent. Since 7 Nov each is a THVD1452 with a DE of its own, on only while
  Mamka sends to its line (the owner: every RS-485 its own DE).
- **Two THVD1452 on a unit** (to 7 Nov 2026): the first received from the master and drove the
  return pair on its own Y/Z, the second only received the return pair for the echo. A THVD1450
  on the return pair does both on the same A/B, its receiver always on, and another receives from
  the master: three THVD1450, one part on every unit, smaller and cheaper (the owner).
- **The digital rail at 3.7 V** (to 10 Oct 2026). It saved ~0.3 W across the suit against 4 V, but
  at the worst corner the cable, the filters and the connectors left the modules' TPS7A2033 ~3.35 V,
  under the 3.45 V its dropout (at most 145 mV) needs and the 3.6 V its ±1.5% asks (SBVS338H, 5.5),
  and the head's motors ~3.5–3.6 V, short of the 3.55 V their overdrive needs (SLOS754C). 4 V gives
  both room for ~0.3 W. The analog rail stays at 6 V: 5.5 V would save only ~0.06 W, and the
  headroom helps the analog LDO reject ripple.

## The frame and the output

- **A short START pulse.** Conversions run only while START is high; a pulse would stop the
  measurement after the first conversion (SBAS459K, 9.4.1.1 and 9.4.1.5). START stays high.
- **More than one byte per joint axis** on the output. Over 120° a byte's step is 0.47° and its
  rounding 0.14° RMS, under what IMUs and EMG deliver; more bits would carry noise, and the
  Hailo, where one is fitted, hands out UINT8 as it is.
- **Three angles for the shoulder and the hip.** Any three angles in a row have a pose where the
  first and third axes line up, and for the shoulder in the ISB convention it is the arm hanging
  at the side. They go out as a swing and a twist instead, with the unreachable pose put behind
  the head or the back.
- **A second number in the output frame.** RTP carries a sequence number and a timestamp, the
  one to see a loss, the other to place the data in time. CI-BTP carries the sample number
  alone, at the owner's wish: a lost snapshot frame shows as a jump in it, a lost event is caught
  by the event packet's own counter, and a meta packet comes again within a second.
- **Signing the firmware.** MCUboot checks a SHA-256 and a signature on every image. The suit
  takes images from Baťa alone, and whoever has Baťa has the suit with or without a signature,
  so the CRC-32 guards against a bad transfer and nothing more; a signature would cost a key and
  a verification in every unit.
- **Framing on the lines.** Byte stuffing or a sync word, as HDLC or COBS do, is not needed: the
  slots say where a frame begins, and every kind of frame has one length and its own CRC.
- **Labelling the contact points by hand.** The rule that marks them, a limb that neither hangs
  nor is held must rest on something, marks the recordings as well, so nobody labels.
- **Three SPIs into Baťa,** Mamka's two processors as slaves of his header, the limbs on one at
  37.5 MHz, the head and the trunk striped over two at 11.1 MHz through the ROCK's translators
  (until Nov 2026). One Ethernet carries the whole suit, ~23 % of it, its frames as they came in
  one datagram a cycle (see [Mamka](../mamka/WHY.md)).
- **A START wire between Mamka's processors** for the first *start* on both halves of the suit
  (until Nov 2026). One processor starts both senders by one timer's trigger.

## The frames and the modes

What was tried for the frames and the modes and left:

- **The frame of 40 B with an info byte to each channel,** the ADS1299's status word
  regrouped into every frame. No byte a channel is needed: an electrode come off shows in its
  own channel, and the lead-off check's bits go in the diagnostics.
- **A control frame of 6 B and containers of eleven types.** Two frames, 34 B and 8 B, now
  carry the data and the whole setting both ways, a command, a chip and its registers; firmware
  has a frame of its own, 519 B.
- **A universal list of container types for the whole suit** (22 Oct 2026): the owner wanted no
  universal protocol grown out of it, but the bytes link by link, alike where they can be. A new
  sensor takes a chip's number and a map of registers, and no command of its own.
- **A mailbox of 1–64 B** for the answers (22 Oct 2026). An answer is a frame of 8 or 34 B in
  the free part of the unit's slot.
- **The cycle packed by the map on the lines,** as EtherCAT packs its process data, the units one
  after another and one shared window at the cycle's end (22 Oct 2026, a misreading of the
  owner's map). The map is the table of what is fitted and says what the bytes mean; the fixed
  slots stay on the lines and say who sends when.
- **A unit's number and tables in its flash,** on 22 Oct 2026 also in two copies, A and B, in
  the flash's high-cycle area, with a *save* command. A unit keeps nothing in flash but its
  firmware: the map and every setting live on Baťa, keyed by the UID, and go down at every
  start, so a unit replaced is only a new UID.
- **A tag of 16 bits, the CRC of the UID,** to tell the units apart in *assign*: two units
  with the same tag would have taken the same number. The whole UID cannot clash.
- **The ADS1299's registers in the rotation,** and **the answer to a write as the registers
  read back** (to 24 Oct 2026). The answer is the result in 8 B; whoever wants to check
  reads the registers.
- **START low while stopped.** What it would save the datasheet does not give, and every new
  start would need the sync again; the ADS1298 run on idle through the whole active mode, and
  only the lines' power off and on ends the sync.
- **Two frames of 34 B for a module of two chips** (29 Oct 2026), the second chip's channels in a
  frame of their own, 0x24, back to back with the first in the slot. Sixteen bytes of header and CRC
  and four empty IMU bytes on every module every cycle, a fifth of the limbs' data to Baťa; one
  frame of 58 B, a kind of its own, carries both chips with six, the kind telling the length as with
  every frame (the owner).
- **3,840 SPS as the suit's rate** (to 29 Oct 2026), a band to ~1 kHz for fast movements and the
  twitches of a nervous system that does not work as it should. With two chips a module it doubled
  the data, the lines at 45 %, for a band above the ~500 Hz that
  surface EMG uses (SENIAM's 10–500 Hz; Delsys at 1,926 SPS, Meta at 2,000, OT at 2,048): 1,920 is
  the rate and 3,840 the setting to try, a twitch of a few milliseconds seen at either.
- **The IMUs' step of 60 Hz at 1,920 SPS** (to 29 Oct 2026), thirty-two samples kept at the lower
  rate. The step is 1/120 s at either rate, the frames counted mod 16 at 1,920 and mod 32 at 3,840.
- **The IMUs at 1,920 Hz, sixteen samples a step** (to 4 Nov 2026), a sample every cycle, read as
  it came. Eight a step at 960 Hz, the 800 Hz setting under the same REF, is what Xsens's MTw does,
  sampling at 1,000 Hz and sending 120 (its leaflet), and halves the I3C's load and the units'
  work (the owner); the step, its 12 B and the frames stay.
- **The sock as the foot's only way** (until Nov 2026): a unit in a boot hides badly and chafes
  (the owner). The sock, Kurja nožka, is for bare feet or slippers; in a boot the foot's four IMUs
  ride on the calf's module, whose extension's switch gives it eight places. A hand without the
  glove is done the same on its forearm's.
- **Eight places more in the datagram** (until Nov 2026): twenty units of 60 B and eight would be
  1,480 B, past the 1,472 B one Ethernet frame holds; seven carry the twenty diagnostics over three
  cycles.
- **The neck's module of one ADS1298** (until Nov 2026): eight channels are too few for the neck and
  the upper back (the owner); every module has two, 36 in the suit with the gloves' and the socks'.
- **4 B of IMU steps a frame** (until Nov 2026): five IMUs a step, where a calf with its foot has
  six; 6 B carry eight, a module's frame 60 B and the glove's with it.
- **The foot's and the hand's IMUs on their module's bus** (to 29 Oct 2026), two beyond the joint
  on the strip that crosses it. The hand and the foot want more than a module's four places (the
  owner: losing their detail makes no sense), so a unit of the glove's kind in the limb's fourth
  slot carries them, the sock Nosok up to eight and the glove 20, in frames of 58 B with the hand's
  eight channels; the modules keep four IMUs each.
- **The glove's frame of 34 B of steps alone, and the Bratiški as units behind their Staršaja**
  (to 29 Oct 2026), with numbers of their own from *discover* passed on down their wires and
  "IMUs alone" as a kind of unit. The hand got its own eight channels on the glove's board, so the
  glove and the sock send 0x25, 58 B, eight channels and 28 B of steps, and the Bratiški became
  Staršaja's chips.
- **The Bratiški as Staršaja's chips** (to 4 Nov 2026): 0x07–0x0A, a part of their own, their
  image a firmware's kind of its own kept in her RAM and written through ST's bootloader, her
  state 6 meanwhile, their steps on links of their own. Staršaja reads all the glove's and the
  sock's IMUs herself, two on every SDA at a time (see [Rubaška](../rubaska/WHY.md)), so the
  chips, the part, the kind and the state went with them, the kinds after it moving up one.
- **The line clock as the switch between the modes** (23 Oct 2026): every
  unit on its HSI at 38,400 Bd until Mamka raised its line's clock, then at 19.66 Mbaud, and back
  when the clock went. It took a second setting of every peripheral for the HSI and a change of
  rate on every wire at once, and a unit that missed the change was deaf at the other rate.
  Professional systems start on their own oscillator, lock to the reference and stay on it, as
  a studio's clocks do, and change their states by command at one rate, as EtherCAT and CANopen
  do; so the clock runs from Mamka's start and every wire keeps one rate (24 Oct 2026), a change
  in the software alone.
- **"The first block erases the bank"** instead of an explicit *begin*. A first block lost in the
  broadcast would leave the bank unerased, and sent again it would erase all that came meanwhile.
- **Mamka's record of 768 B in two halves of 384 B,** a half on each SPI with a header and
  a CRC each. Each processor sends one transfer in places of 34 B, processor 2's striped in words
  of 4 B over her two SPIs.
- **The frame of data of 37 B in the active mode** (to 24 Oct 2026): the address,
  an IMU multiplex of 4 B, a rotation of 4 B and a sample number of 16 bits in each. The owner's
  frame of 34 B took its place, the unit's number and the cycle's in every frame, the IMUs'
  steps sent at once after the step (24 Oct 2026, evening).
- **The trimmed frames of data** (24 Oct 2026, afternoon): 30 B a module, 13 B the glove, 7 B
  Nataša, the address left to the CRC, the IMUs and a rotation of 128 B spread a byte at a time
  over 32 and 128 frames, the sample's low byte. A frame that says neither whose it is nor which
  cycle, and slow data spread over a hundred frames, are hard to check and to mend; one frame of
  34 B for every unit's data, and the slow data in the diagnostics every 32 cycles, replaced them.
- **The cycle repacked by the map on the SPIs** (24 Oct 2026, afternoon): the units' payloads
  under one CRC-32, a header of 8 B, late frames 0x20 for the repeats, ~30 % less on the SPIs.
  The frames go as they came again, their CRC guarding the way to Baťa too, in places sized by
  their kind; the data have no repeat on the lines (24–25 Oct 2026).
- **A repeat of a frame of data** (to 24 Oct 2026): the unit kept its last 16 frames and sent
  a bad one again in its slot, Mamka filing it late. A frame that fails its CRC is a gap now,
  which the filters and the model take.
- **CI-UTP, the firmware's container** behind the mark 0xC1A1 (to 24 Oct 2026). A block of
  firmware is a frame of its own kind, 519 B, so the suit has two protocols, CI-STP inside and
  CI-BTP out; the mark is left to CI-BTP's *subscribe*.
- **A bank byte in every command** (to 24 Oct 2026). An IMU switches its page of registers by a
  register of its own like any other, the LSM6DSV16X by FUNC_CFG_ACCESS (DS13510 Rev 4, 9.1), and
  the unit's own chip has one space of registers in ranges, so a read is the chip, the register
  and the count in 8 B.
- **The address by nibbles,** the line and the unit on it (23–24 Oct 2026). A number tied to a
  line breaks when a unit moves; the type and the unit's own number took its place, the line
  Mamka's to know and the slot hers to deal (5 Nov 2026).
- **Line 8 for the headband,** Nataša and Míša in two slots of 256 B, the sound both ways in
  packets of 198 B, each keeping the cycle on its own timer from the suit clock, Mamka's heartbeat
  the correction (until Nov 2026). The headband is one unit now and talks to Baťa over USB, its
  pictures too big for a slot (see [Mamka](../mamka/WHY.md)); line 8 is a reserve.
- **Nataša's raw frame to disk,** CI-BTP's packet 17. Her microphones' frames come to 296 kB/s
  against the 150 kB/s of processor 2's UART of the time, and all the frame held reaches Baťa
  anyway: the sound over the I2S, the buttons and the state as events.
- **The raw recording,** CI-BTP's packet 16, a processor's cycle to disk, ~2 MB/s (to 25 Oct 2026),
  and an archive of our own, compressed, weighed as an example. Nothing
  is recorded unless asked, and then perhaps only parts, uncompressed, in a format someone
  already uses: BDF for the signals, CSV for small parts.
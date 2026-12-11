<div align="center">

# The principle

**How the suit works: from the electrode to the computer, block by block.**

↑ [NIC-Crazy_Ivan](README.md)

</div>

---

Each block in short; its part's page holds the figures, their sources and the open questions.

## The chain

The electrodes and the IMUs sit on the sensing modules, the Rebjata, one in every piece of the suit,
and on the gloves and the socks. Each hangs on one of Mamka's eight lines, the Pupovina, which
brings it power, the suit's clock and its commands, and takes its data back. Mamka, the base board
in the backpack, gathers every unit's frame on the one clock and sends the whole suit to Baťa, the
computer beside her, over Ethernet. Baťa turns the signals into gestures and the joints' angles, and
gives them to whoever asks: a computer, a game, a lab or a robot. Nataša, the headband, works on her
own, or as Baťa's USB device with the suit.

## Tomography

"Tomography", in quotes: not every electrode against every other, which no eight channels could
give, but channels that each take a mix of muscles. A channel is a chord across a piece of the
body, its two electrodes measured against each other, never against a reference. **Where exactly
the electrodes go is not laid out yet:** we do not know how to do it well, and we are asking
professionals for advice. Whatever the layout, near the heart the pairs stay short, across the
spine they run only diagonally, the palm, the sole and the seat stay bare, as they are pressed on,
and nothing goes into the hair.

The reason is that you never put the suit on exactly the same way twice. So we don't follow an
exact point on the body. We follow how signals resemble each other and how they evolve. Whether
it works we do not know; studies suggest it might (see [Bogatyr](bogatyr/README.md)).

## The suit's units

- **Twenty units at most:** sixteen sensing modules, two ADS1298 on every one, the head and the neck
  too, 16 channels on 32 electrodes, the two gloves and the two socks; 288 channels, 596 electrodes;
  every channel differential, no reference electrode; the bias electrode straight on the first
  chip's RLDOUT ([Rubaška](rubaska/HARDWARE.md#sensing-module)).
- **The suit's IMU, the LSM6DSV16X,** held to the suit's clock by a reference on INT2, 24 or 15 Hz
  from the suit clock, its 800 Hz setting at 960 Hz, eight samples a step; two a bus by their
  addresses; four on a module, eight with the **extension**, the glove's switch, fitted on every
  module and used on the forearms and the calves: the foot's four on its calf in a boot, a hand's
  without the glove on its forearm; 100 IMUs on a suit with two gloves and two socks, 44 on the
  modules ([Rubaška](rubaska/HARDWARE.md#the-extension)).
- **The glove, Vešč, one board on the back of the hand:** the hand's ADS1298, 16 electrodes on 8
  channels, its Staršaja alone with 24 IMUs in six zones, two IMUs a branch, each I3C's SDA switched
  among its branches by three TS3USB3031, each zone with its own SCL; the finger strips passive;
  **the sock, Kurja nožka,** the same board for the foot on a bare foot or in slippers, four IMUs to
  start, up to eight ([Rubaška](rubaska/HARDWARE.md#the-glove)).
- **The modules' analog supply on the LP2985,** and an RC at every input where a cable arrives
  ([Rubaška](rubaska/HARDWARE.md#power)); the inputs one 4.99 kΩ a lead and one 220 pF C0G a
  channel, no TVS.
- **The strips polyimide everywhere:** at most two short strips a module; two layers, the leads
  between a copper layer and a shielding film, both driven at the body's common mode by a TLV9001S,
  a follower's place at every stud under a 0 Ω part
  ([Rubaška](rubaska/HARDWARE.md#the-strips-ground-layer)).
- **Connectors for assembly and repair only:** the units potted whole in a gel on Kaščej, which is
  rinsed while the clothes are washed, Strejda Al the compression overall over it; the line on
  Picoflex in tin, a tap anywhere on the cable
  ([Porjadok](porjadok/HARDWARE.md#cable-and-connectors-in-the-suit),
  [Rubaška](rubaska/CONSTRUCTION.md#harness-and-washing)).
- **Two bias drivers at once caught by software,** 100 kΩ on the bias lead
  ([Rubaška](rubaska/HARDWARE.md#right-leg-drive)).

## Mamka and the lines

- **Mamka, one STM32H5F4** for the eight lines and the household; the suit to Baťa over Ethernet,
  one UDP datagram a cycle, 1,446 B with the whole suit and seven places more, ~23 Mbit/s, a ring of
  ~0.38 s for a cycle asked again; the header's SPI and I2S kept as another way, chosen in software;
  her USB for service only; the lines' 4 V from an LM62460 behind eight TPS259474 branches
  ([Mamka](mamka/README.md)).
- **Eight lines, each a port,** all on Mamka's one processor at 19.66 Mbaud, four slots of 128 B: by
  default a piece of the suit a line, the limbs on lines 1–4, the head and the trunk on lines 5–7,
  and the map says which piece is on which line, by hand too; line 8 a reserve, open for a simple
  headband ([Porjadok](porjadok/HARDWARE.md#links-between-boards)).
- **1,920 SPS the rate,** the professionals', 3,840 the setting to try; the step 16 samples, 120 Hz;
  one frame of data a unit, 60 B, a module's 0x24 with 6 B of IMU steps, the glove's and the sock's
  0x25; frames of 34 B and 8 B for everything else, 519 B for firmware
  ([Porjadok](porjadok/SOFTWARE.md#a-units-data)).
- The units' cores at 49.152 MHz, the lines on a PLL of their own
  ([Porjadok](porjadok/SOFTWARE.md#the-clock-tree)); three THVD1450 on every unit
  ([Porjadok](porjadok/HARDWARE.md#drivers-on-a-unit)).
- Two modes: the service mode from power-on, *discover* and *assign* by the whole UID, then the bus
  test, *get ready* and *start*; the suit clock on every line from the start
  ([Porjadok](porjadok/SOFTWARE.md#the-modes)).
- Every processor watching itself alike, nothing added to the boards; Baťa on the RK3588's watchdog,
  starting halted after an unclean stop ([Porjadok](porjadok/SOFTWARE.md#watchdogs),
  [Storož](bata/SOFTWARE.md#storož)).
- Nothing kept in a unit's flash but its firmware and its boot log, NIC-SDK's record of each of its
  last 64 starts, Mamka's too ([Porjadok](porjadok/SOFTWARE.md#the-boot-log),
  [Mamka](mamka/SOFTWARE.md#the-boot-log)); the map and every setting on Baťa, keyed by the unit's
  UID ([Baťa](bata/SOFTWARE.md#the-map)); firmware broadcast in blocks of 512 B
  ([updating](porjadok/SOFTWARE.md#updating-firmware)).

## The layout on the body

- **Bogatyr,** the layout on the body: the rules any layout keeps (near the heart short, across the
  spine only diagonally, nothing in the hair, nothing where the body is pressed); **the electrodes'
  places not laid out,** asked of professionals ([Bogatyr](bogatyr/README.md)).

## The headband

- **Nataša, the headband,** a unit of her own on a Boardcon RV1126B module with Linux, the LGA1126B
  the aim: four 60 GHz radars at 45°, two global-shutter cameras toed out on a stiff arc, an
  infrared and a white light, two microphones, two open speakers, four motors and buttons; on her
  own the phone's Bluetooth headset, with no app in the phone; with the suit Baťa's USB device; her
  cubs on her board, Míša who watches, Soňa who listens, Nikita with the rhythm and Taťána who
  reads, the small family; the big family is the suit ([Nataša](natasa/README.md)).

## The backpack

Baťa and the power come in fittings, and the pieces combine freely:

| piece | variant | what it is |
|---|---|---|
| Baťa | *small* | Mamka beside him, the model on his own NPU, no Terem |
| Baťa | *normal*, *brutal* | Mamka beside him, Terem in his two slots with one or two Umnicas |
| the power | 5 A | the BMS lets out 5 A: Baťa alone |
| the power | 10 A | the BMS lets out 10 A: Baťa and Borovičok, with room to spare |

- **Baťa *small*, 5 A:** a small suit, a headband and a few modules, the least power.
- **Baťa with Terem, 5 A:** one or two Umnicas, and in his *brutal* fitting the whole system with
  glasses on his USB-C.
- **Baťa and Borovičok, 10 A:** Baťa runs only the suit, and Borovičok is a full computer with the
  glasses; the suit is his mouse and keyboard.

The details are under [Baťa](bata/README.md) and [Babuška](babuska/HARDWARE.md#power-variants).

- **Mrazík,** the cooling: flat for now, Mamka beside Baťa on a flat cable; its form, size, layout
  and class of protection set once everything is made and put together
  ([Babuška](babuska/CONSTRUCTION.md#mrazík)).
- The battery on LiFePO4, the EVE C40 in 4S1P the first candidate ([Babuška](babuska/HARDWARE.md)).
- **Terem** for two 2280 cards, the Hailo-10H with 8 GB or a card such as Axelera's Metis M.2, a
  supply each from an LM62460 ([Terem](terem/README.md)).

## The output and the software

- CI-BTP in three classes and four rates, its meta packets by the map; recordings only when asked,
  in BDF ([output](porjadok/SOFTWARE.md#ci-btp)).
- The codecs and the simulator for all of it ([software](software/protocol/README.md)), and Baťa's
  software on recordings: the recorder into BDF+, the signal chain, the map
  ([software](software/README.md)).

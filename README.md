<div align="center">

<img src="NIC-Crazy_Ivan.jpg" width="100%"/>

★ N.I.C. ★

# NIC-Crazy_Ivan

**English** · [Čeština](README.cs.md) · [Русский](README.ru.md)

**A neural suit** — up to 596 electrodes and 108 inertial units, 64 of them in the gloves and the
socks, on a suit you put together from pieces like a sleeve, a trouser leg, the torso or a headband.

[![License: MIT](https://img.shields.io/badge/License-MIT-red.svg)](https://opensource.org/licenses/MIT)
[![License: CERN-OHL-P v2](https://img.shields.io/badge/License-CERN--OHL--P%20v2-red.svg)](https://ohwr.org/cern_ohl_p_v2.txt)
![Version: 0.65 — concept](https://img.shields.io/badge/version-0.65%20concept-blue.svg)

</div>

> ⚠️ **Concept 0.65:** a design on paper, every part described, every frame, message and register
> written down, the protocols as Python code with tests; no board has been drawn and nothing is
> built.

## What it is

A suit covered in electrodes and motion sensors. It is made of pieces: a sleeve, a trouser
leg, the torso, a headband around the head and more. Each piece has its own line and its own sensing
modules, and you can join pieces in any combination. A bigger suit is simply more pieces on the same
bus. Each wearer takes only the pieces that make sense for them, a quadriplegic for instance. It
measures the body alone, the muscles (EMG) and the motion (IMUs), on one time base.

The muscles' own signals and the body's motion go to a computer in the backpack, a Radxa ROCK 5T
with its own NPU or up to two Hailo-10H AI accelerators, and the whole body becomes the
controller for a computer or a game.

What it is for:

- **First, a controller.** The one thing every suit needs is the detecting unit,
  [Baťa](bata/README.md), and he acts only as a controller, so the suit can be connected to a
  computer, a smart TV, anything; the computer worked on is Borovičok. Playing games, drawing in
  AutoCAD, programming, writing messages: all of it standing, walking in a meadow, on a park
  bench.
- **Second, rehabilitation.** A suit that precise can catch the signals of an injured or disabled
  person's muscles; a doctor sees them, says what they show and sets the load, this arm more,
  that less. An aid beside the doctor, not a certified medical device.
- **Beside them, the headband** [Nataša](natasa/README.md) and her cubs (below), which work on
  their own too, for the blind and the deaf.

## The parts

| part | what it is |
|---|---|
| [**Rubaška**](rubaska/README.md) | the suit itself: the pieces with their sensing modules, the glove Vešč and the sock Kurja nožka, the electrodes and the harness |
| [**Bogatyr**](bogatyr/README.md) | the layout on the body: the rules, the counts and the IMUs; the electrodes' places wait for professionals' advice |
| [**Nataša**](natasa/README.md) | the headband: four radars, two cameras, microphones, speakers, vibration and buttons on one board; the phone's headset on her own, Baťa's over USB with the suit |
| [**Mamka**](mamka/README.md) | the base board: one processor for the eight lines, the clock for the whole suit, the Ethernet to Baťa and the suit's power |
| [**Baťa**](bata/README.md) | the computer in the backpack, a Radxa ROCK 5T, with Umnica, the Hailo-10H, or its own NPU alone |
| [**Terem**](terem/README.md) | the board in the ROCK 5T's two M.2 slots: two accelerator cards with a supply each |
| [**Babuška**](babuska/README.md) | the battery and its BMS, the hard-shell backpack, the power variants |
| [**Porjadok**](porjadok/README.md) | what holds for every module: processor, firmware, links between boards |
| [**software**](software/README.md) | the code: the protocols as Python codecs with tests, the simulator, the recorder and the map; later the firmware and Baťa's programs |

### The family in the backpack

The names are Russian words written in Latin letters the Czech way; what they mean is in
[`NAMES.md`](NAMES.md).

| who | what it does |
|---|---|
| **Mamka** | the base board: runs the suit, its lines, its clock and its power |
| **Baťa** | computer A: a ROCK 5T, Mamka beside him on a flat cable and the Ethernet |
| **Umnica** | the Hailo-10H, the model's accelerator |
| **Terem** | the board in the ROCK 5T's two M.2 slots: two cards with a supply each |
| **Babuška** | the battery |
| **Ključnica** | the BMS; its button switches the suit on and off |
| **Kormilica** | the suit's power on Mamka: the lines' converters and the 6 V |
| **Borovičok** | computer B, if wanted: a full computer beside Baťa over Ethernet, with the glasses and the programs |
| **Ďaďa Sem** | the cameras: two USB cameras into Baťa, read by his second Umnica, in the small and normal fittings by his own NPU |
| **Budilnik** | wakes a wearer who has left the suit alone with a line in the headphones, and if nobody answers shuts the suit down |
| **Storož** | Baťa's halt daemon: on a fatal fault he stops the suit's services, keeps the terminal open and says why |
| **Kommunalka** | the backpack |
| **Chodiki** | the suit's clock |

On the body the suit is **Rubaška** on **Kaščej**, the harness; where everything sits on it is
**Bogatyr**. The sensing modules, the **Rebjata**, hang on the **Pupovina**: the eight lines, one a
piece of the suit, which bring power, the clock and data to them, to the gloves and to the socks.
Every sensing unit's processor is a **Staršaja**; in the glove, **Vešč**, and the sock, **Kurja
nožka**, she reads every IMU of the hand or the foot herself. The suit's rules are the **Porjadok**,
and its power, from Babuška down, the **Pitanije**.

The pieces combine freely: Baťa *small*, *normal* or *brutal*, the power at 5 or 10 A, from a small
suit with a headband to Baťa and Borovičok side by side; the fittings are in
[`PRINCIPLE.md`](PRINCIPLE.md#the-backpack).

### Nataša and her cubs

[Nataša](natasa/README.md) is the headband, a unit of her own on a Rockchip module with Linux: she
watches where a white cane does not reach, listens for the deaf and reads for the blind. Her
functions are her cubs, all on her board. **On her own** she is the phone's Bluetooth headset, the
phone's navigation speaking through her; **with the suit** she is on Baťa's USB.

| cub | what it does |
|---|---|
| [**Míša**](misa/README.md) | watches: an obstacle at the head's height, and what comes fast and quietly, from behind and the sides too, with four radars and two cameras; a warning by vibration, a short word when asked |
| [**Soňa**](sona/README.md) | for the deaf: listens and tells by vibration a siren, a bell, a horn or a cry, and from which side |
| [**Nikita**](nikita/README.md) | rhythm you can feel: the beat of the music as vibration |
| [**Taťána**](tatana/README.md) | reads and writes: books and a text the cameras see, aloud; with the suit, types what you dictate |

**Two families:** the small family is the headband alone, Nataša and her cubs; the big family is the
whole suit, which adds the EMG, the motion, dictation into a computer and
[**Pomoščnik**](pomoscnik/README.md), who looks at a part, reads its marking and finds it, with the
glasses and the cameras. A wearer in the suit may keep the small family alone.

The cubs run as modes, switched on as needed. At a social event or anywhere with many people, and
when walking with a companion, Míša's warnings and Soňa go off with one button: the companion
guides, close contact would set Míša off all the time, and an alarm shows in how the people around
react.

## How it works

The electrodes and the IMUs sit on the sensing modules, one to three in every piece of the suit, and
on the gloves and the socks. Each hangs on one of Mamka's eight lines, which bring it power, the
suit's clock and its commands. Mamka gathers every unit's frame on the one clock and sends the whole
suit to Baťa over Ethernet; Baťa turns the signals into gestures and the joints' angles, for whoever
asks.

The channels are a "tomography", in quotes: not every electrode against every other, but channels
that each take a mix of muscles, a chord across a piece of the body. You never put the suit on
exactly the same way twice, so it follows not an exact point on the body but how the signals
resemble each other and how they evolve. Whether it works we do not know; studies suggest it might.
**Where exactly the electrodes go is not laid out yet:** we are asking professionals for advice.

Block by block, with the rates, the frames and the power: [`PRINCIPLE.md`](PRINCIPLE.md).

## What it must do

The EMG at 1 920 SPS, the IMUs in steps of 120 Hz, tens of milliseconds at most from a muscle to the
output, a working day on one charge in the smaller fittings — every requirement with its range, and
how we know it works, in [`REQUIREMENTS.md`](REQUIREMENTS.md).

## Where to find what

The pages are in English.

| page | what |
|---|---|
| **Start here** | |
| [`STATUS.md`](STATUS.md) | what is closed, what is open, what only a built suit can tell |
| [`REQUIREMENTS.md`](REQUIREMENTS.md) | what the suit must do, in ranges, and how we know it works |
| [`PRINCIPLE.md`](PRINCIPLE.md) | how it works, block by block: the units, the lines, the clock, the backpack, the output |
| [`PARTS.md`](PARTS.md) | the main parts chosen, each with the page that chooses it |
| [`NAMES.md`](NAMES.md) | the family, and what the names mean |
| **The suit** | |
| [`rubaska/`](rubaska/README.md) | the suit itself: the pieces, the sensing modules, the glove and the sock, the electrodes, the harness |
| [`bogatyr/`](bogatyr/README.md) | the layout on the body |
| [`porjadok/`](porjadok/README.md) | what holds for every module: the processor, the firmware, the lines, the output |
| **The backpack** | |
| [`mamka/`](mamka/README.md) | the base board |
| [`bata/`](bata/README.md) | the computer, his software and what he does with the signals |
| [`terem/`](terem/README.md) | the board for the two accelerator cards |
| [`babuska/`](babuska/README.md) | the battery, the BMS, the backpack and the power variants |
| **The headband** | |
| [`natasa/`](natasa/README.md) | Nataša, the headband |
| [`misa/`](misa/README.md), [`sona/`](sona/README.md), [`nikita/`](nikita/README.md), [`tatana/`](tatana/README.md) | her cubs |
| [`pomoscnik/`](pomoscnik/README.md) | the helper, with the suit |
| **The software** | |
| [`software/`](software/README.md) | the protocols as Python codecs with tests, the simulator, the recorder and the map |
| **Behind it** | |
| [`WHY.md`](WHY.md) | what was considered and set aside, part by part |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | how a change comes in: the pages' form, the code, what helps most |

Every part's folder holds its `README.md` and, as it needs, `HARDWARE.md`, `SOFTWARE.md`,
`CONSTRUCTION.md` and `WHY.md`.

## Open

What is closed, what is open and what only a built suit can tell is in [`STATUS.md`](STATUS.md);
every page ends with its own open questions. The largest is where the electrodes go on the body,
asked of professionals.

The software under the MIT licence, see [LICENSE](LICENSE); the hardware design, the pages and the
pictures, under the CERN-OHL-P v2, see [LICENSE-HW](LICENSE-HW).

## Acknowledgements

To the AI assistant Claude (Anthropic), for its great help with this project.

Vive la résistance ! ✊

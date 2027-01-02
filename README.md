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

## Do you know this?

Nothing is built yet, so an answer can still change the design. One sentence is enough, “not worth
it” too. GitHub needs an account, e-mail does not.

- **Do you walk with a white cane?** Would you wear a headband that warns by vibration of an
  obstacle at head height? What should it warn of, and what not?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=NIC-Crazy_Ivan%3A%20Do%20you%20walk%20with%20a%20white%20cane%3F&body=Do%20you%20walk%20with%20a%20white%20cane%3F%20Would%20you%20wear%20a%20headband%20that%20warns%20by%20vibration%20of%20an%20obstacle%20at%20head%20height%3F%20What%20should%20it%20warn%20of%2C%20and%20what%20not%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20Do%20you%20walk%20with%20a%20white%20cane%3F&body=Do%20you%20walk%20with%20a%20white%20cane%3F%20Would%20you%20wear%20a%20headband%20that%20warns%20by%20vibration%20of%20an%20obstacle%20at%20head%20height%3F%20What%20should%20it%20warn%20of%2C%20and%20what%20not%3F%0A%0AAnswer%3A%20)
- **Do you work a computer other than by hand, or help someone who does?** What is worst about the
  way it is done today?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=NIC-Crazy_Ivan%3A%20Do%20you%20work%20a%20computer%20other%20than%20by%20hand%2C%20or%20help%20someone%20who%20does%3F&body=Do%20you%20work%20a%20computer%20other%20than%20by%20hand%2C%20or%20help%20someone%20who%20does%3F%20What%20is%20worst%20about%20the%20way%20it%20is%20done%20today%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20Do%20you%20work%20a%20computer%20other%20than%20by%20hand%2C%20or%20help%20someone%20who%20does%3F&body=Do%20you%20work%20a%20computer%20other%20than%20by%20hand%2C%20or%20help%20someone%20who%20does%3F%20What%20is%20worst%20about%20the%20way%20it%20is%20done%20today%3F%0A%0AAnswer%3A%20)
- **Do you place EMG electrodes on people?** Where on the body is the signal good every time, and
  where almost never?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=NIC-Crazy_Ivan%3A%20Do%20you%20place%20EMG%20electrodes%20on%20people%3F&body=Do%20you%20place%20EMG%20electrodes%20on%20people%3F%20Where%20on%20the%20body%20is%20the%20signal%20good%20every%20time%2C%20and%20where%20almost%20never%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20Do%20you%20place%20EMG%20electrodes%20on%20people%3F&body=Do%20you%20place%20EMG%20electrodes%20on%20people%3F%20Where%20on%20the%20body%20is%20the%20signal%20good%20every%20time%2C%20and%20where%20almost%20never%3F%0A%0AAnswer%3A%20)

<details>
<summary><b>More questions</b></summary>

- **Are you deaf, and do you dance?** Would a headband that vibrates to the beat help? How do you
  catch the beat today?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=NIC-Crazy_Ivan%3A%20Are%20you%20deaf%2C%20and%20do%20you%20dance%3F&body=Are%20you%20deaf%2C%20and%20do%20you%20dance%3F%20Would%20a%20headband%20that%20vibrates%20to%20the%20beat%20help%3F%20How%20do%20you%20catch%20the%20beat%20today%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20Are%20you%20deaf%2C%20and%20do%20you%20dance%3F&body=Are%20you%20deaf%2C%20and%20do%20you%20dance%3F%20Would%20a%20headband%20that%20vibrates%20to%20the%20beat%20help%3F%20How%20do%20you%20catch%20the%20beat%20today%3F%0A%0AAnswer%3A%20)
- **Do you have text read aloud to you?** What bothers you most about today's readers?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=NIC-Crazy_Ivan%3A%20Do%20you%20have%20text%20read%20aloud%20to%20you%3F&body=Do%20you%20have%20text%20read%20aloud%20to%20you%3F%20What%20bothers%20you%20most%20about%20today%27s%20readers%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20Do%20you%20have%20text%20read%20aloud%20to%20you%3F&body=Do%20you%20have%20text%20read%20aloud%20to%20you%3F%20What%20bothers%20you%20most%20about%20today%27s%20readers%3F%0A%0AAnswer%3A%20)
- **Do you work in rehabilitation?** What would you want to see of a patient's muscles that you
  cannot see today?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=NIC-Crazy_Ivan%3A%20Do%20you%20work%20in%20rehabilitation%3F&body=Do%20you%20work%20in%20rehabilitation%3F%20What%20would%20you%20want%20to%20see%20of%20a%20patient%27s%20muscles%20that%20you%20cannot%20see%20today%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20Do%20you%20work%20in%20rehabilitation%3F&body=Do%20you%20work%20in%20rehabilitation%3F%20What%20would%20you%20want%20to%20see%20of%20a%20patient%27s%20muscles%20that%20you%20cannot%20see%20today%3F%0A%0AAnswer%3A%20)
- **Do you have clothes with electrodes or conductive fabric?** How many washes did they last, and
  what went first?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=NIC-Crazy_Ivan%3A%20Do%20you%20have%20clothes%20with%20electrodes%20or%20conductive%20fabric%3F&body=Do%20you%20have%20clothes%20with%20electrodes%20or%20conductive%20fabric%3F%20How%20many%20washes%20did%20they%20last%2C%20and%20what%20went%20first%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20Do%20you%20have%20clothes%20with%20electrodes%20or%20conductive%20fabric%3F&body=Do%20you%20have%20clothes%20with%20electrodes%20or%20conductive%20fabric%3F%20How%20many%20washes%20did%20they%20last%2C%20and%20what%20went%20first%3F%0A%0AAnswer%3A%20)
- **Do you wear a motion capture suit?** How long does it take to put on, and what shifts while
  you wear it?
  → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=NIC-Crazy_Ivan%3A%20Do%20you%20wear%20a%20motion%20capture%20suit%3F&body=Do%20you%20wear%20a%20motion%20capture%20suit%3F%20How%20long%20does%20it%20take%20to%20put%20on%2C%20and%20what%20shifts%20while%20you%20wear%20it%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20Do%20you%20wear%20a%20motion%20capture%20suit%3F&body=Do%20you%20wear%20a%20motion%20capture%20suit%3F%20How%20long%20does%20it%20take%20to%20put%20on%2C%20and%20what%20shifts%20while%20you%20wear%20it%3F%0A%0AAnswer%3A%20)

</details>

<details>
<summary><b>Technical questions</b></summary>

Ten things no datasheet says, for someone who has done them. Each is a thread of its own, in
English; one sentence is enough here too, [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=NIC-Crazy_Ivan%3A%20a%20technical%20question) as well.

- **RS-485 down a flat cable:** does 19.66 Mbaud hold over 1 m with four units tapped in?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/13)
- **I3C along a finger:** what clock did you reach over 22 cm of flex?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/14)
- **Several IMUs on one reference:** how far apart do their samples land?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/15)
- **Surface EMG:** how far apart can a pair sit before it stops being one muscle?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/16)
- **The heart in the trunk's EMG:** how do you take it out live, without a second of delay?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/17)
- **A bare flex along a finger:** how many bends did yours survive?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/18)
- **Electronics in soft silicone gel, rinsed again and again:** where did the water get in?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/19)
- **UDP on an RK3588:** what is the worst latency to a program on an isolated core?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/20)
- **The RK3588's NPU on mainline Linux:** how big a model runs?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/21)
- **Four 60 GHz radars on one headband:** do they blind each other?
  → [the thread](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/22)

</details>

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

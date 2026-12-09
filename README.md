<div align="center">

<img src="NIC-Crazy_Ivan.jpg" width="100%"/>

# NIC-Crazy_Ivan

**English** · [Čeština](README.cs.md) · [Русский](README.ru.md)

**A neural suit:** up to 596 electrodes and 108 inertial units, 64 of them in the gloves and the
socks, on a suit you put together from pieces like a sleeve, a trouser leg, the torso or a
headband.

The muscles' own signals and the body's motion go to a computer in the backpack, a Radxa ROCK 5T
with its own NPU or up to two Hailo-10H AI accelerators, and the whole body becomes the
controller for a computer or a game.

**Coming soon™.** Well — not *that* soon.

</div>

> **Beta 0.65:** a concept at the design stage, nothing is built yet; what is closed, what is
> open and what is only an estimate is under [Status](STATUS.md).

---

## What it is

A suit covered in electrodes and motion sensors. It is made of pieces: a sleeve, a trouser
leg, the torso, a headband around the head and more. Each piece is a module of its own, and you
can join pieces in any combination. A bigger suit is simply more pieces on the same bus. Each
wearer takes only the pieces that make sense for them, a quadriplegic for instance. It measures
the body alone, the muscles (EMG) and the motion (IMUs), on one time base.

## What it is for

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

**How we know it works:** as a controller, the wearer does real work in place of a mouse and a
keyboard, draws a part in AutoCAD, writes a message, plays a game, standing and walking alike,
and after each putting on a short calibration is enough, since the suit is never put on the same
way twice; for rehabilitation, a doctor tells from the record which muscle works and how hard,
side against side and day against day, and it agrees with what the doctor finds by examining.

**What it must do,** in ranges: the EMG at 1,920 SPS, its band to ~500 Hz, the professionals' rate,
3,840 SPS a setting to try for fast movements in sport and for the twitches of a nervous system that
does not work as it should; the IMUs in steps of 120 Hz; tens of milliseconds at most from a muscle
to the output; gestures for a computer and the joints' angles, wrong by units of degrees; a
calibration of a few minutes at most; a working day, ~8 h, on one charge in the smaller fittings;
sweat and light rain, not immersion. The weight and the price are to be seen.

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

## Parts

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

## The family in the backpack

The names are Russian words written in Latin letters the Czech way, their meaning in English
beside them:

| who | meaning | what it does |
|---|---|---|
| **Mamka** | mum | the base board: runs the suit, its lines, its clock and its power |
| **Baťa** | dad, and in slang the boss | computer A: a ROCK 5T, Mamka beside him on a flat cable and the Ethernet |
| **Umnica** | the clever one | the Hailo-10H, the model's accelerator |
| **Terem** | the upper chamber | the board in the ROCK 5T's two M.2 slots: two cards with a supply each |
| **Babuška** | grandma | the battery |
| **Ključnica** | the housekeeper with the keys | the BMS; its button switches the suit on and off |
| **Kormilica** | the wet nurse | the suit's power on Mamka: the lines' converters and the 6 V |
| **Borovičok** | grandfather mushroom | computer B, if wanted: a full computer beside Baťa over Ethernet, with the glasses and the programs |
| **Ďaďa Sem** | Uncle Sam | the cameras: two USB cameras into Baťa, read by his second Umnica, in the small and normal fittings by his own NPU |
| **Budilnik** | the alarm clock | wakes a wearer who has left the suit alone with a line in the headphones, and if nobody answers shuts the suit down |
| **Storož** | the night watchman | Baťa's halt daemon: on a fatal fault he stops the suit's services, keeps the terminal open and says why |
| **Kommunalka** | a communal flat | the backpack |
| **Chodiki** | the wall clock with weights | the suit's clock |

On the body the suit is **Rubaška** (the shirt) on **Kaščej** (Koschei), the harness; where
everything sits on it is **Bogatyr** (the strongman). The sensing modules, the **Rebjata** (the
kids), hang on the **Pupovina** (the umbilical cord): the eight lines, one a piece of the suit,
which bring power, the clock and data to them, to the gloves and to the socks. Every sensing unit's
processor is a **Staršaja** (the elder); in the glove, **Vešč** (the Thing), and the sock, **Kurja
nožka** (the chicken leg), she reads every IMU of the hand or the foot herself. The suit's rules are
the **Porjadok** (order), and its power, from Babuška down, the **Pitanije** (food, and a power
supply).

The pieces combine freely:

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

The details are under [Baťa](bata/README.md) and [Babuška](babuska/HARDWARE.md#power-variants), and
why each name under [Names](NAMES.md).

## Nataša and her cubs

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

**Two levels:** level 1 (the small family) is the headband alone, Nataša and her cubs; level 2 (the
big family) is the whole suit, which adds the EMG, the motion, dictation into a computer and
[**Pomoščnik**](pomoscnik/README.md) (the helper), who looks at a part, reads its marking and finds
it, with the glasses and the cameras. A wearer in the suit may keep level 1 alone.

The cubs run as modes, switched on as needed. At a social event or anywhere with many people, and
when walking with a companion, Míša's warnings and Soňa go off with one button: the companion
guides, close contact would set Míša off all the time, and an alarm shows in how the people around
react.

## Acknowledgements

To the AI assistant Claude (Anthropic), a big help in the whole project: the suit is designed
with AI, and these pages were written with it.

---

The software under the MIT licence, see [LICENSE](LICENSE); the hardware design, the pages and the
pictures, under the CERN-OHL-P v2, see [LICENSE-HW](LICENSE-HW).

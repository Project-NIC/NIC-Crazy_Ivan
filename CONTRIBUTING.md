<div align="center">

# Contributing

**How a change comes into NIC-Crazy_Ivan.**

↑ [NIC-Crazy_Ivan](README.md)

</div>

---

NIC-Crazy_Ivan is a concept, and its pages are the design. This repository holds the published
design; the work goes on in a private repository and comes here in whole steps. A change is welcome
all the same: open an issue or a discussion with what you found, or a pull request against `main`.
It is read, taken into the work, and comes out with the next step, credited in its commit.

## What helps most

What is open is listed in [`STATUS.md`](STATUS.md), and every page ends with its open questions.
The advice most wanted is a professional's: where the electrodes go on the body
([Bogatyr](bogatyr/README.md)).

## Technical questions

What no datasheet says and only someone who has done it knows. Each has a thread in
[Discussions](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/categories/q-a) with the
figures we count on; a measurement, a photo of what broke or one sentence is enough.

| if you have | the question | what it decides |
|---|---|---|
| run RS-485 near its limit | [does 19.66 Mbaud hold over 1 m of flat cable with four taps](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/13) | the suit's lines ([Porjadok](porjadok/HARDWARE.md#open-questions)) |
| taken I3C off the board | [what clock it reaches over 22 cm of flex](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/14) | the glove's bus ([Rubaška](rubaska/HARDWARE.md#the-glove)) |
| held several IMUs to one reference | [how far apart their samples land](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/15) | the IMUs' common time ([Rubaška](rubaska/HARDWARE.md#the-imu)) |
| measured surface EMG on large muscles | [how far apart a pair can sit](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/16) | the trunk's electrodes ([Bogatyr](bogatyr/CONSTRUCTION.md#open-questions)) |
| cleaned the heart out of EMG live | [how to do it without a second of delay](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/17) | the trunk's signals ([Baťa](bata/SIGNALS.md#the-ecg-and-the-breath)) |
| had a flex bending at a joint | [how many bends it survived, and in what shape](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/18) | the glove's strips ([Rubaška](rubaska/CONSTRUCTION.md#open-questions)) |
| potted electronics in gel and washed them | [where the water got in](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/19) | the modules' shells ([Rubaška](rubaska/CONSTRUCTION.md#harness-and-washing)) |
| an RK3588 with an isolated core | [the worst latency of UDP to a program](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/20) | the way into Baťa ([Baťa](bata/SOFTWARE.md#latency)) |
| run a model of your own on the RK3588's NPU with mainline Linux | [how big a model runs](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/21) | the small fitting, without a Hailo ([Baťa](bata/SOFTWARE.md#open-questions)) |
| run more than one 60 GHz radar in one place | [do they blind each other](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/22) | the headband's radars ([Nataša](natasa/HARDWARE.md#open-questions)) |

## The pages

- **One page owns each fact.** A change goes into the page that owns it; another page may repeat
  it, never contradict it.
- **A page states the design alone:** what is, not what was or what else was weighed. What was
  set aside and why goes into the part's `WHY.md`; what is not yet decided into
  [`STATUS.md`](STATUS.md), *What is open*, and the page's own open questions.
- **Every fact cites its source:** the datasheet with its revision, the standard, the paper; and
  gives the figure as the source gives it.
- **The form:** English; the decimal point, a space between thousands and before the unit (3.2 V,
  12 000 mAh); lines of 100 characters at most outside tables and links; names as
  [`NAMES.md`](NAMES.md) has them.
- **Prices are rough,** only an idea of what a thing costs: a part's price beside the part, with
  where it comes from, and what a whole unit costs in the README once it is known; a price that
  decides a choice stays in the `WHY.md` that tells it. No stock: it changes faster than the pages.
- **The three READMEs go together:** a change to `README.md` is made in `README.cs.md` and
  `README.ru.md` too, in the same place.
- **Links hold:** relative links and `#anchors` keep working; a moved section takes its links with
  it.

## The code

- **The protocols,** [`software/protocol/`](software/protocol/README.md), are Python 3 with the
  standard library only, and carry their tests: `python3 -m unittest discover -s tests -t .` in
  that folder.
- A change to the design and a change to the code go together: the page first, the code to it.

## Licence

By contributing you agree that your contribution is licensed as the repository is: the software
under the MIT licence ([`LICENSE`](LICENSE)); the hardware design, the pages and the pictures under
the CERN-OHL-P v2 ([`LICENSE-HW`](LICENSE-HW)).

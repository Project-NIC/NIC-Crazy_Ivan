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

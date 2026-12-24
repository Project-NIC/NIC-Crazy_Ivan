<div align="center">

# Terem: hardware

**The board in the ROCK 5T's two M.2 slots: the sockets, the converters, the lines to Mamka.**

↑ [Terem](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## What is on it

| part | package | count | what it does |
|---|---|---|---|
| two M.2 Key M card edges | 2280 | 2 | into the ROCK 5T's two slots at once, the board held by their standoffs at 80 mm and ~90 mm long |
| M.2 socket, Key M, H5.6, and its standoff | 2280 | 2 | one Hailo-10H 2280 module each, or another card such as Axelera's Metis M.2 (see [Baťa](../bata/HARDWARE.md#umnica)), the socket right behind its edge, the standoff ~7.5 mm past the ROCK's |
| LM62460, LM62460RPHR | VQFN-HR 16, 4.5 × 3.5 mm | 2 | a 3.3 V converter for each module, 6 A (TI SNVSBZ4A, November 2021); the LM61480 for 8 A and the LM61495 for 10 A on the same footprint |
| polymer, 220 µF 6.3 V | | 4 | two at each socket's 3.3 V, for a card's peaks (see [the converters](#the-converters)) |
| EEHZA1H470P | SMD 8 × 10.2 mm | 2 | the bulk on the battery input: 47 µF 50 V hybrid polymer, the house part |
| Amass XT30 | | 1 | the battery in from Mamka, near the pack's 10 V ~1.8 A with two Hailos at their most, ~2.6 A with two cards at M.2's 11.55 W each |
| chip fuse, 1206 or 1812 | SMD | 1 | right at the input, before the bank: fast-acting, ~2–5 A by the cards fitted, its value from the measured start (see [Babuška](../babuska/HARDWARE.md#power-variants)) |
| IDC box header, 2 × 5 | 2.54 mm grid | 1 | to Mamka on a 10-wire flat cable: each converter's EN and PGOOD, six grounds; Mamka's line part |
| stiffener | aluminium or 1.6 mm FR4 bar | 1 | screwed across the back plate and the rails, keeping the 0.8 mm frame flat (see [construction](CONSTRUCTION.md#the-board)) |

## The two slots

The ROCK 5T's two M.2 Key M slots lie side by side on its underside with standoffs for 2280
(Radxa). Terem is one board with a card edge for each, so it goes in as one piece: an M.2 card
goes into its connector at an angle and is pressed down, so both edges must meet their
connectors together, which asks the two slots to be coplanar, of one height and orientation, at a
spacing the board copies. Radxa's 2D drawing and 3D model (V1.2, dl.radxa.com) show they are:
both sockets on the underside, side by side and turned the same way, the cards' axes 23.5 mm
apart; the same socket body in the model, 8.15 × 21.85 mm and 4.225 mm below the board; the two
2280 standoff holes, Ø2.7 mm, on one line 77.4 mm from the sockets' pegs. Terem is one board.
The schematic draws both sockets as one symbol and names no part, so their exact type is not
known.

- **Each socket sits right behind its edge,** and a 2280 card in it reaches ~7.5 mm past the ROCK's
  standoffs, where Terem has a standoff of its own for the card's screw: two holes a slot, the
  ROCK's and the card's, none shared. The two cards cover the board from the sockets to its end, so
  the converters and the connectors take a strip along one long side (see
  [CONSTRUCTION](CONSTRUCTION.md#the-board)). The PCIe pairs run ~10–20 mm from an edge to its
  socket, 85 Ω differential and matched within 0.1 mm in a pair, far inside what Gen 3 allows;
  CLKREQ#, PERST#, PEWAKE# and the rest pass straight through. Each slot gives its module the two
  lanes the ROCK wires to it (the board itself in [CONSTRUCTION.md](CONSTRUCTION.md)).
- **The edges' 3.3 V pins are not connected** at all: the ROCK's one SY8113B feeds nothing
  here (see [Baťa](../bata/HARDWARE.md#umnica)). Each converter is enabled by a pin of the ROCK
  instead, below.
- **Any other card:** a socket is a plain M.2 Key M for 2280 with PCIe and its own 3.3 V, so
  another accelerator or any other card of that length goes in, with only the software changed,
  as long as it keeps to M.2's own 3.3 V, 3.5 A on average and 7 A for 100 µs (PCI-SIG's M.2
  rev 4.0, as Axelera's datasheet gives it), and works on the slot's two lanes. Axelera's Metis
  M.2, 1 GB, or M.2 Max, 8 GB, take 11.55 W at most on average, 10 W of TDP, 3.5–9 W typically
  (Axelera's Metis M.2 datasheet, issue 9, 2026), in the version without its fan for Mrazík.
- **Height:** the sockets of H5.6, which Axelera's card asks for (its datasheet), the Hailo-10H's
  fit in them to check; the sockets' and the modules' height under the ROCK, inside Mrazík, the
  modules on pads against the block's wall (see
  [Terem](CONSTRUCTION.md#the-connectors-and-the-mounting), and
  [Babuška](../babuska/CONSTRUCTION.md#mrazík)).

## The converters

A **TI LM62460** for each module (LM62460RPHR, 6 A, TI SNVSBZ4A, November 2021), one of a family on
one footprint, the LM61480 for 8 A and the LM61495 for 10 A in its place, and Mamka's 4 V on the
same cell. A card takes 3.5 A on average and up to 7 A for 100 µs (above), a Hailo-10H up to 8.25 W,
~2.5 A (Hailo's datasheet Rev. 1.0, 3.1): the converter runs at about half for the average, and its
low-side limit, 5.7–8.1 A (SNVSBZ4A, current limits), with half its ~1.6 A of ripple gives ~6.5 A at
the least, the rest of a peak, ~50 µC, coming from the socket's two polymers, ~0.1 V. The cell, the
same on both slots: RT on ground for 2.2 MHz; the inductor 0.68 µH, TI's for 2.2 MHz (SNVSBZ4A,
table 9-4: Würth 744373460068), saturating at least at the 12.6 A of the short-circuit limit, its
rating to read; 5 × 22 µF of ceramic out, TI's minimum at 2.2 MHz and 6 A (table 9-3), with 15 pF
and 4.99 kΩ in series across the divider's top; C_IN 2 × 10 µF 50 V and 2 × 470 nF, a pair at VIN1
and at VIN2; 100 nF on CBOOT, RBOOT 0 Ω; 1 µF on VCC; BIAS on the output with 100 nF; SPSP on
ground, no spread spectrum; the divider 100 kΩ over 43.2 kΩ, 1.00 V ± 1 % at FB, 3.31 V; SYNC/MODE
on ground for PFM at light load, ~5 µA unloaded (its pin table). From 14.6 V at 2.2 MHz the on-time
is ~103 ns against the 81 ns minimum at most.

- **EN from the ROCK, straight.** Each converter's EN is a trace from a GPIO of the ROCK, **EN A**
  from header pin 16 (GPIO3_A4) and **EN B** from pin 32 (GPIO3_C2), across Mamka and the cable
  (see [Mamka](../mamka/HARDWARE.md#on-baťas-header)), with 100 kΩ to ground at the pin and
  nothing else: no transistor, no divider. EN may be tied to the input and switches on at
  1.161–1.365 V, with 0.25–0.5 V of hysteresis (SNVSBZ4A, electrical characteristics),
  so a 3.3 V high is on and a low or a floating pin is off. Both GPIOs rest at a pull-down out of
  reset (`GPIO3_A4_d`, `GPIO3_C2_d`, the ROCK 5T schematic V1.2), so the modules are off until
  Linux says otherwise; a pin that rests pulled up, as pin 33 does (`GPIO3_A7_u`), suits a PGOOD,
  not an EN.
- **The PCIe driver does the switching,** not a script. In the device tree each EN is a
  `regulator-fixed` with `enable-active-high` and no `vin-supply`, the converter running from the
  battery (the ROCK's own slot rail, `vcc3v3_pcie30` on GPIO1_A4, named there would be raised for
  nothing; see [Baťa](../bata/SOFTWARE.md#the-kernel)), and each port names it as its
  `vpcie3v3-supply`: `pcie3x4` for slot A, `pcie3x2` for slot B (mainline `rk3588-rock-5t.dts` and
  its `rk3588-rock-5b-5bp-5t.dtsi`; the ROCK's rail is such a regulator already). The driver,
  `pcie-dw-rockchip.c`, enables the regulator before it touches the PHY, holds PERST# low, waits
  `PCIE_T_PVPERL_MS`, 100 ms, and lets it go; so the module gets its own 3.3 V (on after 0.82–1.2
  ms, then a soft start of 1.7–2.7 ms, t_EN and t_SS, SNVSBZ4A) and the reset in the order the M.2
  sequence asks, with `startup-delay-us` set to the converter's soft start. A module is powered only
  while its port's driver holds its regulator on.
- **Off and on at runtime** go through the same driver, patched: the stock `pcie-dw-rockchip.c`
  has no `remove` and `suppress_bind_attrs`, so Baťa's kernel carries a small patch that adds
  the remove and allows unbind and bind (see [Baťa](../bata/SOFTWARE.md#the-kernel)). `unbind` of
  a port drops PERST#, the port and, through the devm cleanup, the regulator, so that module's
  3.3 V, with the other module untouched; `bind` runs the boot sequence again, regulator, 100 ms,
  PERST#. No script touches the EN pin itself, the driver owns it. An empty slot stays powered
  (the DWC core waits for a link and goes on without one), which costs nothing here. The
  *normal* profile disables one port in the overlay, so its EN never rises.
- **PGOOD to the ROCK.** Each converter's RESET, its power good, an open drain, low under 92–96.5 %
  of its setpoint and while EN is low (SNVSBZ4A), goes over the same cable and
  Mamka's traces onto a free GPIO of the ROCK's header each, A's and B's, chosen when the boards
  are drawn and each pin's path checked on the ROCK's schematic, with 10 kΩ pull-ups from
  header pin 1,
  the ROCK's own 3.3 V, so nothing drives an unpowered RK3588. The ROCK reads them on an edge
  interrupt and knows at once which Umnica lost her supply; the link itself tells it first
  (a dead module drops the link and its driver reads all ones), PGOOD says why. A converter in
  hiccup, after a short, retries after 40 ms (t_W, SNVSBZ4A), so its PGOOD flaps until
  its EN goes low.
- **What the module sees** is only this 3.3 V; it makes its own 1.8 V and core voltages from it,
  so the two converters, the ROCK's and Terem's, share no node and no frequency.
- **Current,** the converters' ~10 % with it, an estimate: two modules at their typical 2.5 W are
  ~0.4 A from the battery at its nominal 12.8 V, at the datasheet's 8.25 W ~1.4 A, ~1.8 A near its
  10 V end, two cards at M.2's 11.55 W ~2.0 and ~2.6 A; the XT30 carries 15 A continuous by its
  distributors (Amass's sheet to be read).
- **Off with the suit:** with the ROCK down, both ENs rest at their pull-downs, at 0 V, under EN's
  low threshold, and each converter sleeps at 0.66 µA, 7.5 µA at most (I_SD, SNVSBZ4A), so
  Terem may hang on the battery unswitched, as Mamka's own converters do: it comes from Mamka's
  battery input, behind her fuse (see [Mamka](../mamka/HARDWARE.md#the-computers-supply)), through
  its own chip fuse. The ROCK itself is fed and switched by its eFuse on Mamka (see
  [Mamka](../mamka/HARDWARE.md#the-computers-supply)).
- **The chip fuse** sits right at the XT30, before the bank: the converters' limits guard their
  outputs, and the fuse takes Terem off alone should the bank or a converter's input fail short.
- **The battery input** carries the house input bank, two 47 µF hybrid polymers with 10 µF 50 V
  and 100 nF, as on Mamka; the converters take their peaks from it.
- **To Mamka** on a few centimetres of 10-wire flat cable in a 2 × 5 IDC box header, the part
  Mamka has for her lines. Wire by wire: 1 GND, 2 EN A, 3 PGOOD A, 4 GND, 5 EN B, 6 PGOOD B,
  7–10 GND. The four signals only pass across Mamka to the header.

## Open questions

- the Hailo-10H 2280's drawing: where its chip and its memory lie, for the block's face over it,
- a module with its EN low in a live slot: the host's pull-ups and the reference clock into an
  unpowered Hailo-10H, from its sheet; the Hailo driver's own low-power states as the way to
  rest a module while running,
- the XT30's rating from Amass's own sheet.

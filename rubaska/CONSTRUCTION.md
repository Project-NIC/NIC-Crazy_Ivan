<div align="center">

# Rubaška: construction

**The electrodes and their leads, the fabric, the harness and the washing, and the glove.**

↑ [Rubaška](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## Electrodes

Where each electrode sits on the body, muscle by muscle, is under
[Bogatyr](../bogatyr/CONSTRUCTION.md); here is what the electrodes and their strips are made of and
how they ride the body. Every module has its 32 electrodes and a bias electrode, 33; 528 on a suit
of 16, 596 with the gloves' and the socks' 17 each (see
[Right-leg drive](HARDWARE.md#right-leg-drive)).

- **The head and the neck are joined like a turtleneck,** one piece of the suit on three plugs
  (see [Babuška](../babuska/CONSTRUCTION.md#the-backpack)): the headband above, the neck's unit
  below, fabric between them over the back of the head and behind the ears.
  The face, the chin and the throat stay free. The fabric holds the band and the neck's unit in
  place without a strap; no electrode in the hair, the strip above the ears on an edge shaved at
  most, as under a bowl cut (see [Bogatyr](../bogatyr/CONSTRUCTION.md#the-electrodes-rules)).
- **The glove is tight,** elastic in the middle, its seams sitting in the spaces between the
  fingers so that it hardly moves.

**Material.** The first choice is a stud of conductive silicone in a ring of dissipative silicone
that keeps the skin's own moisture from drying, both from one maker (a proposal for the first suit);
stainless-steel studs and sintered Ag/AgCl are tried beside it on the first arm. Nothing absorbent
touches the skin.

- The grade is **316L**, the steel of body jewellery. 316Ti is not needed: its titanium protects
  the steel at high temperatures (welding), not on the skin.
- **The source is body jewellery:** flat discs of 316L in ASTM F138, the implant grade, 3 to 8 mm
  across with a 1.2 mm internal thread, and the 14g posts of the same steel that fit them, sold
  by the piece (Painful Pleasures, $0.99 a disc, $0.39 from 100, October 2026): a polished
  electrode of exactly 6 or 8 mm for about a dollar with its post, the post through the strip and
  the ring where a pressed stud would be, cut to length or a short screw, chosen when the strip is
  drawn. Marine press studs in 316 are too large for it, and cheap "stainless" snaps are 304 or
  plated brass (see [why not](WHY.md#the-electrodes-and-the-suit)).
- Stainless steel has more low-frequency noise and drift than Ag/AgCl, which is acceptable for
  EMG. The chips' inputs themselves would cope even with dry contacts (SBAS459K, Electrical
  Characteristics): 1 000 MΩ of input impedance, 500 MΩ with the lead-off current on, and a bias
  current of ±1 nA from 0 to 70 °C, so a 1 MΩ contact shifts the input by 1 mV, and the input
  range is ±VREF / gain, ±333 mV at our gain of 12 on the 4 V reference. The input filter would
  not: with 1 MΩ contacts its corner falls to ~360 Hz, inside the band.
- **Moist, not dry.** A ring around each electrode keeps the skin's own moisture under it from
  drying; it absorbs nothing, for hygiene. Bare metal on
  dry skin is far off: 2.68 MΩ·cm² at 10 Hz for 304 steel, 2.06 for titanium, measured on people
  (Goyal et al. 2022, PMC9656728), so ~5 MΩ under an 8 mm stud and ~10 MΩ under a 6 mm one, scaled
  by the area (an inference); in the same paper an ECG through bare 6 cm² electrodes could not be
  read in 7 of 10 people, and a swab of alcohol between electrode and skin, filling the air gaps and
  wetting the skin, brought its SNR to 13–15 dB in the one subject the paper shows (its figure 9;
  no group figure is given). Moist skin is another matter: a first try on a
  slightly sweaty hand read a lead on the order of 2 kΩ (how it was read is not recorded).
  Tens of kilohms stay the working figure, on the safe side, until the bench measures it. The ring
  is of dissipative silicone, ~1 GΩ, the stud's skin-safe base mixed to the dissipative range
  (10⁴–10¹¹ Ω by ANSI/ESD S541, from memory, to be checked), not plain plastic, which would charge
  by friction. Moisture also lets
  charge from friction decay faster.
- **8 mm studs where there is room, 6 mm on the forearm, the hand and the foot,** each in a ring at
  least
  5 mm wide. The ring keeps even a small stud moist, but its contact and its noise still grow as
  it shrinks (see [The noise](HARDWARE.md#the-noise)). The rings' width is found on the body
  with the electrodes' places (see [Bogatyr](../bogatyr/CONSTRUCTION.md)); the small muscles'
  pairs, 2–3 cm apart, are the tightest.
- 316L contains nickel; anyone allergic to nickel tries it on the skin first.
- **Conductive silicone is the first choice,** the cheapest, carbon-filled, ~5 Ω·cm, silver in the
  mix a choice: nothing in it corrodes and
  it is washed with the suit; its few ohms are nothing against the skin's tens of kilohms. Dry,
  carbon rubber touches the skin worse than metal: 15 mm discs on a forearm at ~1 N gave about three
  times the impedance of steel or gold for half an hour, textured ones about five (Kusche, Kaufmann
  and Ryschka, Biomed. Phys. Eng. Express 5(1), 2018, arXiv 1910.05033; measured at 24–391 kHz, not
  in the EMG band). The EMS suits that wear it wet it, and its resistance drifts with temperature,
  time and stretch. The form is a moulded plug of a push-in silicone foot's shape, PINGOOD's
  GMC-3RF-SFB as the pattern: a domed face Ø 12 × 3 mm on a stem Ø 8 × 2 mm with a 1.1 mm shoulder,
  55 Shore A, pushed through the fabric into a stainless eyelet on the strip, the dissipative ring
  round it holding the moisture; a moulder runs such a tool in the conductive compound, so no tool
  is paid for. The face is a low, smooth lens with nothing to catch as the suit is pulled on, unlike
  the rubber electrodes of the Mollii suit, an overall of 58 for electrostimulation, found
  cumbersome to put on (PMC10575854). Tried on the first arm beside the steel.

**The offset.** Two metal electrodes on the skin differ by a DC voltage that adds to the channel
and wanders. Steel polarises; Ag/AgCl hardly does, which makes it the reference electrode of the
field: under current pulses of ±5 nA stainless steel and platinum polarised at once, off the
figure's scale, while sintered Ag/AgCl held (Tallgren et al., Clin Neurophysiol 116, 2005, fig. 2;
slow EEG). So no DC lead-off current runs through the studs (see
[Rubaška's software](SOFTWARE.md#an-electrode-coming-off)).

- Wet Ag/AgCl ECG electrodes: a median offset of 0.5–4 mV (*The electrical characteristics of
  some commercial ECG electrodes*, PubMed 621452).
- Dry metal electrodes in the ear: a spread of 46 mV, from −108 to +176 mV over 122 measurements
  (*Dry Electrodes for Human Bioelectrical Signal Monitoring*, Sensors 2020, PMC7374322).
- Stainless steel on the skin: no figure found.
- ECG amplifiers are commonly required to work with ±300 mV of offset (IEC 60601-2-25, read only
  second hand, not in the standard itself).
- Titanium films on steel come close to Ag/AgCl in the quality of surface EMG (Rodrigues et al.,
  Materials 2020, PMC7254203; Ti–Au films, Sensors 2021, 21, 8143); their offset was not
  measured. Titanium is covered by its oxide and so polarises like steel; that is our inference.
- The gain is 12 for this, ±333 mV on the ADS1298 (see
  [Software](SOFTWARE.md#the-ads129xs-settings)).
- The offset needs no instrument: the chips' inputs are DC-coupled, an AC coupling being the
  datasheet's other way, not ours (SBAS459K, 10.1.2), so the mean of a raw channel is the
  offset, and a few minutes recorded on Baťa show its drift.

**The price** of the electrodes, as listed in October 2026, figured roughly for ~560 of them
(the suit has 596):

| electrode | apiece | for ~560 | where listed |
|---|---|---|---|
| 316L discs, ASTM F138, 6 and 8 mm, with their posts | $0.99 a disc, $0.39 from 100; a post about the same | ~$600 | Painful Pleasures (US) |
| titanium discs, ASTM F136, mostly 2–5 mm | $10–14 at retail; $1–2 at Alibaba from 10 pieces | for samples | Pierced Owl, Urban Body Jewelry; Right Grand |
| sintered Ag/AgCl pellets and discs | $7–15 from 500 pieces; $8–12 with a lead, from 100 | ~$4 000–9 000 | Greentek (Wuhan), its Alibaba store |
| sintered Ag/AgCl, 12 mm | €0.17–0.21 from 5 000 pieces | the least order ~€850–1 050 | Alibaba |
| sintered Ag/AgCl discs of 6–8 mm, and a snap with a 4 or 8 mm cavity, by the piece | €23–30, the snap €33.20; from $10.93; $18 | for samples | Medcat (NL); Neurospec; BioMed Electrodes |
| sintered Ag/AgCl cups, single use | $19.95 for 24 | ~$480 a set | Compumedics (Neuromedical Supplies) |
| plated AgCl snap studs for ECG, 3.9 mm | $0.04–0.09 | ~$50 | Alibaba, Honsung: disposable grade, the plating wears |
| conductive silicone, carbon-filled, ~5 Ω·cm | a sheet 500 × 500 × 1 mm $1.2–40; a moulded part $0.30–0.60 from 1 000 | ~$400 moulded | Alibaba; Milesun, Better Silicone (Xiamen); Wave Company's ElecSil (Korea) |

The titanium discs take the same post as the steel ones. The sintered Ag/AgCl pieces are EEG
discs, pellets and a snap, not studs: how they would sit in the strip is not known. A sintered
electrode is Ag/AgCl right through and is renewed by rubbing its face; the makers tie its DC
stability to a chloride gel, and how it fares on sweat alone was not found.

**The band's strip.** The electrodes do not hang on wires: each band is a flexible printed
circuit that carries the studs and runs to the module, polyimide made by JLCPCB, two layers and
a shielding film, on the torso and on the limbs alike.

- **A piece of a cone's mantle.** A flat flexible circuit can be bent to a cylinder or a cone,
  but not to a sphere or an irregular surface (Vanfleteren et al., *Printed circuit board
  technology inspired stretchable circuits*, MRS Bulletin 37, 2012). A limb under its band is
  near a cone, and the trunk too, so a strip that wraps round is cut as a sector of a ring, the
  cone unrolled: its angle is the difference of the girths at its two edges over its width, its
  outer radius the larger girth over that angle; it then lies on the body without wrinkling or
  pulling sideways.
- **The polyimide does not stretch; an elastic gap in the fabric does.** The strip only wraps round
  the body, a static bend, which polyimide bears well. A band of it is **at most two short strips**
  to a module's connector, from its opposite sides, the gap off the module's side, ~20 cm at most,
  meeting at a gap of elastic fabric that takes the wearer's size and the swell of a
  working muscle: after contractions an arm measured 0.4–1.0 cm more (Journal of Sports Science and
  Medicine 2008, 7, table 2), and the arm flexed against relaxed 33.4 → 35.3 cm in men and 29.3 →
  29.8 cm in women (Frontiers in Nutrition 2025, DOI 10.3389/fnut.2025.1534453, 139 players; flexed
  at the biceps' peak, so an upper figure). On the limbs the gap lies beside the bone the IMU wants,
  never over it, since the IMU's five-wire strip must not cross the one place made to stretch:
  beside the ulna's edge on the forearm, over the flexors, beside the tibia on the calf, on the
  posterior midline, on the outer side of the upper arm beside the deltoid's insertion and beside
  the iliotibial tract on the thigh (see [Bogatyr](../bogatyr/CONSTRUCTION.md#the-imus)), so that
  the inner side carries electrodes too; by anatomy, to be checked against the atlas. Where a gap
  wants another place, the module moves, settled when the band is drawn. The module sits on the
  outer side, where nothing rubs it. The torso's areas, over the shoulder above all, which turns in
  three axes, take what their layout asks for.
- **The pads** at their places (see [Bogatyr](../bogatyr/CONSTRUCTION.md)). The strip ends in a
  stiffened tail, in the module's lever connector of 36 ways on the first arm and soldered to the
  board in a series (see [hardware](HARDWARE.md#sensing-module)); JLCPCB makes flexible circuits
  up to 234 × 490 mm in regular orders, with stiffeners of polyimide, FR4 or steel (JLCPCB, *Flex
  PCB capabilities*).
- **Shielded on both faces:** JLCPCB's two-layer flex, 0.11 mm, the leads on one layer and a solid
  copper layer on the other, toward the skin, where the sweat is; on the leads' face JLCPCB's 18 µm
  shielding film over the coverlay, joined through openings to pads of the shield along both edges,
  and those through vias to the copper layer every few centimetres, one node, no fence of them; the
  leads a few tenths of a millimetre in from the edge (our estimate), a clearance round every stud
  in the copper and in the film. The strip is ~0.13 mm with the film; JLCPCB asks ten times the
  thickness for a multi-layer bend, ~1.3 mm, and recommends one or two layers wherever a flex bends
  again and again (JLCPCB, *Flex PCB capabilities*). A hatch would shield little, its openings far
  wider than the trace's distance from it (our inference, to be measured). Copper inside polyimide
  is taken to bear washing better than a film on its surface (our judgment), so the copper faces the
  skin and the film's hold is tried in the washing test. The layers are driven at the body's common
  mode by default, or put on the module's ground, and every stud has a follower's place beside it
  under a 0 Ω part, with a +5 V trace by the edge, fitted only if the strip's own noise asks (see
  [hardware](HARDWARE.md#the-strips-ground-layer)). A channel's P and N run side by side from where
  they meet, on thin leads, 3 mil.
- **Less charge from friction.** In a cable the charge is made where the insulation rubs the
  shield as it bends (US patent 6 232 789); the low-noise cables put a graphite layer there
  (PCB Piezotronics, *WPL 43, Accelerometer Signals*). In a printed circuit the layers are bonded
  and do not rub, so it should make less; that is our inference, and no source gives the charge
  in figures (makers of cables state only ratios, such as ~1 000 times less than RG58, FEMTO,
  CAB-LN1), so it is measured on a sample.
- **The moist contact eases the rest.** Charge from friction is a small current, and the
  voltage it makes is that current times the contact; at tens of kilohms instead of a megohm
  it is ten to twenty times smaller, and so is the mains that unequal contacts turn into a
  difference.
- The strip is sewn into the band under the dissipative layer, so that nothing rubs it, in sewn
  channels, the needle through copper-free holes only; the strips and their islands lie in pockets
  that move to new fabric when it wears out first.
- **Where a strip bends with the body,** on the hand, at the ankle, over the shoulder blade, it is
  judged by the bend that moves, not the static one: two layers there, rolled-annealed copper, no
  via and no stiffener's edge in the bend; the ankle crossed below or behind the outer malleolus,
  and every such place bend-tested.

**The stud on the strip.** The stud is pressed through the strip at its pad and holds it by
pressure; a rivet through a flexible circuit's pads, held by its clamping force, is used in
wearables (a wearable neurostimulator, US patent application 2024/0039190).

- The pad is gold (ENIG), stiffened under the stud, so that the press does not tear the
  polyimide.
- A soft disc spring under the stud keeps the pressure as the materials move with heat.
- A non-curing, elastic sealant on the pad before the press: the press squeezes it out, the
  metals meet directly, and the sealant round them shuts out sweat and water. Gold against
  steel in sweat would make a cell; sealed, it stays dry and the strip can be washed. Which
  sealant, and how many washes it bears, the sample shows.

**Fabric.** What touches the strips and the rings is cotton or dissipative; the elastic, the
compression, the zip and the hook-and-loop cannot be cotton. The base is cotton; cotton sits near
the middle of the triboelectric series, synthetics at its ends.

- A conductive suit would short the electrodes or carry crosstalk between them. A
  **static-dissipative** fabric is used instead. ANSI/ESD S541 calls a material conductive
  below 10⁴ Ω, dissipative from 10⁴ to below 10¹¹ Ω and insulative above. A dissipative layer
  drains the charge slowly without shorting the signals.
- **From the top of that range,** gigaohms between neighbouring electrodes. It may then lie on
  the skin and touch the electrodes: against even a dry 1 MΩ contact, 1 GΩ makes ~0.1% of
  crosstalk, and against a moist one far less.
- **No wire:** the charge from friction drains through the fabric into the skin, and the body
  is held by the right-leg drive; currents of nanoamperes do not trouble it.
- Carbon, not silver: silver is too expensive, and fabric with a grid of carbon fibres is sold
  for antistatic workwear.

## Harness and washing

The electrodes, the leads, the units and the line cables ride on a simple strap harness worn
under the clothes. The harness is rinsed in clean water with everything on it; the clothes go
into the washing machine. Taking the cables and the units off and putting them back for every
wash would wear them out sooner than wearing the suit does.

- **The units stay on.** Each sits in a 3D-printed shell with a red star, the project's logo,
  potted whole in Dow SYLGARD 527, a silicone dielectric gel, its connectors mated, so a
  connector opens only at assembly and repair. For a repair the gel comes out, Dow's OS fluids
  helping, and the place is cleaned, dried and patched with more gel (Dow, SYLGARD 527). The gel is
  soft, so the shell holds it (our inference); Dow gives it no IP rating. The shells are printed by
  FDM, not in resin, whose residue, as a flux's, keeps a platinum-cured silicone from curing; the
  boards are washed; a conformal coat covers the analog inputs, against the gel's vapour at 1 GΩ.
- **Contact spray** goes only where there is no gel, on the Weipu connectors in their shells and
  Mamka's IDC: sulfur, amines, tin compounds and oils can stop a platinum-cured silicone from
  curing (general knowledge; Dow's list not read).
- The cable bundles lie in the straps along the main axes of bending. That has to be drawn,
  tried and sewn as a prototype.
- **The harness, Kaščej, is cut from an overall.** A whole close-fitting overall, gloves
  included, is sewn, the bands' places are marked on the wearer, and the rest is cut away: the bands
  stay, joined by strips of fabric. The strips hold the bands to one another, so a band shifts and
  turns less than one on its own, the shift the pairs must bear. Nothing is left over the groin or
  the larynx. A bought compression overall serves as the pattern only, being synthetic; the harness
  is of the suit's cotton with some stretch.
- **Two pieces, joined at the waist, the top opening at the front,** down the chest and the belly,
  where no pair of electrodes goes (see
  [Bogatyr](../bogatyr/CONSTRUCTION.md#the-electrodes-rules)), and so Strejda Al over it: a top and
  trousers, so that the toilet asks no undressing whole, the closure a zip or hook-and-loop chosen
  with the harness's construction (a proposal); a full putting-on and taking-off
  timed on the first suit.
- **Over it goes Strejda Al,** a tight
  compression overall, one of the clothes: it presses the bands to the body, keeps the
  electrodes' pressure and moisture, and goes into the washing machine with the rest.
- **Tightening straps** in the harness where the electrodes want more pressure, dry contacts above
  all: a looser strip of fabric over the studs with loops of fabric sewn into it, a strap drawn
  through the loops inside, pulled and clipped, so that it presses the studs to the skin. Pressure
  lowers a dry contact's impedance most up to ~5 N an electrode and little beyond (Kusche et al.
  2018, 15 mm discs, 1–20 N, at 24–391 kHz), but 5 N on a 15 mm disc is ~28 kPa (our arithmetic),
  much to wear for hours; the strap's force and what is bearable are measured on the first arm.
  The ring carries the load, flush with the stud, the stud proud of it a few tenths of a millimetre,
  the suit pressing ~30–40 mmHg as compression garments do; the straps clear of the peroneal nerve
  at the fibula's head and the ulnar nerve at the elbow.

The cable and its connectors are described under
[Porjadok](../porjadok/HARDWARE.md#cable-and-connectors-in-the-suit).

## The glove

Vešč's board sits on the back of the hand, over the bases of the second and third metacarpals,
in a low enclosure of its own (see [hardware](HARDWARE.md#the-glove)); its 16 electrodes and
its IMUs are laid out under [Bogatyr](../bogatyr/CONSTRUCTION.md#the-gloves).

- **The hand's strip** carries the sixteen electrodes and the bias in its studs, as a band's
  strip does (see [electrodes](#electrodes)), polyimide like the bands', round the hand's edges
  and over its back under the board, its tail in the board's 20-way lever connector on the first
  glove and soldered in a series.
- **The finger strips are bare polyimide flex** from JLCPCB, cut as a meander, one a finger and one
  for the thumb, five, and a short one over the carpus, in the glove's inner layer. Each has six
  leads, its zone's SCL, the SDA of its branch A and of its branch B, REF, +3.3 V and ground, two
  IMUs a branch on Staršaja's switched I3C (see [hardware](HARDWARE.md#the-glove)); a finger's runs
  along the side of the finger, never across its back, where the skin stretches least; from the
  board to a fingertip ~15 cm straight and up to ~22 cm as a meander, the length the bus's timing is
  computed with (estimates, to measure). The IMU boards are small rigid islands soldered to it
  through plated holes, as LED strips are joined, the joint widened, stiffened and potted (see [the
  IMU board](HARDWARE.md#the-imu-board)); a repair is heat, lift, a new piece. The strip's tail goes
  into a six-way lever connector on the board on the first glove and is soldered in a series. A torn
  strip is replaced alone. Its shape and its life are left to a bending test.
- **A glove of two layers** with a hook-and-loop closure: the outer one comes off, and the inner
  one with the strips can be changed, its strips unplugged from the board on the first glove and
  unsoldered in a series.
- **The fallback** is the IMU boards on Kyocera AVX IDCs with PTFE wires of 28 AWG along the
  sides of the fingers (see [the IMU board](HARDWARE.md#the-imu-board)), should the meander
  fail its bending test.
- **Across the wrist** goes the arm's line alone, its flat cable sewn in a loose loop over the
  wrist's ulnar side to the board's Picoflex header; the glove comes off the cable and its strips
  only for a repair, as a module does. The glove is cut with the sleeve, one piece of the harness
  (see [Harness and washing](#harness-and-washing)).

## The foot

Two ways, by what the foot wears. **The sock,** Kurja nožka, for a bare foot or slippers, is made
as the glove is (see [hardware](HARDWARE.md#the-sock)): a sock of two layers with a hook-and-loop
closure at the ankle, the inner one carrying the foot's strip of sixteen electrodes and two IMU
strips, the outer one over them; the board sits on the outer side of the calf a hand above the
lateral malleolus in its enclosure, as a module sits. **In a boot** there is no sock and no
electrode: the foot's four IMUs on two flat strips, under a thin sleeve that does not chafe, go to
the calf's module and its extension (see [hardware](HARDWARE.md#the-extension)). Either way the
strips run along the foot's sides and over the instep, never under the sole, which is stood on,
and come up across the ankle behind the lateral malleolus, in meanders, as the line's cable crosses
the wrist. Where the electrodes and the IMUs sit is under
[Bogatyr](../bogatyr/CONSTRUCTION.md#the-feet).

## Open questions

- the band's strip on a sample: bent, tapped and rubbed while recording, on a dummy body of
  resistors first, its fit on the limb as a piece of a cone, the elastic gap beside the bone, and
  the girths that set the strips' lengths; the swell of a working muscle on the first arm,
  and meanders moulded in silicone only if it wants them,
- the bench, in this order: the dummy body's resistors alone, the P and N sides matched and then one
  side deliberately mismatched, while only the strip moves; then the contact's impedance measured in
  magnitude and phase over the recording band, its area, moisture and pressure held, and only then
  an R and C fitted to it, never taken from the material's resistivity (Goyal et al., PMC9656728, a
  phantom and its fitting); a contact disturbed by a guided displacement with a stop, a fixed
  preload and a force trace, the normal load apart from a sideways one, the leads held still (Cömert
  and Hyttinen, PMC4242479); and with a solenoid or a motor, a run with it powered but still, for
  its own pickup,
- the strip's ground layers: the copper layer and the film, driven and on ground, the film's hold
  through washing, its stiffness on the limb, and what the strip generates by itself (see
  [hardware](HARDWARE.md#the-strips-ground-layer)),
- the units potted in the gel: rinsed with the harness again and again, and a potted module in
  the washing test beside the materials; a repair, the gel dug out and patched
  ([asked in Discussions](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/19)),
- the foot: the sock's strips on the foot, gripping the floor and washing; the IMU strips in a boot,
  that they do not chafe; across the ankle,
- the stud on the strip: the disc spring, the sealant, washed again and again; the contact
  through it and the offset, against a stud on a wire,
- the ring around the electrode: its dissipative material and shape, and the contact it gives,
  measured,
- the contact at putting-on and as it settles, with no gel and no alcohol: on skin washed with
  shower gel and dried, expected to fail, and on skin sweaty after a day's work, expected to hold;
  the steel, the conductive silicone lens and dry sintered Ag/AgCl side by side, with and without
  the straps, followed by the lead-off check over the first 15 minutes (dry metal halved its
  impedance in 5 minutes and settled in ~15, Kusche et al. 2018) and then measured on the bench as
  above; whether the tone can tell the wearer when the contact is ready,
- the electrodes on a sample: 316L discs, titanium discs, sintered Ag/AgCl and conductive silicone
  side by side on one arm: the contact, the noise, the skin, and the offset with its drift, and the
  washing, fifty times in the suit's one regime, the machine with no spin, then dripped dry, the
  rings replaceable; a pair dry against the same sprayed wet; a full day on the skin; Ag/AgCl goes
  in only if the steel drifts too far,
- the girths under each band, and the studs' and rings' sizes they allow,
- the backpack's straps over the shoulders' units: they must run beside the electrodes or be
  padded,
- body hair: the bands' path trimmed against untrimmed, on the first arm;
- a module's face on the skin under the compression, ~0.3 W a module and ~0.35 W the glove, against
  43 °C on the skin, which IEC 60601-1:2005 holds an absolute maximum for an applied part (its
  Annex A, the rationale of 11.1.2; the times in its Table 24 not yet read),
- a prototype of the harness, cut from an overall; how much stretch the cotton may carry,
- the glove: the finger strips' meanders in a bending test, their shape and life
  ([asked in Discussions](https://github.com/Project-NIC/NIC-Crazy_Ivan/discussions/18)), gripping and
  washing; the risk the soldered islands carry, one IMU lost costing a piece of strip; the
  joints widened, stiffened and potted; the tails in the lever connectors on the first glove;
  the board on the back of the hand in a grip and a fall; the hand's electrodes under the board
  and at the thumb's edge as the thumb turns to the palm,
- the headband's electrodes above the ears on a shaved edge, and beside the eye under the
  glasses' arms; the layout itself is under
  [Bogatyr](../bogatyr/CONSTRUCTION.md#open-questions).

## Ideas for later

- buttons on the gloves.

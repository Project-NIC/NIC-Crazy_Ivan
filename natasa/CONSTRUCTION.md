<div align="center">

# Nataša: construction

**The headband:** where the radars, the cameras, the light, the microphones, the speakers, the
motors, the buttons and the board sit.

↑ [Nataša](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## On the head

**One thin closed ring,** with no modules to add and nothing hanging off it: as small and as light
as it can be made, so that it reads as a sports band and not as a helmet. It is laid out round the
glasses, the XREAL One Pro taken as the reference (its user manual, *Hardware introduction*): a
temple runs from the hinge by the eye straight to the top of the ear and bends down behind it, the
USB-C at the end of the left one, the buttons under the right one and the speakers under both by
the ear. **The headband runs above the glasses' temples** and presses on them nowhere, above the
ear and behind it least of all.

| zone | what sits there | why |
|---|---|---|
| the forehead, middle | the two cameras toed out, the star between them, the forehead's motor off the skin, all on the stiff arc | they look ahead; the light away from the lenses; the motor buzzes from where the wearer looks |
| the forehead's corners, outside | the two front radars, at 45° to the front, tilted ~15° down, at the arc's ends | the head's height ahead and the sides |
| the forehead and the temples, inside | the 16 electrodes (see [Bogatyr](../bogatyr/CONSTRUCTION.md#the-modules)) | the front half |
| the temple, outside | a camera's snap mount (see [Baťa](../bata/HARDWARE.md#ďaďa-sem)) | near the eye, on the outside, pressing on no electrode |
| right behind the ear, both sides | four buttons, a microphone, a speaker, a side motor, above the head's bias, which lies low on the right mastoid behind the earlobe | the back half begins; the ear guides the hand to the buttons |
| the back of the head, its corners | the two back radars, at 45° to the back | behind and the sides |
| the back of the head | the board with its module, the cell, the nape's motor | the back half, no electrodes |
| down behind the neck | the USB-C cable to the backpack, the glasses' cable from the left temple, Ďaďa Sem's cables | one way out, into the turtleneck |

- **The stiff arc** runs inside the band across the forehead from one front radar to the other
  and carries the two cameras, the star, the forehead's motor and the front radars, so that the
  cameras keep their calibration and the radars their angles (see
  [hardware](HARDWARE.md#the-cameras)); the rest of the band is soft and is set to the head.
- **The cameras' cables,** flat, ~30 cm, run along the band to the board at the back.
- **The radars** sit outside the band behind a plastic cover, which a 60 GHz wave must cross:
  low-loss plastic (PC, ABS, PP, PMMA), no metal or metallic paint, smooth and whole over the field
  of view and not tilted, ~2.5 mm (λ/2) from the radar or a multiple, and half a wavelength in the
  material thick, c / (2 f √εr) (UG105041 r1.10, 5.2): ~1.5 mm of PC (εr 2.75), ~1.7 mm of PP
  (εr 2.2), by Acconeer's table of materials at 60 GHz.
- **The microphones,** one behind each ear, for stereo, where hearing aids sit; their ports at the
  bottom, the sound through a hole in the board under each, on the ear's board with that side's
  four buttons; what covers the holes against sweat and wind is still open.
- **The speakers** open, beside the ear and not over it.
- **The motors,** four: left and right behind the ears, the nape, and the forehead's on the arc,
  off the skin and off the electrodes. They sit as far from the microphones as the headband allows
  and are held apart mechanically.
- **A motor and the electrodes, two ways.** Electrically a motor is quieted at the source: its
  two wires a twisted pair; no capacitor across it, since the DRV2603's outputs have edge-rate
  control and need "no output filter or ferrites" (SLOS754C, 8.3.8). Mechanically no filter helps:
  the motor turns at 9,000 rpm, 150 Hz, inside the EMG's band, and an electrode it shakes on the
  skin makes a real signal at the contact. Hence the forehead's motor off the skin, and Baťa, who
  knows when a motor runs, marks that time in the data.
- **The board** lies flat on the back half, which has no electrodes, the cell beside it: the
  headband is one piece with the head's band of 16 on its front half (see
  [Bogatyr](../bogatyr/CONSTRUCTION.md#the-modules)).
- **The USB-C socket** at the back, its cable down into the turtleneck and through the backpack's
  grommet; not watertight with a USB-C, a magnetic adapter the wearer's choice.

## Open questions

- the stiff arc: its material and shape; an aluminium one would also spread the heat of a stronger
  white light (a thought, see [WHY](WHY.md)),
- the radars' plastic cover: its plastic chosen, and its loss tried on a sample,
- what a radar's frame and a running motor show in the head's EMG, tried on a sample,
- where the microphones sit, and what covers their holes against sweat and wind: the hole in the
  board at least 0.5 mm (DS-000069, *PCB design and land pattern layout*), and a soft rubber or
  silicone seal on the board's outer side over the hole (InvenSense AN-1124-00 Rev 1.0),
- the speakers at the ear beside the glasses' own,
- the board's and the cell's size and weight at the back of the head,
- the glasses' temple measured, and the gap the headband leaves above the ear and behind it.

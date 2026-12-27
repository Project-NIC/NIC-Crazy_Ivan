<div align="center">

# Nataša

**The headband: radars, cameras, microphones, speakers and vibration on one board.**

↑ [NIC-Crazy_Ivan](../README.md)

</div>

---

> **Do you walk with a white cane?** Would you wear a headband that warns by vibration of an
> obstacle at head height? What should it warn of, and what not?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=Nata%C5%A1a%3A%20Do%20you%20walk%20with%20a%20white%20cane%3F&body=Do%20you%20walk%20with%20a%20white%20cane%3F%20Would%20you%20wear%20a%20headband%20that%20warns%20by%20vibration%20of%20an%20obstacle%20at%20head%20height%3F%20What%20should%20it%20warn%20of%2C%20and%20what%20not%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Nata%C5%A1a%3A%20Do%20you%20walk%20with%20a%20white%20cane%3F&body=Do%20you%20walk%20with%20a%20white%20cane%3F%20Would%20you%20wear%20a%20headband%20that%20warns%20by%20vibration%20of%20an%20obstacle%20at%20head%20height%3F%20What%20should%20it%20warn%20of%2C%20and%20what%20not%3F%0A%0AAnswer%3A%20)

## What it does

Nataša is the headband, a unit of her own on a **Rockchip module** with Linux. She watches where
a white cane does not reach: **an obstacle at the head's height, and what comes fast and quietly,
from behind and the sides too.** Otherwise she keeps quiet and leaves the ears free. She adds to
the cane and the guide dog and replaces neither.

**On her own** she is the phone's Bluetooth headset: the phone's navigation speaks through her,
its assistant answers her button, its internet is hers; no app in the phone. **With the suit** she
talks to [Baťa](../bata/README.md) over USB, not on the suit's lines. Her functions are her cubs
(below). One board, made in versions by what is fitted, one
firmware, the settings deciding what runs:

| version | fitted | how she tells |
|---|---|---|
| for the deaf | the radars, two microphones, the motors | by vibration; the radars hear what comes from behind for them |
| for the blind | the radars, two cameras, the light, two speakers, the motors | by vibration and voice |
| for the deafblind | the radars, the cameras, the light, the microphones, the motors | by vibration alone |
| with the suit | all of it | as the wearer sets |

- **four radars** at 60 GHz round the head: what is near and how fast it comes, in the dark, in
  fog and snow too,
- **two cameras** at the front: what lies ahead and what it is, a door, a step, a line's number,
- **a star on the forehead:** an infrared light for the cameras at night, a white one to see by,
- **two microphones,** one behind each ear, for the phone, [Soňa](../sona/README.md) and
  [Taťána](../tatana/README.md),
- **two speakers** at the ears, open, the ears left free,
- **vibration:** four motors, for the warnings, Soňa and [Nikita](../nikita/README.md),
- **buttons** behind the ears: two for every day, the rest for whoever wants them,
- **Bluetooth and Wi-Fi** in one module, and **her own cell,** charged from the USB-C.

**Why so.** Aids for the blind are left in a drawer in 30–50 % of cases, for being seen, slow,
talking too much, hard to learn and dear (*Wearable Travel Aids for Blind and Partially Sighted
People*, PMC9324285; T&F 10.1080/10400435.2019.1682084). Over 40 % of the blind are hurt or fall
at the head's height every few months whatever aid they use (GuideTouch, arXiv 2601.13813). Over
a third of the blind and partially sighted asked had a collision or a near one with an electric
car (Monash University's MUARC). Blind users take a vibration for a quick warning, a voice for
detail (KIT, ICCHP 2014; arXiv 2606.00025). Hence a quiet ring, radars for the head's height and
for what comes quietly, vibration to warn and a voice to tell.

## Her cubs and the two families

**Her cubs** are her functions, each of which once had a board of its own and now shares hers:

| cub | what he or she does | the small family, on Nataša | the big family, the suit adds |
|---|---|---|---|
| [Míša](../misa/README.md) | watches: the head's height, what comes quietly from behind and the sides | the radars and the cameras | his objects go to Baťa too |
| [Soňa](../sona/README.md) | listens, for the deaf: a siren, a bell, a horn, a cry, and from which side | YAMNet on her NPU | — |
| [Nikita](../nikita/README.md) | the music's beat on the motors | the room's music or the phone's | Baťa's music too |
| [Taťána](../tatana/README.md) | reads and writes | books, a text the cameras see, dictation through the phone | dictation into a computer as a keyboard |

**Two families:** the small family is the headband, Nataša and her cubs, with the phone or without
it; the big family is the suit, Baťa with the EMG, the motion and
[Pomoščnik](../pomoscnik/README.md) with the glasses. A wearer in the suit may keep the small family
alone.

**When Baťa falls silent** on her USB, she tells the wearer "unit disconnected" by herself.
Ďaďa Sem's cameras stay Baťa's (see
[Baťa](../bata/HARDWARE.md#ďaďa-sem)).

| file | what is in it |
|---|---|
| [HARDWARE.md](HARDWARE.md) | the module, the radars, the cameras, the light, Bluetooth and Wi-Fi, the microphones, the speakers, the buttons, the motors, the IMU, the USB and the power |
| [SOFTWARE.md](SOFTWARE.md) | what she does, the radars' and the cameras' work, the light, the head's tilt, the phone, the voice, the USB to Baťa, the buttons and the vibration |
| [CONSTRUCTION.md](CONSTRUCTION.md) | where things sit on the head |
| [WHY.md](WHY.md) | what is not used, and why |

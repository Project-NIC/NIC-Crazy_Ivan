<div align="center">

# Nikita

**Nataša's cub with the rhythm:** the beat of the music as vibration, for dancing and learning to
dance.

↑ [Nataša](../natasa/README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## What he does

A deaf person does not hear the music, and someone leading them has to keep giving the beat by
hand. Nikita gives it instead: [Nataša](../natasa/README.md)'s headband vibrates on the beat. He is
one of her cubs and runs on the headband herself.

- **On the beat, not after it.** Finding the beats in music is a classic task with open
  libraries, and it runs on a processor in real time. Nikita predicts the next beat and vibrates
  on it; a pulse that only reacts would come late.
- **The one.** The first beat of the bar, the "one" of a waltz, gets a stronger or longer
  pulse. Standard dances are counted from it.
- **By the style of the music.** Nikita follows the instrument that carries the beat in that
  style: the bass drum low down, the hi-hat high up.
- **Where the music comes from:** the room, through her microphones, for dancing; the phone, its
  stream over Bluetooth into her, where she can hold back the sound she plays a little and so
  knows each beat before it sounds; with the suit, Baťa's music over the USB, the pulses delayed
  by as much as Bluetooth headphones paired with Baťa lag (see
  [Nataša's software](../natasa/SOFTWARE.md#bluetooth-headphones-with-the-suit)).

**BeatNet** does the tracking (Heydari, Cwitkowitz and Duan, ISMIR 2021, arXiv 2108.03576):
convolutional and recurrent layers that look only at what has sounded already, and two particle
filters that follow the beat, the downbeat and the metre together, with no time signature given
in advance. It has a mode that listens to a microphone. The downbeat is the "one". It runs on
Nataša's cores, with no NPU.

| level | where he runs | what he does |
|---|---|---|
| 1 (the small family), the headband | Nataša's cores | the room's music or the phone's |
| 2 (the big family), the suit | the same | Baťa's music too |

## Open questions

- BeatNet on one Cortex-A53 in real time, beside the other cubs,
- the delay from the music to the pulse, and how far ahead to predict,
- the patterns of the beat on the four motors.

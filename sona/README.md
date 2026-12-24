<div align="center">

# Soňa

**Nataša's cub who listens, for the deaf: tells by vibration what sounds around, and where.**

↑ [Nataša](../natasa/README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## What she does

Soňa listens to the surroundings through [Nataša](../natasa/README.md)'s two
microphones. When a sound that matters comes up, a siren or a doorbell, the headband vibrates, on
the side the sound came from. She is one of Nataša's cubs and runs on the headband herself, with
or without the suit.

## Recognising the sounds

Recognising sounds is a solved task with ready models. YAMNet, for one, recognises 521 of the
527 classes of Google's AudioSet and is built on MobileNet v1, a network made for phones. Its
classes include:

| kind | AudioSet classes |
|---|---|
| danger | Police car (siren), Ambulance (siren), Fire engine, fire truck (siren), Civil defense siren, Smoke detector, smoke alarm, Fire alarm, Car alarm |
| attention | Vehicle horn, car horn, honking, Doorbell, Baby cry, infant cry |

The list of classes is in the
[YAMNet repository](https://github.com/tensorflow/models/tree/master/research/audioset/yamnet).

**YAMNet as it is, on Nataša's NPU.** It takes 16 kHz mono, the microphones' 48 kHz taken down,
and has 3.7 million weights, 69.2 million multiplies for each 0.96 s of sound (its repository).
Rockchip's model zoo carries it for the RV1126B: the network with its own log-mel front end,
exported from TensorFlow Hub, takes a window of 3 s of raw sound, in FP16, at a real-time factor
of 0.005, 15 ms for the 3 s, its inference alone at the NPU's top clock
([rknn_model_zoo](https://github.com/airockchip/rknn_model_zoo) v2.5.0: its benchmark table and
`examples/yamnet`). The window moves on by a second, each run on the last 3 s, ~1.5 % of the NPU's
time. Her cores stay free for the others; on a core it would still take only a small part of one
Cortex-A53. A smaller model trained for the classes above is not needed; each class gets a threshold
of its own.

- **The side:** the two microphones sit behind the ears, and the sound's arrival and its level
  between them tell left from right; the warning buzzes on that side.
- **With Míša:** a horn or a siren while [Míša](../misa/README.md)'s radar sees something coming
  nearer warns harder.
- **The doorbell at home** also over the home Wi-Fi, where the bell can tell it.

Each kind of sound gets its own vibration pattern, set by the user: a long vibration for danger
and a short one for attention, for example. The motors are described under
[Nataša's hardware](../natasa/HARDWARE.md#vibration), the patterns under
[her software](../natasa/SOFTWARE.md#buttons-and-vibration).

| level | where she runs | what she does |
|---|---|---|
| 1 (the small family), the headband | Nataša's NPU | all of the above |
| 2 (the big family), the suit | the same | her events go to Baťa too |

## Open questions

- each class's threshold, set on recordings of real sirens, bells and alarms,
- the time from the sound to the vibration: about a second where a sound tells its class as soon as
  it fills one frame of 0.96 s, up to 3 s where it must fill the window (an estimate),
- YAMNet's time on her NPU beside Míša's detector, and the side told by two microphones, tried,
- the patterns: which tell apart best on the head.

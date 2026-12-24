<div align="center">

# Nataša: software

**What runs in the headband: the radars, the cameras, the voice, the phone, the USB to Baťa.**

↑ [Nataša](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

## The system

**A small Linux of our own, built by [Buildroot](https://buildroot.org):** the kernel, BusyBox,
glibc, the libraries she needs and our daemon; no packages, no desktop.

- **The kernel is Rockchip's 6.1**
  ([`develop-6.1`](https://github.com/rockchip-linux/kernel/tree/develop-6.1)), the line Boardcon
  has on the module's reference carrier, the drivers built in and loadable modules switched off
  (`CONFIG_MODULES=n`). The mainline kernel, read at 7.4, has the RV1126B's clocks but neither its
  pins nor its device tree.
- **glibc,** because Rockchip's library for the NPU (`librknnrt.so`, closed, 8 MB) is built against
  it.
- **On the eMMC** the system lies twice, read-only, so a cut supply does not harm it; an update
  writes the other copy, and the older one comes back when the newer does not start. The settings,
  the models and the journal lie apart from it. The models stay on the eMMC and take memory only
  when used.
- **Closed parts:** the NPU's library, and Rockchip's program in the boot loader that sets up the
  memory.

**Our daemon** does the rest: the radars, the cameras' pipeline on the NPU, the light, the
voice, the buttons, the motors' patterns, the Bluetooth to the phone and the link to Baťa.
**Her cubs share the board** (see [Nataša](README.md#her-cubs-and-the-two-families)): Míša's
radars on a core and his detector on the NPU, Soňa's YAMNet on the NPU too, Nikita's BeatNet on a
core, Taťána's Piper on a core and her OCR on the NPU when asked; four Cortex-A53 and the NPU, each
measured first. Nothing of the suit's lines runs here; the suit's frames are
[Porjadok](../porjadok/SOFTWARE.md)'s and Mamka's.

## What she does

Her watch is [Míša](../misa/README.md)'s, the cub who watches:

- **Quiet by default.** She buzzes or speaks only when something is there; she never says
  "clear", which no sensor can promise.
- **Three tasks:** an obstacle at the head's height ahead; something fast or quiet coming from
  behind or the sides, a car, a bicycle, a scooter; and, on request, what is ahead.
- **A warning by vibration,** at once, on the side it comes from; **detail by voice,** short, when
  asked or when it matters.
- **The crossing mode,** on command: she watches both sides of the street and tells what comes.
- **The cane finds the ground,** a step down and the kerb; she does not lead.

## The radars' work

The four modules give their targets, each with its range, speed and angles; she sets them in the
head's frame by the IMU and keeps a short list of the objects round the head, each with its place,
its speed and whether it comes nearer. **The warning:** something at the head's height nearer
than the set distance, or coming faster than the set speed, plays pattern 5 on the motor of its
side, the forehead ahead, the nape behind, until it passes, with Baťa hung or halted too; built
in as 1.0 m and 2.0 m/s until changed. While she sleeps, a radar's detection line wakes her.

## The cameras' work

The cameras run **while she walks** (the IMU tells) **and on request;** otherwise they sleep. The
two pictures go into a small detector on her NPU, YOLOv8n in INT8 at 320 × 320 to start, measured
first: what lies ahead and how far, the distance from the two pictures' disparity in the middle
and from the head's motion at the sides, or from a model's depth, chosen when measured. **On
request:** what is ahead, a line's number at a stop, the traffic light, a text, a banknote, at
full resolution while she stands. The results join the radars' list; with the suit they go to Baťa
as messages, "a door 2 m ahead, on the left". Whether her pictures also go to Baťa, as Ďaďa Sem's
do, is a thought, not decided.

**The pictures are never copied.** The camera's input writes a picture into the memory by itself,
and the NPU reads it from there: the kernel's driver hands the buffer over as a dma-buf (Rockchip's
`cif/capture.c`), and the NPU's library takes it as it is (`rknn_create_mem_from_fd` in
`rknn_api.h`). The size the detector wants is made on the way, by the sensor or the ISP, not by the
cores. In the kernel are the drivers, the AR0235's among them, which is ours to write; the detector,
the disparity and the list are in the daemon, where a mistake starts only the daemon again.

## The light

**The infrared** comes on by itself when the picture is too dark and she walks, and goes off when
she stands. **The white** is the wearer's, by a button or a word.

## The head's tilt

The IMU gives the head's tilt from gravity, the accelerometer measuring it straight, the gyroscope
smoothing the jolts of walking; nothing drifts there. Only the heading, the turn about the
vertical, drifts, and the picture corrects it: the lines and the things a built place is full of,
rails, lamps, roofs, stand upright or level, and a recognized thing sets the head's turn against
it. Where the picture fails, at night, in fog, before a bare wall, the IMU goes on
alone.

## On her own: the phone

She is the phone's Bluetooth headset, on the classic Bluetooth's own profiles, so that no app is
needed in the phone:

- **A2DP:** the phone's sound in her speakers, its navigation's voice among it; the navigation
  stays the phone's, which knows the way and has the maps;
- **HFP:** calls, and the **voice recognition** command a headset's button sends: the phone opens
  its assistant (Gemini on Android, Siri on an iPhone) and listens through her microphones;
- **PAN:** the phone's internet;
- **Wi-Fi** at home, for the doorbell and the updates.

**Her settings** are a small web page she serves over the Bluetooth network, which the phone's
browser opens and its screen reader reads. **Service** is over SSH, with a password or a key, open
only on the local network. **SOS:** after a fall the IMU sees, or a long press, she says that she
will call and, unless stopped within 5 s, dials the set number through the phone with HFP's dial
command.

## The voice: the button and the word

A press, a beep, then speak. **A short press** is for her own words, recognized on the module:
quiet, what is ahead, the battery, crossing, the light. **A hold** opens the phone's assistant
("navigate on foot to …"), or with the suit Taťána's dictation. The beep and her answer are
sounds the wearer sets.

**A spoken word** in place of the button is a setting. She listens for it while she walks, awake
for the radars anyway; on hearing the phone's word she sends the phone the button's command, so
that the phone needs no wake word of its own (Gemini in Czech has none). The recognizer is to be
chosen: openWakeWord, Porcupine or Vosk with a small grammar, Czech tried first.

## The USB to Baťa

With the suit she is a USB device of three functions at once, through Linux's USB gadget
(configfs):

- **a sound card,** USB Audio Class 2: the microphones up and the speakers down, 48 kHz, 16 bits,
  stereo, so Baťa's PipeWire takes her as any sound card;
- **a network card,** CDC NCM: Baťa's events to her over UDP, and her settings' web page. Her NCM
  function carries Microsoft's OS descriptor (configfs `os_desc`, the compatible ID `WINNCM`), so
  that Windows 11 loads its own UsbNcm driver with no INF file (Microsoft's list of supported USB
  classes: CDC subclass 0Dh to `UsbNcm.sys`);
- **a keyboard,** USB HID: her eight buttons, as a USB headset gives its own (Android's *USB
  Headset Specification*, *Control functions* and *Software mapping*), so that Baťa's Linux takes
  them as an input device by itself, with no program of his.

**Her buttons up:** a report of 1 B at every change, a press and a release each (the spec: no
key latched), a bit a button, 1 pressed, in the application collection Consumer Control (0x0C,
0x01). The spec would have Telephony's Headset (0x0B, 0x05) for a headset with a microphone, but
Linux makes an input device only of the collections its `IS_INPUT_APPLICATION` names
(`include/linux/hid.h`, `hidinput_connect` in `drivers/hid/hid-input.c`), Consumer Control among
them and Headset not. Her gadget's product string is `Natasa`, which the name of Baťa's input
device holds.

| bit | button | HID usage | Baťa's key (Linux, `drivers/hid/hid-input.c`) |
|---|---|---|---|
| 0 | main | Consumer 0x0CF, Voice Command | `KEY_VOICECOMMAND` |
| 1 | volume + | Consumer 0x0E9, Volume Increment | `KEY_VOLUMEUP` |
| 2 | volume − | Consumer 0x0EA, Volume Decrement | `KEY_VOLUMEDOWN` |
| 3 | repeat | Button 1 | `BTN_0` |
| 4 | mode | Button 2 | `BTN_1` |
| 5 | forward | Button 3 | `BTN_2` |
| 6 | back | Button 4 | `BTN_3` |
| 7 | quiet | Button 5 | `BTN_4` |

- The three on the Consumer page are the spec's functions D, B and C; the Button page's, outside
  a joystick, a gamepad or a mouse, become `BTN_MISC` and on (`hid-input.c`), keys no system acts
  on by itself, so on a computer her volume works as a headset's and the other five do nothing.
- **Baťa's events down:** she is a CI-BTP subscriber on his port, UDP 61001 (see
  [Porjadok](../porjadok/SOFTWARE.md#ci-btp)), her *subscribe* once a second asking for the
  events (type 5), so it is her heartbeat to him too. When Storož halts Baťa she gets event 8,
  *halted*, the reason in `which`, once a second and says the reason; at the resume event 9 once;
  otherwise an alive frame once a second. When the battery is low, halted or not, she gets event 10
  every second, the state of charge in `which`: she tells the wearer when it first comes, and again
  when it says 0, the suit then about to go off. For the reasons 8–10 her main button held 3 s
  resumes him (see [Baťa](../bata/SOFTWARE.md#storož)).
- **The addresses:** she 172.31.254.2, Baťa 172.31.254.1, a network 172.31.254.0/30 of their
  own, as Mamka's 172.31.255.0/30 is (see [Mamka](../mamka/SOFTWARE.md#the-ethernet-to-baťa)).
- **Laid out with her software:** her state and the radars' and the cameras' results up, Baťa's
  commands, the motors' patterns and her settings down; CI-BTP's packet type 4 is kept for her
  results.

**When Baťa falls silent,** no frame of his for 3 s, she tells the wearer "unit disconnected" by
herself, by voice and on the motors, and goes on alone: her own warnings, her buttons' taps.

## Buttons and vibration

**Buttons:** eight, debounced by Linux's `gpio-keys`, each press confirmed by a short pattern, which
a setting can turn off; with the suit their presses go up to Baťa as keys (see [the
USB](#the-usb-to-baťa)).

**The motors:** the four DRV2603 have no registers, only a PWM in, so the patterns, the strength
and the brake are hers. The settings page, or Baťa over the link, sets them:

| what | the fields |
|---|---|
| each motor: the left, the right, the forehead, the nape | the pattern (0 stop, 1–15), the strength (0–100 %), the repeats (0 until stopped), a pulse (its length in 10 ms; one pulse now) |
| the settings | the warning's distance (0.1 m, 0 off), its speed (0.2 m/s, 0 off), the press confirmation's pattern (0 off) and its strength; built in as 1.0 m, 2.0 m/s, pattern 1 and a middle strength |
| patterns 8–15 | up to 8 steps, a step's length in 10 ms, on and off in turn from on |

- **Patterns 0–7 are built in,** in steps of on and off: 0 nothing; 1 a tap, 50 ms; 2 long,
  300 ms; 3 a double tap, 50 on, 100 off, 50 on; 4 a triple tap, the same with a third; 5 a
  slow pulse, 200 on, 800 off; 6 a fast pulse, 100 on, 150 off; 7 a ramp, 50, 100 and 200 ms
  on with 100 ms off between. Patterns 8–15 are defined by the settings or by Baťa and are lost
  at power-off, so they are written at start. Which pattern means what is a setting, so it can
  change.
- **Strength** is the duty of the PWM above the 50 % that means nothing, scaled to the ~94 % of
  the motor's 3.0 V (see [hardware](HARDWARE.md#vibration)); the overdrive at a start and the
  brake at the end of every "on" are hers.
- **Starts are spread:** when more than two motors are to run, she starts them 50 ms apart.
- **A short press and a hold** on each button. What they do is a setting, so it can change; a
  first assignment, the main and quiet for every day:

| side | button | short | hold |
|---|---|---|---|
| right | main | her word: a beep, then speak | the phone's assistant; with the suit, dictation: speak while it is held, Taťána types it on release |
| right | volume + | louder | |
| right | volume − | quieter | |
| right | repeat | say the last message again | SOS after 3 s, 5 s to stop it |
| left | mode | the crossing mode on or off; with the suit, the next assistant on or off | the state: the battery and what is on |
| left | forward | the next sentence | the next paragraph or chapter |
| left | back | the previous sentence | the previous paragraph or chapter |
| left | quiet | the warnings off or on, Soňa's with them, for a social event or a companion | the white light on or off |

## Bluetooth headphones with the suit

With the suit, Bluetooth headphones paired with Baťa, bone conduction ones for instance, can take
her speakers' place: the ROCK 5T has Bluetooth 5.2, PipeWire sends the sound there and her
speakers stay quiet, her microphones listening on, two against the headphones' one. Bluetooth adds
delay: SBC, the codec every A2DP device has, commonly takes 150–220 ms; when the music plays from
the computer, Nikita delays its pulses by as much, so the beat in the ears and on the head stays
together.

## Open questions

- the detector's time and draw with two cameras on the NPU, and the distance from the stereo pair
  against a model's depth,
- the radars' list from the four modules, tried in a street, and the heading from the picture,
- HFP's hands-free role with the voice recognition and the dial commands on the module's Linux
  (BlueZ with PipeWire or oFono), tried with Android and an iPhone; an iPhone was reported
  (2015) to answer a headset's dial command with an error,
- "navigate on foot to …" in Czech through Gemini, tried with a headset; the word's recognizer in
  Czech,
- the settings page reached from an iPhone over the Bluetooth network,
- the gadget's three functions on the module's kernel, the USB controller's endpoints for them given
  neither in the RV1126B's datasheet (Rev 1.3) nor in its TRM Part 1 (V1.0), and Windows taking the
  network card by its `WINNCM` (Windows 10 reported to want the driver picked by hand),
- the two copies of the system on the RV1126B: how its boot loader chooses one and goes back,
- a picture's way from the camera to the NPU with no copy, the ISP in between, tried on the module,
- Rockchip's kernel with every driver built in, the 1YN's firmware files with them,
- her heartbeat's 3 s against Baťa's real gaps.

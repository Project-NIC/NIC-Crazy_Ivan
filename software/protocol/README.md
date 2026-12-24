# The protocols in Python

**CI-STP and CI-BTP as code:** codecs for every frame, place and packet the pages of
[Porjadok](../../porjadok/SOFTWARE.md), [Mamka](../../mamka/SOFTWARE.md) and
[Rubaška](../../rubaska/SOFTWARE.md#the-glove) describe, with tests.
Python 3, the standard library only.

| file | what is in it |
|---|---|
| `ci/crc.py` | CRC-16/CCITT-FALSE and the CRC-32 of a firmware image |
| `ci/stp.py` | the four frames, 34 B, 60 B, 8 B and 519 B, each kind with its one length; the commands and their answers, *discover* with the unit's kind and the line Mamka writes in, *assign* with the slot she deals, the reads and the writes, the LED's blink, *direct write*, *get ready*, *start*, *stop*, the heartbeat, *Mamka?*, *send cycles again*, the bus test with PRBS-9 and its bytes in error counted in a frame as it came; a module's frame of data, 60 B with its two chips and 6 B of steps, up to 8 IMUs, the glove's and the sock's of 60 B with eight channels and 30 B of steps, the IMU steps and their assembler, the glove's steps from Staršaja's 24 places; the diagnostics for 16 channels with the bias's driver as read back and the last reset's cause; the unit's table; Mamka's datagrams to Baťa, a cycle in places of 60 B and seven places of 34 B more, the seven taken by themselves, a cycle sent again, frames one after another; Mamka's events, measuring started and stopped among them, her power's six commands and the BMS's block of her chip 0x04, 25 B; the firmware's blocks, *begin* and the map; Mamka's events, *discover*'s end among them, GPS, UTC and the battery's block; a sensing unit's boot log and Mamka's own on her chip 0x05: the names, what a start and an end put in NIC-SDK's record of 64 B, and the reads |
| `ci/btp.py` | the place list; the output frames in three classes and their packets: snapshot, meta (the eight, with builders, the map in meta 1), ECG, event, vitals; *subscribe* and Baťa's answer, on his UDP port 61001 |
| `ci/port.py` | Baťa's port as systemd hands it over; the subscribers heard and answered as Baťa answers, each sent the packets of its types in as few frames of its class as hold them, an alive frame once a second to each that got nothing else, and lapsing 5 s after its last *subscribe*; the output service's and Storož's |
| `ci/charge.py` | the battery's charge against Baťa's two thresholds, 20 % and 0 %, each told once, after three readings in a row; the output service's and Storož's |
| `suitsim/` | the simulator: modules, gloves and socks, or the feet's IMUs on the calves, with made-up EMG, ECG and IMU steps, the limbs on lines 1–4 and the head and the trunk on lines 5–7, all on Mamka's one processor, frames damaged and dropped, the diagnostics, one datagram a cycle into her ring, datagrams lost on the way; Mamka's bring-up, *discover*'s two rounds on every line with the units' waits and their collisions, every unit without a number answering in both, *discover* alone with nothing powered off, her BMS's block read, measuring from *start* to *stop* with her events 6 and 7, a heartbeat a second, a unit answering *get ready* and refusing it in the active mode, the cycles sent again from her ring, *assign* down the UID's line with a slot dealt there, a write to one unit, to a type or to all, the bus test, the units answering from their tables, boot logs and registers; Baťa taking the cycles in order, asking for a lost one again, the IMU steps, the ECG and the output frames; a reader that summarizes a file |
| `tests/` | round trips, sizes, limits, the CRC vectors, and the simulator end to end; Mamka's bring-up, two units whose waits are the same parted, a unit that lost its number found again; the bus test over a cable that damages bytes; the battery's charge at its thresholds, one wrong reading, no reading yet |

Run the tests from this folder, or a second of the suit into files:

```
python3 -m unittest discover -s tests -t .
python3 -m suitsim --seconds 1 --modules 16 --bad 0.001 --lost 0.001 --out sim
python3 -m suitsim --summarize sim/output.cibtp
```

**The boot log needs NIC-SDK:** the record and its line are taken from its `tools/bootlog.py`,
looked for in `NIC-SDK` checked out beside this repository, or where `NIC_SDK` says. Without it
everything else works, the boot logs are not read, and their tests are skipped.

The second line writes `table.json` (the units, as the [recorder](../recorder/README.md) reads
them), `ethernet.bin` (Mamka's datagrams, 1 446 B a cycle with the whole suit, one after another,
each with its header) and `output.cibtp` (the live stream at 128 frames a second in the class of
512 B), and prints how many frames went bad, how many datagrams were lost and came again, how many
places Baťa found empty and how many IMU steps he put together.

The code is the second reading of the pages: where a page leaves a detail open, the code
chooses and its docstring says so. Firmware in C comes later and follows the same layouts.

# Software

**What runs on the suit's computers and on a PC,** beside the pages that describe the parts.

| folder | what is in it |
|---|---|
| [protocol/](protocol/README.md) | CI-STP and CI-BTP as Python codecs with tests, and the suit simulator that writes the SPIs' transfers and the live output |
| [signals/](signals/README.md) | Baťa's signal chain on recordings: the EMG's band, the mains tracked and taken out, the envelopes, the QRS, the ECG and the heart taken out of the EMG (numpy, scipy) |
| [map/](map/README.md) | Baťa's map: what is fitted and every unit's settings by UID, every bring-up finished, a page of plain HTML forms with the bus test; the place list and a first joint list |
| [link/](link/README.md) | the Mamka link: the one owner of the UDP socket to Mamka, Baťa's services its clients over a local socket, each answer back to the one who asked |
| [storoz/](storoz/README.md) | Storož: Baťa's start after a clean or an unclean stop, Mamka asked for the suit, the halt and the resume through systemd, Mamka told the reason, the BMS's alarms, the bias's drivers and her silence watched, the wearer told of a low battery and the suit shut down at its end, Baťa switched off in order when she says so |
| [reader/](reader/README.md) | Mamka's reader: the measurement started at the end of every bring-up, her cycles in order, a lost one asked for again, the IMU steps, the counts |
| [output/](output/README.md) | Baťa's output service while the suit runs: CI-BTP's *subscribe* answered, Mamka's buttons and BMS alarms sent on as events, the battery low told, an alive frame once a second |
| [recorder/](recorder/README.md) | Baťa's recorder: Mamka's transfers into BDF+, every EMG channel and IMU step as the chips gave them, the gaps and events as annotations |
| [units/](units/README.md) | Baťa's systemd units: the suit's target and Storož's, Baťa's port, the link, the map, the reader and the output, Borovičok's power-off |
| [install/](install/README.md) | Baťa's install: the code and the units into place, the board's watchdog, the journal, the kernel's arguments; Mamka's port and cpu7 set at every boot |

Baťa's programs come here as they are written. Firmware in C waits for the first board: it is
not written against paper.

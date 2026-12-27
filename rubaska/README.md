<div align="center">

# Rubaška

**The suit itself: its pieces with up to 596 electrodes and 108 IMUs.**

↑ [NIC-Crazy_Ivan](../README.md)

</div>

---

> **Do you have clothes with electrodes or conductive fabric?** How many washes did they last, and
> what went first?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=Ruba%C5%A1ka%3A%20Do%20you%20have%20clothes%20with%20electrodes%20or%20conductive%20fabric%3F&body=Do%20you%20have%20clothes%20with%20electrodes%20or%20conductive%20fabric%3F%20How%20many%20washes%20did%20they%20last%2C%20and%20what%20went%20first%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Ruba%C5%A1ka%3A%20Do%20you%20have%20clothes%20with%20electrodes%20or%20conductive%20fabric%3F&body=Do%20you%20have%20clothes%20with%20electrodes%20or%20conductive%20fabric%3F%20How%20many%20washes%20did%20they%20last%2C%20and%20what%20went%20first%3F%0A%0AAnswer%3A%20)

## Pieces

A piece is what one line serves (see [Porjadok](../porjadok/HARDWARE.md#links-between-boards)): a
sleeve with its shoulder, three modules and the glove; a trouser leg with its hip, three and the
sock, or in a boot the foot's IMUs on the calf's; the headband; the torso's front, one; its back
with the neck, two. Pieces join in any combination, and a piece carries its modules as the suit is
populated; where each sits on the body is under [Bogatyr](../bogatyr/README.md).

## Sensing module

The sensing module is the suit's basic block; a suit has 8 to 16 of them. Together they are the
*Rebjata*, on the end of Mamka's [Pupovina](../porjadok/HARDWARE.md#links-between-boards). A module
is one board in its piece, as small as it can be: fewer and smaller parts, fewer pads, smaller
connectors. Its IMUs sit along the bones, each on a small board of its own, joined to the module by
I3C, two IMUs to a bus. No SPI runs over a cable anywhere. Every module carries two ADS1298,
16 channels on 32 electrodes, every channel differential; on the forearms and the calves the
extension reads eight IMUs instead of four, for a hand without the glove or a foot without the sock.

What the module is made of, pin by pin, is under [hardware](HARDWARE.md); what its firmware does
under [software](SOFTWARE.md); the electrodes, the fabric and the harness under
[construction](CONSTRUCTION.md); and what was tried and dropped under [why not](WHY.md).

| file | what is in it |
|---|---|
| [HARDWARE.md](HARDWARE.md) | the sensing module's board: parts, pins, the IMUs on I3C, the input circuit, connectors; the IMU and its board; the right-leg drive and the reference; the strip's ground layer; the power; the extension; the glove, Vešč, one board for the hand's EMG and IMUs, its Staršaja reading every IMU on switched branches, and the sock, Kurja nožka |
| [SOFTWARE.md](SOFTWARE.md) | the ADS1298's and the IMUs' settings, an electrode coming off, the glove and the sock on the line and their IMUs on switched branches, the rules from the errata |
| [CONSTRUCTION.md](CONSTRUCTION.md) | the electrodes and their strips, the fabric, the harness, the overall over it and the washing, the glove's strips and layers |
| [WHY.md](WHY.md) | what is not used, and why |

## Scale

| | a module | a forearm's or a calf's, its extension used | the glove | the sock | the suit of 16, with two gloves and two socks |
|---|---|---|---|---|---|
| ADS1298 | two | two | one | one | 36 |
| **measuring electrodes**, 16 a chip (8 differential channels) | **32** | **32** | **16** | **16** | **576** |
| the bias electrode | 1 | 1 | 1 | 1 | 20 |
| electrodes in all | 33 | 33 | 17 | 17 | **596** |
| IMUs | up to 4 | up to 8; in a boot a calf's two and its foot's four | 24 | 4 to start, up to 8 | 44 on the modules, 48 on the gloves, 8 to 16 on the socks, **100 to 108** |

The ADS1298 sample at **1 920 SPS**, 3 840 SPS a setting to try (see
[software](SOFTWARE.md#the-ads129xs-settings)). The IMUs sample at 960 Hz and give one step of
eight samples per 16 ADS samples (120 Hz), interleaved into the frames; see
[Porjadok](../porjadok/SOFTWARE.md#the-frames).

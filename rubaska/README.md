<div align="center">

# Rubaška

**The suit itself:** the pieces with their sensing modules, up to 562 electrodes and 100 IMUs, 48
of them in the two gloves.

↑ [NIC-Crazy_Ivan](../README.md)

</div>

---

## Pieces

A piece is what one line serves (see [Porjadok](../porjadok/HARDWARE.md#links-between-boards)): a
sleeve with its shoulder, three modules and the glove; a trouser leg with its hip, three and the
foot's IMUs on the calf's; the headband; the torso's front, one; its back with the neck, two. Pieces
join in any combination, and a piece carries its modules as the suit is populated; where each sits
on the body is under [Bogatyr](../bogatyr/README.md).

## Sensing module

The sensing module is the suit's basic block; a suit has 8 to 16 of them. Together they are the
*Rebjata*, on the end of Mamka's [Pupovina](../porjadok/HARDWARE.md#links-between-boards). A module
is one board in its piece, as small as it can be: fewer and smaller parts, fewer pads, smaller
connectors. Its IMUs sit along the bones, each on a small board of its own, joined to the module by
I3C, two IMUs to a bus. No SPI runs over a cable anywhere. Every module carries two ADS1298,
16 channels on 32 electrodes, every channel differential; on the forearms and the calves the
extension reads eight IMUs instead of four.

What the module is made of, pin by pin, is under [hardware](HARDWARE.md); what its firmware does
under [software](SOFTWARE.md); the electrodes, the fabric and the harness under
[construction](CONSTRUCTION.md); and what was tried and dropped under [why not](WHY.md).

| file | what is in it |
|---|---|
| [HARDWARE.md](HARDWARE.md) | the sensing module's board: parts, pins, the IMUs on I3C, the input circuit, connectors; the IMU and its board; the right-leg drive and the reference; the strip's ground layer; the power; the extension; the glove, Vešč, one board for the hand's EMG and IMUs, its Staršaja reading every IMU on switched branches |
| [SOFTWARE.md](SOFTWARE.md) | the ADS1298's and the IMUs' settings, an electrode coming off, the glove on the line and its IMUs on switched branches, the rules from the errata |
| [CONSTRUCTION.md](CONSTRUCTION.md) | the electrodes and their strips, the fabric, the harness, the overall over it and the washing, the glove's strips and layers |
| [WHY.md](WHY.md) | what is not used, and why |

## Scale

| | a module | a forearm's or a calf's, with the extension | the glove | the suit of 16, with two gloves |
|---|---|---|---|---|
| ADS1298 | two | two | one | 34 |
| **measuring electrodes**, 16 a chip (8 differential channels) | **32** | **32** | **16** | **544** |
| the bias electrode | 1 | 1 | 1 | 18 |
| electrodes in all | 33 | 33 | 17 | **562** |
| IMUs | up to 4 | up to 8; a calf's two and its foot's four | 24 | 80 places on the modules, 52 fitted with the feet's; 48 on the gloves, **100** |

The ADS1298 sample at **1,920 SPS**, 3,840 SPS a setting to try (see
[software](SOFTWARE.md#the-ads129xs-settings)). The IMUs sample at 960 Hz and give one step of
eight samples per 16 ADS samples (120 Hz), interleaved into the frames; see
[Porjadok](../porjadok/SOFTWARE.md#the-frames).

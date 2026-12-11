<div align="center">

# Babuška: why not

**The graveyard:** what was considered for the battery and the backpack and why it is not used.

↑ [Babuška](README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

Each entry says what it was and why it went, so that nobody digs it up without knowing. Where a
thing waits in reserve, it says so.

## The battery

- **A bought pack.** In a bought pack the cells, the welds and the protection cannot be checked.
  The pack is assembled from cells, with a BMS whose every threshold is set by us.
- **Cobalt-based lithium-ion** on the body. LiFePO4 and sodium-ion carry no cobalt. A chemistry
  that may not be charged in the cold was barred too at first, but the suit charges only from 0 °C
  anyway (below), so LiFePO4.
- **Sodium-ion 32140 in 4S2P as the first pack**. The EVE C40, LiFePO4, gives the
  same energy in four cells instead of eight and ~0.74 kg lighter, 180 Wh a kilogram against 113,
  with the BMS and the chargers made for it. Sodium stays in reserve, better in the cold, and said
  to tolerate storage at 0 V.
- **Lithium titanate (LTO).** The safest lithium chemistry and 6,000–45,000 cycles, but ~74–84 Wh
  a kilogram against sodium's ~100–130: ~0.4–0.7 kg more for the same energy. It stays in
  reserve, with the 18650 and Toshiba's SCiB packs worked out, should the other two disappoint.
- **Five cells in series.** Full, five LiFePO4 cells give 18.25 V, and Mamka's 3.3 V from it at
  the converters' 2.2 MHz of the time was 82 ns of on-time against the LMR43610's worst-case
  minimum of 75 ns, little to spare; four gave 14.6 V and 103 ns. Five sodium cells, 20 V, came to
  exactly 75 ns. At 1 MHz the on-time no longer pinches, but 18.25 V lies over the
  computers' eFuses' ~17.7 V overvoltage lockout, and its ring on plugging in, ~19–30 V by an
  estimate, past their 28 V (see [hardware](HARDWARE.md#the-battery)). A higher input also costs
  more switching loss at light load.
- **Smaller cells, 26700 in 4S3P.** The same energy as 32140 in 4S1P with three times the cells,
  the welds and the balancing; the 32140 won among the sodium cells.
- **The suit worn while it charges**, the charger's output floating and the
  right-leg drive holding the common voltage against its noise. Floating is not isolated: a bought
  charger's filter capacitors pass mains current into the suit's ground, and the limits for a
  device on the skin are tighter than for one in the hand. A charger made for that, or the suit
  switched off by its charging connector, would answer it; neither is worth it while the suit is
  a prototype, so it is taken off to charge (see [hardware](HARDWARE.md#charging)).
- **Charging the pack to 100% and down to 0%.** Between 20 and 80% the cells live longer, and the
  suit still gets 154 Wh; the BMS's 0–100% is remapped onto that window. On LiFePO4's flat curve
  the top at 80% cannot be the charger's voltage, so a full charge comes back only should the BMS
  not stop the charge by its count (see [hardware](HARDWARE.md#the-battery)).
- **Charging in the cold.** The EVE C40 takes no charge under 0 °C, and the sodium 32140 only at
  a lower voltage and current, which a plain CC/CV source cannot give; the BMS stops charging
  under 0 °C.
- **A second BMS for the 10 A variant.** The JK B1A8S10P is a 100 A part; 5 A and 10 A are one
  register (0x1038). Only the fuses and the connector differ; the wire is 2.5 mm² in both.
- **USB-C for charging.** The connector is small and fragile; the backpack has one sturdy
  charging connector and a bought LiFePO4 charger plugs into it.
- **A charger made for 4S sodium-ion,** AccuPower's NATEC at 15.2 V, the first candidate.
  It went with the sodium pack; LiFePO4's chargers stop at 14.6 V, EVE's 3.65 V a cell.
- **An LED driver as the charger,** a constant-voltage and constant-current one with trimmers
  (Mean Well HLG-60H-15A: 13.5–17 V, 2.4–4 A, HLG-60H-SPEC). It is sold for LEDs, not for
  batteries, such drivers do poorly on batteries in our experience, and a bought charger
  for LiFePO4 does the job.
- **A full charge to 3.65 V once a month** for the balance and the count. JK's board balances
  from 3.0 V a cell, over the whole plateau, and its count is anchored to 100% just under the
  voltage the charge ends at, so it is set right at every charge: the full charge is needed for
  neither (see [software](SOFTWARE.md#the-bmss-settings); that it is not needed is from
  experience with JK boards, not in the documents read). It stays a choice.

## The backpack

- **A 3D-printed backpack.** A whole backpack would take a large printer; a home printer prints
  the insert, and the shell is bought.
- **A dark shell.** In the sun it could come near the 40 °C and 50 °C the BMS allows for charging
  and discharging; the shell is light-coloured.
- **A fan on the Hailos.** The modules lie under one heatsink, as Raspberry Pi advises a heatsink
  for its AI HAT+ 2 with the same chip, inside Mrazík, whose fins the backpack's air passes; a
  measurement is to confirm that it is enough.
- **The computers' stack bare in the insert, or in a perforated metal box** of its size. The
  backpack's air passed over the boards themselves, with its dust and the
  moisture from under a jacket. Mrazík closes the stack in aluminium (IP44 flat, IP55 closed) and
  takes the heat out through its walls to fins outside, where the air passes (see
  [construction](CONSTRUCTION.md#mrazík)).
- **The glasses' cable through a connector in the shell.** It passes through a grommet and plugs
  in inside, its strain held there, so it stays an ordinary cable.
- **One connector for the whole suit,** an Amphenol PT 24-61 (MIL-DTL-26482 Series 1, 61
  contacts, a quarter-turn bayonet, IP67). It took five lines of 11 contacts;
  eight lines take 88, and a piece of the suit is better taken off by itself.
- **The Littelfuse 216 as the pack's fuse.** A fast-acting ceramic 5 × 20 mm, 1,500 A at
  250 V AC, but its sheet (revised 06/18/15) gives no DC rating at all, and the pack is DC. The
  Optifuse FCD of the same size is rated 250 V AC and DC; Littelfuse's own 487, rated for DC,
  starts at 8 A.

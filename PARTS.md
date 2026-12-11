<div align="center">

# The parts

**The main parts chosen, each with the page that chooses it.**

↑ [NIC-Crazy_Ivan](README.md)

</div>

---

Every board lists its own parts, with packages and sources, on its part's `HARDWARE.md`; the main
ones are here. A whole suit's bill of materials is **open**: it comes with the drawn boards.

| part | what it does | chosen in |
|---|---|---|
| **The suit** | | |
| TI ADS1298, two on every module | the EMG: 8 biopotential channels each, 24-bit | [Rubaška](rubaska/HARDWARE.md#sensing-module) |
| ST STM32H523CCU6 | a sensing unit's processor, the Staršaja | [Rubaška](rubaska/HARDWARE.md#sensing-module) |
| ST LSM6DSV16X | the IMU, on a small board of its own | [Rubaška](rubaska/HARDWARE.md#the-imu) |
| TI TS3USB3031 | the glove's and the sock's switches of the IMUs' buses | [Rubaška](rubaska/HARDWARE.md#the-glove) |
| TI TLV9001S | the strip's ground layer's driver | [Rubaška](rubaska/HARDWARE.md#the-strips-ground-layer) |
| TI THVD1450 | a unit's line drivers, three on every unit | [Porjadok](porjadok/HARDWARE.md#drivers-on-a-unit) |
| Molex Picoflex | the line's cable in the suit | [Porjadok](porjadok/HARDWARE.md#cable-and-connectors-in-the-suit) |
| **The backpack** | | |
| ST STM32H5F4ZJT6 | Mamka's processor: every line, the Ethernet to Baťa, the battery and the power | [Mamka](mamka/HARDWARE.md#what-is-on-it) |
| Microchip LAN8742A | Mamka's Ethernet PHY | [Mamka](mamka/HARDWARE.md#what-is-on-it) |
| TI LM62460 | the lines' 4 V on Mamka; a card's supply on Terem | [Mamka](mamka/HARDWARE.md#what-is-on-it), [Terem](terem/HARDWARE.md#the-converters) |
| TI TPS259474 | a line's branch; a computer's eFuse | [Mamka](mamka/HARDWARE.md#what-is-on-it) |
| Radxa ROCK 5T | Baťa, the computer | [Baťa](bata/HARDWARE.md#which-computer) |
| Hailo-10H, or Axelera's Metis M.2 | Umnica, the model's accelerator, in Terem's slots | [Baťa](bata/HARDWARE.md#umnica), [Terem](terem/HARDWARE.md#what-is-on-it) |
| EVE C40, LiFePO4, 4S1P | Babuška, the battery, the first candidate | [Babuška](babuska/HARDWARE.md#the-battery) |
| Jikong JK B1A8S10P | Ključnica, the BMS | [Babuška](babuska/HARDWARE.md#the-bms) |
| **The headband** | | |
| Boardcon RV1126B module | Nataša's processor, with Linux | [Nataša](natasa/HARDWARE.md#the-module) |
| Infineon BGT60CUTR13AIP, four | the radars round the head, 60 GHz | [Nataša](natasa/HARDWARE.md#the-radars) |
| AR0235 camera modules, two | the global-shutter cameras | [Nataša](natasa/HARDWARE.md#the-cameras) |

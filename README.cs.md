<div align="center">

<img src="NIC-Crazy_Ivan.jpg" width="100%"/>

★ N.I.C. ★

# NIC-Crazy_Ivan

[English](README.md) · **Čeština** · [Русский](README.ru.md)

**Neurální oblek** — až 596 elektrod a 108 inerciálních jednotek, 64 z nich v rukavicích a
ponožkách, na obleku, který si skládáš z dílů, jako je rukáv, nohavice, trup nebo čelenka.

[![License: MIT](https://img.shields.io/badge/License-MIT-red.svg)](https://opensource.org/licenses/MIT)
[![License: CERN-OHL-P v2](https://img.shields.io/badge/License-CERN--OHL--P%20v2-red.svg)](https://ohwr.org/cern_ohl_p_v2.txt)
![Version: 0.65 — concept](https://img.shields.io/badge/version-0.65%20concept-blue.svg)

</div>

> ⚠️ **Koncept 0.65:** návrh na papíře, každá část popsaná, každý rámec, zpráva a registr sepsané,
> protokoly jako kód v Pythonu s testy; žádná deska ještě není nakreslená a nic není postavené.

## Co to je

Oblek pokrytý elektrodami a čidly pohybu. Skládá se z dílů: rukáv, nohavice, trup, čelenka kolem
hlavy a další. Každý díl má vlastní linku a vlastní snímací moduly a díly se dají spojit v jakékoli
kombinaci. Větší oblek je prostě víc dílů na stejné sběrnici. Každý si vezme jen díly, které mu
dávají smysl, třeba kvadruplegik. Měří jen tělo, svaly (EMG) a pohyb (IMU), na jedné časové
základně.

Vlastní signály svalů a pohyb těla jdou do počítače v batohu, Radxa ROCK 5T s vlastním NPU nebo
až se dvěma AI akcelerátory Hailo-10H, a celé tělo se stává ovladačem počítače nebo hry.

K čemu je:

- **Za prvé ovladač.** Jediné, co potřebuje každý oblek, je vyhodnocovací jednotka,
  [Baťa](bata/README.md), a ten slouží jen jako ovladač, takže se oblek dá připojit k počítači,
  chytré televizi, k čemukoli; počítač, na kterém se pracuje, je Borovičok. Hrát hry, kreslit
  v AutoCADu, programovat, psát zprávy: to vše vestoje, při chůzi po louce, na lavičce v parku.
- **Za druhé rehabilitace.** Takhle přesný oblek zachytí signály svalů zraněného nebo postiženého
  člověka; lékař je vidí, řekne, co ukazují, a nastaví zátěž, tuhle ruku víc, tamtu míň. Pomůcka
  vedle lékaře, ne certifikovaný zdravotnický prostředek.
- **Vedle toho čelenka** [Nataša](natasa/README.md) a její medvíďata (níže), která fungují i sama,
  pro nevidomé a neslyšící.

## Části

| část | co to je |
|---|---|
| [**Rubaška**](rubaska/README.md) | oblek sám: díly se snímacími moduly, rukavice Vešč a ponožka Kurja nožka, elektrody a postroj |
| [**Bogatyr**](bogatyr/README.md) | rozložení na těle: pravidla, počty a IMU; místa elektrod čekají na radu odborníků |
| [**Nataša**](natasa/README.md) | čelenka: čtyři radary, dvě kamery, mikrofony, reproduktory, vibrace a tlačítka na jedné desce; sama sluchátko telefonu, s oblekem na USB Bati |
| [**Mamka**](mamka/README.md) | základní deska: jeden procesor pro osm linek, hodiny celého obleku, Ethernet k Baťovi a napájení obleku |
| [**Baťa**](bata/README.md) | počítač v batohu, Radxa ROCK 5T, s Umnicí, Hailo-10H, nebo jen s vlastním NPU |
| [**Terem**](terem/README.md) | deska ve dvou slotech M.2 ROCKu 5T: dvě karty akcelerátorů, každá s vlastním zdrojem |
| [**Babuška**](babuska/README.md) | baterie a její BMS, batoh s pevnou skořepinou, varianty napájení |
| [**Porjadok**](porjadok/README.md) | co platí pro každý modul: procesor, firmware, spoje mezi deskami |
| [**software**](software/README.md) | kód: protokoly jako kodeky v Pythonu s testy, simulátor, záznam a mapa; později firmware a Baťovy programy |

### Rodina v batohu

Jména jsou ruská slova psaná latinkou po česku; co znamenají, je v [`NAMES.md`](NAMES.md).

| kdo | co dělá |
|---|---|
| **Mamka** | základní deska: řídí oblek, jeho linky, hodiny a napájení |
| **Baťa** | počítač A: ROCK 5T, Mamka vedle něj na plochém kabelu a Ethernetu |
| **Umnica** | Hailo-10H, akcelerátor modelu |
| **Terem** | deska ve dvou slotech M.2 ROCKu 5T: dvě karty, každá s vlastním zdrojem |
| **Babuška** | baterie |
| **Ključnica** | BMS; jejím tlačítkem se oblek zapíná a vypíná |
| **Kormilica** | napájení obleku na Mamce: měniče linek a 6 V |
| **Borovičok** | počítač B, je-li chtěn: plný počítač vedle Bati přes Ethernet, s brýlemi a programy |
| **Ďaďa Sem** | kamery: dvě USB kamery do Bati, čte je jeho druhá Umnica, v osazení small a normal jeho vlastní NPU |
| **Budilnik** | hláškou do sluchátek probudí toho, kdo nechal oblek být, a když se nikdo neozve, oblek vypne |
| **Storož** | Baťův zastavovací démon: při fatální chybě zastaví služby obleku, nechá otevřený terminál a řekne proč |
| **Kommunalka** | batoh |
| **Chodiki** | hodiny obleku |

Na těle je oblek **Rubaška** na **Kaščejovi**, postroji; kde na něm co sedí, je **Bogatyr**. Snímací
moduly, **Rebjata**, visí na **Pupovině**: na osmi linkách, jedna na díl obleku, které jim,
rukavicím a ponožkám nesou napájení, hodiny a data. Procesor každé snímací jednotky je **Staršaja**;
v rukavici, **Vešč**, a v ponožce, **Kurja nožka**, čte sama každou IMU ruky nebo chodidla. Pravidla
obleku jsou **Porjadok** a jeho napájení, od Babušky dolů, **Pitanije**.

Díly se volně kombinují: Baťa *small*, *normal* nebo *brutal*, napájení 5 nebo 10 A, od malého
obleku s čelenkou po Baťu a Borovička vedle sebe; osazení jsou v
[`PRINCIPLE.md`](PRINCIPLE.md#the-backpack).

### Nataša a její medvíďata

[Nataša](natasa/README.md) je čelenka, samostatná jednotka na modulu Rockchip s Linuxem: hlídá,
kam nedosáhne bílá hůl, poslouchá za neslyšící a čte nevidomým. Její funkce jsou její medvíďata,
všechna na její desce. **Sama** je sluchátkem telefonu přes Bluetooth a mluví přes ni navigace
telefonu; **s oblekem** je na USB Bati.

| medvídě | co dělá |
|---|---|
| [**Míša**](misa/README.md) | hlídá: překážku ve výšce hlavy a to, co se blíží rychle a potichu, i zezadu a z boků, čtyřmi radary a dvěma kamerami; varuje vibrací, na požádání krátkým slovem |
| [**Soňa**](sona/README.md) | pro neslyšící: poslouchá a vibrací řekne sirénu, zvonek, klakson nebo pláč, a z které strany |
| [**Nikita**](nikita/README.md) | rytmus, který cítíš: doba hudby jako vibrace |
| [**Taťána**](tatana/README.md) | čte a píše: nahlas knihy a text, který vidí kamery; s oblekem píše, co diktuješ |

**Dvě rodiny:** malá rodina je čelenka sama, Nataša s medvíďaty; velká rodina je celý oblek, který
přidá EMG, pohyb, diktát do počítače a [**Pomoščnika**](pomoscnik/README.md), který se podívá na
součástku, přečte její označení a najde ji, s brýlemi a kamerami. V obleku si člověk může nechat jen
malou rodinu.

Medvíďata běží jako režimy, zapínané podle potřeby. Na společenské akci nebo kdekoli mezi mnoha
lidmi a při chůzi s průvodcem se Míšova varování a Soňa vypnou jedním tlačítkem: vede průvodce,
blízký kontakt by Míšu spouštěl pořád a poplach je vidět na tom, jak lidé kolem reagují.

## Jak to funguje

Elektrody a IMU sedí na snímacích modulech, jeden až tři v každém dílu obleku, a na rukavicích a
ponožkách. Každý visí na jedné z osmi Mamčiných linek, které mu nesou napájení, hodiny obleku a
příkazy. Mamka sbírá rámec každé jednotky na jedněch hodinách a posílá celý oblek Baťovi po
Ethernetu; Baťa mění signály na gesta a úhly kloubů, pro toho, kdo o ně požádá.

Kanály jsou „tomografie“, v uvozovkách: ne každá elektroda proti každé, ale kanály, z nichž každý
zachytí směs svalů, tětiva napříč kusem těla. Oblek se nikdy neoblékne přesně stejně, takže
nesleduje přesný bod na těle, ale jak si signály jsou podobné a jak se vyvíjejí. Jestli to funguje,
nevíme; studie naznačují, že by mohlo. **Kde přesně elektrody budou, ještě není rozložené:** ptáme
se odborníků.

Blok po bloku, s frekvencemi, rámci a napájením: [`PRINCIPLE.md`](PRINCIPLE.md).

## Co musí umět

EMG na 1 920 SPS, IMU v krocích po 120 Hz, nejvýš desítky milisekund od svalu k výstupu, pracovní
den na jedno nabití v menších osazeních — každý požadavek s rozsahem, a jak poznáme, že to funguje,
v [`REQUIREMENTS.md`](REQUIREMENTS.md).

## Kde co najít

Stránky jsou anglicky.

| stránka | co |
|---|---|
| **Začni tady** | |
| [`STATUS.md`](STATUS.md) | co je uzavřené, co otevřené, co řekne až postavený oblek |
| [`REQUIREMENTS.md`](REQUIREMENTS.md) | co musí oblek umět, v rozsazích, a jak poznáme, že to funguje |
| [`PRINCIPLE.md`](PRINCIPLE.md) | jak to funguje, blok po bloku: jednotky, linky, hodiny, batoh, výstup |
| [`PARTS.md`](PARTS.md) | hlavní vybrané součástky, každá se stránkou, která ji vybírá |
| [`NAMES.md`](NAMES.md) | rodina a co jména znamenají |
| **Oblek** | |
| [`rubaska/`](rubaska/README.md) | oblek sám: díly, snímací moduly, rukavice a ponožka, elektrody, postroj |
| [`bogatyr/`](bogatyr/README.md) | rozložení na těle |
| [`porjadok/`](porjadok/README.md) | co platí pro každý modul: procesor, firmware, linky, výstup |
| **Batoh** | |
| [`mamka/`](mamka/README.md) | základní deska |
| [`bata/`](bata/README.md) | počítač, jeho software a co dělá se signály |
| [`terem/`](terem/README.md) | deska pro dvě karty akcelerátorů |
| [`babuska/`](babuska/README.md) | baterie, BMS, batoh a varianty napájení |
| **Čelenka** | |
| [`natasa/`](natasa/README.md) | Nataša, čelenka |
| [`misa/`](misa/README.md), [`sona/`](sona/README.md), [`nikita/`](nikita/README.md), [`tatana/`](tatana/README.md) | její medvíďata |
| [`pomoscnik/`](pomoscnik/README.md) | pomocník, s oblekem |
| **Software** | |
| [`software/`](software/README.md) | protokoly jako kodeky v Pythonu s testy, simulátor, záznam a mapa |
| **Pozadí** | |
| [`WHY.md`](WHY.md) | co se zvažovalo a odložilo, část po části |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | jak přichází změna: podoba stránek, kód, co pomůže nejvíc |

Složka každé části má svůj `README.md` a podle potřeby `HARDWARE.md`, `SOFTWARE.md`,
`CONSTRUCTION.md` a `WHY.md`.

## Co je otevřené

Co je uzavřené, co otevřené a co řekne až postavený oblek, je v [`STATUS.md`](STATUS.md); každá
stránka končí svými otevřenými otázkami. Největší je, kam na těle elektrody patří; ptáme se
odborníků.

Software pod licencí MIT, viz [LICENSE](LICENSE); návrh hardwaru, stránky a obrázky pod CERN-OHL-P
v2, viz [LICENSE-HW](LICENSE-HW).

## Poděkování

AI asistentovi Claude (Anthropic) za velkou pomoc s tímto projektem.

Vive la résistance ! ✊

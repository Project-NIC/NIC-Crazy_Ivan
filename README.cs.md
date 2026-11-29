<div align="center">

<img src="NIC-Crazy_Ivan.jpg" width="100%"/>

# NIC-Crazy_Ivan

[English](README.md) · **Čeština** · [Русский](README.ru.md)

**Neurální oblek:** až 596 elektrod a 108 inerciálních jednotek, 64 z nich v rukavicích a
ponožkách, na obleku, který si skládáš z dílů, jako je rukáv, nohavice, trup nebo čelenka.

Vlastní signály svalů a pohyb těla jdou do počítače v batohu, Radxa ROCK 5T s vlastním NPU nebo
až se dvěma AI akcelerátory Hailo-10H, a celé tělo se stává ovladačem počítače nebo hry.

**Coming soon™.** No, zas *tak* brzy ne.

</div>

> **Beta 0.62:** koncept ve stádiu návrhu, nic ještě není postaveno; co je uzavřené, co otevřené a
> co je jen odhad, je ve [stavu projektu](STATUS.md) (anglicky). Ostatní stránky jsou anglicky.

---

## Co to je

Oblek pokrytý elektrodami a čidly pohybu. Skládá se z dílů: rukáv, nohavice, trup, čelenka kolem
hlavy a další. Každý díl je samostatný modul a díly se dají spojit v jakékoli kombinaci. Větší
oblek je prostě víc dílů na stejné sběrnici. Každý si vezme jen díly, které mu dávají smysl,
třeba kvadruplegik. Měří jen tělo, svaly (EMG) a pohyb (IMU), na jedné časové základně.

## K čemu je

- **Za prvé ovladač.** Jediné, co potřebuje každý oblek, je vyhodnocovací jednotka,
  [Baťa](bata/README.md), a ten slouží jen jako ovladač, takže se oblek dá připojit k počítači,
  chytré televizi, k čemukoli; počítač, na kterém se pracuje, je Borovičok. Hrát hry, kreslit
  v AutoCADu, programovat, psát zprávy: to vše vestoje, při chůzi po louce, na lavičce v parku.
- **Za druhé rehabilitace.** Takhle přesný oblek zachytí signály svalů zraněného nebo postiženého
  člověka; lékař je vidí, řekne, co ukazují, a nastaví zátěž, tuhle ruku víc, tamtu míň. Pomůcka
  vedle lékaře, ne certifikovaný zdravotnický prostředek.
- **Vedle toho čelenka** [Nataša](natasa/README.md) a její medvíďata (níže), která fungují i sama,
  pro nevidomé a neslyšící.

**Jak poznáme, že to funguje:** jako ovladač zastane uživatel skutečnou práci místo myši a
klávesnice, nakreslí díl v AutoCADu, napíše zprávu, zahraje hru, vestoje i při chůzi, a po každém
oblečení stačí krátká kalibrace, protože oblek se nikdy neoblékne dvakrát stejně; při
rehabilitaci lékař z nahrávky pozná, který sval pracuje a jak silně, stranu proti straně a den
proti dni, a souhlasí to s tím, co zjistí vyšetřením.

**Co musí umět,** v rozsazích: EMG na 1 920 SPS, pásmo do ~500 Hz, frekvence profesionálů, 3 840 SPS
jako nastavení k vyzkoušení pro rychlé pohyby ve sportu a pro záškuby nervové soustavy, která
nefunguje, jak má; IMU v krocích po 120 Hz; nejvýš desítky milisekund od svalu k výstupu; gesta pro
počítač a úhly kloubů s chybou v jednotkách stupňů; kalibrace nejvýš pár minut; pracovní den,
~8 h, na jedno nabití v menších osazeních; pot a slabý déšť, ne ponoření. Hmotnost a cena se
ukážou.

## Tomografie

„Tomografie“ v uvozovkách: ne každá elektroda proti každé, to by žádných osm kanálů nedalo, ale
kanály, z nichž každý zachytí směs svalů. Kanál je tětiva napříč kusem těla, jeho dvě elektrody
měřené proti sobě, nikdy proti referenci. **Kde přesně elektrody budou, ještě není rozložené:**
nevíme, jak to udělat dobře, a ptáme se odborníků. Ať bude rozložení jakékoli, u srdce zůstanou
páry krátké, přes páteř vedou jen šikmo, dlaň, chodidlo a sedací plocha zůstanou holé, protože se
na ně tlačí, a nic nejde do vlasů.

Důvod je ten, že oblek se nikdy neoblékne přesně stejně. Nesledujeme proto přesný bod na těle.
Sledujeme, jak si signály jsou podobné a jak se vyvíjejí. Jestli to funguje, nevíme; studie
naznačují, že by mohlo (viz [Bogatyr](bogatyr/README.md)).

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

## Rodina v batohu

Jména jsou ruská slova psaná latinkou po česku, vedle nich jejich význam:

| kdo | význam | co dělá |
|---|---|---|
| **Mamka** | máma | základní deska: řídí oblek, jeho linky, hodiny a napájení |
| **Baťa** | táta, slangově šéf | počítač A: ROCK 5T, Mamka vedle něj na plochém kabelu a Ethernetu |
| **Umnica** | chytrá | Hailo-10H, akcelerátor modelu |
| **Terem** | horní komnata | deska ve dvou slotech M.2 ROCKu 5T: dvě karty, každá s vlastním zdrojem |
| **Babuška** | babička | baterie |
| **Ključnica** | klíčnice | BMS; jejím tlačítkem se oblek zapíná a vypíná |
| **Kormilica** | kojná | napájení obleku na Mamce: měniče linek a 6 V |
| **Borovičok** | stařeček hříbeček | počítač B, je-li chtěn: plný počítač vedle Bati přes Ethernet, s brýlemi a programy |
| **Ďaďa Sem** | strýček Sam | kamery: dvě USB kamery do Bati, čte je jeho druhá Umnica, v osazení small a normal jeho vlastní NPU |
| **Budilnik** | budík | hláškou do sluchátek probudí toho, kdo nechal oblek být, a když se nikdo neozve, oblek vypne |
| **Storož** | noční hlídač | Baťův zastavovací démon: při fatální chybě zastaví služby obleku, nechá otevřený terminál a řekne proč |
| **Kommunalka** | komunální byt | batoh |
| **Chodiki** | nástěnné hodiny se závažími | hodiny obleku |

Na těle je oblek **Rubaška** (košile) na **Kaščejovi** (Kostěj), postroji; kde na něm co sedí, je
**Bogatyr** (bohatýr). Snímací moduly, **Rebjata** (děti), visí na **Pupovině** (pupeční šňůra): na
osmi linkách, jedna na díl obleku, které jim, rukavicím a ponožkám nesou napájení, hodiny a data.
Procesor každé snímací jednotky je **Staršaja** (ta starší); v rukavici, **Vešč** (Věc), a v
ponožce, **Kurja nožka** (kuří nožka), čte sama každou IMU ruky nebo chodidla. Pravidla obleku jsou
**Porjadok** (pořádek) a jeho napájení, od Babušky dolů, **Pitanije** (jídlo, a také napájení).

Díly se volně kombinují:

| díl | varianta | co to je |
|---|---|---|
| Baťa | *small* | Mamka vedle něj, model na jeho vlastním NPU, bez Teremu |
| Baťa | *normal*, *brutal* | Mamka vedle něj, Terem v jeho dvou slotech s jednou nebo dvěma Umnicemi |
| napájení | 5 A | BMS pustí 5 A: Baťa sám |
| napájení | 10 A | BMS pustí 10 A: Baťa a Borovičok, s rezervou |

- **Baťa *small*, 5 A:** malý oblek, čelenka a pár modulů, nejmenší spotřeba.
- **Baťa s Teremem, 5 A:** jedna nebo dvě Umnice a v osazení *brutal* celý systém s brýlemi na
  jeho USB-C.
- **Baťa a Borovičok, 10 A:** Baťa vede jen oblek a Borovičok je plný počítač s brýlemi; oblek je
  jeho myš a klávesnice.

Podrobnosti jsou u [Bati](bata/README.md) a [Babušky](babuska/HARDWARE.md#power-variants), a proč
se kdo jak jmenuje, ve [jménech](NAMES.md).

## Nataša a její medvíďata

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

**Dvě úrovně:** úroveň 1 (malá rodina) je čelenka sama, Nataša s medvíďaty; úroveň 2 (velká
rodina) je celý oblek, který přidá EMG, pohyb, diktát do počítače a
[**Pomoščnika**](pomoscnik/README.md) (pomocník), který se podívá na součástku, přečte její
označení a najde ji, s brýlemi a kamerami. V obleku si člověk může nechat jen úroveň 1.

Medvíďata běží jako režimy, zapínané podle potřeby. Na společenské akci nebo kdekoli mezi mnoha
lidmi a při chůzi s průvodcem se Míšova varování a Soňa vypnou jedním tlačítkem: vede průvodce,
blízký kontakt by Míšu spouštěl pořád a poplach je vidět na tom, jak lidé kolem reagují.

## Poděkování

Asistentovi s umělou inteligencí Claudovi (Anthropic), velká pomoc v celém projektu: oblek je
navrhovaný s AI a tyto stránky jsou s ní psané.

---

Software pod licencí MIT, viz [LICENSE](LICENSE); návrh hardwaru, stránky a obrázky pod
CERN-OHL-P v2, viz [LICENSE-HW](LICENSE-HW).

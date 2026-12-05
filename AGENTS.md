# Instruksar for KI-agentar

Denne fila gjeld for alle KI-verktøy som arbeider i repoet (Claude Code, Antigravity, Gemini, Cursor, Codex o.a.). Les heile før du endrar noko.

## Prosjektet

Flysimulator i nettlesaren: Gloster Gladiator (biplan frå 1940) eller Supermarine Spitfire, med avgang, landing, skyting, øvingsbomber, eit fiendefly (bot), poeng og oppdragsliste. Eitt kart i ekte storleik over Vestlandet frå Bergen til Sandnes (terreng frå Kartverket), med fire flyplassar: Sørstokken (Stord), Flesland (Bergen), Karmøy (Haugesund) og Sola (Stavanger). Flytida mellom dei skal vere realistisk. Eigar: Frode (GitHub: Frodolini), IT-lærar ved Stord vgs.

Neste store steg er fleirspelar på LAN med Node.js og WebSocket (sjå «Vegen vidare»).

**Repoet er hovudkopien.** Spelet ligg ope på https://frodolini.github.io/flysimulator/ via GitHub Pages frå `main`. Ein eldre kopi finst som artefakt på claude.ai, men han blir ikkje oppdatert lenger. Alle endringar skal gjerast her.

## Filer

| Fil | Innhald |
|---|---|
| `index.html` | Heile spelet: HTML, CSS og JavaScript i éi fil |
| `vestland.bin` | Terreng: 721 × 1871 Int16 i halvmeter (little-endian), rader = z, kolonnar = x, 100 m rutenett |
| `tools/lag_vestland_terreng.py` | Lagar `vestland.bin` på nytt frå Kartverket sin WCS |

## Absolutte reglar

- **All tekst brukarane ser, skal vere på nynorsk.** Det gjeld knappar, meldingar, hjelpetekst, README og kommentarar i koden. Ikkje bokmål.
- **Grøn tittellinje** (`#bar`, gradient `#2e7d32` → `#1b5e20`) er eigaren sitt varemerke. Behald ho.
- **Ingen byggesteg.** Spelet skal køyre som statiske filer. Ingen npm-pakkar i klienten, ingen bundlar.
- **Three.js** blir lasta via importmap frå `cdn.jsdelivr.net/npm/three@0.170.0`. Ikkje byt versjon utan grunn.
- **Behald éi HTML-fil** så lenge det går an. Klientkode for fleirspelar kan gå i same fil.
- **Mobil og berøringsskjerm skal fungere:** gass-spak, stikke, vipp-styring og knappane i `#touch`. Test på 390 px breidd og på iPad.
- **Ikkje legg inn personopplysningar**, til dømes heimeadresser eller koordinatar for der folk bur. Repoet kan bli offentleg.
- **Kreditér Kartverket** (CC BY 4.0) når du brukar data derifrå.

## Arkitektur i `index.html`

Skriptet er ein ES-modul pakka i `{ … }`. Seksjonane er merka `/* ---------- Namn ---------- */`, i denne rekkjefølgja:

Konstantar → Verda → Terreng → Scene → Flyet → Våpen → Øvingsbomber og blink → Poeng → Oppdraget → Skytemål → Fiendefly (bot) → Krasj → Tilstand → Fysikk → Input → Lyd → Kamera, UI → Namnelappar → Hovudløkke.

### Koordinatar og einingar

- SI-einingar: meter, sekund, kg, newton.
- Three.js-aksar: **+Y opp, −Z framover på flyet (nasa), +X høgre.**
- Verda: lokal transversal Mercator (lat 59,59°, lon 5,42°). **x = aust, z = sør, nord er −Z** (tilnærma sann nord, så kursinstrumentet treng inga korreksjon).
- `WORLD` gir rutenettet: `x0 = −36000`, `z0 = −97000`, `cell = 100`, `nx = 721`, `nz = 1871`.

### Verda (`RUNWAYS`, `AIRPORTS`, `LABELS`, `TOWNS`)

- `RUNWAYS`: senter (`x`, `z`), `len`, `w`, `hdg` (sann kurs frå `le` mot `he`), `elev`. Ved oppstart får kvar bane einingsvektorane `dx/dz` (langs banen) og `nx/nz` (til høgre).
- `AIRPORTS`: `id` (brukt i `#hash` og `localStorage`), namn, `rw` (indeks til startbana), `end` (`'le'` eller `'he'`: kva bane ein startar frå), `tgt` (bombeblink), `tgtSide`, `apron` (+1/−1: kva side forplass og hangarar ligg på).
- `BASE` er startflyplassen. `setBase(a)` flyttar blink, ballongar og slepefly dit. Måla ligg alltid ved startflyplassen.
- `runwayAt(x, z)` gir bana punktet ligg på, eller `null`. Bruk denne, ikkje faste aksar.
- Nye flyplassar: legg til bane i `RUNWAYS` og flyplass i `AIRPORTS`. Bana blir flata ut og teikna automatisk. Blinken bør liggje på flatt land 250–550 m frå banen.

### Terreng

- `H` (Float32Array) er høgdene etter utflating av baner, forplassar og blinkar. `RAW` er rådata frå fila, og `FIELD` merkjer flyplassområde.
- `groundAt(x, z)` gir høgda **nøyaktig slik terrengrutene er triangulerte**. Bruk denne til kollisjon og plassering.
- Terrenget er delt i ruter på 64 × 64 celler. Alle har ein grov versjon (kvar 4. celle). Ruter nærare kameraet enn `HI_R` får full oppløysing, som blir bygd ved behov og kasta igjen. Skjørt langs kantane skjuler sprekker.
- Sjø: høgd < 0. Vassflata ligg på y = 0 og følgjer kameraet. Innsjøar blir fargelagde der rådataa er heilt flate.

### Fysikk

- Fast tidssteg **1/120 s** (`DT`) i `step(dt)`, uavhengig av biletrate.
- Tilstand i `S`: `pos`, `vel`, `quat`, `w` (vinkelfart i flyaksane), `thr`, `onGround`, `engineOn`, `stalled` m.m.
- Løft, motstand (inkl. indusert), sidekraft, motorkraft og tyngd. Steiling over `A_STALL` (~15,5°).
- Kontrollrater blir skalerte med dynamisk trykk. Stabilitetsledd pluss litt hjelp: dempar pendling og rettar opp vengene når stikka er sleppt.
- Halehjulsfly: står med om lag 9° nase opp (`TAIL_DOWN`).
- Krasjreglar: for hardt nedslag (< −6 m/s), krengning > 20°, nase eller vengtipp i bakken, sjø, bratt terreng.

### Flytypar (`PLANES`)

- `PLANES.gladiator` og `PLANES.spitfire`: modell (`make`), masse, vengeflate, `cd0`, `kInd`, `pMax`, `tStatic`, `aStall`, `cl0` (løft ved 0°), hjul, `tailDown`, rull- og stamprate, våpen og skuddtakt, nase- og vengetipp-punkt for krasj, cockpitkamera, motorlyd (`snd`), `botK` (fart på fiendeflyet) og fart for tips i menyen.
- `setPlane(id)` set dei globale flydata (`MASS`, `WING`, `CD0` …), byter modell og våpen og lagrar valet i `localStorage` (`flysim_fly`). Etterpå må `reset()` køyrast.
- Rettleiande (full gass, vassrett i 1500 m): Gladiator om lag 400 km/t, Spitfire om lag 520 km/t. Avgang: Gladiator lettar om lag 148 km/t etter 340 m, Spitfire om lag 174 km/t etter 405 m.
- Nytt fly: legg til ein modell (nasa mot −Z, hjula slik at `wheel` og `tailDown` stemmer med halehjulet) og ei oppføring i `PLANES`, og ein knapp i `.maps.fly`.

### Fiendefly (bot)

- Eitt fiendefly, styrt av `updateBot(dt)` i hovudløkka (ikkje i `step`). Kinematisk: posisjon, retning `bot.d`, fart `bot.v`, avgrensa svingrate. Ingen full fysikk.
- Nivå i `BOT_LVL[1..3]` (lett, middels, vanskeleg): fart, svingrate, skytekjegle, rekkjevidd, spreiing, treffradius, skade per treff, kor mange treff det tåler, forsprang i siktet og kor ofte det vrir seg unna. `bot.lvl = 0` er av.
- Modus: `attack` (jagar med forsprang og skyt i salvar), `break` (bryt av under 160 m), `evade` (vrir seg unna når spelaren sit bak), `patrol` (sirklar når spelaren står på bakken eller har krasja; skyt ikkje då).
- Ser framover langs kursen og trekkjer opp for å halde om lag 140 m over terrenget, og held seg 4 km innanfor kartkanten.
- Dukkar opp 6 s etter at spelaren er over 150 m, og 20 s etter at det er skote ned. `reset()` fjernar det.
- Spelaren har `S.hp` (0–100), vist i `#hp`. Fiendeskot (`ebullets`) gir skade, og på 0 kallar `hurtPlayer` `crash()`. Stå i ro på bakken for å reparere.
- Poeng: skote ned 400, krasja i terrenget medan spelaren er i lufta 200. Tel i `tally.fiende`. Ikkje ein del av oppdragslista.
- Seinare på LAN: andre spelarar kan erstatte boten, men behald han for øving åleine.

### Vipp-styring (nettbrett)

- Knappen `#tiltB` («VIPP») i `#touch`. `toggleTilt()` ber om løyve med `DeviceOrientationEvent.requestPermission()` på iOS (må skje i eit klikk), og lyttar så på `deviceorientation`.
- `onTilt` reknar om beta/gamma til «opp»-vektoren i skjermen sine aksar (brukar `window.orientation` eller `screen.orientation.angle`). Det gir lik styring på langs og på tvers, og ingen hopp når brettet passerer loddrett.
- Midtstillinga (`tilt.r0`, `tilt.p0`) blir sett når vipp blir slått på, i `reset()` og når skjermen roterer. Fullt utslag ved 28° rull og 25° stamp, dødsone 2°. Verdiane blir lagde til `inp.roll`/`inp.pitch` i `readInput`.
- Når vipp er på, får `<html>` klassen `tilt`: stikka blir gøymd, og SKYT/BOMBE flyttar ned.
- **Krev sikker tilkopling (https).** På LAN over vanleg http vil iOS ikkje gi sensordata. Tenk på dette når fleirspelarserveren kjem (sjølvsignert sertifikat, Tailscale eller Cloudflare Tunnel).

### Spelstatus

`state`: `'menu' | 'fly' | 'crashed'`, pluss `paused`. `reset()` set flyet tilbake og nullstiller oppdraget. Poenga varer heile økta.

### localStorage-nøklar

`flysim_start` (startflyplass), `flysim_fly` (flytype), `flysim_fiende` (nivå for fiendeflyet, 0–3, standard 1), `fornebu1940_rekord` og `fornebu1940_names` (eldre namn som er behaldne, så rekorden ikkje forsvinn). Bruk alltid `try/catch`.

### Testkrok

`window.__sim` gir tilgang til `plane`, `PLANES`, `setPlane(id)`, `tilt`, `S`, `inp`, `run(n)` (køyrer n fysikksteg), `setPaused()`, `reset()`, `setBase(id)`, `base`, `AIRPORTS`, `RUNWAYS`, `groundAt`, `runwayAt`, `visited`, `tiles`, `renderer`, `score`, `tally`, `done`, skytemåla og fiendeflyet (`bot`, `enemy`, `ebullets`, `setBotLvl(n)`, `spawnBot()`, `runBot(n, dt)` som køyrer n steg av boten). **Ikkje fjern han.** Han blir brukt til automatiske testar.

## Køyring og testing

```bash
python3 -m http.server 8000   # krev webserver (fetch av vestland.bin)
```

Automatisk test med Playwright og headless Chrome:

- Start-flagg: `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`
- Headless gir låg biletrate, så sanntidstestar går seint. Test fysikk med `__sim.setPaused(true)` og `__sim.run(n)` i staden.
- Sjekk alltid at konsollen er fri for feil, og at avgang og landing verkar på **alle fire** flyplassane (`__sim.setBase(id)`).
- Sjekk at Stord–Bergen med autopilot i om lag 700 m og 75 % gass tek om lag 11–12 minutt.
- Følg med på `renderer.info.render` (om lag 120 teiknekall og 250 000 trekantar er normalt).

Etter endringar i fiendeflyet: køyr `__sim.run(2)` og `__sim.runBot(1)` saman i ei løkke med spelaren i rett linje i 900 m. Rettleiande: lett tek spelaren ned til om lag 45 % på 70 s, middels skyt han ned på om lag 60 s, vanskeleg på om lag 35 s. Boten skal aldri kome under om lag 120 m over terrenget når spelaren sirklar rundt Kattnakken.

Etter endringar i fysikken: kontroller at Gladiatoren lettar ved om lag 130–140 km/t, og at ei mjuk innflyging (−1,5 m/s, ~145 km/t) gir godkjend landing.

## Commit og PR

- Korte commit-meldingar på nynorsk, i notid: «Legg til …», «Rett …».
- Éin funksjon per commit når det går an.
- Ikkje commit genererte mellombelsfiler (`*.tif`). `vestland.bin` skal berre endrast via skriptet i `tools/`.

## Vegen vidare (fleirspelar på LAN)

Planlagd arkitektur:

- **Server:** Node.js + `ws` på éin port. Serveren sender òg ut `index.html` og `vestland.bin`, så elevane opnar `http://server-ip:3000`. Skal kunne køyre på Proxmox (LXC/Docker) eller ein vanleg PC.
- **Klienten styrer sitt eige fly** og sender `state` (pos, quat, vel, thr, skyt) 20 gonger/s.
- **Serveren eig felles ting:** slepefly, ballongar, poengtavle, skade. Første treff vinn.
- **Andre fly** blir viste med om lag 100 ms interpolasjon.
- **Treff mellom spelarar:** skytaren sin klient melder `hit`, serveren gjer ein enkel kontroll og sender `event`.
- **Meldingar:** JSON (`join`, `state`, `fire`, `hit`, `bomb` / `snapshot`, `event`).
- Same server skal seinare kunne brukast over internett (Tailscale eller Cloudflare Tunnel).

Rekkjefølgje: 1) server som sender ut spelet, 2) sjå kvarandre, 3) felles mål og poengtavle, 4) treff og skade, 5) lobby og val av side.

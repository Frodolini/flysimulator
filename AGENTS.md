# Instruksar for KI-agentar

Denne fila gjeld for alle KI-verktøy som arbeider i repoet (Claude Code, Antigravity, Gemini, Cursor, Codex o.a.). Les heile før du endrar noko.

## Prosjektet

Flysimulator i nettlesaren: ein Gloster Gladiator (biplan frå 1940) med avgang, landing, skyting, øvingsbomber, poeng og oppdragsliste. To kart: **Fornebu 1940** (oppdikta terreng) og **Sørstokken · Stord** (ekte terreng frå Kartverket). Eigar: Frode (GitHub: Frodolini), IT-lærar ved Stord vgs.

Neste store steg er fleirspelar på LAN med Node.js og WebSocket (sjå «Vegen vidare»).

**Repoet er hovudkopien.** Spelet ligg ope på https://frodolini.github.io/flysimulator/ via GitHub Pages frå `main`. Ein eldre kopi finst som artefakt på claude.ai, men han blir ikkje oppdatert lenger. Alle endringar skal gjerast her.

## Filer

| Fil | Innhald |
|---|---|
| `index.html` | Heile spelet: HTML, CSS og JavaScript i éi fil |
| `stord.txt` | Høgdedata for Stord: 481 × 481 Int16 i halvmeter, base64, rader = z, kolonnar = x |
| `tools/lag_stord_terreng.py` | Lagar `stord.txt` på nytt frå Kartverket sin WCS |

## Absolutte reglar

- **All tekst brukarane ser, skal vere på nynorsk.** Det gjeld knappar, meldingar, hjelpetekst, README og kommentarar i koden. Ikkje bokmål.
- **Grøn tittellinje** (`#bar`, gradient `#2e7d32` → `#1b5e20`) er eigaren sitt varemerke. Behald ho.
- **Ingen byggesteg.** Spelet skal køyre som statiske filer. Ingen npm-pakkar i klienten, ingen bundlar.
- **Three.js** blir lasta via importmap frå `cdn.jsdelivr.net/npm/three@0.170.0`. Ikkje byt versjon utan grunn.
- **Behald éi HTML-fil** så lenge det går an. Klientkode for fleirspelar kan gå i same fil.
- **Mobil og berøringsskjerm skal fungere:** gass-spak, stikke og knappane i `#touch`. Test på 390 px breidd.
- **Ikkje legg inn personopplysningar**, til dømes heimeadresser eller koordinatar for der folk bur. Repoet kan bli offentleg.
- **Kreditér Kartverket** (CC BY 4.0) når du brukar data derifrå.

## Arkitektur i `index.html`

Skriptet er ein ES-modul pakka i `{ … }`. Seksjonane er merka `/* ---------- Namn ---------- */`, i denne rekkjefølgja:

Konstantar → Kart → Terreng → Scene → Flyet → Våpen → Øvingsbomber og blink → Poeng → Oppdraget → Skytemål → Krasj → Tilstand → Fysikk → Input → Lyd → Kamera, UI → Namnelappar → Hovudløkke.

### Koordinatar og einingar

- SI-einingar: meter, sekund, kg, newton.
- Three.js-aksar: **+Y opp, −Z framover (flynasa), +X høgre.**
- **Rullebana ligg alltid langs Z-aksen med midten i origo.** Start ved `z = RWY_LEN/2 − 60` med nasa mot −Z.
- På Stord er terrenget rotert slik at −Z peikar langs rullebane 33. `MAP.hdgOff` (324,8°) gjer om spelkurs til sann kurs på instrumentet.

### Kart (`MAPS`)

`MAP` blir vald frå `location.hash` (`#fornebu` / `#sorstokken`) eller frå `localStorage`. Kartbyte lastar sida på nytt. Felt: `fieldH`, `rwyLen`, `rwyW`, `hdgOff`, `tgt` (bombeblink), `towns` (hus), `labels` (stadnamn frå Kartverket), `size`/`seg` (terrengrutenett), `fog`, tekstar. Nytt kart = ny oppføring i `MAPS`, pluss eventuelle data.

- `heightFn(x, z)` gir terrenghøgd for å byggje meshen. På Stord: bilineært frå `SDATA` + utflating av bane, forplass og blink.
- `groundAt(x, z)` gir høgda **nøyaktig slik meshen er triangulert**. Bruk denne til kollisjon og plassering.
- Sjø: høgd < 0. Vassflata ligg på y = 0.

### Fysikk

- Fast tidssteg **1/120 s** (`DT`) i `step(dt)`, uavhengig av biletrate.
- Tilstand i `S`: `pos`, `vel`, `quat`, `w` (vinkelfart i flyaksane), `thr`, `onGround`, `engineOn`, `stalled` m.m.
- Løft, motstand (inkl. indusert), sidekraft, motorkraft og tyngd. Steiling over `A_STALL` (~15,5°).
- Kontrollrater blir skalerte med dynamisk trykk. Stabilitetsledd pluss litt hjelp: dempar pendling og rettar opp vengene når stikka er sleppt.
- Halehjulsfly: står med om lag 9° nase opp (`TAIL_DOWN`).
- Krasjreglar: for hardt nedslag (< −6 m/s), krengning > 20°, nase eller vengtipp i bakken, sjø, bratt terreng.

### Spelstatus

`state`: `'menu' | 'fly' | 'crashed'`, pluss `paused`. `reset()` set flyet tilbake og nullstiller oppdraget. Poenga varer heile økta.

### localStorage-nøklar

Alle startar med `fornebu1940_`: `rekord`, `map`, `names`. Bruk alltid `try/catch`.

### Testkrok

`window.__sim` gir tilgang til `S`, `inp`, `run(n)` (køyrer n fysikksteg), `setPaused()`, `reset()`, `score`, `tally`, `done` og skytemåla. **Ikkje fjern han.** Han blir brukt til automatiske testar.

## Køyring og testing

```bash
python3 -m http.server 8000   # Stord-kartet krev webserver (fetch av stord.txt)
```

Automatisk test med Playwright og headless Chrome:

- Start-flagg: `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`
- Headless gir låg biletrate, så sanntidstestar går seint. Test fysikk med `__sim.setPaused(true)` og `__sim.run(n)` i staden.
- Sjekk alltid at konsollen er fri for feil, at begge karta lastar, og at avgang og landing verkar.

Etter endringar i fysikken: kontroller at Gladiatoren lettar ved om lag 130–140 km/t, og at ei mjuk innflyging (−1,5 m/s, ~145 km/t) gir godkjend landing.

## Commit og PR

- Korte commit-meldingar på nynorsk, i notid: «Legg til …», «Rett …».
- Éin funksjon per commit når det går an.
- Ikkje commit genererte mellombelsfiler (`*.tif`, `stord.bin`).

## Vegen vidare (fleirspelar på LAN)

Planlagd arkitektur:

- **Server:** Node.js + `ws` på éin port. Serveren sender òg ut `index.html` og `stord.txt`, så elevane opnar `http://server-ip:3000`. Skal kunne køyre på Proxmox (LXC/Docker) eller ein vanleg PC.
- **Klienten styrer sitt eige fly** og sender `state` (pos, quat, vel, thr, skyt) 20 gonger/s.
- **Serveren eig felles ting:** slepefly, ballongar, poengtavle, skade. Første treff vinn.
- **Andre fly** blir viste med om lag 100 ms interpolasjon.
- **Treff mellom spelarar:** skytaren sin klient melder `hit`, serveren gjer ein enkel kontroll og sender `event`.
- **Meldingar:** JSON (`join`, `state`, `fire`, `hit`, `bomb` / `snapshot`, `event`).
- Same server skal seinare kunne brukast over internett (Tailscale eller Cloudflare Tunnel).

Rekkjefølgje: 1) server som sender ut spelet, 2) sjå kvarandre, 3) felles mål og poengtavle, 4) treff og skade, 5) lobby og val av side.

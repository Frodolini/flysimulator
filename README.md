# Flysimulator · Vestlandet

Ein flysimulator i nettlesaren. Du flyg ein Gloster Gladiator eller ein Supermarine Spitfire langs kysten frå Bergen til Sandnes i ekte storleik. Terrenget er laga frå Kartverket sine høgdedata, og det er fire flyplassar:

- **Stord lufthamn Sørstokken** (14/32)
- **Bergen lufthamn Flesland** (17/35)
- **Haugesund lufthamn Karmøy** (13/31)
- **Stavanger lufthamn Sola** (18/36 og 10/28)

Avstandane er ekte: Stord–Bergen tek om lag 11–12 minutt i marsjfart, Stord–Sola om lag 20. Byar, øyar, fjordar og fjell har namnelappar, og navigasjonslinja viser avstand, kurs og flytid til flyplassen du vel.

**Spel her:** https://frodolini.github.io/flysimulator/ (`#sorstokken`, `#bergen`, `#haugesund` eller `#stavanger` vel startflyplass)

Prototype laga med Three.js. Alt er i éi HTML-fil, utan byggesteg.

## Køyr spelet lokalt

Spelet hentar terrenget frå `vestland.bin`, så sida må lastast frå ein webserver (ikkje `file://`):

```bash
python3 -m http.server 8000
# opne http://localhost:8000
```

## Styring

| Tast | Funksjon |
|---|---|
| W / S | Meir / mindre gass |
| ↓ / ↑ | Nase opp / ned |
| ← / → | Rull (styrer òg på bakken) |
| A / D | Sideror |
| B | Bremse |
| Mellomrom | Skyt |
| V | Slepp øvingsbombe |
| E | Motor av / på |
| F | Fiendefly: av / lett / middels / vanskeleg |
| N | Stadnamn av / på |
| T | Byt navigasjonsmål |
| C · M · R · P | Kamera · lyd · ny start · pause |

Spelkontroll og berøringsskjerm fungerer òg.

**Vipp-styring på iPad og mobil:** trykk **VIPP** nede til venstre og trykk «Tillat». Vipp til sidene for å rulle, og vipp toppen mot deg for å dra nasa opp. Midtstillinga er slik du held brettet når du slår det på, og ved Ny start. Slå gjerne på rotasjonslåsen. Vipp krev https, så det verkar på GitHub Pages.

## Oppdrag og poeng

Ta av, treff bombeblinken ved banen, skyt ned ein ballong og slepemålet bak slepeflyet, og land trygt til slutt. Måla ligg alltid ved startflyplassen.

Avgang 100 · landing 50–300 (+100 for presis landing) · heile oppdraget 500 · langtur til ein annan flyplass 300 · bombe 40–250 · ballong 50 · slepemål 150 · fiendefly 400 (200 om det krasjar i terrenget) · krasj −200 · treff på slepeflyet −100. Rekorden blir lagra i nettlesaren.

## Fly

Vel fly i menyen:

- **Gloster Gladiator** – biplan, snill og sein (om lag 400 km/t), fire maskingevær, lettar ved om lag 145 km/t.
- **Supermarine Spitfire** – rask og kvikk (om lag 520 km/t), åtte maskingevær, lettar ved om lag 170 km/t og treng meir fart inn mot landing.

Fiendeflyet blir raskare når du flyg Spitfire, så det er like utfordrande.

## Fiendefly

Når du er i lufta, dukkar det opp eitt fiendefly som jagar deg. Det raude merket viser kvar det er. Kom deg bak det og skyt, eller sving krapt når det kjem mot deg. Treff gir skade på flyet ditt (sjå «Flyet» under poenga), og på 0 % fell du ned. Stå i ro på bakken, så blir flyet reparert. Vel nivå i menyen, med knappen «Fiende» eller med F: lett (standard), middels eller vanskeleg.

## Filer

| Fil | Innhald |
|---|---|
| `index.html` | Heile spelet |
| `vestland.bin` | Terreng: 721 × 1871 punkt (100 m), Int16 i halvmeter |
| `tools/lag_vestland_terreng.py` | Lagar `vestland.bin` på nytt frå Kartverket |
| `AGENTS.md` | Instruksar for KI-agentar som arbeider i repoet (`CLAUDE.md` peikar hit) |

## Vidare planar

- Node.js-server med WebSocket, så fleire kan fly saman på LAN
- Felles mål og poengtavle, deretter luftkamp mellom spelarar

## Kjelder og lisensar

- Høgdedata og stadnamn: © [Kartverket](https://www.kartverket.no/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Banedata (tersklar, lengder, høgder): [OurAirports](https://ourairports.com/data/) (fri bruk)
- [Three.js](https://threejs.org/) (MIT), lasta frå jsDelivr

# Flysimulator 1940

Ein flysimulator i nettlesaren. Du flyg ein Gloster Gladiator, ta av, skyt, bomb og land. Det er to kart:

- **Fornebu 1940** – oppdikta fjordlandskap rundt Fornebu, 9. april 1940.
- **Sørstokken · Stord** – ekte terreng for Stord og øyane rundt, laga frå Kartverket sine høgdedata, med rullebane 15/33 og stadnamn.

**Spel her:** https://frodolini.github.io/flysimulator/ (`#sorstokken` går rett til Stord)

Prototype laga med Three.js. Alt er i éi HTML-fil, utan byggesteg.

## Køyr spelet

Stord-kartet hentar høgdedata frå `stord.txt`, så sida må lastast frå ein webserver (ikkje `file://`):

```bash
python3 -m http.server 8000
# opne http://localhost:8000
```

Eller slå på GitHub Pages for repoet (Settings → Pages → Deploy from branch → `main` / root).

Vel kart på startkortet, eller gå direkte til `#sorstokken` / `#fornebu`.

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
| N | Stadnamn av / på |
| C · M · R · P | Kamera · lyd · ny start · pause |

Spelkontroll og berøringsskjerm fungerer òg.

## Oppdrag og poeng

Ta av, treff bombeblinken, skyt ned ein ballong og slepemålet bak slepeflyet, og land trygt til slutt.

Avgang 100 · landing 50–300 (+100 for presis landing) · heile oppdraget 500 · bombe 40–250 · ballong 50 · slepemål 150 · krasj −200 · treff på slepeflyet −100. Rekorden blir lagra i nettlesaren.

## Filer

| Fil | Innhald |
|---|---|
| `index.html` | Heile spelet |
| `stord.txt` | Høgdedata for Stord-kartet (481 × 481 rutenett, Int16 i halvmeter, base64) |
| `tools/lag_stord_terreng.py` | Lagar `stord.txt` på nytt frå Kartverket |
| `AGENTS.md` | Instruksar for KI-agentar som arbeider i repoet (`CLAUDE.md` peikar hit) |

## Vidare planar

- Node.js-server med WebSocket, så fleire kan fly saman på LAN
- Felles mål og poengtavle, deretter luftkamp mellom spelarar
- Fleire scenario frå 9. april 1940 (Sola, Narvik)

## Kjelder og lisensar

- Høgdedata og stadnamn: © [Kartverket](https://www.kartverket.no/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Banedata for Sørstokken (tersklar 15/33): offentlege flyplassdata
- [Three.js](https://threejs.org/) (MIT), lasta frå jsDelivr

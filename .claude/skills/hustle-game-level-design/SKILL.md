---
name: hustle-game-level-design
description: Progettare meccaniche, economia, progressione, lezioni e spazi di gioco per HUSTLE. Usare quando si aggiunge o bilancia una funzione, un prezzo, una missione o un luogo.
---
# Game Design e Level Design

## Prima
Leggere `GAME_DESIGN.md` e `DEVELOPMENT_STATUS.md`. La fantasia è: dal gioco dei tre bicchieri al casinò, con ironia, da soli o con amici.

## Ogni funzione risponde a
1. Cosa fa il giocatore con le mani?
2. Che scelta deve fare?
3. Cosa rischia e cosa guadagna?
4. Come capisce che ha funzionato, in meno di un secondo?
5. Perché rifarla domani?

## Economia
- Tutti i prezzi in costanti di `Sim`, `Lab` o `Venues`, mai nella vista.
- Una macchina si ripaga in 1-3 giorni di gioco; oltre, sembra una punizione.
- La prima ora resta povera (test `TheFirstHourStaysPoor`).
- Ogni fonte di soldi ha un costo, un rischio o del tempo.

## Insegnare
- Una cosa alla volta, quando serve, facendo: `Lezioni.cs`, freccia e una riga.
- Chi l'ha già fatta da solo non la deve sentire.
- Messaggi di blocco utili: dire cosa manca e dove trovarlo.

## Luoghi
- L'obiettivo si vede prima di raggiungerlo; una luce o un colore indica la via.
- Posti diversi per ruoli diversi: il Principale **vende**, il vecchio magazzino **produce**, il locale **consuma**.
- Spazio per girarsi, soprattutto in più giocatori.

## Testi
Italiano semplice, frasi corte, umorismo asciutto. Ogni frase nuova in cinque traduzioni: `python Tools/Lingue/controlla.py` deve dare zero mancanti.

## Verifica
Simulare in un test alcuni giorni di guadagni, poi giocare il primo uso senza spiegazioni. Aggiornare `GAME_DESIGN.md`.

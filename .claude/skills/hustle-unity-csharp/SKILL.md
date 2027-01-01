---
name: hustle-unity-csharp
description: Scrivere C# per HUSTLE su Unity 6000.6: architettura, simulazione autoritativa, salvataggi, rete, stile del codice e novità delle API. Usare per ogni modifica in Assets/Scripts.
---
# Unity C# avanzato

## Architettura (da non rompere)
- `Sim`: regole, soldi, tempo. Nessuna dipendenza dalla scena. Cambia solo con `Execute("comando")` e `Tick(minuti)`.
- `Town` (classe parziale): vista e interazione. Manda comandi con `Send`.
- `Coop`: chi ospita decide. Un comando nuovo va fra quelli ammessi.
- Matematica pura a parte (`Spazio`, `Motion`, `Adpcm`): si prova senza scena.

## Aggiungere una regola
1. Test in `Assets/Tests/Edit`, compreso il caso vietato (soldi, livello, proprietà).
2. Comando in `Sim`; i soldi passano da `Charge` o `Post`.
3. Salvataggio: campo in coda a Pack/Unpack. Le partite vecchie devono caricarsi; `Save()` dopo `Load()` deve ridare lo stesso testo; valori impossibili rifiutati.
4. Vista in `Town`, poi lezione, guida e sei lingue.

## Stile
PascalCase per le API, camelCase per i privati, commento `<summary>` breve in italiano. Niente pacchetti nuovi senza permesso.

## Unity 6.3-6.6: cosa è cambiato
- `InstanceID` sostituito da `EntityId` (6.4): non si converte in `int`, non si ordina.
- URP Compatibility Mode tolto (6.4): pass personalizzati solo con Render Graph.
- `DEVELOPMENT_BUILD` e `UNITY_64` deprecati (6.6).
- Mesh Collider, Terrain Detail e Particle Shape vogliono Read/Write acceso sulla mesh, altrimenti la build fallisce (6.6).
- Ricarica del dominio spenta nei progetti nuovi (6.6): le variabili statiche restano fra un Play e l'altro. Vanno azzerate, per esempio con `RuntimeInitializeOnLoadMethod(SubsystemRegistration)`.
- Ricerca in scena: `FindAnyObjectByType`, `FindObjectsByType`.

## Trappole
- `==null` su un oggetto Unity distrutto è vero, `?.` e `??` no.
- Cicli per fotogramma senza `new`, LINQ o stringhe cucite.
- Chi si registra in `OnEnable` si toglie in `OnDisable`.

Fonti: [6.3](https://docs.unity.com/en-us/engine/6000.6/manual/whats-new/unity63), [6.4](https://docs.unity.com/en-us/engine/6000.6/manual/whats-new/unity64), [6.6](https://docs.unity.com/en-us/engine/6000.6/manual/whats-new/unity66).

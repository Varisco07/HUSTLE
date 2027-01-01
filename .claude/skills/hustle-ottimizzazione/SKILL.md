---
name: hustle-ottimizzazione
description: Misurare e migliorare FPS, CPU, GPU e memoria di HUSTLE. Usare per scatti, cali di fluidità, sale piene di gente o build troppo grande.
---
# Ottimizzazione

## Metodo
1. Misurare nella **build**, non nell'Editor, sempre nello stesso punto.
2. Capire se limita la CPU o la GPU: abbassando la risoluzione, se gli FPS non salgono è la CPU.
3. Cambiare una cosa sola e rimisurare. Se non migliora, tornare indietro.
4. Tenere conto del peggiore fotogramma, non solo della media.

Bilancio: 16,6 ms a 60 FPS, 33,3 ms a 30.

## Strumenti
- `-hustleQA` scrive media, minimo e cinque punti più lenti in `Logs/collaudo/rapporto.txt`.
- `ProfilerRecorder` legge i contatori anche nella build finale; `FrameTimingManager` dà i tempi CPU e GPU con 4 fotogrammi di ritardo e va acceso in Player > Frame Timing Stats.
- Frame Debugger per capire perché due oggetti non si raggruppano.

## CPU
- Zero allocazioni per fotogramma: liste riusate, niente LINQ in `Update`, testi ricalcolati solo se cambiano. Cercare il marcatore `GC.Alloc`.
- Lavori lenti a intervalli, come `tick=.8f` in `Floor`.
- Chi è lontano dorme: i passanti oltre 85 m non animano.
- Confronti fra tutte le coppie solo su chi è vicino, distanza al quadrato prima della radice.

## GPU
- Materiali condivisi, SRP Batcher acceso. Su URP Unity consiglia di tenere spenti *GPU Instancing* dei materiali e static batching quando si usa il GPU Resident Drawer.
- Versioni `_far` e livelli di distanza (`Layer`, `Small`, `Wide`).
- Meno luci con ombra, meno trasparenze sovrapposte.

## Memoria
- Read/Write spento sulle mesh che non lo usano.
- Texture grandi quanto si vedono. BC7 per il colore, BC5 per le normali su PC.
- `Destroy` anche per materiali e mesh creati dal codice.

Fonti: [metodi per i draw call](https://docs.unity.com/en-us/engine/6000.6/manual/analysis/graphics-performance-profiling/reduce-draw-calls/optimizing-draw-calls-choose-method), [ProfilerRecorder e tempi](https://docs.unity3d.com/Manual/frame-timing-manager-record-timing-data.html), [garbage collector](https://docs.unity3d.com/Manual/performance-garbage-collector.html).

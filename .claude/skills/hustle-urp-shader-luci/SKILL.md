---
name: hustle-urp-shader-luci
description: URP, Shader Graph e illuminazione di HUSTLE: luci di interni, ombre, giorno e notte, shader, post-processing. Usare per scene buie o bruciate, ombre sbagliate, magenta o effetti nuovi.
---
# URP, Shader Graph e luci

## Stato del progetto
`Assets/Settings/PC_RPAsset.asset`: HDR, MSAA 4x, ombre fino a 90 m con 4 cascate, SRP Batcher acceso, GPU Resident Drawer spento. `PC_Renderer.asset` usa **Forward+**: il limite di 4 luci per oggetto del vecchio Forward non è il vincolo principale.

## Illuminare
1. Una luce principale con direzione chiara, poi riempimento, poi accenti.
2. Caldo contro freddo: interni caldi, notte petrolio.
3. Il punto da usare è il più luminoso.
4. Ombre solo alle luci che disegnano la forma. Le lampade di `Lamp1` hanno `LightShadows.None` apposta.
5. Emissivo per i neon, più una luce vera solo se deve illuminare qualcosa.
6. Giorno e notte li governa `Weather`: provare sempre alba, mezzogiorno, tramonto, notte.

## Shader
- Partire da URP Lit. Shader Graph solo per effetti che Lit non fa.
- Le proprietà per materiale stanno in `CBUFFER_START(UnityPerMaterial)`, altrimenti si perde lo SRP Batcher.
- Poche parole chiave: ogni `multi_compile` moltiplica le varianti e il tempo di build. `shader_feature` per ciò che non cambia durante il gioco.
- Uno shader caricato per nome va incluso nella build, altrimenti appare magenta.
- Pass personalizzati: `ScriptableRenderPass.RecordRenderGraph`. Il modo compatibilità non esiste più dal 6.4.

## GPU Resident Drawer, se un giorno serve
Richiede Forward+ o Deferred+, SRP Batcher, varianti BatchRendererGroup su *Keep All*, niente MaterialPropertyBlock e niente Animator nella gerarchia. Allunga la build: misurare prima e dopo.

Fonti: [GPU Resident Drawer](https://docs.unity.com/en-us/engine/6000.6/manual/analysis/graphics-performance-profiling/in-urp/reduce-draw-calls-urp/reduce-rendering-work-on-cpu/gpu-resident-drawer), [scelta del metodo](https://docs.unity.com/en-us/engine/6000.6/manual/analysis/graphics-performance-profiling/reduce-draw-calls/optimizing-draw-calls-choose-method).

---
name: hustle-materiali-pbr
description: Creare e correggere materiali PBR, texture e atlanti per HUSTLE in Blender e URP. Usare per colori sbagliati, superfici di plastica, normali invertite, texture sfocate o cuciture.
---
# Materiali PBR e texture

## Regole fisiche
- Metallico 0 oppure 1; valori intermedi solo per sporco o transizioni.
- Base color senza luci né ombre dipinte. Evitare nero e bianco puri.
- La rugosità racconta il materiale più del colore: variarla.

## Da Blender a URP Lit
| Dato | URP Lit | Importazione |
|---|---|---|
| Base color | Base Map | sRGB acceso |
| Metallico | rosso della mappa combinata | sRGB **spento** |
| Occlusione | verde della stessa mappa | sRGB **spento** |
| Liscio = 1 - rugosità | alfa della stessa mappa | sRGB **spento** |
| Normale | Normal Map | tipo *Normal map*, asse Y positivo |

La stessa texture combinata va assegnata sia a Metallic sia a Occlusion: Unity prende da sola i canali giusti.

- Principled BSDF 5.3: gli ingressi si chiamano `Specular IOR Level`, `Transmission Weight`, `Coat Weight`, `Sheen Weight`, `Emission Color`. Non usare i nomi vecchi.
- I nodi procedurali di Blender **non** passano nell'FBX: vanno cotti (`bpy.ops.object.bake`, Cycles) o rifatti in Unity.

## In HUSTLE
- Materiali condivisi in `Assets/Resources/City/Mats`; i modelli li richiamano per nome di slot. Riusare prima di crearne.
- Palette degli oggetti: bianco caldo `#F3EEE4`, grafite `#2B2D33`, grigio `#A4A8AD`, al massimo due accenti fra `#D8432F`, `#1F6F68`, `#F2B632`, `#2F6DA8`.
- Variante di colore: materiale condiviso o Material Variant, non `MaterialPropertyBlock`: rompe lo SRP Batcher e il GPU Resident Drawer.
- Texture a lati potenza di due, mipmap accese nel mondo 3D, atlante con margine fra i pezzi.

## Verifica
Guardare il materiale a mezzogiorno, al tramonto, di notte e al chiuso. Nessun magenta: il collaudo elenca i materiali assenti e gli shader non validi.

Fonti: [Lit, texture combinata](https://docs.unity.com/en-us/engine/6000.0/manual/materials-and-shaders/built-in/shaders-in-universalrp/channel-packed-texture).

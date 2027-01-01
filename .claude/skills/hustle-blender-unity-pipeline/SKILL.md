---
name: hustle-blender-unity-pipeline
description: Portare modelli da Blender 5.3 a Unity 6 in HUSTLE: esportazione FBX, scala, assi, materiali, meta, icone e controllo. Usare ogni volta che un FBX entra o cambia nel progetto.
---
# Da Blender a Unity

## Esportazione FBX
Valori di partenza del 5.3.1 letti dal programma: `axis_forward='-Z'`, `axis_up='Y'`, `apply_unit_scale=True`, `apply_scale_options='FBX_SCALE_NONE'`, `bake_space_transform=False`, `mesh_smooth_type='OFF'`, `use_tspace=False`, `use_triangles=False`, `add_leaf_bones=True`, `bake_anim=True`.

Per un oggetto fermo di HUSTLE la chiamata già in uso è in `Tools/Blender/Generators/city04.py`. Usare quella, così tutti i modelli hanno gli stessi assi e la stessa scala:
```python
bpy.ops.export_scene.fbx(filepath=..., use_selection=True, bake_space_transform=True, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, use_triangles=True)
```
- `use_mesh_modifiers=False`: i modificatori vanno applicati prima, altrimenti si perdono.
- `use_tspace=True` solo con mappe normali.
- Cambiare un solo parametro su un solo modello lo fa ruotare o scalare diverso dagli altri.

## Importazione in Unity
- Un modello nuovo prende le stesse impostazioni di uno simile: copiare il `.meta` e **cambiare il `guid`**. Due guid uguali rompono i riferimenti.
- Sostituendo un FBX tenere il suo `.meta`.
- Read/Write acceso solo se la mesh serve a un Mesh Collider, a un terreno o alle particelle.
- *Bake Axis Conversion* converte geometria e animazioni; spento, ruota il nodo radice. Non mescolare i due modi nello stesso gruppo di modelli.

## Procedura
1. Copia dei file attuali (o commit Git) prima di sovrascrivere.
2. Bake in una cartella temporanea, mai direttamente in `Assets`.
3. Controllo numerico prima e dopo:
   ```bash
   "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --factory-startup --python-exit-code 1 --python .claude/skills/hustle-blender-unity-pipeline/scripts/ispeziona_fbx.py -- Assets/Resources/City/Models/Coloratrice.fbx
   ```
   Confrontare ingombro, triangoli e nomi dei materiali.
4. Anteprima renderizzata e **guardata**.
5. Copia in `Assets/Resources/City/Models`, icona in `City/Icons` se l'oggetto si compra.
6. Foto nel gioco accanto a una persona.
7. Riga in `ASSET_REGISTRY.md`.

Fonti: [importazione modelli](https://docs.unity.com/en-us/engine/6000.6/manual/assets-and-media/asset-types/models/importing/fbximporter-model).

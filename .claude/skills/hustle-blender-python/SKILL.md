---
name: hustle-blender-python
description: Scrivere o correggere script Python per Blender 5.3 (bpy, bmesh) che generano, modificano o esportano modelli di HUSTLE, soprattutto senza interfaccia. Usare per ogni file in Tools/Blender.
---
# Blender Python (5.3)

## Lancio
```bash
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --factory-startup --python-exit-code 1 -t 4 --python script.py -- argomenti
```
- `--python-exit-code 1` è obbligatorio: senza, uno script fallito esce con 0.
- Gli argomenti dello script stanno dopo `--`: `sys.argv[sys.argv.index('--')+1:]`.
- Il Python di Blender (3.13) non ha `shapely` né `PIL`; `numpy` sì. Non installare pacchetti senza permesso.

## API verificate sul 5.3.1 installato
| Vecchio | Adesso |
|---|---|
| `action.fcurves`, `action.groups` | non esistono: azioni a livelli, `action.slots`, `action.layers`, `action.fcurve_ensure_for_datablock(obj, data_path, index=i)`. Prima va assegnata: `obj.animation_data_create().action = action`, altrimenti dà errore |
| `mesh.use_auto_smooth`, `calc_normals()`, `calc_normals_split()` | `mesh.set_sharp_from_angle(angle=)`, `mesh.corner_normals`, operatore `shade_auto_smooth` |
| `mesh.vertex_colors` | `mesh.color_attributes` |
| `scene.node_tree` | `scene.compositing_node_group` (già segnato per la rimozione in 6.0) |
| motore `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` |
| `material.use_nodes=True` | non serve: i nodi ci sono già |
| `bmesh.ops.lathe` | non esiste: `bmesh.ops.spin` |
| `context` copiato a dizionario | `with bpy.context.temp_override(...)` |

Se un nome non è in tabella, non andare a memoria: interrogare Blender con `bl_rna.properties` o `get_rna_type().properties`.

## Regole
1. Preferire `bpy.data` e `bmesh` agli operatori: non dipendono da selezione e modalità.
2. `bm.free()` sempre; `ensure_lookup_table()` prima di usare indici.
3. Seme fisso per ogni casualità: due lanci devono dare lo stesso FBX.
4. Dopo una modifica al generatore fare un **bake di controllo** con i parametri vecchi: deve dare gli stessi file di prima. Solo dopo cambiare i parametri.

## In HUSTLE
- `Tools/Blender/Generators/city/kit.py`: classe `Mesh` in coordinate Unity (x destra, y alto, z avanti, metri; il davanti guarda -z). Conversione: `(-x, -z, y)`.
- `Mesh.add` orienta le facce dal volume con segno: un guscio aperto può risultare rovesciato e quindi invisibile. Costruire interno ed esterno come un solo pezzo chiuso.
- I file del progetto hanno CRLF: negli script di modifica confrontare dopo aver normalizzato.
- `city04.py` completo richiede `shapely`. Per un modello solo, lanciare il suo generatore.

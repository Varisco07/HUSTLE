---
name: hustle-rigging-animazioni
description: Rig, pesi, pose e animazioni per HUSTLE, sia procedurali in C# sia fatte in Blender ed esportate. Usare quando un personaggio si muove male, scivola, o serve una posa nuova.
---
# Rigging e animazioni

## Come funziona qui
Gli omini **non** usano Animator: `Motion` calcola le rotazioni (funzioni pure, provabili) e `Puppet` le applica. Le pose sono in `Motion.Pose`. Prima di aggiungere una clip, valutare una posa nuova in `Motion`.

## Principi
- Anticipazione, azione, assestamento: anche un gesto di 0,3 s li ha tutti e tre.
- Smorzamento indipendente dai fotogrammi: `k = 1 - exp(-velocità*dt)`, mai `Lerp(a,b,0.1f)`.
- Il piede a terra non scivola: la velocità del passo deve essere la velocità reale. Lo misura `FeetStayOnTheGround`.
- Chi si siede: prima cammina fino alla sedia, poi cambia posa.

## Se serve un rig vero in Blender
- Ossa con nomi `.L`/`.R`, root a terra nell'origine, rotazioni e scale applicate prima dell'esportazione.
- Massimo 4 influenze per vertice, pesi normalizzati: limitare con `vertex_group_limit_total` e `vertex_group_normalize_all`.
- Animazioni in 5.3: azioni a slot; curve con `action.fcurve_ensure_for_datablock`.
- Esportazione FBX: `add_leaf_bones=False` (il valore di partenza è `True`), `use_armature_deform_only=True`, `bake_anim_use_all_actions` solo se servono tutte.

## Verifica
Guardare a velocità normale e rallentata, da davanti e di lato; provare avvio, arresto, giro su sé stessi e passaggio fra due pose. Se cambia `Motion`, eseguire i test PlayMode.

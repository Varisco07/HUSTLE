# Registro
Modelli originali HUSTLE generati da Tools/Blender/Generators/street.py. Nessun contenuto di terzi incorporato negli FBX e nessuna licenza esterna richiesta per i modelli. Percorsi Assets/Art/Models/<nome>.fbx, Tools/Blender/Previews/<nome>.png. Prefab e materiali derivati in Assets/Art tramite StreetMaker.

| Nome | Uso | Stato |
|---|---|---|
| Table | banco pieghevole di 154 cm | ART PASS |
| Cup | guscio cavo di 13,2 cm | ART PASS |
| Die | dado di 4,05 cm | ART PASS |
| Front | facciata, tende, pluviale | ART PASS |
| Lamp | lanterna | ART PASS |
| Walk | marciapiede | ART PASS |
| Bin | cassonetto | ART PASS |
| Milo | cliente senza rig | BLOCKOUT |

Audio originale sintetizzato in Assets/Scripts/Street.cs, BLOCKOUT. Settings e file iniziali dal template Unity URP Blank 17.2.6 distribuito con l’Editor, condizioni Unity. Nessuna musica.

## v0.2
Moduli originali aggiunti da Tools/Blender/Generators/polish.py con gli stessi percorsi e condizioni dei modelli sopra. Head, Jacket, Jeans, Sleeve formano Milo articolato, ART PASS. Il vecchio renderer Milo rimane disattivato. Store, Bench, Parcel, Cover e Note sono ART PASS. Materiali procedurali URP in Assets/Art/Materials, trattamenti di facciata, segnaletica e cavi in Assets/Editor/Detail.cs. Audio sintetico interno. HUD con [Lato Regular e Bold](https://github.com/google/fonts/tree/main/ofl/lato) originali in Assets/Resources, copyright tyPoland Lukasz Dziedzic, SIL OFL 1.1 in Assets/Fonts/OFL.txt e Builds/v0.2/Lato-LICENSE.txt. I quattro riferimenti esterni rimangono esclusi da Assets e Git.
## 0.3 | Modelli e materiali
- Cast03, generatore originale Tools/Blender/Generators/cast03.py e Assets/Resources/Cast03.fbx. Quattordici gruppi mesh, scala metrica controllata in Unity, testa centrata a 1,622 m, altezza con berretto 1,918 m. Base comune di Milo, Nora, Elia e Teo. Materiali URP creati per istanza di Street e riusati per colore. Mani e abiti senza marchi. ART PASS, articolazioni rigide e pose nel codice di Cast.cs e Street.cs.
- District.cs modifica Prototype_Street, riusa Front, Cup, Note e gli altri prefab. TerraGrain, Terra, Bark, Leaf, Canopy, Dusk03, Cream e CupRed originali, skybox procedurale di Unity e profilo Dusk03. Nuove superfici e vegetazione ART PASS.
- Audio sintetico interno e Lato Regular/Bold OFL 1.1 già registrati nella 0.2. Licenza font copiata in Builds/v0.3/Lato-LICENSE.txt. Nessuna musica o nuova risorsa di terzi. L’immagine in ImmaginiSpunto è solo un riferimento locale.

## Vicolo serale
Evening.cs, materiali Urban, mesh Crown e Rain e manifesto originali HUSTLE. Nessuna risorsa esterna.

Variation.cs | ClosedFront, Wear, Ripple, toni Urban, contatore e cassetta postale originali. Riutilizzo di Front, Walk e Crown.

## 0.4 | Città
Modelli, texture, materiali e planimetria originali, generati da Tools/Blender/Generators/city04.py e dalla cartella city. FBX, PNG e .mat in Assets/Resources/City. Extras.fbx amplia Cast03 con capelli, cappelli, abiti, gambe con ginocchio e mano modellata. Hand.fbx ha quattro forme: Rest, Grip, Point, Pinch. Le insegne usano il font incorporato in Blender convertito in mesh. Nessuna risorsa scaricata. ART PASS fino alla verifica in Unity.
## 0.4 | Angolo di città
Nessuna risorsa di terzi nuova. Script e modelli scritti da un assistente AI (Claude) su indicazioni del progetto.

| Elemento | Fonte | Licenza | Generato con AI | Stato |
|---|---|---|---|---|
| Signs.fbx, insegne 3D | Tools/Blender/Generators/city_signs.py, .blend in Tools/Blender/Sources | Originale. Lettere da Lato Bold, SIL OFL 1.1 già registrato | Sì, tramite script | BLOCKOUT |
| CityMeshes.asset, edifici, casinò, arredi, natura | Assets/Editor/City | Originale | Sì, tramite script | BLOCKOUT |
| Materiali in Assets/Art/City/Materials | CityPalette.cs | Originale | Sì, tramite script | BLOCKOUT |
| Shader GradientSky e Backdrop | Assets/Art/City/Shaders | Originale | Sì | BLOCKOUT |
| Profili CityDusk e CityNight | CitySliceBuilder.Systems.cs | Originale | Sì, tramite script | BLOCKOUT |

Riutilizzati Table, Cup, Die, Note, Milo e Cast03. Le foto in `img/` sono riferimenti locali di terzi, escluse da Git e mai importate. Nome GOLDEN GOOSE provvisorio, da verificare prima della pubblicazione.

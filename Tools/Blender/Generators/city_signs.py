"""Original 3D shop signs for City_Slice, extruded from the bundled Lato Bold (SIL OFL 1.1)."""
import pathlib
import bpy

ROOT = pathlib.Path(__file__).resolve().parents[3]
FONT = ROOT / "Assets/Resources/Lato-Bold.ttf"
OUTPUT = ROOT / "Assets/Art/City/Models/Signs.fbx"
SOURCE = ROOT / "Tools/Blender/Sources/city_signs.blend"

SIGNS = {
    "SignGolden": "GOLDEN",
    "SignGoose": "GOOSE",
    "SignLaundry": "LAVANDERIA",
    "SignShop": "ALIMENTARI",
    "SignPawn": "PEGNI",
    "SignOpen": "APERTO",
}


def create_sign(name, text, font):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = text
    curve.font = font
    curve.size = 1.0
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.extrude = 0.07
    curve.bevel_depth = 0.012
    curve.bevel_resolution = 1
    curve.resolution_u = 4
    curve.space_character = 1.08
    sign = bpy.data.objects.new(name, curve)
    sign.rotation_euler.x = 1.5707963
    bpy.context.collection.objects.link(sign)
    bpy.ops.object.select_all(action="DESELECT")
    sign.select_set(True)
    bpy.context.view_layer.objects.active = sign
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    print("SIGN", name, tuple(round(value, 3) for value in sign.dimensions))


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    font = bpy.data.fonts.load(str(FONT))
    for name, text in SIGNS.items():
        create_sign(name, text, font)
    for path in (OUTPUT, SOURCE):
        path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.fbx(filepath=str(OUTPUT), use_selection=True, bake_space_transform=True, bake_anim=False)
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE), compress=True)


main()

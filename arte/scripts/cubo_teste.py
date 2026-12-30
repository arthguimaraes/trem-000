"""Cubo com chanfro que prova o caminho do Blender até a Godot. Não faz parte do trem."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from padroes import CHANFRO_ESTRUTURA, GRADE


def gerar(saida):
    selecionados = bpy.context.selected_objects
    ativo = bpy.context.view_layer.objects.active

    bpy.ops.mesh.primitive_cube_add(size=GRADE, location=(0, 0, 0))
    cubo = bpy.context.active_object
    cubo.name = cubo.data.name = "cubo_teste"
    cubo.data.shade_smooth()
    chanfro = cubo.modifiers.new("chanfro", "BEVEL")
    chanfro.width = CHANFRO_ESTRUTURA
    chanfro.segments = 3
    chanfro.harden_normals = True
    bpy.ops.export_scene.gltf(filepath=str(saida), export_format="GLB", use_selection=True, export_apply=True)

    # Pelo conector, a cena aberta é do Arthur: sai só o que este script criou.
    bpy.data.meshes.remove(cubo.data)
    for objeto in selecionados:
        objeto.select_set(True)
    bpy.context.view_layer.objects.active = ativo


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])

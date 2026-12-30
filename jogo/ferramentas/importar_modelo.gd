@tool
extends EditorScenePostImport
## Troca cada material do .glb pelo de mesmo nome em res://materiais/. O modelo só diz o nome.


func _post_import(cena: Node) -> Object:
	for no: Node in cena.find_children("*", "MeshInstance3D", true, false):
		var malha: Mesh = (no as MeshInstance3D).mesh
		for i: int in malha.get_surface_count():
			var material: Material = malha.surface_get_material(i)
			var caminho: String = "res://materiais/%s.tres" % (material.resource_name if material else "")
			if ResourceLoader.exists(caminho):
				malha.surface_set_material(i, load(caminho))
			else:
				push_error("%s: não existe %s" % [get_source_file(), caminho])
	return cena

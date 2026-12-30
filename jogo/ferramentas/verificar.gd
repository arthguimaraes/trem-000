extends SceneTree
## Carrega todos os scripts e monta todas as cenas do projeto. Sai com código 1 se algo falhar.


func _initialize() -> void:
	var falhas: int = _conferir("res://") + _conferir_longe()
	quit(1 if falhas > 0 else 0)



## Cada <peça>_longe.glb precisa estar ligado à peça, com os mesmos nomes. Se falhar, apague .godot/imported/<peça>.glb-* e importe de novo.
func _conferir_longe() -> int:
	var falhas: int = 0
	for nome: String in DirAccess.get_files_at("res://modelos"):
		if not nome.ends_with("_longe.glb"):
			continue
		var peca: Node = (load("res://modelos/" + nome.replace("_longe", "")) as PackedScene).instantiate()
		var longe: Node = (load("res://modelos/" + nome) as PackedScene).instantiate()
		var certa: bool = peca.get_meta("longe", "") == "res://modelos/" + nome
		for molde: Node in longe.find_children("*", "MeshInstance3D", true, false):
			certa = certa and peca.get_node_or_null(longe.get_path_to(molde)) is MeshInstance3D
		if not certa:
			printerr("A peça não troca de modelo pela distância: ", nome)
			falhas += 1
		peca.free()
		longe.free()
	return falhas


func _conferir(pasta: String) -> int:
	var falhas: int = 0
	for nome: String in DirAccess.get_directories_at(pasta):
		if not nome.begins_with("."):
			falhas += _conferir(pasta.path_join(nome))
	for nome: String in DirAccess.get_files_at(pasta):
		if nome.get_extension() not in ["gd", "tscn"]:
			continue
		var recurso: Resource = load(pasta.path_join(nome))
		var cena: Node = recurso.instantiate() if recurso is PackedScene else null
		if recurso == null or (recurso is PackedScene and cena == null):
			printerr("Não carregou: ", pasta.path_join(nome))
			falhas += 1
		if cena != null:
			cena.free()
	return falhas

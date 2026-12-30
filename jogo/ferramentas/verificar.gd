extends SceneTree
## Carrega todos os scripts e monta todas as cenas do projeto. Sai com código 1 se algo falhar.


func _initialize() -> void:
	var falhas: int = _conferir("res://")
	quit(1 if falhas > 0 else 0)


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

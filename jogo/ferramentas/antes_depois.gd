extends SceneTree
## Compara a peça aprovada (em cima) com a proposta de arte/propostas/ (embaixo), na mesma luz e do mesmo ponto.
## Uso: godot --path jogo --script res://ferramentas/antes_depois.gd -- saida.png luminaria

const LADO: int = 900
## Cada vista: alvo, direção em graus (giro, altura), distância e modo da luz. À noite, a peça fica acesa.
const VISTAS: Dictionary = {
	"luminaria": [
		# A neutra vem primeiro: o céu é o mesmo recurso em todas, e a noturna escureceria os reflexos das outras.
		[Vector3(0.095, 0.045, 0.045), Vector2(26, 14), 0.25, "neutra"],
		[Vector3(0.095, -0.045, 0.045), Vector2(26, 14), 0.25, "neutra"],
		[Vector3(-0.095, -0.045, 0.045), Vector2(-26, 14), 0.25, "neutra"],
		[Vector3(0.095, 0.045, 0.045), Vector2(36, 16), 0.25, "noturna"],
		[Vector3(-0.095, 0.045, 0.045), Vector2(36, 16), 0.25, "noturna"],
	],
}


func _initialize() -> void:
	NivelDetalhe.ligado = false
	var saida: String = OS.get_cmdline_user_args()[0]
	var nome: String = OS.get_cmdline_user_args()[1]
	var arquivos: Array[String] = ["res://modelos/%s.glb" % nome, ProjectSettings.globalize_path("res://").path_join("../arte/propostas/%s.glb" % nome)]
	var telas: Array[SubViewport] = []
	for arquivo: String in arquivos:
		for vista: Array in VISTAS[nome]:
			if FileAccess.file_exists(arquivo):
				telas.append(_tela(arquivo, vista))
	for i: int in 60:
		await process_frame
	var colunas: int = VISTAS[nome].size()
	var folha: Image = Image.create_empty(LADO * colunas, LADO * (telas.size() / colunas), false, Image.FORMAT_RGB8)
	for i: int in telas.size():
		var imagem: Image = telas[i].get_texture().get_image()
		imagem.convert(Image.FORMAT_RGB8)
		folha.blit_rect(imagem, Rect2i(0, 0, LADO, LADO), Vector2i(i % colunas, i / colunas) * LADO)
	quit(0 if folha.save_png(saida) == OK else 1)


func _tela(arquivo: String, vista: Array) -> SubViewport:
	var tela: SubViewport = SubViewport.new()
	tela.size = Vector2i(LADO, LADO)
	tela.own_world_3d = true
	tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(tela)
	Qualidade.igualar(tela, root)
	var luz: Node3D = (load("res://cenas/luz_fixa.tscn") as PackedScene).instantiate()
	luz.set("modo", vista[3])
	tela.add_child(luz)
	(luz.get_node("Principal") as DirectionalLight3D).directional_shadow_max_distance = 0.6
	var peca: Node3D = _peca(arquivo)
	tela.add_child(peca)
	if vista[3] != "noturna":
		(peca.get_node("Luz") as Node3D).visible = false
		for no: Node in peca.find_children("*", "MeshInstance3D", true, false):
			(no as MeshInstance3D).set_instance_shader_parameter("energia", 0.0)
	var parede: MeshInstance3D = MeshInstance3D.new()
	var cinza: StandardMaterial3D = StandardMaterial3D.new()
	cinza.albedo_color = Color(0.5, 0.5, 0.5)
	cinza.roughness = 0.9
	parede.mesh = QuadMesh.new()
	(parede.mesh as QuadMesh).size = Vector2(4, 4)
	parede.material_override = cinza
	parede.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tela.add_child(parede)
	var camera: Camera3D = Camera3D.new()
	camera.fov = 26.0
	camera.near = 0.005
	tela.add_child(camera)
	var direcao: Vector3 = Basis.from_euler(Vector3(deg_to_rad(-vista[1].y), deg_to_rad(vista[1].x), 0)) * Vector3.BACK
	camera.look_at_from_position(vista[0] + direcao * float(vista[2]), vista[0])
	return tela


## As duas versões entram pelo mesmo leitor, para a importação não virar diferença. O resto vem da cena da peça.
func _peca(arquivo: String) -> Node3D:
	var leitor: GLTFDocument = GLTFDocument.new()
	var estado: GLTFState = GLTFState.new()
	leitor.append_from_buffer(FileAccess.get_file_as_bytes(arquivo), "", estado)
	var novo: Node = leitor.generate_scene(estado)
	var peca: Node3D = (load("res://pecas/%s.tscn" % arquivo.get_file().get_basename()) as PackedScene).instantiate()
	var malhas: Array[Node] = novo.find_children("*", "MeshInstance3D", true, false)
	if malhas.is_empty():
		printerr("%s: nenhuma malha lida" % arquivo)
		quit(1)
	for no: Node in malhas:
		var malha: Mesh = (no as MeshInstance3D).mesh
		for i: int in malha.get_surface_count():
			malha.surface_set_material(i, load("res://materiais/%s.tres" % malha.surface_get_material(i).resource_name))
		(peca.find_child(no.name, true, false) as MeshInstance3D).mesh = malha
	novo.free()
	return peca

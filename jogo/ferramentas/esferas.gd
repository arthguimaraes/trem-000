extends SceneTree
## Os doze materiais em esferas de 12 cm, nas luzes neutra, âmbar e noturna.
## Uso: godot --path jogo --script res://ferramentas/esferas.gd -- saida.png [até três materiais, vistos de perto]

const TELA: Vector2i = Vector2i(1800, 900)
const RAIO: float = 0.06


func _initialize() -> void:
	var nomes: Array[String] = []
	for arquivo: String in DirAccess.get_files_at("res://materiais"):
		if arquivo.get_extension() == "tres":
			nomes.append(arquivo.get_basename())
	var escolhidos: PackedStringArray = OS.get_cmdline_user_args().slice(1)
	if not escolhidos.is_empty():
		nomes.assign(escolhidos)
	var telas: Array[SubViewport] = []
	for modo: String in ["neutra", "ambar", "noturna"]:
		telas.append(_tela(modo, nomes))
	for i: int in 60:
		await process_frame
	var folha: Image = Image.create_empty(TELA.x, TELA.y * 3, false, Image.FORMAT_RGB8)
	for i: int in 3:
		var imagem: Image = telas[i].get_texture().get_image()
		imagem.convert(Image.FORMAT_RGB8)
		folha.blit_rect(imagem, Rect2i(Vector2i.ZERO, TELA), Vector2i(0, TELA.y * i))
	quit(0 if folha.save_png(OS.get_cmdline_user_args()[0]) == OK else 1)


func _tela(modo: String, nomes: Array[String]) -> SubViewport:
	var tela: SubViewport = SubViewport.new()
	tela.size = TELA
	tela.own_world_3d = true
	tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	tela.msaa_3d = Viewport.MSAA_4X
	root.add_child(tela)
	var luz: Node3D = (load("res://cenas/luz_fixa.tscn") as PackedScene).instantiate()
	luz.set("modo", modo)
	tela.add_child(luz)
	var camera: Camera3D = Camera3D.new()
	camera.fov = 20.0
	tela.add_child(camera)
	var colunas: int = mini(nomes.size(), 6)
	var perto: float = 6.0 / colunas
	camera.look_at_from_position(Vector3(0, 0.0, 1.05 / perto), Vector3.ZERO)
	for i: int in nomes.size():
		var esfera: MeshInstance3D = MeshInstance3D.new()
		esfera.mesh = _esfera()
		esfera.material_override = load("res://materiais/%s.tres" % nomes[i])
		esfera.position = Vector3((i % 6 - (colunas - 1) / 2.0) * 0.122, 0.085 - 0.175 * (i / 6) if nomes.size() > 6 else 0.0, 0)
		tela.add_child(esfera)
		var rotulo: Label = Label.new()
		rotulo.text = nomes[i]
		rotulo.add_theme_font_size_override("font_size", 22)
		rotulo.position = Vector2(60 + (i % 6) * 296 * perto, 385 + 425 * (i / 6) if nomes.size() > 6 else 850)
		tela.add_child(rotulo)
	return tela


## Esfera com UV em metros e os pesos de uma peça nova: sem desgaste, toda aberta, sem emissão.
func _esfera() -> ArrayMesh:
	var base: SphereMesh = SphereMesh.new()
	base.radius = RAIO * 0.9
	base.height = RAIO * 1.8
	var partes: Array = base.get_mesh_arrays()
	var uv: PackedVector2Array = partes[Mesh.ARRAY_TEX_UV]
	var cores: PackedColorArray = PackedColorArray()
	for i: int in uv.size():
		uv[i] *= Vector2(TAU, PI) * RAIO * 0.9
		cores.append(Color(0, 1, 0))
	partes[Mesh.ARRAY_TEX_UV] = uv
	partes[Mesh.ARRAY_COLOR] = cores
	var malha: ArrayMesh = ArrayMesh.new()
	malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, partes)
	return malha

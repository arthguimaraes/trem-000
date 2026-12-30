extends SceneTree
## Prova do reflexo planar: três ângulos e um passeio de dez quadros, na tela do jogo.
## Uso: godot --path jogo --fixed-fps 60 --script res://ferramentas/reflexo.gd -- pasta

## Nome, lugar do olho e ponto para onde olha.
const ANGULOS: Array[Array] = [
	["longe", Vector3(-0.40, 1.65, 0.95), Vector3(1.25, 1.30, -1.45)],
	["meio", Vector3(0.55, 1.65, 0.25), Vector3(1.25, 1.30, -1.45)],
	["perto", Vector3(0.95, 1.65, -0.50), Vector3(1.25, 1.35, -1.45)],
]


func _initialize() -> void:
	var pasta: String = OS.get_cmdline_user_args()[0]
	var tela: SubViewport = SubViewport.new()  # o Windows encolhe a janela
	tela.size = Vector2i(1920, 1080)
	tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(tela)
	Qualidade.igualar(tela, root)
	tela.add_child((load("res://cenas/prova_reflexo.tscn") as PackedScene).instantiate())
	var camera: Camera3D = Camera3D.new()
	camera.fov = 70.0
	tela.add_child(camera)
	camera.make_current()
	for i: int in 40:
		await process_frame
	var falhou: bool = false
	for angulo: Array in ANGULOS:
		camera.look_at_from_position(angulo[1], angulo[2])
		falhou = await _gravar(tela, "%s/reflexo_%s.png" % [pasta, angulo[0]]) or falhou
		falhou = _ampliar(tela, camera, "%s/reflexo_%s_300.png" % [pasta, angulo[0]]) or falhou
	for i: int in 10:
		var olho: Vector3 = (ANGULOS[0][1] as Vector3).lerp(ANGULOS[2][1], i / 9.0)
		camera.look_at_from_position(olho, ANGULOS[0][2])
		falhou = await _gravar(tela, "%s/reflexo_andando/%02d.png" % [pasta, i + 1]) or falhou
	quit(1 if falhou else 0)


## A janela a 300%, sem suavizar.
func _ampliar(tela: SubViewport, camera: Camera3D, saida: String) -> bool:
	var meio: Vector2i = Vector2i(camera.unproject_position(Vector3(1.25, 1.32, -1.45)))
	var recorte: Image = tela.get_texture().get_image().get_region(Rect2i(meio - Vector2i(240, 180), Vector2i(480, 360)))
	recorte.resize(1440, 1080, Image.INTERPOLATE_NEAREST)
	return recorte.save_png(saida) != OK


func _gravar(tela: SubViewport, saida: String) -> bool:
	DirAccess.make_dir_recursive_absolute(saida.get_base_dir())
	await RenderingServer.frame_post_draw
	return tela.get_texture().get_image().save_png(saida) != OK

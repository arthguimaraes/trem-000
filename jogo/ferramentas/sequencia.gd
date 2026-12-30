extends SceneTree
## Grava dez quadros em ordem de um movimento ou de uma quebra, na luz fixa.
## Uso: godot --path jogo --fixed-fps 60 --script res://ferramentas/sequencia.gd -- pasta xicara_quebrando

## Quadros gravados, a 60 por segundo.
const QUADROS: Dictionary = {
	"xicara_quebrando": [12, 15, 18, 19, 20, 22, 25, 29, 36, 90],
	"porta_abrindo": [0, 6, 12, 18, 24, 30, 36, 42, 48, 54],
}


func _initialize() -> void:
	var argumentos: PackedStringArray = OS.get_cmdline_user_args()
	var nome: String = argumentos[1]
	var tela: SubViewport = SubViewport.new()  # a janela do jogo não é quadrada
	tela.size = Vector2i(900, 900)
	tela.msaa_3d = Viewport.MSAA_4X
	tela.positional_shadow_atlas_size = 4096
	tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(tela)
	root.add_child((load("res://cenas/luz_fixa.tscn") as PackedScene).instantiate())
	_chao()
	var camera: Camera3D = Camera3D.new()
	tela.add_child(camera)
	var peca: Node3D
	if nome == "porta_abrindo":
		peca = (load("res://pecas/porta_interna.tscn") as PackedScene).instantiate()
		camera.fov = 26.0
		camera.look_at_from_position(Vector3(1.6, 1.5, 4.9), Vector3(0, 1.0, 0.1))
		root.add_child(peca)
	else:
		camera.fov = 20.0
		camera.look_at_from_position(Vector3(0.25, 0.42, 1.2), Vector3(0, 0.14, 0))
	for i: int in 40:  # texturas, céu e sombras se estabilizam
		await process_frame
	if nome == "xicara_quebrando":
		peca = (load("res://pecas/xicara.tscn") as PackedScene).instantiate()
		peca.position.y = 0.48
		peca.rotation_degrees = Vector3(0, -15, 12)
		root.add_child(peca)

	var falhou: bool = false
	var quadros: Array = QUADROS[nome]
	var numero: int = 0
	for quadro: int in int(quadros[-1]) + 1:
		if nome == "porta_abrindo":
			(peca.find_child("folha", true, false) as Node3D).rotation_degrees.y = -80.0 * smoothstep(0.0, 54.0, quadro)
		await process_frame
		if quadro in quadros:
			await RenderingServer.frame_post_draw
			numero += 1
			falhou = tela.get_texture().get_image().save_png("%s/%02d.png" % [argumentos[0], numero]) != OK or falhou
	quit(1 if falhou else 0)


func _chao() -> void:
	var corpo: StaticBody3D = StaticBody3D.new()
	var forma: CollisionShape3D = CollisionShape3D.new()
	forma.shape = BoxShape3D.new()
	(forma.shape as BoxShape3D).size = Vector3(20, 1, 20)
	corpo.position.y = -0.5
	corpo.add_child(forma)
	var piso: MeshInstance3D = MeshInstance3D.new()
	piso.mesh = PlaneMesh.new()
	(piso.mesh as PlaneMesh).size = Vector2(300, 300)
	piso.position.y = 0.5
	var cinza: StandardMaterial3D = StandardMaterial3D.new()
	cinza.albedo_color = Color(0.5, 0.5, 0.5)
	cinza.roughness = 0.9
	piso.material_override = cinza
	piso.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	corpo.add_child(piso)
	root.add_child(corpo)

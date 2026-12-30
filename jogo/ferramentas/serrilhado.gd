extends SceneTree
## Compara os métodos de antisserrilhado da seção 7.10: mesma cena, mesmo instante, um SubViewport por método.
## Grava cada quadro em RGB cru, para ferramentas/serrilhado.py medir. "ref" desenha com o dobro da resolução e MSAA 8x.
## Uso: godot --path jogo --fixed-fps 60 --script res://ferramentas/serrilhado.gd -- pasta parada|andando|balanco

const TELA: Vector2i = Vector2i(1920, 1080)
const QUADROS: int = 30
const AQUECER: int = 40  # sombras, sonda de reflexo e histórico do TAA
## Método: MSAA, antisserrilhado de tela e TAA.
const METODOS: Dictionary = {
	"sem": [Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_DISABLED, false],
	"msaa4_smaa": [Viewport.MSAA_4X, Viewport.SCREEN_SPACE_AA_SMAA, false],
	"msaa8": [Viewport.MSAA_8X, Viewport.SCREEN_SPACE_AA_DISABLED, false],
	"msaa8_smaa": [Viewport.MSAA_8X, Viewport.SCREEN_SPACE_AA_SMAA, false],
	"taa": [Viewport.MSAA_DISABLED, Viewport.SCREEN_SPACE_AA_DISABLED, true],
	"ref": [Viewport.MSAA_8X, Viewport.SCREEN_SPACE_AA_DISABLED, false],
}


func _initialize() -> void:
	var pasta: String = OS.get_cmdline_user_args()[0]
	var movimento: String = OS.get_cmdline_user_args()[1]
	root.disable_3d = true
	var cena: Node3D = (load("res://cenas/prova_encaixe.tscn") as PackedScene).instantiate()
	root.add_child(cena)
	var partida: Camera3D = cena.get_node("Camera")
	var telas: Dictionary[String, SubViewport] = {}
	var cameras: Array[Camera3D] = []
	for nome: String in METODOS:
		var tela: SubViewport = SubViewport.new()
		tela.size = TELA * 2 if nome == "ref" else TELA
		tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(tela)
		Qualidade.igualar(tela, root)
		aplicar(tela, nome)
		var camera: Camera3D = Camera3D.new()
		camera.fov = partida.fov
		tela.add_child(camera)
		telas[nome] = tela
		cameras.append(camera)
	var falhou: bool = false
	for i: int in range(-AQUECER, QUADROS):
		for camera: Camera3D in cameras:
			camera.transform = _lugar(partida.transform, movimento, i)
		await RenderingServer.frame_post_draw
		if i < 0 or (movimento == "parada" and i % 6 > 0):  # parada, cinco quadros bastam para ver se algo treme
			continue
		for nome: String in telas:
			var imagem: Image = telas[nome].get_texture().get_image()
			imagem.convert(Image.FORMAT_RGB8)
			if nome == "ref":
				imagem.shrink_x2()
			var arquivo: FileAccess = FileAccess.open("%s/%s_%s_%02d.rgb" % [pasta, movimento, nome, i], FileAccess.WRITE)
			falhou = arquivo == null or not arquivo.store_buffer(imagem.get_data()) or falhou
	quit(1 if falhou else 0)


static func aplicar(tela: Viewport, metodo: String) -> void:
	tela.msaa_3d = METODOS[metodo][0]
	tela.screen_space_aa = METODOS[metodo][1]
	tela.use_taa = METODOS[metodo][2]


## Passo lento, 1 m/s. O balanço soma giro e subida do carro, com duas ondas que não se repetem juntas.
func _lugar(partida: Transform3D, movimento: String, quadro: int) -> Transform3D:
	var t: float = quadro / 60.0
	match movimento:
		"andando":
			return Transform3D(partida.basis, partida.origin + Vector3(t, 0, 0))
		"balanco":
			var giro: Basis = Basis.from_euler(Vector3(deg_to_rad(0.25) * sin(t * 7.0), 0, deg_to_rad(0.5) * sin(t * 4.4)))
			return Transform3D(partida.basis * giro, partida.origin + Vector3(0, 0.006 * sin(t * 9.0), 0.012 * sin(t * 4.4)))
	return partida

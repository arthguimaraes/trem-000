extends SceneTree
## Procura pontos claros que correm pelas bordas quando a câmera anda devagar (seção 7.10), no carro e no reflexo da janela.
## Cada percurso tem 30 quadros a 0,5 m/s. De cada ponto sai um recorte por quadro, em RGB cru, para ferramentas/pontos.py.
## Uso: godot --path jogo --fixed-fps 60 --script res://ferramentas/pontos.gd -- pasta método [inteiro|-] [percurso...]
## O método é um dos de serrilhado.gd, ou "projeto" para o que está gravado. `inteiro` grava também a tela toda, a cada dez quadros.

const TELA: Vector2i = Vector2i(1920, 1080)
const RECORTE: Vector2i = Vector2i(120, 80)
const QUADROS: int = 30
const PASSO: float = 0.5 / 60.0
const Serrilhado: GDScript = preload("res://ferramentas/serrilhado.gd")
## Nome: cena, lugar do olho, ponto para onde olha, direção do passo e os pontos do carro a ampliar.
## O que está no reflexo tem o Z espelhado no vidro: z' = -2,91 - z.
const PERCURSOS: Dictionary = {
	"corredor": ["reflexo", Vector3(-1.6, 1.65, 0.35), Vector3(1.4, 1.2, -0.4), Vector3(1, 0, 0), {"grelha do teto": Vector3(0.1, 2.34, 0.0), "friso do teto": Vector3(0.6, 2.11, 1.39), "alto da janela": Vector3(1.40, 1.666, -1.38)}],
	"parede": ["reflexo", Vector3(-0.4, 1.65, 0.6), Vector3(0.6, 1.2, -1.4), Vector3(1, 0, 0), {"moldura e peitoril": Vector3(0.25, 0.92, -1.36), "friso da parede": Vector3(0.45, 0.80, -1.39), "luminária": Vector3(0.0, 1.9, -1.35), "pé da poltrona": Vector3(0.9, 0.02, -0.62)}],
	"reflexo": ["reflexo", Vector3(-0.1, 1.65, 0.6), Vector3(1.25, 1.3, -1.45), Vector3(0.8, 0, -0.6), {"porta no reflexo": Vector3(1.82, 1.0, -3.2)}],
	"teto": ["encaixe", Vector3(-1.5, 1.65, 0.0), Vector3(1.0, 2.35, 0.3), Vector3(1, 0, 0), {"canto do teto": Vector3(0.7, 2.11, -1.39)}],
	"grelha": ["reflexo", Vector3(0.75, 1.55, -0.35), Vector3(1.35, 1.15, -1.45), Vector3(0.8, 0, -0.6), {"grelha no reflexo": Vector3(1.82, 0.40, -2.92), "peitoril a 1 m": Vector3(1.25, 0.93, -1.36)}],
	"porta": ["encaixe", Vector3(-0.4, 1.5, 0.25), Vector3(1.85, 0.8, 0.0), Vector3(1, 0, 0), {"grelha da porta": Vector3(1.82, 0.40, 0.0), "maçaneta e batente": Vector3(1.82, 1.02, 0.28)}],
	"almofada": ["encaixe", Vector3(0.75, 1.4, 0.1), Vector3(1.85, 1.2, 0.05), Vector3(0, 0, -1), {"almofada da porta": Vector3(1.80, 1.51, 0.213)}],
}


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var tela: SubViewport = SubViewport.new()  # o Windows encolhe a janela
	tela.size = TELA * 2 if args[1] == "ref" else TELA
	tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.disable_3d = true
	root.add_child(tela)
	Qualidade.igualar(tela, root)
	if args[1] != "projeto":
		Serrilhado.aplicar(tela, args[1])
	var camera: Camera3D = Camera3D.new()
	camera.fov = 70.0
	tela.add_child(camera)
	var falhou: bool = false
	for nome: String in PERCURSOS:
		if args.size() > 3 and nome not in args.slice(3):
			continue
		var percurso: Array = PERCURSOS[nome].slice(1)
		var cena: Node = (load("res://cenas/prova_%s.tscn" % PERCURSOS[nome][0]) as PackedScene).instantiate()
		cena.get_node("Camera").free()
		tela.add_child(cena)
		camera.make_current()
		camera.look_at_from_position(percurso[0], percurso[1])
		for i: int in 40:  # sombras, sonda de reflexo e histórico do TAA
			await process_frame
		var recortes: Dictionary[String, PackedByteArray] = {}
		for i: int in QUADROS:
			camera.position = percurso[0] + percurso[2] * PASSO * i
			await RenderingServer.frame_post_draw
			var imagem: Image = tela.get_texture().get_image()
			imagem.convert(Image.FORMAT_RGB8)
			if args[1] == "ref":
				imagem.shrink_x2()
			for ponto: String in percurso[3]:
				var meio: Vector2i = Vector2i(camera.unproject_position(percurso[3][ponto]) * (0.5 if args[1] == "ref" else 1.0))
				var canto: Vector2i = (meio - RECORTE / 2).clamp(Vector2i.ZERO, TELA - RECORTE)
				recortes[ponto] = recortes.get(ponto, PackedByteArray()) + imagem.get_region(Rect2i(canto, RECORTE)).get_data()
			if args.size() > 2 and args[2] == "inteiro" and i % 10 == 0:
				falhou = imagem.save_png("%s/%s_%s_%02d.png" % [args[0], nome, args[1], i]) != OK or falhou
		for ponto: String in recortes:
			var arquivo: FileAccess = FileAccess.open("%s/%s_%s.rgb" % [args[0], ponto, args[1]], FileAccess.WRITE)
			falhou = arquivo == null or not arquivo.store_buffer(recortes[ponto]) or falhou
		cena.free()
	quit(1 if falhou else 0)

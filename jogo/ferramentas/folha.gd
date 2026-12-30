extends SceneTree
## Folha de contato: o modelo em quatro ângulos, na mesma luz, ao lado de outros modelos-padrão.
## Uso: godot --path jogo --script res://ferramentas/folha.gd -- saida.png macaneta

const LADO: int = 1000
const REFERENCIA: int = 1000
const ABERTURA: float = 26.0

## Cada vista: rótulo, alvo, direção em graus (giro, altura), distância, partes giradas e modo da luz.
## Um número no fim afasta os cacos de uma peça quebrada. Sem modo, a luz é neutra e as lâmpadas da peça ficam apagadas.
const VISTAS: Dictionary = {
	"macaneta": {"fundo": 0.0, "vistas": [
		["frente", Vector3(-0.03, -0.045, 0.02), Vector2(0, 0), 0.60, {}],
		["três quartos", Vector3(-0.03, -0.04, 0.025), Vector2(38, 18), 0.56, {}],
		["perfil, vista de baixo, alavanca a 35°", Vector3(-0.03, -0.045, 0.025), Vector2(-62, -20), 0.56, {"alavanca": Vector3(0, 0, 35)}],
		["detalhe a 25 cm", Vector3(-0.035, -0.005, 0.03), Vector2(24, 30), 0.27, {}],
	]},
	"porta_interna": {"vistas": [
		["verniz contra a luz", Vector3(0, 1.0, 0), Vector2(22, 10), 4.7, {}],
		["três quartos, folha a 35°", Vector3(0, 1.0, 0.1), Vector2(-30, 8), 4.9, {"folha": Vector3(0, -35, 0)}],
		["dobradiça a 40 cm", Vector3(-0.32, 0.98, -0.04), Vector2(30, 12), 0.45, {}],
		["detalhe a 60 cm", Vector3(0.23, 1.06, 0.03), Vector2(-24, 14), 0.62, {}],
	]},
	"luminaria": {"fundo": 0.0, "vistas": [
		# A primeira vista é neutra: o céu é o mesmo recurso em todas, e a noturna escureceria os reflexos das outras.
		["aro aberto para trocar a lâmpada", Vector3(0, 0.02, 0.05), Vector2(-28, -14), 0.85, {"aro": Vector3(-75, 0, 0)}],
		["três quartos, acesa à noite", Vector3(0, 0, 0.03), Vector2(36, 16), 0.72, {}, "noturna"],
		["acesa à noite, a 1,8 m", Vector3(0, 0, 0.03), Vector2(20, 0), 1.8, {}, "noturna"],
		["detalhe a 25 cm", Vector3(0.07, -0.035, 0.045), Vector2(26, 14), 0.27, {}],
	]},
	"xicara": {"cena": "xicara_com_pires", "vistas": [
		["com o pires, de frente", Vector3(0.005, 0.03, 0), Vector2(0, 16), 0.42, {}],
		["três quartos", Vector3(0.005, 0.03, 0), Vector2(32, 32), 0.42, {}],
		["por dentro", Vector3(0.0, 0.035, 0), Vector2(-25, 66), 0.42, {}],
		["detalhe a 20 cm", Vector3(0.012, 0.042, 0.02), Vector2(18, 20), 0.21, {}],
	]},
	"pires": {"vistas": [
		["de frente", Vector3(0, 0.008, 0), Vector2(0, 16), 0.44, {}],
		["três quartos", Vector3(0, 0.008, 0), Vector2(32, 45), 0.44, {}],
		["por baixo", Vector3(0, 0.008, 0), Vector2(20, -45), 0.44, {}],
		["detalhe a 20 cm", Vector3(0.03, 0.012, 0.03), Vector2(24, 28), 0.21, {}],
	]},
	"xicara_quebrada": {"vistas": [
		["cacos afastados", Vector3(0.005, 0.035, 0), Vector2(20, 24), 0.62, {}, "neutra", 0.7],
		["por trás", Vector3(0.005, 0.035, 0), Vector2(200, 24), 0.62, {}, "neutra", 0.7],
		["encaixados", Vector3(0.005, 0.03, 0), Vector2(20, 24), 0.40, {}, "neutra"],
		["detalhe da fratura", Vector3(-0.01, 0.04, 0), Vector2(150, 40), 0.30, {}, "neutra", 0.7],
	]},
	"pires_quebrado": {"vistas": [
		["cacos afastados", Vector3(0, 0.01, 0), Vector2(20, 45), 0.68, {}, "neutra", 0.4],
		["de lado", Vector3(0, 0.01, 0), Vector2(-40, 25), 0.68, {}, "neutra", 0.4],
		["encaixados", Vector3(0, 0.01, 0), Vector2(20, 45), 0.50, {}, "neutra"],
		["detalhe da fratura", Vector3(0.03, 0.01, 0.03), Vector2(30, 35), 0.28, {}, "neutra", 0.4],
	]},
	"placa": {"fundo": 0.0, "vistas": [
		["frente", Vector3(0, 0, 0), Vector2(0, 0), 0.92, {}],
		["três quartos", Vector3(0, 0, 0), Vector2(36, 14), 0.92, {}],
		["de lado, com a luz rasante", Vector3(0, 0, 0), Vector2(-66, 6), 0.80, {}],
		["detalhe a 25 cm", Vector3(0.125, -0.045, 0), Vector2(18, 10), 0.28, {}],
	]},
	"parafuso": {"piso": -0.03, "vistas": [
		["de lado", Vector3(0, -0.011, 0), Vector2(0, 0), 0.09, {}],
		["três quartos", Vector3(0, -0.011, 0), Vector2(30, 35), 0.09, {}],
		["por cima", Vector3(0, 0, 0), Vector2(0, 80), 0.05, {}],
		["detalhe da fenda", Vector3(0, -0.002, 0), Vector2(30, 38), 0.035, {}],
	]},
	"rebite": {"piso": -0.012, "vistas": [
		["de lado", Vector3(0, -0.0015, 0), Vector2(0, 0), 0.035, {}],
		["três quartos", Vector3(0, -0.0015, 0), Vector2(30, 35), 0.035, {}],
		["por baixo", Vector3(0, -0.002, 0), Vector2(20, -45), 0.035, {}],
		["por cima", Vector3(0, 0, 0), Vector2(0, 80), 0.035, {}],
	]},
	"poltrona": {"vistas": [
		["frente", Vector3(0, 0.53, 0), Vector2(0, 6), 2.7, {}],
		["três quartos", Vector3(0, 0.52, 0), Vector2(38, 16), 3.1, {}],
		["por trás", Vector3(0, 0.52, 0), Vector2(150, 12), 3.1, {}],
		["detalhe a 60 cm", Vector3(-0.12, 0.52, 0.12), Vector2(-28, 28), 0.85, {}],
	]},
	"janela": {"vistas": [
		["frente", Vector3(0, -0.03, 0), Vector2(0, 0), 2.6, {}],
		["três quartos", Vector3(0, -0.03, 0), Vector2(35, 14), 2.6, {}],
		["lado de fora", Vector3(0, -0.03, 0), Vector2(150, 8), 2.6, {}],
		["detalhe a 40 cm", Vector3(-0.36, -0.33, 0.02), Vector2(28, 26), 0.6, {}],
	], "piso": -0.6},
	"modulo_parede": {"vistas": [
		["por dentro", Vector3(0, 1.05, 0), Vector2(0, 0), 5.0, {}],
		["três quartos", Vector3(0, 1.05, 0), Vector2(35, 10), 5.2, {}],
		["por fora", Vector3(0, 1.05, 0), Vector2(150, 8), 5.2, {}],
		["detalhe a 80 cm", Vector3(-0.38, 0.93, 0), Vector2(24, 14), 1.0, {}],
	]},
	"modulo_teto": {"vistas": [
		["virado para cima", Vector3(0, 0, 0), Vector2(90, 40), 6.7, {".": Vector3(180, 0, 0)}],
		["três quartos", Vector3(0, 0, 0), Vector2(40, 30), 6.2, {".": Vector3(180, 0, 0)}],
		["perfil do canto", Vector3(0.62, -0.1, 1.2), Vector2(75, 14), 1.5, {".": Vector3(180, 0, 0)}],
		["detalhe da saída de ar", Vector3(-0.42, -0.25, 0), Vector2(-28, 38), 1.0, {".": Vector3(180, 0, 0)}],
	], "piso": -0.29},
}


func _initialize() -> void:
	var argumentos: PackedStringArray = OS.get_cmdline_user_args()
	var saida: String = argumentos[0]
	var nome: String = argumentos[1]
	var vistas: Array = VISTAS[nome]["vistas"]
	var telas: Array[SubViewport] = []
	for vista: Array in vistas:
		telas.append(_tela(nome, vista, LADO))
	for outro: String in VISTAS:
		if outro != nome and telas.size() < 6:  # as três primeiras são as que o Arthur aprovou
			telas.append(_tela(outro, VISTAS[outro]["vistas"][1], REFERENCIA))
	for i: int in 90:  # texturas, céu e sombras se estabilizam
		await process_frame

	var altura: int = LADO * 2 + (REFERENCIA if telas.size() > 4 else 0)
	var folha: Image = Image.create_empty(LADO * 2, altura, false, Image.FORMAT_RGB8)
	folha.fill(Color(0.36, 0.36, 0.36))
	for i: int in telas.size():
		var imagem: Image = telas[i].get_texture().get_image()
		imagem.convert(Image.FORMAT_RGB8)
		var lugar: Vector2i = Vector2i(i % 2, i / 2) * LADO if i < 4 else Vector2i((i - 4) * REFERENCIA, LADO * 2)
		folha.blit_rect(imagem, Rect2i(Vector2i.ZERO, imagem.get_size()), lugar)
	quit(0 if folha.save_png(saida) == OK else 1)


func _tela(nome: String, vista: Array, lado: int) -> SubViewport:
	var tela: SubViewport = SubViewport.new()
	tela.size = Vector2i(lado, lado)
	tela.own_world_3d = true
	tela.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	tela.msaa_3d = Viewport.MSAA_4X
	tela.scaling_3d_scale = 1.5
	tela.positional_shadow_atlas_size = 4096
	root.add_child(tela)
	var luz: Node3D = (load("res://cenas/luz_fixa.tscn") as PackedScene).instantiate()
	if vista.size() > 5:
		luz.set("modo", vista[5])
	tela.add_child(luz)
	(luz.get_node("Principal") as DirectionalLight3D).directional_shadow_max_distance = float(vista[3]) * 2.0

	var cena: String = "res://pecas/%s.tscn" % VISTAS[nome].get("cena", nome)
	var peca: Node3D = (load(cena if ResourceLoader.exists(cena) else "res://modelos/%s.glb" % nome) as PackedScene).instantiate()
	tela.add_child(peca)
	for no: Node in ([peca] + peca.find_children("*", "RigidBody3D", true, false)):
		if no is RigidBody3D:
			(no as RigidBody3D).freeze = true  # na folha não há mesa
	if vista.size() <= 5:
		for no: Node in peca.find_children("*", "VisualInstance3D", true, false):
			if no is Light3D:
				(no as Light3D).visible = false
			else:
				(no as GeometryInstance3D).set_instance_shader_parameter("energia", 0.0)
	if vista.size() > 6:  # peça quebrada: afasta os cacos do meio, para ver a fratura
		for caco: Node in peca.get_children():
			(caco as Node3D).position *= 1.0 + float(vista[6])
	var giros: Dictionary = vista[4]
	for parte: String in giros:
		(peca if parte == "." else peca.find_child(parte, true, false) as Node3D).rotation_degrees = giros[parte]

	var fundo: MeshInstance3D = MeshInstance3D.new()
	fundo.mesh = PlaneMesh.new()
	(fundo.mesh as PlaneMesh).size = Vector2(300, 300)
	var cinza: StandardMaterial3D = StandardMaterial3D.new()
	cinza.albedo_color = Color(0.5, 0.5, 0.5)
	cinza.roughness = 0.9
	fundo.material_override = cinza
	fundo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # 300 m de piso gastam a precisão da sombra
	if VISTAS[nome].has("fundo"):  # peça de parede: o fundo é a parede onde ela está presa
		fundo.rotation_degrees.x = 90
		fundo.position.z = VISTAS[nome]["fundo"]
	fundo.position.y = VISTAS[nome].get("piso", 0.0)
	tela.add_child(fundo)

	var camera: Camera3D = Camera3D.new()
	camera.fov = ABERTURA
	camera.near = 0.005
	tela.add_child(camera)
	var giro: Vector2 = vista[2]
	var direcao: Vector3 = Basis.from_euler(Vector3(deg_to_rad(-giro.y), deg_to_rad(giro.x), 0)) * Vector3.BACK
	var alvo: Vector3 = vista[1]
	camera.look_at_from_position(alvo + direcao * float(vista[3]), alvo)

	var rotulo: Label = Label.new()
	rotulo.text = "%s: %s" % [nome, vista[0]]
	rotulo.position = Vector2(16, 12)
	rotulo.add_theme_font_size_override("font_size", 22 if lado == LADO else 16)
	tela.add_child(rotulo)
	return tela

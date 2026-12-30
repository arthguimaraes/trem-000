class_name Espelho
extends SubViewport
## Reflexo planar de uma janela (seção 7.3). Uma câmera no lugar espelhado do olho enxerga o carro pelo vão do vidro:
## o plano próximo dela é o próprio vidro, então nada atrás dele entra, e a imagem cobre exatamente a janela.
## O vidro precisa estar centrado na origem dele, com a frente em +Z, como em arte/scripts/janela.py.

const CAMADA_REPLICA: int = 1 << 18  # aparece no carro e falta no reflexo
const CAMADA_REFLEXO: int = 1 << 19  # aparece no reflexo e falta no carro

@export var vidro: MeshInstance3D
@export var so_na_replica: Array[Node3D]
@export var so_no_reflexo: Array[Node3D]
@export var ligado: bool = true

var camera: Camera3D = Camera3D.new()
var _face: AABB


func _init() -> void:
	add_child(camera)


func _ready() -> void:
	process_priority = 1000  # depois de quem move a câmera, para o reflexo não atrasar um quadro
	_face = vidro.get_aabb()
	use_hdr_2d = true  # a tela principal aplica a curva de cor uma vez só
	var ambiente: Environment = find_world_3d().environment.duplicate()
	ambiente.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	ambiente.glow_enabled = false
	camera.environment = ambiente
	camera.cull_mask = 0xFFFFF & ~CAMADA_REPLICA
	Qualidade.igualar(self, get_parent().get_viewport())
	# shortcut: o material do vidro é um só, então há um reflexo por vez; ao mudar de janela, trocar `vidro`
	(vidro.get_active_material(0) as ShaderMaterial).set_shader_parameter("reflexo", get_texture())
	_separar(so_na_replica, CAMADA_REPLICA)
	_separar(so_no_reflexo, CAMADA_REFLEXO)


## As luzes são as mesmas nas duas vistas. Sem isto, a porta que ninguém vê faria sombra no carro.
func _separar(nos: Array[Node3D], camada: int) -> void:
	for no: Node3D in nos:
		for malha: Node in [no] + no.find_children("*", "GeometryInstance3D", true, false):
			if malha is GeometryInstance3D:
				(malha as GeometryInstance3D).layers = camada
				(malha as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(_delta: float) -> void:
	var principal: Viewport = get_parent().get_viewport()
	var olho: Camera3D = principal.get_camera_3d()
	if olho == null:
		return
	olho.cull_mask &= ~CAMADA_REFLEXO
	var ativo: bool = ligado and acompanhar(olho, principal.get_visible_rect().size)
	render_target_update_mode = SubViewport.UPDATE_ALWAYS if ativo else SubViewport.UPDATE_DISABLED
	vidro.set_instance_shader_parameter("planar", Vector2(_face.size.x, _face.size.y) if ativo else Vector2.ZERO)


## Põe a câmera no lugar espelhado de `olho`. Devolve false se a janela está fora da vista ou de costas.
func acompanhar(olho: Camera3D, tela: Vector2) -> bool:
	var frente: Transform3D = vidro.global_transform.translated_local(Vector3(0, 0, _face.end.z))
	var p: Vector3 = frente.affine_inverse() * olho.global_position
	if p.z < 0.02:
		return false
	for plano: Plane in olho.get_frustum():
		var fora: int = 0
		for canto: Vector2 in [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(-0.5, 0.5), Vector2(0.5, 0.5)]:
			fora += int(plano.is_point_over(frente * Vector3(canto.x * _face.size.x, canto.y * _face.size.y, 0)))
		if fora == 4:
			return false
	size = _tamanho(olho, frente, tela)
	camera.global_transform = frente * Transform3D(Basis(Vector3.UP, PI), Vector3(p.x, p.y, -p.z))
	camera.set_frustum(_face.size.y, Vector2(p.x, -p.y), p.z, 60.0)
	return true


## O reflexo sai no tamanho em que a janela aparece. Menor, estica e mostra degraus; maior, o vidro pula pontos e serrilha.
## O tamanho muda em saltos de 25%, para não refazer a imagem a cada quadro.
func _tamanho(olho: Camera3D, frente: Transform3D, tela: Vector2) -> Vector2i:
	var cantos: Array[Vector2] = []
	for canto: Vector2 in [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(0.5, 0.5), Vector2(-0.5, 0.5)]:
		var ponto: Vector3 = frente * Vector3(canto.x * _face.size.x, canto.y * _face.size.y, 0)
		cantos.append(olho.unproject_position(ponto) if not olho.is_position_behind(ponto) else Vector2.INF)
	var largura: float = tela.x
	if Vector2.INF not in cantos:
		var alto: float = maxf(cantos[1].distance_to(cantos[2]), cantos[3].distance_to(cantos[0])) * _face.size.x / _face.size.y
		largura = maxf(maxf(cantos[0].distance_to(cantos[1]), cantos[2].distance_to(cantos[3])), alto)
	largura = tela.x * pow(1.25, -floorf(maxf(log(tela.x / largura) / log(1.25), 0.0)))
	return Vector2i(roundi(largura), roundi(largura * _face.size.y / _face.size.x))

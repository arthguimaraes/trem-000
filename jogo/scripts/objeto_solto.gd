class_name ObjetoSolto
extends RigidBody3D
## Objeto que cabe na mão: soa ao bater e, se for frágil, quebra em cacos que continuam no mundo.
# shortcut: só há inteiro e quebrado. Os três estágios da seção 11.5 entram na bancada da etapa 2.

signal quebrou(lugar: Vector3)

const TOQUE_MINIMO: float = 0.35  ## m/s. Abaixo disto é só o peso da peça parada.

@export var quebrado: PackedScene
@export var sons_toque: Array[AudioStream]
@export var sons_quebra: Array[AudioStream]
@export var velocidade_quebra: float = 2.8  ## m/s perdidos na batida: uma queda de uns 40 cm no chão duro.

var _partido: bool = false
var _descanso: float = 0.0
var _antes: Vector3


func _ready() -> void:
	contact_monitor = true
	max_contacts_reported = 6
	continuous_cd = true  # a parede da louça tem 3 mm


func _integrate_forces(estado: PhysicsDirectBodyState3D) -> void:
	_descanso -= estado.step
	# O impulso do contato vem zerado no primeiro quadro da batida: vale a velocidade que a peça perdeu.
	var golpe: float = (estado.linear_velocity - _antes - estado.total_gravity * estado.step).length()
	_antes = estado.linear_velocity
	if estado.get_contact_count() == 0:
		return
	if golpe > velocidade_quebra and quebrado != null and not _partido:
		_partido = true
		_quebrar.call_deferred()
	elif golpe > TOQUE_MINIMO and _descanso <= 0.0:
		_descanso = 0.08
		_soar.call_deferred(sons_toque, golpe)


func _quebrar() -> void:
	_soar(sons_quebra, velocidade_quebra)
	var modelo: Node3D = quebrado.instantiate()
	var malhas: Array[Node] = modelo.find_children("*", "MeshInstance3D", true, false)
	for no: Node in malhas:
		var malha: MeshInstance3D = no
		var caco: ObjetoSolto = ObjetoSolto.new()
		caco.name = "%s_%s" % [name, malha.name]
		caco.mass = mass / malhas.size()
		caco.physics_material_override = physics_material_override
		caco.sons_toque = sons_toque
		var lugar: Transform3D = global_transform * malha.transform
		malha.owner = null
		malha.reparent(caco, false)
		malha.transform = Transform3D.IDENTITY
		var forma: CollisionShape3D = CollisionShape3D.new()
		forma.shape = malha.mesh.create_convex_shape(true, true)
		caco.add_child(forma)
		add_sibling(caco)
		caco.global_transform = lugar
		caco.linear_velocity = linear_velocity + (lugar.origin - global_position).normalized() * 0.4
		caco.angular_velocity = angular_velocity
		caco._antes = caco.linear_velocity
	modelo.free()
	quebrou.emit(global_position)
	queue_free()


func _soar(sons: Array[AudioStream], golpe: float) -> void:
	if sons.is_empty():
		return
	var som: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
	som.stream = sons.pick_random()
	som.volume_db = linear_to_db(clampf(golpe / 3.0, 0.05, 1.0))
	som.pitch_scale = randf_range(0.95, 1.05) * (1.0 if mass > 0.05 else 1.35)  # caco pequeno soa mais agudo
	som.max_distance = 15.0
	som.finished.connect(som.queue_free)
	get_parent().add_child(som)
	som.global_position = global_position
	som.play()

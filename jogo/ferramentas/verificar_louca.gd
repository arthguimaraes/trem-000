extends SceneTree
## Prova da louça: em repouso fica inteira, de 2 cm fica inteira, de 1 m quebra e os cacos ficam no chão.


func _initialize() -> void:
	_provar()


func _provar() -> void:
	var chao: StaticBody3D = StaticBody3D.new()
	var forma: CollisionShape3D = CollisionShape3D.new()
	forma.shape = BoxShape3D.new()
	(forma.shape as BoxShape3D).size = Vector3(20, 1, 20)
	chao.position.y = -0.5
	chao.add_child(forma)
	root.add_child(chao)

	var falhas: PackedStringArray = []
	var mesa: Node3D = _por("res://pecas/xicara_com_pires.tscn", Vector3.ZERO)
	var baixa: Node3D = _por("res://pecas/xicara.tscn", Vector3(2, 0.02, 0))
	var alta: Node3D = _por("res://pecas/xicara.tscn", Vector3(4, 1.0, 0))
	var prato: Node3D = _por("res://pecas/pires.tscn", Vector3(6, 1.0, 0))
	for i: int in 180:
		await physics_frame
	if not mesa.has_node("Xicara") or not mesa.has_node("Pires"):
		falhas.append("a xícara parada no pires quebrou")
	else:
		var xicara: Node3D = mesa.get_node("Xicara")
		if xicara.position.distance_to(Vector3(0, 0.0063, 0)) > 0.002:
			falhas.append("a xícara andou sozinha no pires: %s" % xicara.position)
		if not (xicara as RigidBody3D).sleeping:
			falhas.append("a xícara parada não dormiu na física")
	if not is_instance_valid(baixa):
		falhas.append("a xícara quebrou caindo de 2 cm")
	if is_instance_valid(alta) or is_instance_valid(prato):
		falhas.append("a louça não quebrou caindo de 1 m")
	var cacos: int = 0
	for no: Node in root.get_children():
		if no is ObjetoSolto and String(no.name).contains("caco"):
			cacos += 1
			if absf((no as Node3D).position.y) > 0.1:
				falhas.append("%s saiu do chão: %s" % [no.name, (no as Node3D).position])
	if cacos < 15:
		falhas.append("só %d cacos no chão" % cacos)
	for falha: String in falhas:
		printerr("Louça: ", falha)
	print("Louça: %d cacos no chão" % cacos)
	for no: Node in root.get_children():
		no.queue_free()
	# O áudio solta os sons alguns quadros depois de parar.
	for i: int in 30:
		OS.delay_msec(10)
		await process_frame
	quit(0 if falhas.is_empty() else 1)


func _por(cena: String, lugar: Vector3) -> Node3D:
	var no: Node3D = (load(cena) as PackedScene).instantiate()
	no.position = lugar
	root.add_child(no)
	return no

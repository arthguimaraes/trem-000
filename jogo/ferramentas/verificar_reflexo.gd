extends SceneTree
## Prova do espelho: cada ponto do carro aparece no vidro onde a lei da reflexão manda, a 1 pixel, e a porta só no reflexo.


func _initialize() -> void:
	_provar()


func _provar() -> void:
	var cena: Node3D = (load("res://cenas/prova_reflexo.tscn") as PackedScene).instantiate()
	root.add_child(cena)
	root.size = Vector2i(1920, 1080)
	await process_frame
	var olho: Camera3D = cena.get_node("Camera")
	var espelho: Espelho = cena.get_node("Espelho")
	var vidro: MeshInstance3D = espelho.vidro
	var medida: Vector3 = vidro.get_aabb().size
	var plano: float = vidro.global_position.z + vidro.get_aabb().end.z
	var falhas: PackedStringArray = []
	for lugar: Vector3 in [Vector3(-0.4, 1.65, 0.95), Vector3(0.55, 1.65, 0.25), Vector3(0.95, 1.65, -0.5), Vector3(1.2, 1.2, -1.3)]:
		olho.look_at_from_position(lugar, Vector3(1.25, 1.3, -1.45))
		await process_frame
		await process_frame
		if espelho.render_target_update_mode != SubViewport.UPDATE_ALWAYS:
			falhas.append("o reflexo não ligou com a janela à vista, em %s" % lugar)
		for ponto: Vector3 in [Vector3(1.8, 1.9, 0.3), Vector3(1.8, 1.0, -0.3), Vector3(0.0, 1.9, 1.3)]:
			var atras: Vector3 = Vector3(ponto.x, ponto.y, 2.0 * plano - ponto.z)
			var cruza: Vector3 = lugar.lerp(atras, (plano - lugar.z) / (atras.z - lugar.z)) - vidro.global_position
			var esperado: Vector2 = Vector2(0.5 - cruza.x / medida.x, 0.5 - cruza.y / medida.y) * Vector2(espelho.size)
			var achado: Vector2 = espelho.camera.unproject_position(ponto)
			if achado.distance_to(esperado) > 1.0:
				falhas.append("olho em %s: o ponto %s aparece em %s, e deveria em %s" % [lugar, ponto, achado, esperado])
	olho.look_at_from_position(Vector3(0.55, 1.65, 0.25), Vector3(0.55, 1.5, 1.4))
	await process_frame
	await process_frame
	if espelho.render_target_update_mode != SubViewport.UPDATE_DISABLED:
		falhas.append("o reflexo continua ligado com a janela fora da vista")
	for malha: Node in cena.get_node("Porta").find_children("*", "MeshInstance3D", true, false):
		var camadas: int = (malha as MeshInstance3D).layers
		if camadas & olho.cull_mask or not camadas & espelho.camera.cull_mask:
			falhas.append("%s aparece no carro ou falta no reflexo" % malha.name)
	for falha: String in falhas:
		printerr("Reflexo: ", falha)
	quit(1 if falhas else 0)

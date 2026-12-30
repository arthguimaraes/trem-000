## Mede o desempenho em 1080p em um percurso fixo de câmera, sem limite de quadros.
## Uso: godot --path jogo --script res://ferramentas/desempenho.gd [-- res://cena.tscn]
extends SceneTree

const AQUECER := 3.0
const MEDIR := 15.0
const PERCURSO: Array[Vector3] = [Vector3(-1.6, 1.65, 0.35), Vector3(0.9, 1.65, 0.0), Vector3(-1.2, 1.3, 0.0)]
const GIRO: Array[float] = [-76.0, -200.0, -436.0]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var cena := args[0] if args else "res://cenas/prova_encaixe.tscn"
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	# O Windows encolhe a janela; assim o desenho é sempre 1080p, em qualquer monitor.
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE
	root.content_scale_size = Vector2i(1920, 1080)
	root.add_child((load(cena) as PackedScene).instantiate())
	var camera := Camera3D.new()
	camera.fov = 70.0
	root.add_child(camera)
	camera.make_current()
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	print("%s | %s | %s" % [RenderingServer.get_video_adapter_name(), OS.get_processor_name(), cena])
	await medir("como está no projeto", camera)
	root.msaa_3d = Viewport.MSAA_4X
	root.screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA
	await medir("MSAA 4x com SMAA", camera)
	quit()


func medir(nome: String, camera: Camera3D) -> void:
	var tela := root.get_viewport_rid()
	var quadros: Array[float] = []
	var gpu := 0.0
	var fisica := 0.0
	var memoria := 0.0
	var triangulos := 0
	var desenhos := 0
	var inicio := Time.get_ticks_usec()
	var anterior := inicio
	while true:
		var t := (anterior - inicio) / 1e6 - AQUECER
		if t >= MEDIR:
			break
		var trecho := clampf(t / MEDIR, 0.0, 1.0) * (PERCURSO.size() - 1)
		var i := mini(int(trecho), PERCURSO.size() - 2)
		camera.position = PERCURSO[i].lerp(PERCURSO[i + 1], trecho - i)
		camera.rotation_degrees = Vector3(-8, lerpf(GIRO[i], GIRO[i + 1], trecho - i), 0)
		await process_frame
		var agora := Time.get_ticks_usec()
		if t >= 0.0:
			quadros.append((agora - anterior) / 1000.0)
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(tela)
			fisica = maxf(fisica, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
			memoria = maxf(memoria, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))
			triangulos = maxi(triangulos, RenderingServer.viewport_get_render_info(tela, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME))
			desenhos = maxi(desenhos, RenderingServer.viewport_get_render_info(tela, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))
		anterior = agora
	quadros.sort()
	var total: float = quadros.reduce(func(a: float, b: float) -> float: return a + b, 0.0)
	var piores := quadros.slice(-maxi(1, quadros.size() / 100))
	var soma_piores: float = piores.reduce(func(a: float, b: float) -> float: return a + b, 0.0)
	print("%s, %s: média %.0f q/s | 1%% piores %.0f q/s | pior quadro %.1f ms | GPU %.2f ms | física máx. %.2f ms | memória de vídeo %.2f GB | %d triângulos visíveis | %d desenhos | %d quadros" % [
		nome, root.get_texture().get_size(), quadros.size() * 1000.0 / total, piores.size() * 1000.0 / soma_piores, quadros[-1],
		gpu / quadros.size(), fisica, memoria / 1e9, triangulos, desenhos, quadros.size()])

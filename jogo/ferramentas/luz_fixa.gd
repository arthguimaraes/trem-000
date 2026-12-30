extends Node3D
## Luz das folhas de contato. É sempre a mesma, para as peças poderem ser comparadas.

@export_enum("neutra", "ambar", "noturna") var modo: String = "neutra"


func _ready() -> void:
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_ULTRA)
	var ambiente: Environment = ($Ambiente as WorldEnvironment).environment.duplicate()
	($Ambiente as WorldEnvironment).environment = ambiente
	var principal: DirectionalLight3D = $Principal
	var recorte: DirectionalLight3D = $Recorte
	match modo:
		"neutra":
			ambiente.background_energy_multiplier = 0.8
		"ambar":  # 2700 K, a luz de dentro do trem
			principal.light_color = Color(1.0, 0.66, 0.34)
			recorte.light_color = Color(1.0, 0.72, 0.42)
			ambiente.background_energy_multiplier = 0.25
		"noturna":  # 7000 K, a luz de fora
			principal.light_color = Color(0.82, 0.88, 1.0)
			principal.light_energy = 0.22
			recorte.light_color = Color(0.7, 0.8, 1.0)
			recorte.light_energy = 0.25
			ambiente.background_energy_multiplier = 0.06
			ambiente.background_color = Color("#0E1822")

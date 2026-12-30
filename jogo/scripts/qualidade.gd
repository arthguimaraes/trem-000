class_name Qualidade
## Um SubViewport não herda o antisserrilhado nem as sombras da tela. Isto copia tudo, para nenhuma imagem sair com outra qualidade.

const COPIADAS: Array[StringName] = [
	&"msaa_3d", &"screen_space_aa", &"use_taa", &"use_debanding", &"anisotropic_filtering_level", &"mesh_lod_threshold",
	&"positional_shadow_atlas_size", &"positional_shadow_atlas_quad_0", &"positional_shadow_atlas_quad_1",
	&"positional_shadow_atlas_quad_2", &"positional_shadow_atlas_quad_3",
]


static func igualar(tela: Viewport, origem: Viewport) -> void:
	for nome: StringName in COPIADAS:
		tela.set(nome, origem.get(nome))

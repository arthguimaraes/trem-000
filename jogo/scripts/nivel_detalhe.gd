class_name NivelDetalhe
extends Node3D
## Troca cada malha da peça pela de mesmo nome em <peça>_longe.glb, sem os chanfros que já não ocupam um pixel (seção 7.10).
## Quem põe este script na peça é ferramentas/importar_modelo.gd.

const TROCA: float = 1.0  # metros, da câmera ao centro da malha
const FOLGA: float = 0.05  # sem ela, o balanço do trem a 1 m faria a peça trocar sem parar

static var ligado: bool = true  # as folhas de contato desligam: mostram sempre a peça aprovada


func _ready() -> void:
	if not ligado:
		return
	var longe: Node = (load(get_meta("longe")) as PackedScene).instantiate()
	for molde: Node in longe.find_children("*", "MeshInstance3D", true, false):
		var perto: MeshInstance3D = get_node(longe.get_path_to(molde))
		var par: MeshInstance3D = MeshInstance3D.new()
		par.name = perto.name + "_longe"
		par.mesh = (molde as MeshInstance3D).mesh
		par.layers = perto.layers
		# A sombra ignora a troca por distância: a peça aprovada continua fazendo a dela, mesmo fora da vista.
		par.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		par.visibility_range_begin = TROCA
		par.visibility_range_begin_margin = FOLGA
		perto.add_child(par)
		# A de perto aparece quando a de longe some. Com um limite para cada uma, quem começasse dentro da folga não veria nenhuma.
		# Vai direto ao servidor porque `visibility_parent` passa para os filhos, e a de longe é filha da de perto.
		var ligar: Callable = RenderingServer.instance_set_visibility_parent.bind(perto.get_instance(), par.get_instance())
		ligar.call()
		perto.tree_entered.connect(ligar)  # a Godot desfaz o vínculo quando a peça muda de lugar na árvore
	longe.free()

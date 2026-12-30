shader_type spatial;
// Vidro com refração. O peso B do vértice diz quanto a luz de dentro se espalha nele.
// O alfa separa os dois vidros: 1 = canelado, que espalha a luz; 0 = liso, de janela.

uniform vec3 cor : source_color = vec3(0.72);
uniform float metalico : hint_range(0.0, 1.0, 1.0) = 0.0;
uniform float rugosidade : hint_range(0.0, 1.0) = 0.05;
uniform float refracao = 0.012;
uniform float leitoso = 0.25;
uniform sampler2D manchas : repeat_enable, filter_linear_mipmap_anisotropic, hint_default_black;
uniform sampler2D riscos : repeat_enable, filter_linear_mipmap_anisotropic, hint_default_black;
uniform vec3 cor_emissao : source_color = vec3(0.902, 0.635, 0.29);
// Vem de scripts/espelho.gd, em luz linear.
uniform sampler2D reflexo : repeat_disable, filter_linear, hint_default_black;
uniform sampler2D tela : hint_screen_texture, repeat_disable, filter_linear_mipmap;

// Mesmos índices de trem.gdshader: uma peça pode ter os dois materiais.
instance uniform float energia : instance_index(3) = 0.0;
instance uniform float desgaste_geral : hint_range(0.0, 2.0), instance_index(0) = 1.0;
// Largura e altura do vidro com reflexo planar, em metros. Zero desliga.
instance uniform vec2 planar : instance_index(4) = vec2(0.0);

varying vec2 lugar;

void vertex() {
	lugar = VERTEX.xy;
}

void fragment() {
	vec4 peso = clamp(COLOR, 0.0, 1.0);  // veja trem.gdshader
	float fosco = leitoso * peso.a;
	float mancha = texture(manchas, UV / 0.16).r;
	float risco = texture(riscos, UV / 0.30).r;
	float sujo = (1.0 - peso.g) * 0.5 + mancha * 0.35;
	float rasante = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);

	vec2 desvio = NORMAL.xy * refracao / max(-VERTEX.z, 0.05) * vec2(PROJECTION_MATRIX[0][0], -PROJECTION_MATRIX[1][1]);
	vec3 atras = textureLod(tela, SCREEN_UV - desvio, peso.a * (1.0 + mancha * 2.0) + fosco * 4.0).rgb;
	vec3 tinta = mix(vec3(1.0), cor, 0.35 * peso.a + rasante * 0.5);

	ALBEDO = cor * (0.04 + 0.12 * fosco + 0.10 * sujo * desgaste_geral);
	METALLIC = metalico;
	// Nas caneluras o reflexo se espalha, para não brilhar mais que a lâmpada.
	float dobra = clamp(length(fwidth(NORMAL)) * 3.0, 0.0, 0.5);
	ROUGHNESS = clamp(rugosidade * mix(0.3, 1.0, peso.a) + mancha * 0.12 + risco * 0.2 + dobra, 0.03, 1.0);
	SPECULAR = 0.35;
	EMISSION = atras * tinta * (1.0 - rasante * 0.6) * (1.0 - fosco * 0.5) + cor_emissao * energia * peso.b * fosco;
	if (planar.x > 0.0) {
		// Janela de trem tem vidro duplo, com quatro faces que refletem: 14% de frente, quase tudo de raspão.
		float uma = 0.04 + 0.96 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 5.0);
		float quanto = 4.0 * uma / (1.0 + 3.0 * uma);
		// De raspão, um pixel da tela cobre vários da imagem refletida: a média de quatro evita o serrilhado.
		vec2 onde = 0.5 - lugar / planar;
		vec2 dx = dFdx(onde), dy = dFdy(onde);
		vec3 refletido = 0.25 * (texture(reflexo, onde + dx * 0.125 + dy * 0.375).rgb + texture(reflexo, onde - dx * 0.125 - dy * 0.375).rgb
				+ texture(reflexo, onde + dx * 0.375 - dy * 0.125).rgb + texture(reflexo, onde - dx * 0.375 + dy * 0.125).rgb);
		EMISSION = EMISSION * (1.0 - quanto) + refletido * quanto;
		ALBEDO *= 0.3;  // à noite, a poeira do vidro não pode clarear por cima do reflexo
		SPECULAR = 0.0;  // a sonda e as luzes já estão na imagem refletida
	}
}

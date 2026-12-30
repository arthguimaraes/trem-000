shader_type spatial;
// Shader dos onze materiais opacos da seção 6.4. Cada .tres muda só os parâmetros.
// Pesos na cor do vértice, gravados por arte/kit.py: R = desgaste, G = abertura, B = emissão,
// alfa = segunda cor (1 = cor de base, 0 = letra ou friso pintado).
// O UV vem em metros.

group_uniforms base;
uniform vec3 cor : source_color = vec3(0.5);
uniform vec3 cor_pintada : source_color = vec3(0.1216, 0.2275, 0.1882);  // verde-garrafa da companhia
uniform float metalico : hint_range(0.0, 1.0, 1.0) = 0.0;
uniform float rugosidade : hint_range(0.0, 1.0) = 0.5;
uniform float tamanho_textura = 1.0;
uniform sampler2D mapa_cor : source_color, repeat_enable, filter_linear_mipmap_anisotropic, hint_default_white;
uniform float contraste_cor = 1.0;
uniform float matiz = 1.0;  // quanto a cor da foto conta, além do claro-escuro
uniform sampler2D mapa_rugosidade : repeat_enable, filter_linear_mipmap_anisotropic, hint_default_white;
uniform float variacao_rugosidade = 1.0;
uniform sampler2D mapa_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float forca_normal = 1.0;
uniform float anisotropia = 0.0;
uniform float veludo = 0.0;
uniform float passo_canelura = 0.0;

group_uniforms verniz;
uniform float verniz : hint_range(0.0, 1.0) = 0.0;
uniform float verniz_rugosidade : hint_range(0.0, 1.0) = 0.05;

group_uniforms uso;
uniform sampler2D manchas : repeat_enable, filter_linear_mipmap_anisotropic, hint_default_black;
uniform sampler2D riscos : repeat_enable, filter_linear_mipmap_anisotropic, hint_default_black;
uniform float tamanho_manchas = 0.16;  // uma digital real tem cerca de 2 cm
uniform float forca_manchas = 0.1;
uniform float forca_riscos = 0.2;
uniform float rugosidade_gasta : hint_range(0.0, 1.0) = 0.6;
uniform vec3 cor_exposta : source_color = vec3(0.5);
uniform float metalico_exposto : hint_range(0.0, 1.0, 1.0) = 0.0;
uniform float limite_exposto = 0.8;
uniform float desgaste_no_veio = 1.0;  // menor que 1 alonga o desgaste no sentido V
uniform float sujeira = 0.5;

group_uniforms luz;
uniform vec3 cor_emissao : source_color = vec3(0.902, 0.635, 0.29);

// Variações por peça, sem criar material novo.
instance uniform float desgaste_geral : hint_range(0.0, 2.0), instance_index(0) = 1.0;
instance uniform float umidade : hint_range(0.0, 1.0), instance_index(1) = 0.0;
instance uniform float variacao : hint_range(0.0, 1.0), instance_index(2) = 0.0;
instance uniform float energia : instance_index(3) = 0.0;

void fragment() {
	// Com MSAA, um pixel coberto só em parte lê o peso extrapolado para fora do triângulo.
	vec4 peso = clamp(COLOR, 0.0, 1.0);
	vec2 uv = UV / tamanho_textura + variacao * vec2(7.31, 3.17);

	// A média do mapa vem do menor mipmap. Dividir por ela deixa a cor da paleta como média exata.
	vec3 media = max(textureLod(mapa_cor, vec2(0.5), 20.0).rgb, vec3(0.001));
	vec3 foto = texture(mapa_cor, uv).rgb / media;
	foto = mix(vec3(dot(foto, vec3(0.3, 0.55, 0.15))), foto, matiz);
	vec3 base = mix(cor_pintada, cor, step(0.5, peso.a)) * mix(vec3(1.0), foto, contraste_cor);
	base *= 1.0 + (variacao - 0.5) * 0.12 * step(0.001, variacao);
	float rug = rugosidade + (texture(mapa_rugosidade, uv).r - textureLod(mapa_rugosidade, vec2(0.5), 20.0).r) * variacao_rugosidade;

	float mancha = texture(manchas, UV / tamanho_manchas + variacao).r;
	float risco = texture(riscos, UV / 0.30 + variacao).r;
	rug += mancha * forca_manchas + risco * forca_riscos;

	// O desgaste entra primeiro onde a superfície já é irregular, e não em degradê liso.
	float contato = peso.r * desgaste_geral;
	float gasto = smoothstep(0.25, 0.75, contato + (mancha - 0.25) * 0.5) * step(0.01, contato);
	float lasca = texture(manchas, UV * vec2(1.0, desgaste_no_veio) / tamanho_manchas).r;
	float exposto = smoothstep(limite_exposto - 0.04, limite_exposto + 0.04, contato + (lasca - 0.25) * 0.35 + (risco - 0.1) * 0.5 * desgaste_no_veio) * step(0.01, contato);
	rug = mix(rug, rugosidade_gasta + mancha * 0.15 + risco * 0.35, gasto);
	base *= 1.0 - gasto * mancha * 0.3;
	base = mix(base, cor_exposta * mix(vec3(1.0), foto, contraste_cor * 0.6), exposto);
	float metal = exposto > 0.5 ? metalico_exposto : metalico;

	float fresta = 1.0 - smoothstep(0.15, 0.75, peso.g);
	float sujo = fresta * sujeira * (0.6 + mancha);
	base *= 1.0 - 0.7 * clamp(sujo, 0.0, 1.0);
	rug = mix(rug, 0.8, clamp(sujo, 0.0, 1.0) * 0.6);

	float canal = 0.0;
	if (passo_canelura > 0.0) {
		float fase = fract(UV.x / passo_canelura);
		float nitidez = 1.0 - smoothstep(0.15, 0.5, fwidth(UV.x / passo_canelura));
		canal = smoothstep(0.34, 0.42, fase) * (1.0 - smoothstep(0.58, 0.66, fase)) * nitidez;
		base *= 1.0 - 0.55 * canal;
	}

	base *= mix(1.0, 0.55, umidade * (1.0 - metalico));
	rug = mix(rug, 0.05, umidade * 0.9);

	// Um chanfro de 1 mm ocupa menos de um pixel: sem isto, o reflexo dele vira uma linha branca.
	float dobra = clamp(length(fwidth(NORMAL)) * 3.0, 0.0, 1.0);
	rug = max(rug, dobra * 0.6);
	float aberto = smoothstep(0.1, 0.6, peso.g);

	ALBEDO = base;
	SPECULAR = 0.5 * aberto * (1.0 - 0.5 * verniz);
	METALLIC = metal;
	ROUGHNESS = clamp(rug, 0.03, 1.0);
	NORMAL_MAP = texture(mapa_normal, uv).rgb;
	NORMAL_MAP_DEPTH = forca_normal * (1.0 - umidade * 0.7);
	AO = mix(1.0, peso.g, 0.8) * (1.0 - 0.5 * canal);
	ANISOTROPY = anisotropia;
	CLEARCOAT = verniz * aberto * (1.0 - dobra) * (1.0 - gasto * 0.85) * (1.0 - exposto);
	CLEARCOAT_ROUGHNESS = clamp(verniz_rugosidade + mancha * forca_manchas + risco * forca_riscos + gasto * 0.3 + dobra * 0.6, 0.02, 1.0);
	RIM = veludo;
	RIM_TINT = 0.6;
	EMISSION = cor_emissao * energia * peso.b;
}

shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled, fog_disabled;
// The drawn grid. Tiles, stains, cracks and squares are ink and wash; shade is pen hatching that only shows where it is dark.
uniform sampler2D tiles : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D stone : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D crackle : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float paving = 0.0;
uniform sampler2D hatch : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D squares : filter_nearest, repeat_disable;     // one dot per square: colour of the wash, how strong
uniform vec2 cells = vec2(11.0, 8.0);
uniform float grid = 1.0;          // 1 = tiles, 0 = plain rough stone
uniform vec3 ink_col : source_color = vec3(.018,.016,.018);
uniform vec3 paper : source_color = vec3(.93,.92,.885);
uniform vec3 stain : source_color = vec3(.80,.66,.50);
uniform vec3 crack_col : source_color = vec3(.55,.05,.09);
uniform vec3 shadow_col : source_color = vec3(.60,.60,.63);
uniform vec3 side_col : source_color = vec3(.80,.78,.76);
uniform float colour = 1.0;
uniform float red = 0.0;
uniform float inverse = 0.0;
varying vec3 wp; varying vec3 wn; varying vec3 op; varying float lineink; 
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; op = VERTEX; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); }
vec2 suv() { vec3 n = abs(wn); return n.y > .75 ? wp.xz : (n.x > n.z ? wp.zy : wp.xy); }
void fragment() {
	vec3 c = paper; lineink = 0.0; ROUGHNESS = 1.0;
	if (grid > .5 && wn.y > .75) {
		vec2 q = op.xz + cells * .5; vec2 cell = clamp(floor(q), vec2(0.0), cells - 1.0); vec2 f = clamp(q - cell, vec2(0.0), vec2(1.0)); float h = h2(cell + 3.7); float k = floor(h * 16.0); float r = floor(h2(cell + 9.1) * 4.0);
		vec2 g = f - .5; vec2 gx = dFdx(q); vec2 gy = dFdy(q);
		for (int i = 0; i < int(r); i++) { g = vec2(-g.y, g.x); gx = vec2(-gx.y, gx.x); gy = vec2(-gy.y, gy.x); }
		g = clamp(g + .5, vec2(.004), vec2(.996)); vec4 t = textureGrad(tiles, (vec2(mod(k, 4.0), floor(k / 4.0)) + g) * .25, gx * .25, gy * .25);
		float w = texture(stone, wp.xz * .21).a; c = mix(c, c * stain, t.g * colour); float ej = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y)); float w2 = texture(stone, wp.zx * .37 + .31).a; float rj = max(t.b, smoothstep(.0, .022, (w2 - .47) * .42 - ej) * (.75 + .25 * smoothstep(.02, .0, abs((w2 - .47) * .42 - ej - .012)))); c = mix(c, c * mix(crack_col, vec3(1.0), .10), rj * red * smoothstep(.30, .52, w)); lineink = t.r;
		// coloured squares: a flat wash with a dry edge, and one loose line round the whole patch
		vec4 s = texelFetch(squares, ivec2(cell), 0); vec2 e = min(f, 1.0 - f); float wob = (w - .5) * .05; 
		if (s.a > 0.0) {
			float in_ = smoothstep(.030, .045, min(e.x, e.y) + wob * .6); float pool = .72 + .5 * smoothstep(.45, .7, w) + .35 * smoothstep(.13, .05, min(e.x, e.y)); c *= mix(vec3(1.0), pow(s.rgb, vec3(pool)), in_ * s.a);
			float l = 0.0; vec4 n; ivec2 o = ivec2(cell);
			n = o.x > 0 ? texelFetch(squares, o + ivec2(-1, 0), 0) : vec4(0.0); if (distance(n, s) > .1) l = max(l, smoothstep(.030, .018, abs(f.x - .045 + wob * .5)));
			n = o.x < int(cells.x) - 1 ? texelFetch(squares, o + ivec2(1, 0), 0) : vec4(0.0); if (distance(n, s) > .1) l = max(l, smoothstep(.030, .018, abs(1.0 - f.x - .045 - wob * .5)));
			n = o.y > 0 ? texelFetch(squares, o + ivec2(0, -1), 0) : vec4(0.0); if (distance(n, s) > .1) l = max(l, smoothstep(.030, .018, abs(f.y - .045 + wob * .5)));
			n = o.y < int(cells.y) - 1 ? texelFetch(squares, o + ivec2(0, 1), 0) : vec4(0.0); if (distance(n, s) > .1) l = max(l, smoothstep(.030, .018, abs(1.0 - f.y - .045 - wob * .5)));
			c = mix(c, pow(s.rgb, vec3(2.6)), l * s.a);
		}
	} else if (paving > .5 && wn.y > .75) {
		vec4 t = texture(crackle, op.xz * .46 + .5); c = mix(c, c * stain, t.g * .7 * colour); c = mix(c, c * mix(crack_col, vec3(1.0), .1), t.b * red); lineink = t.r;
	} else {
		vec4 t = texture(stone, suv() * .42); c = mix(c, c * stain, smoothstep(.56, .60, t.a) * .45 * colour); float lo = smoothstep(.16, .10, op.y + (t.a - .5) * .5) * step(.0, op.y + .02); c = mix(c, c * mix(crack_col, vec3(1.0), .2), red * lo * .8); lineink = smoothstep(.25, .75, t.b);
		if (wn.y < .75) c *= side_col;
	}
	ALBEDO = c;
}
void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec2 u = suv(); bool top = wn.y > .75; float nl = dot(NORMAL, LIGHT); float D; vec4 t;
		if (top) { t = texture(hatch, u * .62); D = .04 + (1.0 - ATTENUATION) * .62; }
		else { t = texture(stone, u * .62); D = .36 + (1.0 - smoothstep(-.3, 1.0, nl) * mix(.25, 1.0, ATTENUATION)) * .50; }
		vec2 th = t.rg * 1.25; vec2 aa = clamp(fwidth(th - D) * .75, vec2(.012), vec2(.45)); vec2 i = smoothstep(-aa, aa, vec2(D) - th); float ink = max(max(i.x, i.y * .9), lineink);
		vec3 col = ALBEDO * mix(vec3(1.0), shadow_col, top ? (1.0 - ATTENUATION) : smoothstep(.45, .9, D) * .6);
		col = mix(col, ink_col, ink); DIFFUSE_LIGHT += col / max(ALBEDO, vec3(.001)) * LIGHT_COLOR / 3.14159;
	}
}

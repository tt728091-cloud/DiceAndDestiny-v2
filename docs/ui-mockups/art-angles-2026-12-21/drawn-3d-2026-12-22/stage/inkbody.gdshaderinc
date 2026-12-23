// A drawing on a model. One small texture holds, for every spot, HOW DARK it must get before the pen marks it.
uniform sampler2D ink_tex : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D map_tex : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D palette : source_color, filter_linear, repeat_disable;   // 32 columns = parts of the body, 16 rows = from one end of the part to the other
uniform vec3 ink_col : source_color = vec3(.018,.016,.018);
uniform vec3 paper : source_color = vec3(.93,.92,.885);
uniform vec3 shade_col : source_color = vec3(.76,.76,.78);
uniform vec3 blood_col : source_color = vec3(.70,.02,.05);
uniform float colour = 0.0;      // 0 = bare white, 1 = fully painted
uniform float blood = 0.0;       // how far it has run
uniform float glow = 0.0;
uniform vec3 glow_col : source_color = vec3(.45,1.,.35);
uniform float pen = .12;        // how much pen there is even in full light
uniform float gain = 1.15;       // how strongly the carved shape asks for ink
uniform float dark = 1.0;        // how heavy the pen is
uniform float boil = 0.0;        // tiny shake of the hand
uniform float t12 = 0.0;
uniform float flash = 0.0;
uniform float inverse = 0.0;
varying flat float part;
varying vec3 wpos;
varying vec4 paint;      // rgb = wash colour, a = how much
varying float tone;
void vertex() {
	part = UV2.x;
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
vec3 blend_wash(vec3 base, vec3 pig, float k) { return base * mix(vec3(1.0), pig, k); }
void fragment() {
	vec4 m = texture(map_tex, UV);
#ifdef SHEET
	ALPHA = m.a; ALPHA_SCISSOR_THRESHOLD = 0.40;
	if (!FRONT_FACING) { NORMAL = NORMAL; }
#endif
	vec4 p = texture(palette, vec2(part, clamp(m.g, .03, .97)));
	// watercolour: thick where it pooled, thin where it ran, a darker rim where it dried
	float w = m.r; float pool = mix(.42, 1.30, smoothstep(.25, .78, w)) + smoothstep(.05, .0, abs(w - .47)) * .28 + smoothstep(.04, .0, abs(w - .66)) * .22;
	vec3 c = paper * pow(max(p.rgb, vec3(.012)), vec3(colour * p.a * pool));
	// blood: thin and bright at the running edge with a dark dried rim, thick and near black where it started
	float bd = blood - m.b; float b = smoothstep(.0, .02, bd); float deep = clamp(bd * 1.9 + (w - .5) * .9, 0.0, 1.0); float rim = smoothstep(.055, .02, bd) * b; vec3 bc = mix(pow(blood_col, vec3(.55)) * paper, blood_col, smoothstep(.02, .42, deep)); bc = mix(bc, blood_col * vec3(.30, .12, .16), smoothstep(.55, 1.0, deep)); bc = mix(bc, blood_col * .55, rim * .8); c = mix(c, bc * mix(vec3(1.0), c, .35), b * .96);
	ALBEDO = c; ROUGHNESS = 1.0; paint = vec4(c, b);
	EMISSION = vec3(0.0);
	if (glow > 0.0 && abs(part * 32.0 - 10.5) < .4) { float i = texture(ink_tex, UV).b; EMISSION = glow_col * glow * (1.0 - smoothstep(.3, .7, i)) * mix(.55, 1.0, smoothstep(.75, .3, m.g)); }
	EMISSION += vec3(flash);
}
void light() {
	vec4 t = texture(ink_tex, UV + boil * vec2(sin(t12 * 91.7 + UV.y * 90.0), cos(t12 * 57.3 + UV.x * 90.0)) * .00035);
	float nl = dot(NORMAL, LIGHT);
#ifdef SHEET
	nl = nl * .78 + .20;
#endif
	if (LIGHT_IS_DIRECTIONAL) {
		float lit = smoothstep(-.30, 1.0, nl) * mix(.18, 1.0, ATTENUATION);
		float a = (t.a - .5); float D = clamp((1.0 - lit) * (.82 - pen) + pen + a * gain, 0.0, .90 + max(a - .22, 0.0) * 1.6) * dark;
		vec2 th = t.rg * 1.25; vec2 aa = clamp(fwidth(th - D) * .75, vec2(.012), vec2(.45));
		vec2 i2 = smoothstep(-aa, aa, vec2(D) - th);
		float ink = max(max(i2.x, i2.y), smoothstep(.35, .65, t.b)); float ad = clamp(fwidth(D), .004, .2); ink = max(ink, smoothstep(-ad, ad, D - .955));
		vec3 col = ALBEDO * mix(vec3(1.0), shade_col, smoothstep(.38, .90, D));
		col = mix(col, ink_col, ink);
		DIFFUSE_LIGHT += col / max(ALBEDO, vec3(.001)) * LIGHT_COLOR / 3.14159;
	} else {
		float g = smoothstep(.05, .5, ATTENUATION * (nl * .6 + .4)) ; float ink = max(step(t.r * 1.25, .55), smoothstep(.35, .65, t.b)); DIFFUSE_LIGHT += LIGHT_COLOR * g * (1.0 - ink * .9);
	}
}

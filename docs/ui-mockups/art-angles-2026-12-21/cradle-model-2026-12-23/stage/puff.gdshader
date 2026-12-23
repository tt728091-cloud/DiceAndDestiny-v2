shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// a small billow the way a pen draws one: round lobes, black inside, white strokes thick where the light falls. dots 1: loose grains instead.
// INSTANCE_CUSTOM: age 0..1, seed, turn, strength
uniform float col = 0.0; uniform float cut = -1.0; uniform vec3 tone : source_color = vec3(.55, .60, .42); uniform float dots = 0.0; uniform float wet = 0.0; uniform float line = .0095;
varying flat vec4 c_; varying flat float s_; float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void vertex() { c_ = INSTANCE_CUSTOM; vec3 c = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0)).xyz;
	if (wet > .5) { // a drop lies along the way it flies
		vec2 d = (VIEW_MATRIX * vec4(MODEL_MATRIX[0].xyz, 0.0)).xy; s_ = length(MODEL_MATRIX[1].xyz); float l = max(length(d), s_ * 1.15); d = normalize(d + vec2(1e-5, 0.0)); c.xy += d * (UV.x * 2.0 - 1.0) * l + vec2(-d.y, d.x) * (UV.y * 2.0 - 1.0) * s_; POSITION = PROJECTION_MATRIX * vec4(c, 1.0); }
	else { s_ = length(MODEL_MATRIX[0].xyz); POSITION = PROJECTION_MATRIX * vec4(c + vec3((UV - .5) * 2.0 * s_, 0.0), 1.0); } }
void fragment() {
	if (c_.w < .01) discard; vec2 p = (UV - .5) * 2.0; float sd = floor(c_.y * 977.0); float age = c_.x; float lum = 0.0;
	if (dots > .5) { vec2 g = p * 8.0 + sd; vec2 q = fract(g) - .5; float k = h(floor(g)); if (length(q + (vec2(h(floor(g) + 5.1), h(floor(g) + 7.7)) - .5) * .72) > .14 * k * k + .035 || h(floor(g) + 3.3) < .50 + .5 * age || length(p) > .95) discard; lum = .55 + .45 * k; }
	else if (wet > .5) { // thrown water: a round head, a tail that thins and breaks up, a bright edge and a dark middle
		float t = UV.x; float bend = (n2(vec2(t * 3.0, sd)) - .5) * .7 * (1.0 - t); float hw = t > .80 ? sqrt(max(0.0, 1.0 - pow((t - .80) / .20, 2.0))) : pow(t / .80, 1.35) * .98 + .02; hw *= .82 + .30 * n2(vec2(t * 7.0, sd + 5.0));
		float e = abs(p.y - bend) / max(hw, .01) ; if (e > 1.0 || (t < .55 && n2(vec2(t * 16.0, sd + 9.0)) < .25 + .55 * age)) discard; float k = hw * s_; float wd = clamp(.0035 / max(k, .001), .10, 1.0);
		lum = k < .013 ? .34 + .58 * h(vec2(sd, 3.0)) : max(step(1.0 - wd * (p.y > bend ? 1.3 : .7), e), step(abs((p.y - bend) / hw - .42), .13) * step(.35, t) * step(t, .86)); }
	else {
		p += (vec2(n2(p * 2.6 + sd), n2(p * 2.6 + sd + 31.0)) - .5) * .34 + (vec2(n2(p * 9.0 + sd), n2(p * 9.0 + sd + 17.0)) - .5) * .10; vec2 q = vec2(9.0); float rk = 1.0; float id = -1.0;
		for (int i = 0; i < 9; i++) { float f = float(i); float a = c_.z + f * 2.39996 + h(vec2(sd, f)) * .9; float d = i == 8 ? .10 : .40 + .16 * h(vec2(f, sd)); float r = (i == 8 ? .46 : .20 + .26 * h(vec2(f + 9.0, sd))) * (1.0 - .35 * age * h(vec2(f, sd + 4.0))); vec2 l = (p - d * vec2(cos(a), sin(a))) / r; if (dot(l, l) < 1.0) { q = l; rk = r; id = f; } }
		if (id < 0.0) discard; float z = sqrt(max(0.0, 1.0 - dot(q, q))); float big = clamp(dot(p, normalize(vec2(-.55, .62))) * .5 + .62, 0.0, 1.0); float sh = clamp(dot(vec3(q, z), normalize(vec3(-.55, .62, .56))), 0.0, 1.0) * mix(.55, 1.15, big);
		float rough = n2(p * 7.0 + sd) * .6 + n2(p * 19.0 + sd) * .4; float open = smoothstep(.22, 1.0, age); if (rough < open * 1.05 - .05) discard; // it frays and opens
		float w = rk * s_; float ph = (q.y * .82 - q.x * .40 + .34 * (q.x + .5 * q.y) * (q.x + .5 * q.y) + .22 * n2(q * 2.4 + id)) * w / line; float tri = abs(fract(ph) - .5) * 2.0; float aa = clamp(fwidth(ph) * 1.6, .02, 1.0);
		float th = clamp(sh * sh * 1.05 - .06 + .55 * (rough - .5), 0.0, .92) * (1.0 - .45 * age); lum = smoothstep(th + aa * .5, th - aa * .5, tri) * step(.001, th); float rim = 1.0 - smoothstep(.0, .008 / w, (1.0 - length(q))); lum = max(lum, rim * smoothstep(.12, .55, sh) * step(.42, rough)); lum *= .72 + .28 * sh;
		if (age > .45 && lum < .10) discard;
	}
	lum *= smoothstep(1.0, .80, age); vec3 w_ = vec3(.90, .90, .86) * pow(lum, 1.6) + .0025; vec3 g = tone * (.40 + .85 * lum) * pow(lum, 1.35) + .0025; ALBEDO = (cut >= 0.0 && SCREEN_UV.x > cut) ? w_ : mix(w_, g, col);
}

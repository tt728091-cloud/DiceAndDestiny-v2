shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D col : source_color, repeat_enable, filter_linear_mipmap_anisotropic; uniform sampler2D nrm : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic; uniform float gain = 1.0; uniform float flood = .5; uniform float rough = .6; uniform vec4 pool = vec4(0.0, 0.0, 0.0, 0.0); // x z radius glow
uniform vec4 rings[8]; uniform float now = 0.0; uniform float vcol = 1.0; uniform float spec = .5;
varying vec3 wp;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * n2(p); p = p * 2.07 + 3.7; a *= .5; } return s; }
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float wave(vec2 p){ float s = .06 * sin(p.x * 9.0 + p.y * 4.0 + now * 1.4) + .06 * sin(p.x * -5.0 + p.y * 10.0 - now * 1.1);
	for (int i = 0; i < 8; i++){ float t = now - rings[i].z; if (rings[i].w <= 0.0 || t < 0.0 || t > 4.0) continue; float r = length(p - rings[i].xy); float f = t * 1.15; s += rings[i].w * sin((r - f) * 24.0) * exp(-pow((r - f) * 3.2, 2.0)) * exp(-t * 1.0) * 1.6; } return s; }
void fragment(){
	vec3 c = texture(col, UV).rgb * mix(vec3(1.0), COLOR.rgb, vcol); vec3 n = texture(nrm, UV).xyz * 2.0 - 1.0; n.z = sqrt(max(0.0, 1.0 - dot(n.xy, n.xy))); vec2 p = wp.xz;
	float f = fb(p * .85 + 4.0) + .10 * (fb(p * 6.0) - .5) - n.x * .02; float w = smoothstep(.62 - flood * .34, .70 - flood * .34, f); float up = step(.5, normalize(cross(dFdy(wp), dFdx(wp))).y * -1.0 + 1.0);
	float d = length(p - pool.xy); float edge = pool.z * (1.0 + .16 * (fb(p * 3.0 + now * .15) - .5)); float po = pool.z > 0.0 ? smoothstep(edge, edge - .16, d) : 0.0; float damp_ = smoothstep(.40 - flood * .34, .70 - flood * .34, f); w = max(w, po);
	float e = .012; float a = wave(p), b = wave(p + vec2(e, 0)), g = wave(p + vec2(0, e)); vec2 gr = vec2(b - a, g - a) / e * .035;
	c *= gain * mix(1.0, .55, max(damp_, w)); c = mix(c, vec3(.0025, .005, .005), w * .72); c = mix(c, vec3(.0008, .0018, .0016), po);
	n = normalize(mix(vec3(n.xy, n.z), vec3(-gr.x, gr.y, 1.0), w * .96)); ALBEDO = c; ROUGHNESS = mix(mix(rough, rough * .55, damp_), .045, w); SPECULAR = spec; NORMAL_MAP = n * .5 + .5; NORMAL_MAP_DEPTH = 1.0;
	EMISSION = vec3(.10, .85, .22) * pool.w * po * smoothstep(edge, 0.0, d) * .10;
}

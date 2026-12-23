shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix, fog_disabled;
// a slow bank of mist lying on the water
uniform float now = 0.0; uniform float seed = 0.0; uniform float strength = .4; uniform vec3 tint = vec3(.012, .024, .022); uniform sampler2D depth_tex : hint_depth_texture;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * n2(p); p = p * 2.07 + 3.7; a *= .5; } return s; }
void fragment(){
	vec2 p = vec2(UV.x * 7.0, UV.y * 2.2); float n = fb(p + vec2(now * .045 + seed * 13.0, seed * 5.0 - now * .02) + .8 * fb(p * 1.6 - now * .03)); float v = 1.0 - UV.y; float a = smoothstep(1.0, .05, v + (n - .5) * .9) * smoothstep(.0, .12, UV.x) * smoothstep(1.0, .88, UV.x) * smoothstep(.22, .75, n);
	float dz = textureLod(depth_tex, SCREEN_UV, 0.0).r; vec4 w = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0); float soft = clamp((VERTEX.z - w.z / w.w) * .8, 0.0, 1.0); ALBEDO = tint * (.6 + n); ALPHA = clamp(a * strength * soft, 0.0, 1.0);
}

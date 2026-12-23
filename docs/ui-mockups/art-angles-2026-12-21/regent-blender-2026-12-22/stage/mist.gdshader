shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;
// soft spray and drifting mist
uniform vec3 tint : source_color = vec3(.30, .46, .43); uniform float strength = .3; varying float fade; varying float sd; uniform sampler2D depth_tex : hint_depth_texture;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * n2(p); p = p * 2.07 + 3.7; a *= .5; } return s; }
void vertex(){ float sc = length(MODEL_MATRIX[1].xyz); sd = fract(MODEL_MATRIX[3].x * 7.3 + INSTANCE_CUSTOM.x * 91.7); MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * sc, INV_VIEW_MATRIX[1] * sc, INV_VIEW_MATRIX[2] * sc, MODEL_MATRIX[3]); fade = COLOR.a; }
void fragment(){
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float n = fb(p * 1.9 + sd * 40.0); float a = smoothstep(1.0, .1, r + (n - .5) * .9) * smoothstep(.25, .7, n); float dz = textureLod(depth_tex, SCREEN_UV, 0.0).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0); float soft = clamp((VERTEX.z - v.z / v.w) * 2.5, 0.0, 1.0); ALBEDO = tint; ALPHA = a * strength * fade * soft;
}

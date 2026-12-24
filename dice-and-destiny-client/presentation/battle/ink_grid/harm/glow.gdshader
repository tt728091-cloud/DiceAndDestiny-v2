shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, depth_test_disabled, blend_mul;
// The light a burning body throws on the floor, the stones and whoever stands near. INSTANCE_CUSTOM: its colour and how strong; the quad only marks where on the picture it can reach.
uniform float col = 0.0; uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
varying flat vec4 how; varying flat vec3 at; varying flat float far;
void vertex() { how = INSTANCE_CUSTOM; at = MODEL_MATRIX[3].xyz; far = length(MODEL_MATRIX[0].xyz) * .5; }
void fragment() {
	float z = texture(depth, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, max(z, .00001), 1.0); vec3 p = (INV_VIEW_MATRIX * vec4(v.xyz / v.w, 1.0)).xyz;
	float d = distance(p, at) / far; float l = how.w * pow(max(0.0, 1.0 - d * d), 2.0) * smoothstep(1.0, .8, length(UV * 2.0 - 1.0)); ALBEDO = vec3(1.0) + mix(vec3(.94, .92, .87) * dot(how.rgb, vec3(.2126, .7152, .0722)) * 1.4, how.rgb, col) * l; ALPHA = 1.0;
}

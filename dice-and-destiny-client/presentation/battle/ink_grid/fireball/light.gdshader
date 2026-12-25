shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never, depth_test_disabled, blend_mul;
// The light in the room, laid over the finished drawing: the hall sinks into the dark and only what the fire reaches comes out of it. Every dot's place in the room is read back from the depth picture. things: whoever and whatever throws a shadow (middle x, z, half width, height).
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform float room = 1.0; uniform vec3 at = vec3(0.0); uniform vec3 tone = vec3(1.0); uniform float power = 0.0; uniform float reach = 2.0; uniform float cast = 0.0; uniform int count = 0; uniform vec4 things[24];
void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }
void fragment() {
	float z = texture(depth, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, max(z, .00001), 1.0); vec3 p = (INV_VIEW_MATRIX * vec4(v.xyz / v.w, 1.0)).xyz;
	vec3 n = normalize(cross(dFdx(p), dFdy(p))); vec3 eye = CAMERA_POSITION_WORLD - p; n *= sign(dot(n, eye)); vec3 way = at - p; float d = length(way); float faces = clamp(dot(n, way / max(d, .001)) * 1.2 + .12, 0.0, 1.0);
	float l = power * faces / pow(1.0 + d * d / (reach * reach), 1.35);
	if (cast > .01 && p.y > .03) for (int i = 0; i < count; i++) {
		vec4 c = things[i]; vec2 a = at.xz - p.xz; float s = clamp(dot(c.xy - p.xz, a) / max(dot(a, a), .0001), 0.0, 1.0); float off = distance(p.xz + a * s, c.xy); float high = mix(p.y, at.y, s);
		float own = smoothstep(c.z * 1.05, c.z * 1.5, distance(p.xz, c.xy)); l *= 1.0 - cast * own * smoothstep(c.z * 1.1, c.z * .7, off) * smoothstep(c.w * 1.05, c.w * .9, high) * smoothstep(.0, .04, s) * smoothstep(1.0, .95, s); }
	ALBEDO = vec3(room) + tone * l; ALPHA = 1.0;
}

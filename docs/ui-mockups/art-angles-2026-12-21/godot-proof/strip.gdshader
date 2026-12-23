shader_type canvas_item;
uniform sampler2D paint; uniform sampler2D bone; uniform sampler2D nz : repeat_enable; uniform float frac = 1.0; uniform vec4 tint : source_color = vec4(1.0);
void fragment() {
	float n = texture(nz, UV * vec2(0.5, 0.06) + 0.2).r; float e = UV.x + (n - 0.5) * 0.16; float k = frac > 0.998 ? 1.0 : smoothstep(-0.004, 0.004, frac - e);
	vec3 b = texture(bone, UV).rgb; vec3 p = texture(paint, UV).rgb * tint.rgb; float lip = smoothstep(0.03, 0.0, abs(frac - e)) * (1.0 - k); COLOR = vec4(mix(b * (1.0 - 0.55 * lip), p, k), 1.0);
}

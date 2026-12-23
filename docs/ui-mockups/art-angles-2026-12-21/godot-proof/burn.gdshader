shader_type canvas_item;
uniform sampler2D nz : repeat_enable; uniform float k = 0.0;
void fragment() { vec4 c = texture(TEXTURE, UV); float n = texture(nz, UV * vec2(0.7, 1.0)).r; float a = smoothstep(k - 0.02, k + 0.02, n + 0.001); vec3 w = vec3(0.86, 0.83, 0.77); float edge = smoothstep(k + 0.09, k + 0.02, n); COLOR = vec4(mix(c.rgb, w, edge * step(0.001, k)), c.a * a); }

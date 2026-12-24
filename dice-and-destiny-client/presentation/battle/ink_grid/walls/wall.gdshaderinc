// The drawn walls round the board: shared by the solid ones (wall.gdshader) and the see-through ones (wall_glass.gdshader).
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic, repeat_disable;   // the sheet of drawn pieces: r pen drawing, g iron
uniform float col = 0.0; uniform float dyed = .85;
uniform float dim = .41;      // the walls stay darker than the board and much darker than the creatures
uniform float bold = .7;
varying vec3 wp;
#include "../kit/weather.gdshaderinc"
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
// light: how much light this side of the stone gets
vec3 wall(vec2 uv, float light) {
	vec4 t = texture(ink, uv); float l = clamp(t.r + (t.r - texture(ink, uv, 2.6).r) * bold, 0.0, 1.0);
	vec3 c = vec3(l); float hy = wp.y;
	if (col > .002) {
		vec3 stone = mix(c, weather(c, wp, 1.0 - smoothstep(.1, 1.5, hy), smoothstep(.5, 2.2, hy) * .8), dyed);   // damp and moss at the foot, streaks where water ran down
		vec3 iron = l * mix(vec3(1.25, .62, .36), vec3(.95, .80, .66), wnoise(wp * 9.0));                          // old iron: rust, with bare metal here and there
		c = mix(c, mix(stone, iron, t.g), col);
	}
	return c * dim * light * (.45 + .55 * smoothstep(0.0, .55, hy)) * mix(1.0, .16, smoothstep(1.7, 4.0, hy));   // hardly any light reaches up there
}

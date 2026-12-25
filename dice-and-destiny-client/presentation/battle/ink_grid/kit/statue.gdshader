shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, alpha_to_coverage_and_one;
// a drawn pillar. Like the creatures' skin; ink_board.gd turns it into a see-through one while somebody stands behind it
#include "statue.gdshaderinc"
void fragment() {
	if (wp.y < -.04) discard;   // wall blocks may be sunk into the floor
	vec4 c = texture(ink, UV); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = .42; ALPHA_ANTIALIASING_EDGE = .3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(ink, 0));
	ALBEDO = stone(c.rgb, UV, SCREEN_UV.x, CAMERA_POSITION_WORLD);
}

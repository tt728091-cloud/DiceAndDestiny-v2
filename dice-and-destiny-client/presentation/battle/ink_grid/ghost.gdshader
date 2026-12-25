shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, fog_disabled, depth_draw_always;
// A pillar somebody stands behind: the same drawing, thin as glass. It is drawn
// twice: first only its distance (shown = 0), so that its own back never shows
// through its front, then its picture. The foot stays solid: the square is
// still taken.
uniform float see = 1.0;      // how much of the shaft is left
uniform float shown = 1.0;    // 0 for the first of the two
#include "kit/statue.gdshaderinc"
#include "fireball/lit.gdshaderinc"
void fragment() {
	vec4 c = texture(ink, UV);
	if (wp.y < -.04 || c.a < .42) discard;
	ALBEDO = in_fire(stone(c.rgb, UV, SCREEN_UV.x, CAMERA_POSITION_WORLD), wp);
	ALPHA = shown * mix(1.0, see, smoothstep(.10, .42, hy));
}

shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, fog_disabled, depth_draw_always;
// A wall the camera stands behind. Like the see-through pillars it is drawn twice: first only its distance (shown = 0), so
// that its far side never shows through its near one, then its picture. What is left of it are its pen lines, thin as breath
// on glass: the dark between them would lie over the whole board like fog.
uniform float see = 1.0;      // how much of the wall is left
uniform float shown = 1.0;    // 0 for the first of the two
#include "wall.gdshaderinc"
#include "../fireball/lit.gdshaderinc"
void fragment() {
	vec3 c = wall(UV, COLOR.r * 2.0, CAMERA_POSITION_WORLD); float line = smoothstep(.10, .60, texture(ink, UV).r) * mix(.16, .05, smoothstep(.2, 2.6, wp.y));
	if (COLOR.g > .5 && texture(ink, UV).b < .4) discard;   // grass and roots (ink_ruins.gd)
	ALBEDO = in_fire(c, wp); ALPHA = shown * mix(line, 1.0, see);
}

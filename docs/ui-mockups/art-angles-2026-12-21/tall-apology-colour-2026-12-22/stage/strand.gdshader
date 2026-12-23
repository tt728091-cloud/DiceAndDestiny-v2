shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// one pen line of hair: a flat ribbon that always faces the viewer and never gets thinner than a pen
#include "sway.gdshaderinc"
uniform float thin = 1.0; uniform float fat = 1.0; uniform float light = 1.0;
varying float bright; varying float wpx; varying float red; varying float fade; varying vec4 pig;
#include "paint.gdshaderinc"
void vertex() {
	vec3 p = VERTEX + sway(VERTEX); vec4 v = MODELVIEW_MATRIX * vec4(p, 1.0); vec3 t = (MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vec3 s = cross(normalize(t + vec3(1e-6)), normalize(v.xyz)); s = normalize(s + vec3(1e-6)); float px = -v.z * 2.0 / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y); px = abs(px);
	float w = UV2.x * fat; float m = max(w, thin * px); wpx = m / px; fade = w / m; v.xyz += s * UV.x * m * .5; v.z += .002;
	POSITION = PROJECTION_MATRIX * v; bright = abs(UV2.y) * light; red = step(UV2.y, 0.0);
	pig = vec4(mix(vec3(.30, .29, .27), vec3(.72, .67, .54), smoothstep(.2, .95, p.y)), max(UV.y, red));
}
void fragment() {
	float e = abs(UV.x); float edge = smoothstep(1.0, .62, e) ; float k = clamp((wpx - 1.6) * .6, 0.0, 1.0);
	float b = bright * mix(1.0, .10 + .90 * edge, k); vec3 warm = mix(vec3(.985, 1.0, .955), vec3(.92, .60, .42), red); vec3 c = b * warm;
	c = mix(c, c * mix(.62, 1.0, fade), 1.0); vec3 dr = pow(clamp(c, 0.0, 1.0), vec3(2.2)); ALBEDO = paint(dr, pig.rgb, pig.a, SCREEN_UV.x) * (1.0 + 1.6 * red * col * (cut < 0.0 ? 1.0 : step(SCREEN_UV.x, cut)));
}

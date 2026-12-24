// What a fire leaves on a body: any body, for every skin includes this (../ink_harm.gd sets it). The surface chars into
// black plates, the cracks between them glow with their heat, and the burning creeps round from the side the fire came
// from. It is worked out from where a spot lies on the body at rest, so that it stays on the skin in every pose, and it
// needs nothing drawn for the single creature.
uniform float harm = 0.0;   // 0: unharmed, and nothing below is worked out
uniform vec4 harm_middle = vec4(0.0, 1.0, 0.0, 1.0);   // the middle of the body and how far it reaches, at rest
uniform vec3 harm_from = vec3(0.0, 0.0, 1.0);   // towards the fire, as seen from the body at rest
uniform float harm_spread = 0.0;   // how far round the burning has come, 0 .. 1
uniform float harm_heat = 0.0;   // its hottest cracks, thousands of kelvin
uniform float harm_char = 0.0;   // how black the burnt part is
uniform vec4 harm_old = vec4(0.0, 0.0, 1.0, 0.0);   // an older burn: its side and how far round it came
uniform float harm_beat = 0.0;
uniform sampler2D harm_sheet : filter_linear_mipmap_anisotropic, repeat_enable;   // R cracks, G the plates in pen, B uneven grain
#define HAS_COL
#include "../fireball/heat.gdshaderinc"
float burnt_side(float side, float spread) { return smoothstep(0.0, .22, side - mix(1.15, -.95, spread)); }
vec3 harmed(vec3 c, vec3 at, vec3 n) {
	if (harm < .001) return c;
	vec3 w = pow(abs(n) + .001, vec3(4.0)); w /= w.x + w.y + w.z; vec3 q = at * .66;
	vec3 s = texture(harm_sheet, q.zy).rgb * w.x + texture(harm_sheet, q.xz + .37).rgb * w.y + texture(harm_sheet, q.xy + .71).rgb * w.z;
	float grain = texture(harm_sheet, q.xy * .45 + q.zz * .29).b; float ragged = (grain - .5) * .9 + (s.b - .5) * .40; vec3 r = (at - harm_middle.xyz) / harm_middle.w;
	float towards = dot(r, harm_from) * .70 + dot(n, harm_from) * .32; float now = burnt_side(towards + ragged, harm_spread) * step(.001, harm_spread);
	float old = burnt_side(dot(r, harm_old.xyz) * .70 + dot(n, harm_old.xyz) * .32 + ragged, harm_old.w) * step(.001, harm_old.w); float light = dot(c, vec3(.2126, .7152, .0722));
	// The drawing stays readable: its own strokes are left as grey ash on black, the plates only darken it.
	vec3 coal = vec3(.0040, .0036, .0034) + vec3(.92, .87, .80) * light * (.13 + .30 * s.g) * (1.0 - .8 * s.r); float dark = max(now * harm_char, old * .70); c = mix(c, coal, dark);
	// It glows in patches, where the wide cracks are; hottest on the side that was struck.
	float patch_ = smoothstep(.41, .70, s.b * .6 + grain * .4 + towards * .18); float crack = smoothstep(.34, .80, s.r) * patch_; float flick = .93 + .07 * sin(harm_beat * 1.7 + grain * 31.0);
	// Burnt out, the widest cracks are left full of pale ash, thin lines on black: that is what shows on a body that was dark before.
	float cold = 1.0 - smoothstep(.9, 1.7, harm_heat); float ashes = max(now * cold, old) * smoothstep(.62, .92, s.r) * smoothstep(.40, .62, s.b * .6 + grain * .4 + towards * .16); c = mix(c, vec3(.33, .31, .285) * (.55 + .45 * grain), ashes * .75);
	float heat = harm_heat * flick * mix(.58, 1.10, smoothstep(-.35, .55, towards)) * mix(.62, 1.08, patch_) * (.55 + .50 * s.r); float brim = now * (1.0 - now) * 4.0;
	vec3 embers = burn(heat) * crack * now + burn(heat * .46) * now * smoothstep(.10, .7, s.r) * patch_ + burn(harm_heat * .58 * flick) * brim * .7 * smoothstep(1.0, 1.8, harm_heat);
	return c + embers * harm;
}

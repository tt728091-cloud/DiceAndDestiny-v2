// What the creatures of the sea leave on a body, in a wound's own shape (KIND, in brine_out.w): SEAR a groove the brine eye's light has
// burnt, its end drawn out where the light was dragged; CRUSH a place that something heavy has burst; COIL welts of a body that was
// wound round this one; TIDE the line up to which a wave stood. They come wet, and as they dry salt grows on them and stays.
// Included by harm.gdshaderinc; ../ink_harm.gd sets it. `at`, `way` and `out` are places and directions on the body at rest.
const int BRINES = 8; const float SEAR = 0.0, CRUSH = 1.0, COIL = 2.0, TIDE = 3.0;
uniform int brines = 0;
uniform vec4 brine_at[BRINES];   // its middle; SEAR, CRUSH: half its length; COIL, TIDE: half its height
uniform vec4 brine_way[BRINES];   // SEAR: the way the light was dragged; COIL: the axis it winds round; TIDE: up; half its width
uniform vec4 brine_out[BRINES];   // out of the body; its kind
uniform vec4 brine_is[BRINES];   // how far it is there 0..1, how wet 0..1, how far the salt has grown 0..1, its luck
uniform vec4 brine_more[BRINES];   // how hot it still is 0..1, how much of its wound is open 0..1, how far it reaches round its middle, how deep into the body
uniform sampler2D salt_sheet : filter_linear_mipmap_anisotropic, repeat_enable;   // R the crystals as drawn, G the order they grow in, B loose grains
vec3 brined(vec3 c, vec3 at, vec4 made, float shine) {
	float flesh = made.x, metal = made.y, cloth = made.z, fair = made.w; float bone = clamp(1.0 - flesh - metal - cloth, 0.0, 1.0);
	vec3 right = dFdx(at), down = dFdy(at); float dot_ = max(length(right), length(down)); vec3 n = cross(right, down); n /= max(length(n), 1e-12); float bare = smoothstep(.45, .12, shine); float close_ = smoothstep(.030, .010, dot_);
	for (int i = 0; i < brines; i++) {
		vec3 d = at - brine_at[i].xyz; float reach = brine_more[i].z; if (dot(d, d) > reach * reach) continue;
		vec3 way = brine_way[i].xyz, out_ = brine_out[i].xyz, over = cross(out_, way); float kind = brine_out[i].w; float deep = dot(d, out_); if (deep < -brine_more[i].w) continue;
		float here = brine_is[i].x, wet = brine_is[i].y, grown = brine_is[i].z, luck = brine_is[i].w, hot = brine_more[i].x, left = brine_more[i].y; float long_ = brine_at[i].w, broad = brine_way[i].w; float a = dot(d, way), o = dot(d, over);
		// Its own flat measure on the skin: across it and along it; coils and tides are measured round the body.
		vec2 u = vec2(o, -a); vec3 side = over; float skims = smoothstep(.99, .80, length(n - out_ * dot(n, out_))); float turn = 0.0;
		if (kind > 1.5) { turn = atan(o, deep); u = vec2(turn * length(vec2(o, deep)), -a); side = over * cos(turn) - out_ * sin(turn); skims = 1.0; }
		vec2 q = u + vec2(luck * 7.0, luck * 13.0); vec2 ux = vec2(dot(right, side), -dot(right, way)), uy = vec2(dot(down, side), -dot(down, way));
		float grain = textureGrad(harm_sheet, q * .55, ux * .55, uy * .55).b - .5; vec3 s = textureGrad(harm_sheet, q * 1.7, ux * 1.7, uy * 1.7).rgb; float fine = s.b - .5;
		// x: 0 in its middle, 1 at its edge, growing outwards. burst: torn open. welt: pressed in. damp: how wet and hurt the skin round it is. salty: where salt gathers.
		float x = 9.0, burst = 0.0, welt = 0.0, damp = 0.0, salty = 0.0, prints = 0.0, riven = 0.0; vec2 grainy = vec2(3.4, .9); float light = dot(c, vec3(.2126, .7152, .0722)); float shrunk = sqrt(max(left, .0001)); float least = dot_ * 1.6;
		if (kind < .5) {
			float t = a / long_; float tail = smoothstep(-.95, 1.0, t); float r = max(broad * mix(1.0, .22, tail) * shrunk, least * step(t, here)); float past = max(max(-1.0 - t, t - mix(-1.0, 1.0, here * shrunk)) * long_, 0.0);
			x = length(vec2(o + grain * broad * .7, past)) / r + fine * .45; burst = smoothstep(1.06, .92, x); damp = smoothstep(4.2, 1.2, x + grain * 2.0); salty = smoothstep(.85, 1.12, x) * smoothstep(2.4, 1.15, x + grain * 2.4) * .78 + .10 * smoothstep(.55, .2, x); riven = smoothstep(3.4, 1.0, x);
		} else if (kind < 1.5) {
			float round_ = atan(o, a); float r = long_ * shrunk * mix(.45, 1.0, here); float rays = textureLod(harm_sheet, vec2(round_ * .42 + luck, luck * 3.0), 2.0).b - .5; float tears = pow(abs(cos(round_ * 2.5 + luck * 40.0 + rays * 6.0 + fine * .8)), 26.0);   // torn open in rays
			x = length(vec2(a, o * 1.15)) / max(r, least) + grain * .60 + fine * .34 - rays * .5; burst = max(smoothstep(.56, .46, x), smoothstep(.45, .75, tears - smoothstep(.55, 1.30, x) * .75)); damp = smoothstep(1.9, .85, x + fine * .5);
			salty = (smoothstep(.60, .86, x) * smoothstep(1.42, .98, x) * .85 + .10 * smoothstep(.75, .3, x)) * (1.0 - .85 * burst); riven = smoothstep(1.7, .8, x) * (1.0 - burst);
		} else if (kind < 2.5) {
			float pitch = broad * 4.6; float w = a / pitch - turn / 6.28318 + grain * .22; float k = round(w); float e = (w - k) * pitch; float on = smoothstep(1.0, .78, abs(k * pitch) / (long_ * shrunk)) * step(abs(turn), 3.1416 * here);
			float thick = max(broad * (.85 + .6 * grain), least); x = abs(e) / thick + fine * .30; welt = smoothstep(1.05, .80, x) * on;
			// Its scales are printed into the skin, and where it dragged it has torn the skin off in strips along its way.
			prints = smoothstep(.55, .20, abs(fract(u.x / (broad * .62) + abs(e) / broad * .55) - .5) * 2.0) * welt * clamp(broad * .5 / dot_ - .3, 0.0, 1.0); float strips = textureGrad(harm_sheet, vec2(u.x * .9 + luck, e * 15.0), vec2(ux.x * .9, ux.y * 15.0), vec2(uy.x * .9, uy.y * 15.0)).b - .5;
			burst = welt * smoothstep(.05, .13, strips + grain * .35) * smoothstep(1.0, .75, x); grainy = vec2(.8, 5.0); damp = smoothstep(2.4, 1.0, x) * on; salty = smoothstep(.85, 1.08, x) * smoothstep(1.60, 1.12, x) * on * smoothstep(-.10, .14, grain + fine * .3) * .85 + .10 * welt;
		} else {
			float line = a / long_ + grain * .60 + fine * .12; float under = smoothstep(.02, -.03, line - (here * 2.0 - 1.0)); x = 1.0; damp = under * smoothstep(-2.6, -.4, line) * left;
			// The water stood highest first and sank by steps; every step has left its line.
			float first = smoothstep(.17, .02, abs(line - .02)), second = smoothstep(.09, .01, abs(line + .42 + fine * .2)), third = smoothstep(.06, .01, abs(line + .74 - grain * .3));
			float streaks = smoothstep(.10, .26, textureGrad(harm_sheet, vec2(q.x * 2.6, q.y * .22), vec2(ux.x * 2.6, ux.y * .22), vec2(uy.x * 2.6, uy.y * .22)).b - .5) * smoothstep(.0, -.10, line) * smoothstep(-1.5, -.2, line);
			salty = max(max(first * .76, second * .42), max(third * .28, streaks * .22)) * smoothstep(0.0, .25, left); burst = smoothstep(.20, .34, fine + grain * .6) * .75 * smoothstep(.10, -.10, line) * smoothstep(-1.4, -.3, line) * smoothstep(.3, .6, left);   // sores, where the salt ate into it
		}
		float all = skims * bare * smoothstep(0.0, .10, left); burst *= all; welt *= all; damp *= all; salty *= all * mix(.45, 1.0, left) * (1.0 - .32 * cloth); riven *= all;
		// Round it: bleached by the light of the brine eye, or wet and bruised, livid on pale skin.
		if (kind < .5) c = mix(c, pow(light, .62) * mix(vec3(.74), vec3(.70, .74, .64), col), damp * .50 * smoothstep(.0, .5, here));
		else { c *= 1.0 - damp * (.22 + .33 * wet) * (kind > 2.5 ? .8 : 1.0); if (kind < 2.5) c = mix(c, light * mix(vec3(.62), mix(vec3(.62, .40, .42), vec3(.80, .42, .50), fair), col), damp * flesh * .55); }
		c *= 1.0 - .55 * welt * smoothstep(1.05, .35, x); c = mix(c, light * mix(vec3(.95), mix(vec3(.86, .84, .78), vec3(1.05, .62, .54), flesh), col) + .02, welt * smoothstep(.62, .85, x) * .60); c *= 1.0 - .62 * prints;
		c *= 1.0 - .80 * smoothstep(.55, .85, s.r) * riven * (kind < .5 ? 1.0 : bone + .55 * metal + .35 * flesh);   // cracks run out from it
		// Torn open: in flesh dark at the rim, then raw strands with a wet gleam; cloth is a hole with blood behind it, bone and brass are stove in.
		float strands = textureGrad(harm_sheet, q * grainy, ux * grainy, uy * grainy).b * .65 + textureGrad(harm_sheet, q * grainy * 2.7, ux * grainy * 2.7, uy * grainy * 2.7).b * .35; float edge = smoothstep(.35, .97, burst); float deep_ = smoothstep(.40, .66, strands + fine * .22);
		vec3 raw = mix(mix(vec3(.006), vec3(.022, .0040, .0032), col), mix(mix(vec3(.060), vec3(.105, .022, .015), col), mix(vec3(.110), vec3(.230, .036, .024), col), wet), deep_ * edge) * (flesh + cloth * .55) + vec3(.0030, .0032, .0028); raw += mix(vec3(.42), vec3(.46, .34, .29), col) * smoothstep(.690, .760, strands + fine * .20) * wet * edge * flesh * close_;
		raw = mix(raw, vec3(light) * mix(vec3(.34), vec3(.36, .33, .27), col) + .30 * light * deep_, (bone + metal) * .85);
		if (kind < .5) { float glassy = smoothstep(.35, .75, s.r); raw = mix(raw * .5, mix(vec3(.018), vec3(.010, .021, .013), col), .6) + mix(vec3(.10), vec3(.048, .092, .060), col) * glassy * smoothstep(.2, .9, x); }
		c = mix(c, raw, burst * (kind > 1.5 ? .88 : .97)); float torn = burst * (1.0 - burst) * 4.0; c = mix(c, light * vec3(.9) + mix(vec3(.16), mix(vec3(.13, .12, .10), vec3(.22, .10, .08), flesh), col), torn * .55 * close_);   // its torn edge
		float gloss = smoothstep(.030, .008, abs(fine + grain * .35 - .10)) * smoothstep(.45, .8, damp) * wet; c += mix(vec3(.30), vec3(.24, .29, .26), col) * gloss * (kind < .5 ? .25 : .55) * close_;
		// The salt: crystal by crystal, the densest where the wound's edge dried first; single grains further out.
		float scale = .80; float far_ = 1.0 - close_; vec3 grit = textureGrad(salt_sheet, q * scale, ux * scale, uy * scale).rgb; float much = clamp(salty + (grain + fine * .5) * .35 * step(.02, salty), 0.0, 1.0) * grown; float show = smoothstep(.05, -.02, grit.g - much * .84) * step(.02, much); show = mix(show, smoothstep(.45, 1.0, much) * .40, far_ * .7);
		float under_ = smoothstep(.10, .0, grit.g - much * .84 - .05) * step(.02, much); c *= 1.0 - .55 * under_ * (1.0 - show); vec3 white = mix(vec3(.66, .65, .61), vec3(.62, .60, .53), col) * (.04 + 1.05 * pow(mix(grit.r, .62, far_ * .6), 1.35)); c = mix(c, white, show * .95);
		c = mix(c, vec3(.52, .51, .46), smoothstep(.35, .8, grit.b) * clamp(damp * 1.3, 0.0, 1.0) * grown * .60 * smoothstep(.014, .005, dot_) * mix(.4, 1.0, left));
		// The groove is still hot: white in the middle, then the light's own green, and cracks that glow as they run out from it.
		if (hot > .003 && kind < .5) { float core = smoothstep(1.0, .15, x) * hot; float veins = smoothstep(.45, .85, s.r) * smoothstep(4.5, 1.0, x) * hot; vec3 g = mix(vec3(.050, .36, .165), vec3(.62, .97, .74), core * core); vec3 w = vec3(.90, .90, .86); c += mix(w, g, col) * (core * 1.15 + veins * .8 + .16 * smoothstep(5.0, .8, x) * hot * hot) * all; }
	}
	return c;
}

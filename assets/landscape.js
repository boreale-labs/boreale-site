// boreale-site (docs/reference.md, "The landscape"): what moves in a home page's
// scene. chrome.js loads it once the page is there, and never for a visitor
// who asked for less motion. The page is whole without it.
//
// Two things. The picture behind the place comes alive: the same picture, drawn
// again on a canvas laid over it, its curtains (its clouds, at dawn) and its
// lake moving a little; its first frame is the still picture. And the scene
// gets the class `live`, under which a site moves a detail of its own place
// (docs/design.md, "What moves"). All of it stops while the scene is out of
// view or the page hidden, and for good with the button on the lake.
'use strict';

(function () {
  const scene = document.querySelector('.scene');
  const view = scene && scene.querySelector('.s-view');
  const sky = scene && scene.closest('.sky');
  const top = document.querySelector('.top');
  if (!view || !sky || !top) return;
  const less = matchMedia('(prefers-reduced-motion: reduce)');
  let paused = false, seen = true, picture = null;

  // ---- The button.
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 's-pause';
  function name() {
    const text = paused ? top.dataset.play : top.dataset.pause;
    button.setAttribute('aria-label', text);
    button.title = text;
    button.classList.toggle('paused', paused);
  }
  button.addEventListener('click', () => { paused = !paused; name(); update(); });
  name();
  sky.append(button);

  function update() {
    const moves = !paused && !document.hidden && seen;
    button.hidden = less.matches;
    scene.classList.toggle('live', !less.matches);
    scene.classList.toggle('held', !moves);
    if (picture) picture(moves && !less.matches);
  }
  less.addEventListener('change', update);
  document.addEventListener('visibilitychange', update);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries) => {
      seen = entries[entries.length - 1].isIntersecting;
      update();
    }).observe(scene);
  }
  update();

  // ---- The picture. Units are the drawing's (tools/draw_landscape.py): its
  // sky from -420, its water from 494, 660 the bottom of the scene.
  const VERTEX = `#version 300 es
in vec2 at; void main() { gl_Position = vec4(at, 0., 1.); }`;
  const FRAGMENT = `#version 300 es
precision highp float;
uniform sampler2D still, moves;
uniform vec4 frame;   // the units at the left and the bottom, units to a pixel, the light: 0 night, 1 dawn
uniform vec2 part;    // where the still picture starts, how wide it is
uniform vec3 paper;   // the page, which the water melts into
uniform float flakes; // how many times the usual snow: a feast's
uniform float t, up;  // seconds, how much it moves: from 0, the still picture
out vec4 colour;

const float SHORE = 494., TOP = -420., SKY = 914., DEEP = 166.;

float hash(vec2 p) {
  vec3 q = fract(vec3(p.xyx) * .1031);
  q += dot(q, q.yzx + 33.33);
  return fract((q.x + q.y) * q.z);
}
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3. - 2. * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
vec3 light(vec2 p) { return texture(still, vec2((p.x - part.x) / part.y, (p.y - TOP) / 1080.)).rgb; }
// The two parts of the other picture, one over the other.
vec2 on(vec2 p, float low) { return vec2((p.x + 560.) / 2560., (clamp((p.y - TOP) / SKY, .002, .998) + low) * .5); }
vec3 veil(vec2 p) { vec3 v = texture(moves, on(p, 0.)).rgb; return v * v; }
float open(vec2 p) { return texture(moves, on(p, 1.)).r; }

// The night with nothing in it: the stops of tools/draw_landscape.py.
vec3 night(float y) {
  float down = (y - TOP) / SKY;
  vec3 c = mix(vec3(8, 16, 32), vec3(12, 30, 61), clamp((down - .12) / .43, 0., 1.));
  c = mix(c, vec3(18, 52, 90), clamp((down - .55) / .25, 0., 1.));
  return mix(c, vec3(31, 90, 114), clamp((down - .80) / .20, 0., 1.)) / 255.;
}
// The curtains over it: their folds sway, light runs along them, each ray waxes and wanes.
vec3 curtains(vec2 p) {
  float high = (320. - p.y) * .0016;
  vec2 q = p;
  q.x += up * (34. * sin(p.x * .0061 - t * .20 + high) + 20. * sin(p.x * .0137 + t * .28 + high * 2.) + 24. * (noise(vec2(p.x * .006 + 40., t * .07)) - .5));
  q.y += up * (15. * sin(p.x * .0084 + t * .18) + 7. * sin(p.x * .021 - t * .26));
  float slow = noise(vec2(p.x * .0042 - t * .04, t * .05));
  float rays = noise(vec2(q.x * .045 + t * .14, p.y * .0016 + t * .11));
  float power = 1. + up * ((slow - .46) * 1.15 + (rays - .5) * .5);
  // Behind the hero's words they only ever dim.
  power = min(power, mix(1. - .1 * up, 1.5, smoothstep(200., 330., p.y)));
  return min(veil(q) * power, .94);
}

// The clouds pass, two takes of them in turn.
float cloud(vec2 p) {
  float a = fract(t / 70. + .5), b = fract(t / 70.);
  vec2 way = vec2(210., 0.);
  float now = mix(veil(p - way * (b - .5)).r, veil(p - way * (a - .5)).r, 1. - abs(2. * a - 1.));
  return mix(veil(p).r, now, up);
}

// The sky now, from what the still picture has there and its stars.
vec3 sky(vec2 p, vec3 here, vec3 star) {
  if (frame.w < .5) return 1. - (1. - night(p.y) - star) * (1. - curtains(p));
  const vec3 white = vec3(1., .953, .937);
  float was = veil(p).r * .5;
  vec3 now = mix((here - white * was) / (1. - was), white, cloud(p) * .5);
  float sun = length((p - vec2(905., 402.)) / vec2(1.5, 1.));
  float swell = sin(t * .21);
  return mix(now, vec3(1., .955, .87), exp(-pow(sun / 210., 1.3)) * .3 * swell * swell);
}

// A few flakes: one to a cell at most, its own size and way down.
float snow(vec2 p, float cell, float speed, float size) {
  p.x += 16. * sin(t * .21 + p.y * .011) + t * speed * .22;
  p.y -= t * speed;
  vec2 id = floor(p / cell);
  float is = hash(id) / flakes;
  if (is > .34) return 0.;
  vec2 centre = vec2(hash(id + 7.3), hash(id + 19.1)) * .7 + .15;
  float r = size * (.7 + is * 1.8), d = length((fract(p / cell) - centre) * cell);
  return smoothstep(r + max(frame.z, .8), r - .4, d) * (.35 + is * 1.4);
}

void main() {
  vec2 p = vec2(frame.x + gl_FragCoord.x * frame.z, frame.y - gl_FragCoord.y * frame.z);
  float dawn = frame.w;
  vec3 c;
  if (p.y < SHORE) {
    c = light(p);
    float clear = open(p);
    if (clear > .004) {
      vec3 star = vec3(0.);
      if (dawn < .5) {  // the stars are what stands out of the blurred picture; each twinkles
        vec3 over = c - textureLod(still, vec2((p.x - part.x) / part.y, (p.y - TOP) / 1080.), 3.).rgb;
        star = vec3(.86, .91, 1.) * max(min(over.r, min(over.g, over.b)) - .02, 0.) / (1. - min(veil(p), .6));
        star *= 1.1 + .7 * sin(t * (.8 + 1.7 * hash(floor(p / 9.))) + 6.28 * hash(floor(p / 9.) + 3.));
      }
      c = mix(c, sky(p, c, star), clear * up);
    }
  } else {
    float d = p.y - SHORE, far = clamp(d / DEEP, 0., 1.);
    // Ripples: long and flat, wider as they come near.
    float a = noise(vec2(p.x * .011 + t * .10, d * .34 / (1. + far * 1.4) - t * .55));
    float b = noise(vec2(p.x * .023 - t * .13, d * .62 / (1. + far * 1.4) - t * .8));
    float wave = (a * .65 + b * .35 - .5) * smoothstep(0., 14., d);
    vec2 q = p + up * wave * vec2(10. + 16. * far, 9. + 8. * far);
    q.y = max(q.y, SHORE + 1.5);
    c = light(q);
    float end = smoothstep(DEEP * .22, DEEP * .97, d);
    vec2 above = vec2(q.x, SHORE - (q.y - SHORE) * 2.1);
    float clear = open(above) * (1. - end);
    if (clear > .004) {
      vec3 was = clamp((c - paper * end) / (1. - end), 0., 1.);
      vec3 then = dawn < .5 ? 1. - (1. - night(above.y)) * (1. - veil(above)) : was;
      c = max(c + (sky(above, was, vec3(0.)) - then) * clear * (1. - end) * up, c * .6);
    }
    // The light on the crests: the aurora's, or the sun's, under it.
    float crest = smoothstep(.62, .86, a * .5 + b * .5) * (1. - end) * smoothstep(2., 16., d);
    float side = (p.x - 905.) / (90. + d * 1.6), under = dawn * exp(-side * side);
    c += up * crest * mix(vec3(.10, .22, .22), vec3(.16) + vec3(.55, .42, .22) * under, dawn);
  }
  if (dawn < .5 || flakes > 1.) {
    float fall = snow(p, 58., 13., .75) * .5 + snow(p + 311., 83., 19., 1.1) * .75 + snow(p + 97., 131., 27., 1.6);
    c += vec3(.86, .92, 1.) * fall * up * .62 * smoothstep(190., 330., p.y) * (1. - smoothstep(470., 520., p.y));
  }
  // A grain, against the bands of a slow gradient.
  colour = vec4(c + (hash(gl_FragCoord.xy + fract(t) * 61.) - .5) / 200., 1.);
}`;

  const connection = navigator.connection;
  if (connection && connection.saveData) return;
  const canvas = document.createElement('canvas');
  canvas.className = 's-alive';
  // Not where a processor would have to draw it: the picture stays still.
  const gl = canvas.getContext('webgl2', {
    alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'low-power', failIfMajorPerformanceCaveat: true,
  });
  if (!gl) return;
  // Some browsers hand out one drawn by the processor all the same: its name says so.
  const named = gl.getExtension('WEBGL_debug_renderer_info');
  const renderer = String(gl.getParameter(named ? named.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
  if (/swiftshader|llvmpipe|softpipe|software|basic render/i.test(renderer)) return;

  const FRAME = 1000 / 30;
  let program = null, where = null, scale = 1, asked = '';
  let width = 0, height = 0, wanted = false, ready = false, lost = false;
  let request = 0, last = 0, clock = 0, slow = 0, frames = 0;

  function link() {
    program = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
  }

  // The browser compiles beside the page, where it can: asked for only once it says it has.
  const beside = gl.getExtension('KHR_parallel_shader_compile');
  function linked(then) {
    if (beside && !gl.getProgramParameter(program, beside.COMPLETION_STATUS_KHR)) { setTimeout(linked, 50, then); return; }
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) { lost = true; return; }
    gl.useProgram(program);
    where = {};
    for (const key of ['still', 'moves', 'frame', 'part', 'paper', 'flakes', 't', 'up']) where[key] = gl.getUniformLocation(program, key);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const at = gl.getAttribLocation(program, 'at');
    gl.enableVertexAttribArray(at);
    gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
    gl.uniform1i(where.still, 0);
    gl.uniform1i(where.moves, 1);
    gl.uniform1f(where.flakes, (window.boreale_feast || {}).snow || 1);
    then();
  }

  function texture(unit, image, mips) {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image);
    if (mips) gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.MIRRORED_REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  }

  // The picture the page shows now (landscape.css chooses it), and what moves in it.
  function dress() {
    const found = /url\("?(.*?)"?\)/.exec(getComputedStyle(view).backgroundImage);
    if (!found || found[1] === asked) return;
    asked = found[1];
    ready = false;
    canvas.classList.remove('shown');
    const [, folder, light, cut] = /^(.*\/)(night|dawn)(-phone)?\.webp/.exec(asked) || [];
    if (!light) return;
    const load = (address) => {
      const image = new Image();
      image.src = address;
      return image.decode().then(() => image);
    };
    const mine = asked;
    Promise.all([load(asked), load(`${folder}${light}-moves.webp`)]).then(([still, moves]) => {
      if (mine !== asked || lost) return;
      for (const unit of [0, 1]) {
        gl.activeTexture(gl.TEXTURE0 + unit);
        gl.deleteTexture(gl.getParameter(gl.TEXTURE_BINDING_2D));
      }
      texture(0, still, true);
      texture(1, moves, false);
      gl.uniform3f(where.paper, ...getComputedStyle(document.body).backgroundColor.match(/[\d.]+/g).slice(0, 3).map((v) => v / 255));
      gl.uniform2f(where.part, cut ? 320 : -560, cut ? 800 : 2560);
      canvas.dawn = light === 'dawn' ? 1 : 0;
      clock = 0;
      // As sharp as the still picture, no more.
      scale = Math.max(1, Math.min(devicePixelRatio || 1, still.naturalHeight / view.offsetHeight));
      ready = true;
      size();
      draw();
      canvas.classList.add('shown');
      run();
    }).catch(stop);
  }

  function size() {
    const whole = view.offsetHeight;
    height = Math.min(whole, sky.offsetHeight);
    width = scene.offsetWidth;
    canvas.style.height = `${height}px`;
    canvas.width = Math.max(1, Math.round(width * scale));
    canvas.height = Math.max(1, Math.round(height * scale));
    gl.viewport(0, 0, canvas.width, canvas.height);
    const unit = 1080 / whole;
    gl.uniform4f(where.frame, 720 - (width / 2) * unit, 660, unit / scale, canvas.dawn);
  }

  function draw() {
    gl.uniform1f(where.t, clock);
    const start = Math.min(clock / 5, 1);
    gl.uniform1f(where.up, start * start * (3 - 2 * start));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  function loop(now) {
    request = requestAnimationFrame(loop);
    const since = now - last;
    if (since < FRAME - 2) return;
    last = now;
    clock += Math.min(since, 100) / 1000;
    draw();
    // A device that cannot follow: half the pixels, and again, then the still picture.
    frames += 1;
    if (since > 42) slow += 1;
    if (frames < 45) return;
    const late = slow > 15;
    frames = slow = 0;
    if (!late) return;
    scale *= 0.7;
    if (scale > 0.45) { size(); draw(); } else stop();
  }

  // Back to the still picture, without a jump.
  function stop() {
    lost = true;
    run();
    canvas.classList.remove('shown');
    setTimeout(() => canvas.remove(), 700);
  }

  function run() {
    cancelAnimationFrame(request);
    if (!wanted || !ready || lost) return;
    last = performance.now();
    frames = slow = 0;
    request = requestAnimationFrame(loop);
  }

  canvas.addEventListener('webglcontextlost', stop);
  picture = (on) => {
    canvas.hidden = less.matches;
    if (on === wanted) return;
    wanted = on;
    run();
  };
  link();
  linked(() => {
    view.after(canvas);
    dress();
    let resizing = 0;
    new ResizeObserver(() => {
      cancelAnimationFrame(resizing);
      resizing = requestAnimationFrame(() => {
        dress();
        if (ready && !lost) { size(); draw(); }
      });
    }).observe(sky);
    matchMedia('(prefers-color-scheme: light)').addEventListener('change', dress);
    update();
  });
})();

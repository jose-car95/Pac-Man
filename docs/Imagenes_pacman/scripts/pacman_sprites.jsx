// pacman_sprites.jsx v2 - genera pacman_sprites.ai (48 mesas de 24x24 px) y exporta los PNG.
// Volumen con degradados radiales, gorra, lengua (boca cerrada) y dientes (boca abierta).
// MODE = "sample" (4 sprites) o "full" (los 48).
#target illustrator
(function () {
var MODE = "full";
var SAMPLE = ["player_right_0", "player_right_2", "player_left_1", "player_up_1"];

var root = new File($.fileName).parent.parent;
var pngDir = new Folder(root.fsName + "/png");
if (!pngDir.exists) pngDir.create();
var logFile = new File(root.fsName + "/scripts/log.txt");
function log(s) { logFile.open("a"); logFile.writeln(s); logFile.close(); }
logFile.open("w"); logFile.writeln("inicio v2 " + MODE); logFile.close();

var doc = null;
function h2(n) { var s = n.toString(16); return s.length < 2 ? "0" + s : s; }
function rgb(hex) {
  var c = new RGBColor();
  c.red = parseInt(hex.substr(1, 2), 16);
  c.green = parseInt(hex.substr(3, 2), 16);
  c.blue = parseInt(hex.substr(5, 2), 16);
  return c;
}
function mix(hex, t, to) {
  var r = parseInt(hex.substr(1, 2), 16), g = parseInt(hex.substr(3, 2), 16), b = parseInt(hex.substr(5, 2), 16);
  return "#" + h2(Math.round(r + (to - r) * t)) + h2(Math.round(g + (to - g) * t)) + h2(Math.round(b + (to - b) * t));
}
function D2R(a) { return a * Math.PI / 180; }
function fillIt(p, col) { p.filled = true; p.fillColor = rgb(col); p.stroked = false; }

// degradado radial de volumen: claro (arriba-izquierda) -> color base -> oscuro (abajo-derecha)
var gradCache = {};
function getGradient(hex) {
  if (gradCache[hex]) return gradCache[hex];
  var g = doc.gradients.add();
  g.name = "volumen_" + hex.substr(1);
  g.type = GradientType.RADIAL;
  g.gradientStops[0].rampPoint = 0;
  g.gradientStops[0].color = rgb(mix(hex, 0.38, 255));
  g.gradientStops[1].rampPoint = 100;
  g.gradientStops[1].color = rgb(mix(hex, 0.5, 0));
  var m = g.gradientStops.add();
  m.rampPoint = 40; m.midPoint = 50; m.color = rgb(hex);
  gradCache[hex] = g;
  return g;
}
// (gx, gy) = centro del degradado en px dentro de la mesa; len = radio
function fillGrad(p, hex, c, gx, gy, len) {
  var gc = new GradientColor();
  gc.gradient = getGradient(hex);
  gc.origin = [c.ox + gx, c.oy - gy];
  gc.length = len;
  gc.angle = 0;
  p.filled = true; p.fillColor = gc; p.stroked = false;
}

// contenedor c = {g: grupo, ox: izquierda de la mesa, oy: arriba de la mesa}; coordenadas en px desde arriba-izquierda
function rect(c, x, y, w, h, col, name) {
  var p = c.g.pathItems.rectangle(c.oy - y, c.ox + x, w, h);
  fillIt(p, col); p.name = name; return p;
}
function ellipse(c, cx, cy, rx, ry, col, name) {
  var p = c.g.pathItems.ellipse(c.oy - (cy - ry), c.ox + cx - rx, rx * 2, ry * 2);
  fillIt(p, col); p.name = name; return p;
}
function poly(c, pts, closed, name) {
  var p = c.g.pathItems.add();
  var xy = [], i;
  for (i = 0; i < pts.length; i++) xy.push([c.ox + pts[i].x, c.oy - pts[i].y]);
  p.setEntirePath(xy);
  p.closed = closed;
  for (i = 0; i < pts.length; i++) {
    var q = pts[i], pp = p.pathPoints[i];
    if (q.l || q.r) {
      pp.leftDirection = q.l ? [c.ox + q.l[0], c.oy - q.l[1]] : xy[i];
      pp.rightDirection = q.r ? [c.ox + q.r[0], c.oy - q.r[1]] : xy[i];
    }
  }
  p.name = name; return p;
}
function arcPoints(cx, cy, r, a0, a1) {
  var sweep = a1 - a0, n = Math.ceil(Math.abs(sweep) / 90 - 1e-9), d = sweep / n;
  var k = 4 / 3 * Math.tan(D2R(d) / 4), pts = [];
  for (var i = 0; i <= n; i++) {
    var a = D2R(a0 + d * i);
    var px = cx + r * Math.cos(a), py = cy - r * Math.sin(a);
    var tx = -r * Math.sin(a), ty = -r * Math.cos(a);
    var pt = { x: px, y: py, l: null, r: null };
    if (i > 0) pt.l = [px - k * tx, py - k * ty];
    if (i < n) pt.r = [px + k * tx, py + k * ty];
    pts.push(pt);
  }
  return pts;
}
function circlePts(cx, cy, r) {
  var pts = arcPoints(cx, cy, r, 0, 360);
  pts[0].l = pts[pts.length - 1].l;
  pts.pop();
  return pts;
}
// el personaje se dibuja mirando a la derecha y se transforma a cada direccion
// left = espejo horizontal (la gorra y el ojo nunca quedan boca abajo); up/down = giro de 90 grados
function mapPt(dir, x, y) {
  var dx = x - 12, dy = y - 12;
  if (dir === "right") return [x, y];
  if (dir === "left") return [24 - x, y];
  if (dir === "up") return [12 + dy, 12 - dx];
  return [12 - dy, 12 + dx];
}
function polyT(c, dir, pts, closed, name) {
  var out = [], i;
  for (i = 0; i < pts.length; i++) {
    var q = pts[i], a = mapPt(dir, q.x, q.y);
    out.push({ x: a[0], y: a[1], l: q.l ? mapPt(dir, q.l[0], q.l[1]) : null, r: q.r ? mapPt(dir, q.r[0], q.r[1]) : null });
  }
  return poly(c, out, closed, name);
}

var YEL = "#FFD60A", EYEDARK = "#14110F", CAP = "#FF6A33", CAPBRIM = "#1C86BA";
var WALL = "#2D5FEB", WALLFILL = "#16286E";
var GHOSTCOL = { red: "#E83A3A", pink: "#FF87C8", cyan: "#37D2E6", orange: "#FF9B28" };
var HALF = [0, 22.5, 45];

function tooth(c, dir, h, d, upper, name) {
  var s = Math.sin(D2R(h)), co = Math.cos(D2R(h));
  var sg = upper ? -1 : 1;
  var ex = co, ey = sg * s, nx = s, ny = -sg * co;
  var t = Math.min(1.7, 0.3 * 2 * d * s), w = 1.9;
  var bx = 12 + d * ex - nx * 0.6, by = 12 + d * ey - ny * 0.6;
  var pts = [
    { x: bx - ex * w / 2, y: by - ey * w / 2 },
    { x: bx + ex * w / 2, y: by + ey * w / 2 },
    { x: bx + ex * w / 2 + nx * (t + 0.6), y: by + ey * w / 2 + ny * (t + 0.6) },
    { x: bx - ex * w / 2 + nx * (t + 0.6), y: by - ey * w / 2 + ny * (t + 0.6) }
  ];
  var p = polyT(c, dir, pts, true, name);
  fillIt(p, "#FFFFFF");
}
function drawPlayer(dir, frame) {
  return function (c) {
    var h = HALF[frame], body, p;
    if (frame === 0) body = polyT(c, dir, circlePts(12, 12, 10), true, "cuerpo");
    else body = polyT(c, dir, [{ x: 12, y: 12, l: null, r: null }].concat(arcPoints(12, 12, 10, h, 360 - h)), true, "cuerpo");
    fillGrad(body, YEL, c, 8, 8, 16);

    if (frame === 0) {
      // lengua asomando por la comisura de la boca cerrada
      var tx = 19.8;
      var tp = [{ x: tx - 2.3, y: 13.5 }, { x: tx + 2.3, y: 13.5 }].concat(arcPoints(tx, 15.8, 2.3, 0, -180));
      p = polyT(c, dir, tp, true, "lengua");
      fillGrad(p, "#FF6F91", c, 17, 14, 6);
      p = polyT(c, dir, [{ x: tx, y: 14.4 }, { x: tx, y: 16.6 }], false, "lengua_surco");
      p.filled = false; p.stroked = true; p.strokeColor = rgb("#C42F5C"); p.strokeWidth = 1; p.strokeCap = StrokeCap.ROUNDENDCAP;
      // linea de la boca cerrada
      p = polyT(c, dir, [{ x: 21.6, y: 12.3, l: null, r: [19.4, 13.8] }, { x: 15.5, y: 13.7, l: [17.2, 14.1], r: null }], false, "boca_cerrada");
      p.filled = false; p.stroked = true; p.strokeColor = rgb("#8C5A00"); p.strokeWidth = 1.2; p.strokeCap = StrokeCap.ROUNDENDCAP;
    } else {
      // dientes simpaticos arriba y abajo
      tooth(c, dir, h, 5.0, true, "diente_sup_1");
      tooth(c, dir, h, 7.4, true, "diente_sup_2");
      tooth(c, dir, h, 5.0, false, "diente_inf_1");
      tooth(c, dir, h, 7.4, false, "diente_inf_2");
    }
    // gorra retro puesta del reves: corona con costuras, boton arriba y visera hacia atras
    var dome = arcPoints(12, 12, 10.8, 156, 24);
    p = polyT(c, dir, dome, true, "gorra_corona");
    fillGrad(p, CAP, c, 8, 3, 12);
    p.stroked = true; p.strokeColor = rgb("#9E2F14"); p.strokeWidth = 0.7;
    p = polyT(c, dir, [{ x: 12.6, y: 1.7, l: null, r: [15.4, 3.2] }, { x: 15.6, y: 7.3, l: [16.2, 5.2], r: null }], false, "gorra_costura_1");
    p.filled = false; p.stroked = true; p.strokeColor = rgb("#A93418"); p.strokeWidth = 0.8; p.strokeCap = StrokeCap.ROUNDENDCAP;
    p = polyT(c, dir, [{ x: 9.2, y: 1.9, l: null, r: [7.4, 3.4] }, { x: 6.9, y: 6.4, l: [7.0, 4.8], r: null }], false, "gorra_costura_2");
    p.filled = false; p.stroked = true; p.strokeColor = rgb("#A93418"); p.strokeWidth = 0.8; p.strokeCap = StrokeCap.ROUNDENDCAP;
    p = polyT(c, dir, [{ x: 7.4, y: 6.2 }, { x: 3.4, y: 6.6 }, { x: 0.8, y: 8.6 }, { x: 1.6, y: 10.2 }, { x: 4.4, y: 9.4 }, { x: 7.4, y: 7.8 }], true, "gorra_visera");
    fillGrad(p, CAPBRIM, c, 3, 7, 7);
    p.stroked = true; p.strokeColor = rgb("#14658C"); p.strokeWidth = 0.7;
    p = polyT(c, dir, circlePts(12, 1.9, 1.1), true, "gorra_boton");
    fillIt(p, "#2AA0D8");
    // ojo
    p = polyT(c, dir, circlePts(10.5, 9.5, 1.5), true, "ojo");
    fillIt(p, EYEDARK);
  };
}
function ghostBody(c, col, name) {
  var pts = arcPoints(12, 12, 10, 180, 0);
  pts.push({ x: 22, y: 22 }, { x: 17, y: 18 }, { x: 12, y: 22 }, { x: 7, y: 18 }, { x: 2, y: 22 });
  var p = poly(c, pts, true, name);
  fillGrad(p, col, c, 8, 6, 18);
  return p;
}
var PUPIL = { right: [1, 0], left: [-1, 0], up: [0, -1], down: [0, 1] };
function drawGhost(color, dir) {
  return function (c) {
    ghostBody(c, GHOSTCOL[color], "cuerpo");
    var gl = ellipse(c, 7.5, 5.2, 2.4, 1.3, "#FFFFFF", "brillo");
    gl.opacity = 45;
    var o = PUPIL[dir];
    ellipse(c, 8, 10, 3, 3, "#FFFFFF", "ojo_izq_blanco");
    ellipse(c, 16, 10, 3, 3, "#FFFFFF", "ojo_der_blanco");
    ellipse(c, 8 + o[0], 10 + o[1], 2, 2, "#1B2A8A", "pupila_izq");
    ellipse(c, 16 + o[0], 10 + o[1], 2, 2, "#1B2A8A", "pupila_der");
  };
}
function drawEdible(c) {
  ghostBody(c, "#1F2FBF", "cuerpo");
  rect(c, 7, 8, 3, 3, "#FFFFFF", "ojo_izq");
  rect(c, 14, 8, 3, 3, "#FFFFFF", "ojo_der");
  var m = poly(c, [{x:3,y:17},{x:6,y:15},{x:9,y:17},{x:12,y:15},{x:15,y:17},{x:18,y:15},{x:21,y:17}], false, "boca");
  m.filled = false; m.stroked = true; m.strokeColor = rgb("#FFFFFF"); m.strokeWidth = 1.5;
  m.strokeJoin = StrokeJoin.MITERENDJOIN; m.strokeCap = StrokeCap.BUTTENDCAP;
}
function drawEyes(c) {
  ellipse(c, 8, 12, 3, 3, "#FFFFFF", "ojo_izq_blanco");
  ellipse(c, 16, 12, 3, 3, "#FFFFFF", "ojo_der_blanco");
  ellipse(c, 8, 12, 2, 2, "#1B2A8A", "pupila_izq");
  ellipse(c, 16, 12, 2, 2, "#1B2A8A", "pupila_der");
}
function drawDot(d) {
  return function (c) {
    var p = ellipse(c, 12, 12, d / 2, d / 2, YEL, "punto");
    fillGrad(p, YEL, c, 12 - d * 0.2, 12 - d * 0.2, d * 0.95);
  };
}
function drawWall(n) {
  return function (c) {
    if (n === 15) rect(c, 0, 0, 24, 24, WALLFILL, "relleno");
    if (n & 1) rect(c, 0, 0, 24, 2, WALL, "linea_arriba");
    if (n & 2) rect(c, 22, 0, 2, 24, WALL, "linea_derecha");
    if (n & 4) rect(c, 0, 22, 24, 2, WALL, "linea_abajo");
    if (n & 8) rect(c, 0, 0, 2, 24, WALL, "linea_izquierda");
  };
}

// ---- lista de sprites ----
var specs = [], i, j, dirs = ["up", "down", "left", "right"];
for (i = 0; i < 4; i++) for (j = 0; j < 3; j++)
  specs.push({ name: "player_" + dirs[i] + "_" + j, layer: "Jugador", draw: drawPlayer(dirs[i], j) });
var cols = ["red", "pink", "cyan", "orange"];
for (i = 0; i < 4; i++) for (j = 0; j < 4; j++)
  specs.push({ name: "ghost_" + cols[i] + "_" + dirs[j], layer: "Fantasmas", draw: drawGhost(cols[i], dirs[j]) });
specs.push({ name: "ghost_edible", layer: "Otros", draw: drawEdible });
specs.push({ name: "ghost_eyes", layer: "Otros", draw: drawEyes });
specs.push({ name: "pacgum", layer: "Otros", draw: drawDot(5) });
specs.push({ name: "super_pacgum", layer: "Otros", draw: drawDot(13) });
for (i = 0; i < 16; i++)
  specs.push({ name: "wall_" + (i < 10 ? "0" : "") + i, layer: "Paredes", draw: drawWall(i) });

if (MODE === "sample") {
  var sel = [];
  for (i = 0; i < specs.length; i++)
    for (j = 0; j < SAMPLE.length; j++) if (specs[i].name === SAMPLE[j]) sel.push(specs[i]);
  specs = sel;
}
log("sprites: " + specs.length);

for (i = app.documents.length - 1; i >= 0; i--) {
  if (app.documents[i].name === "pacman_sprites.ai") app.documents[i].close(SaveOptions.DONOTSAVECHANGES);
}
try {
  doc = app.documents.add(DocumentColorSpace.RGB, 24, 24);
  try { doc.rulerUnits = RulerUnits.Pixels; } catch (e1) { log("rulerUnits: " + e1); }
  try { doc.rasterEffectSettings.resolution = 72; } catch (e2) { log("res: " + e2); }

  var layerNames = ["Jugador", "Fantasmas", "Otros", "Paredes"], layers = {};
  doc.layers[0].name = layerNames[0]; layers[layerNames[0]] = doc.layers[0];
  for (i = 1; i < layerNames.length; i++) { var ly = doc.layers.add(); ly.name = layerNames[i]; layers[layerNames[i]] = ly; }

  for (i = 0; i < specs.length; i++) {
    var col = i % 8, row = Math.floor(i / 8);
    var rc = [col * 32, -row * 32, col * 32 + 24, -row * 32 - 24];
    var ab = (i === 0) ? doc.artboards[0] : doc.artboards.add(rc);
    ab.artboardRect = rc;
    ab.name = specs[i].name;
  }
  for (i = 0; i < specs.length; i++) {
    var r = doc.artboards[i].artboardRect;
    var g = layers[specs[i].layer].groupItems.add();
    g.name = specs[i].name;
    specs[i].draw({ g: g, ox: r[0], oy: r[1] });
  }
  doc.saveAs(new File(root.fsName + "/pacman_sprites.ai"), new IllustratorSaveOptions());

  var o = new ExportForScreensOptionsPNG24();
  o.antiAliasing = AntiAliasingMethod.ARTOPTIMIZED;
  o.interlaced = false;
  o.scaleType = ExportForScreensScaleType.SCALEBYFACTOR;
  o.scaleTypeValue = 1;
  o.transparency = true;
  doc.exportForScreens(pngDir, ExportForScreensType.SE_PNG24, o);
  log("fin ok");
} catch (err) {
  log("ERROR: " + err + " (linea " + err.line + ")");
}
})();

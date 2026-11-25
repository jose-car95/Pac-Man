// pacman_sprites.jsx - genera pacman_sprites.ai (mesas de 24x24 px) y exporta los PNG.
// MODE = "sample" (4 sprites de muestra) o "full" (los 48).
#target illustrator
(function () {
var MODE = "full";
var SAMPLE = ["player_right_2", "ghost_red_right", "wall_03", "pacgum"];

var root = new File($.fileName).parent.parent;
var pngDir = new Folder(root.fsName + "/png");
if (!pngDir.exists) pngDir.create();
var logFile = new File(root.fsName + "/scripts/log.txt");
function log(s) { logFile.open("a"); logFile.writeln(s); logFile.close(); }
logFile.open("w"); logFile.writeln("inicio " + MODE); logFile.close();

function rgb(hex) {
  var c = new RGBColor();
  c.red = parseInt(hex.substr(1, 2), 16);
  c.green = parseInt(hex.substr(3, 2), 16);
  c.blue = parseInt(hex.substr(5, 2), 16);
  return c;
}
function D2R(a) { return a * Math.PI / 180; }
function fillIt(p, col) { p.filled = true; p.fillColor = rgb(col); p.stroked = false; }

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
// arco de circunferencia (grados, convencion matematica, antihorario positivo) con curvas bezier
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

var YEL = "#FFD60A", EYEDARK = "#14110F";
var WALL = "#2D5FEB", WALLFILL = "#16286E";
var GHOSTCOL = { red: "#E83A3A", pink: "#FF87C8", cyan: "#37D2E6", orange: "#FF9B28" };
var DIRANG = { right: 0, up: 90, left: 180, down: 270 };
var PLAYEREYE = { right: [14, 6], left: [10, 6], up: [17, 13], down: [17, 11] };
var HALF = [0, 22.5, 45];

function drawPlayer(dir, frame) {
  return function (c) {
    if (frame === 0) {
      ellipse(c, 12, 12, 10, 10, YEL, "cuerpo");
    } else {
      var phi = DIRANG[dir], h = HALF[frame];
      var pts = [{ x: 12, y: 12, l: null, r: null }].concat(arcPoints(12, 12, 10, phi + h, phi + 360 - h));
      var p = poly(c, pts, true, "cuerpo");
      fillIt(p, YEL);
    }
    var e = PLAYEREYE[dir];
    ellipse(c, e[0], e[1], 2, 2, EYEDARK, "ojo");
  };
}
function ghostBody(c, col, name) {
  var pts = arcPoints(12, 12, 10, 180, 0);
  pts.push({ x: 22, y: 22 }, { x: 17, y: 18 }, { x: 12, y: 22 }, { x: 7, y: 18 }, { x: 2, y: 22 });
  var p = poly(c, pts, true, name);
  fillIt(p, col); return p;
}
var PUPIL = { right: [1, 0], left: [-1, 0], up: [0, -1], down: [0, 1] };
function drawGhost(color, dir) {
  return function (c) {
    ghostBody(c, GHOSTCOL[color], "cuerpo");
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
  return function (c) { ellipse(c, 12, 12, d / 2, d / 2, "#FFE0B5", "punto"); };
}
var SIDES = { 1: "arriba", 2: "derecha", 4: "abajo", 8: "izquierda" };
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

for (i = app.documents.length - 1; i >= 0; i--) { if (app.documents[i].name === "pacman_sprites.ai") app.documents[i].close(SaveOptions.DONOTSAVECHANGES); }
try {
  var doc = app.documents.add(DocumentColorSpace.RGB, 24, 24);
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
    var r = doc.artboards[i].artboardRect; // [izq, arriba, der, abajo]
    if (i < 2) log(specs[i].name + " rect=" + r.join(","));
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

// pacman_ui.jsx - construye pacman_ui.ai (8 mesas) y exporta background, panel_small, panel_large y 5 sombras.
#target illustrator
(function () {
var root = new File($.fileName).parent.parent;
$.evalFile(new File(root.fsName + "/scripts/ui_data.js"));
var expDir = new Folder(root.fsName + "/_export_ui"); if (!expDir.exists) expDir.create();
var logFile = new File(root.fsName + "/scripts/log_ui.txt");
function log(s) { logFile.open("a"); logFile.writeln(s); logFile.close(); }
logFile.open("w"); logFile.writeln("inicio ui"); logFile.close();

function rgb(hex) {
  var c = new RGBColor();
  c.red = parseInt(hex.substr(1, 2), 16); c.green = parseInt(hex.substr(3, 2), 16); c.blue = parseInt(hex.substr(5, 2), 16);
  return c;
}
var NAVY = "#0A0F2C";
for (var di = app.documents.length - 1; di >= 0; di--) { if (app.documents[di].name === "pacman_ui.ai") app.documents[di].close(SaveOptions.DONOTSAVECHANGES); }
try {
  var doc = app.documents.add(DocumentColorSpace.RGB, 1480, 900);
  try { doc.rasterEffectSettings.resolution = 72; } catch (e0) { log("res: " + e0); }
  var layerFondo = doc.layers[0]; layerFondo.name = "Fondo";
  var layerPan = doc.layers.add(); layerPan.name = "Paneles";
  var layerSom = doc.layers.add(); layerSom.name = "Sombras_laberinto";

  var defs = [
    { n: "background", x: 0, y: 0, w: 1480, h: 900 },
    { n: "panel_small", x: 1600, y: 0, w: 408, h: 336 },
    { n: "panel_large", x: 2100, y: 0, w: 848, h: 708 },
    { n: "shadow_right", x: 0, y: 1000, w: 36, h: 36 },
    { n: "shadow_right_top", x: 100, y: 1000, w: 36, h: 36 },
    { n: "shadow_bottom", x: 200, y: 1000, w: 36, h: 36 },
    { n: "shadow_bottom_left", x: 300, y: 1000, w: 36, h: 36 },
    { n: "shadow_corner", x: 400, y: 1000, w: 36, h: 36 }
  ];
  var A = {}, i, j, q;
  for (i = 0; i < defs.length; i++) {
    var d = defs[i], rc = [d.x, -d.y, d.x + d.w, -d.y - d.h];
    var ab = (i === 0) ? doc.artboards[0] : doc.artboards.add(rc);
    ab.artboardRect = rc; ab.name = d.n;
    A[d.n] = { l: rc[0], t: rc[1] };
  }
  function R(g, a, x, y, w, h, col, op) {
    var p = g.pathItems.rectangle(a.t - y, a.l + x, w, h);
    p.filled = true; p.fillColor = rgb(col); p.stroked = false;
    if (op !== undefined) p.opacity = op;
    return p;
  }
  function rects(g, a, list) { for (var k = 0; k < list.length; k++) { var r = list[k]; R(g, a, r[0], r[1], r[2], r[3], r[4]); } }

  // ---------- FONDO ----------
  var a = A["background"];
  var gF = layerFondo.groupItems.add(); gF.name = "background";
  var g1 = gF.groupItems.add(); g1.name = "cielo"; rects(g1, a, UI_DATA.sky);
  var g2 = gF.groupItems.add(); g2.name = "estrellas"; rects(g2, a, UI_DATA.stars);
  var g3 = gF.groupItems.add(); g3.name = "planetas";
  for (i = 0; i < UI_DATA.planets.length; i++) {
    var gp = g3.groupItems.add(); gp.name = UI_DATA.planets[i].name; rects(gp, a, UI_DATA.planets[i].rects);
  }
  log("fondo dibujado");

  function smooth(t) { return t * t * (3 - 2 * t); }
  // degradados por tiras de 1 px (opacidad suave): superior opaco hasta y=70 y fundido hasta y=150; inferior suave en los ultimos 80 px
  var gT = layerFondo.groupItems.add(); gT.name = "degradado_superior";
  R(gT, a, 0, 0, 1480, 70, NAVY, 100).name = "opaco_0_70";
  for (q = 70; q < 150; q++) R(gT, a, 0, q, 1480, 1, NAVY, 100 * (1 - smooth((q + 0.5 - 70) / 80))).name = "fundido_" + q;
  var gB = layerFondo.groupItems.add(); gB.name = "degradado_inferior";
  for (q = 820; q < 900; q++) R(gB, a, 0, q, 1480, 1, NAVY, 80 * smooth((q + 0.5 - 820) / 80)).name = "fundido_" + q;
  log("degradados ok");

  // ---------- PANELES ----------
  var RING = ["#C8F4FF", "#A3E9FF", "#78CBEB", "#4496BE", "#3278A1", "#275F89", "#1F4B73", "#193A61", "#142C51", "#102042", "#0D1736", NAVY];
  function blur(item, r) {
    try { item.applyEffect('<LiveEffect name="Adobe PSL Gaussian Blur"><Dict data="R blur ' + r + ' "/></LiveEffect>'); }
    catch (eb) { log("blur ERR: " + eb); }
  }
  function panel(name, pw, ph) {
    var a2 = A[name];
    var g = layerPan.groupItems.add(); g.name = name;
    var gs = g.groupItems.add(); gs.name = "sombra";
    var s = gs.pathItems.roundedRectangle(a2.t - (24 + 8), a2.l + 24 + 8, pw, ph, 8, 8);
    s.filled = true; s.fillColor = rgb("#000000"); s.stroked = false; s.opacity = 60; s.name = "sombra_desenfocada";
    blur(s, 5.5);
    var gp2 = g.groupItems.add(); gp2.name = "panel";
    for (var k = 0; k < RING.length; k++) {
      var rad = Math.max(0, 8 - k), w = pw - 2 * k, h = ph - 2 * k, p2;
      if (rad > 0) p2 = gp2.pathItems.roundedRectangle(a2.t - (24 + k), a2.l + 24 + k, w, h, rad, rad);
      else p2 = gp2.pathItems.rectangle(a2.t - (24 + k), a2.l + 24 + k, w, h);
      p2.filled = true; p2.fillColor = rgb(RING[k]); p2.stroked = false;
      p2.name = (k === RING.length - 1) ? "relleno" : "borde_luminoso_" + k;
    }
  }
  panel("panel_small", 360, 288);
  panel("panel_large", 800, 660);
  log("paneles ok");

  // ---------- SOMBRAS DEL LABERINTO (60 % -> 0 % en 24 px) ----------
  function f(dd) { return dd >= 24 ? 0 : 60 * 0.5 * (1 + Math.cos(Math.PI * dd / 24)); }
  function ramp(t) { return t >= 24 ? 1 : 0.5 * (1 - Math.cos(Math.PI * t / 24)); }
  function piece(name) { var g = layerSom.groupItems.add(); g.name = name; return g; }
  var x, y, gg;
  gg = piece("shadow_right");
  for (x = 0; x < 24; x++) R(gg, A["shadow_right"], x, 0, 1, 36, "#000000", f(x + 0.5));
  gg = piece("shadow_right_top");
  for (x = 0; x < 24; x++) {
    for (y = 0; y < 24; y++) R(gg, A["shadow_right_top"], x, y, 1, 1, "#000000", f(x + 0.5) * ramp(y + 0.5));
    R(gg, A["shadow_right_top"], x, 24, 1, 12, "#000000", f(x + 0.5));
  }
  gg = piece("shadow_bottom");
  for (y = 0; y < 24; y++) R(gg, A["shadow_bottom"], 0, y, 36, 1, "#000000", f(y + 0.5));
  gg = piece("shadow_bottom_left");
  for (y = 0; y < 24; y++) {
    for (x = 0; x < 24; x++) R(gg, A["shadow_bottom_left"], x, y, 1, 1, "#000000", f(y + 0.5) * ramp(x + 0.5));
    R(gg, A["shadow_bottom_left"], 24, y, 12, 1, "#000000", f(y + 0.5));
  }
  gg = piece("shadow_corner");
  for (y = 0; y < 24; y++) for (x = 0; x < 24; x++) {
    var dist = Math.sqrt((x + 0.5) * (x + 0.5) + (y + 0.5) * (y + 0.5));
    if (dist < 24) R(gg, A["shadow_corner"], x, y, 1, 1, "#000000", f(dist));
  }
  log("sombras ok");

  doc.saveAs(new File(root.fsName + "/pacman_ui.ai"), new IllustratorSaveOptions());
  log("guardado");
  var o = new ExportForScreensOptionsPNG24();
  o.antiAliasing = AntiAliasingMethod.ARTOPTIMIZED; o.interlaced = false;
  o.scaleType = ExportForScreensScaleType.SCALEBYFACTOR; o.scaleTypeValue = 1; o.transparency = true;
  doc.exportForScreens(expDir, ExportForScreensType.SE_PNG24, o);
  log("fin ok");
} catch (err) { log("ERROR: " + err + " (linea " + err.line + ")"); }
})();

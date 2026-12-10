// export_36.jsx - abre el .ai original (sin modificarlo), guarda la copia pacman_sprites_36.ai
// y exporta las 48 mesas a PNG24 con escala 1,5x (36x36 px). No dibuja nada.
#target illustrator
(function () {
var root = new File($.fileName).parent.parent;
var outDir = new Folder(root.fsName + "/sprites_36");
if (!outDir.exists) outDir.create();
var expDir = new Folder(outDir.fsName + "/_export");
if (!expDir.exists) expDir.create();
var logFile = new File(root.fsName + "/scripts/log_36.txt");
function log(s) { logFile.open("a"); logFile.writeln(s); logFile.close(); }
logFile.open("w"); logFile.writeln("inicio export_36"); logFile.close();
try {
  var src = new File("//wsl.localhost/Ubuntu/home/jose/pacman/docs/sprites/pacman_sprites.ai");
  log("origen existe: " + src.exists + " -> " + src.fsName);
  if (!src.exists) return;
  var doc = app.open(src);
  var n = doc.artboards.length, names = [], i;
  for (i = 0; i < n; i++) names.push(doc.artboards[i].name);
  log("mesas: " + n);
  log("nombres: " + names.join(","));
  var r = doc.artboards[0].artboardRect;
  log("mesa0 rect: " + r.join(",") + " modo: " + doc.documentColorSpace);
  doc.saveAs(new File(outDir.fsName + "/pacman_sprites_36.ai"), new IllustratorSaveOptions());
  log("copia guardada: " + doc.fullName.fsName);
  var o = new ExportForScreensOptionsPNG24();
  o.antiAliasing = AntiAliasingMethod.ARTOPTIMIZED;
  o.interlaced = false;
  o.scaleType = ExportForScreensScaleType.SCALEBYFACTOR;
  o.scaleTypeValue = 1.5;
  o.transparency = true;
  doc.exportForScreens(expDir, ExportForScreensType.SE_PNG24, o);
  log("fin ok");
} catch (err) {
  log("ERROR: " + err + " (linea " + err.line + ")");
}
})();

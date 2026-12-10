// inspect_refs.jsx - solo lectura: copia las referencias del proyecto a referencias/ y comprueba el .ai de sprites
#target illustrator
(function () {
var root = new File($.fileName).parent.parent;
var refDir = new Folder(root.fsName + "/referencias"); if (!refDir.exists) refDir.create();
var logFile = new File(root.fsName + "/scripts/log_inspect.txt");
function log(s) { logFile.open("a"); logFile.writeln(s); logFile.close(); }
logFile.open("w"); logFile.writeln("inicio inspect"); logFile.close();
try {
  var d = app.open(new File(root.fsName + "/pacman_sprites.ai"));
  var r = d.artboards[0].artboardRect;
  log("sprites.ai mesas=" + d.artboards.length + " mesa0=" + r.join(",") + " nombre0=" + d.artboards[0].name + " color=" + d.documentColorSpace);
  var r47 = d.artboards[47].artboardRect; log("mesa47=" + r47.join(",") + " " + d.artboards[47].name);
  d.close(SaveOptions.DONOTSAVECHANGES);
} catch (e) { log("ERR sprites: " + e); }
var base = new Folder("//wsl.localhost/Ubuntu/home/jose/pacman/assets/sprites");
log("assets existe: " + base.exists);
var files = base.getFiles("*.png");
log("pngs: " + files.length);
for (var i = 0; i < files.length; i++) {
  var f = files[i];
  var nm = decodeURI(f.name);
  if (!(nm == "menu_background.png" || nm.indexOf("panel_") == 0)) continue;
  try {
    var doc = app.open(f);
    var ab = doc.artboards[0].artboardRect;
    log(nm + " artboard " + (ab[2] - ab[0]) + "x" + (ab[1] - ab[3]) + " pt");
    var o = new ExportOptionsPNG24();
    o.antiAliasing = false; o.transparency = true; o.artBoardClipping = true;
    o.horizontalScale = 100; o.verticalScale = 100;
    doc.exportFile(new File(refDir.fsName + "/" + nm), ExportType.PNG24, o);
    doc.close(SaveOptions.DONOTSAVECHANGES);
  } catch (e2) { log("ERR " + nm + ": " + e2); }
}
log("fin");
})();

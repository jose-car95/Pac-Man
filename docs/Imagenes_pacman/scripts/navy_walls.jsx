#target illustrator
var base="C:/Users/josec/Desktop/Imagenes_pacman/";
var logf=new File(base+"scripts/log_navy.txt"); logf.open("w");
function log(s){logf.writeln(s);}
try{
 log("inicio");
 app.userInteractionLevel=UserInteractionLevel.DONTDISPLAYALERTS;
 var doc=app.open(new File(base+"pacman_sprites.ai"));
 doc.saveAs(new File(base+"pacman_sprites_navy.ai"));
 log("copia creada: "+doc.name+" artboards="+doc.artboards.length);
 var navy=new RGBColor(); navy.red=10; navy.green=15; navy.blue=44;
 var n=0;
 for(var i=0;i<doc.artboards.length;i++){
  var ab=doc.artboards[i]; var nm=ab.name;
  if(nm.indexOf("wall_")!==0) continue;
  doc.artboards.setActiveArtboardIndex(i);
  var r=ab.artboardRect; // l,t,r,b
  var lay=null;
  // capa de paredes
  try{lay=doc.layers.getByName("Paredes");}catch(e){lay=doc.activeLayer;}
  lay.locked=false; lay.visible=true;
  var rc=lay.pathItems.rectangle(r[1],r[0],r[2]-r[0],r[1]-r[3]);
  rc.filled=true; rc.fillColor=navy; rc.stroked=false; rc.opacity=100; rc.name="fondo_navy_"+nm;
  rc.zOrder(ZOrderMethod.SENDTOBACK);
  n++;
 }
 log("rects navy añadidos: "+n);
 doc.save();
 log("guardado navy");
 var ex=new Folder(base+"_export_navy"); if(!ex.exists) ex.create();
 var o=new ExportForScreensOptionsPNG24();
 o.antiAliasing=AntiAliasingMethod.ARTOPTIMIZED; o.scaleType=ExportForScreensScaleType.SCALEBYFACTOR; o.scaleTypeValue=1.5; o.transparency=true;
 doc.exportForScreens(ex,ExportForScreensType.SE_PNG24,o);
 log("exportado");
 log("fin ok");
}catch(e){log("ERR "+e);}
logf.close();

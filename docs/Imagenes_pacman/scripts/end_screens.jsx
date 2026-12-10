#target illustrator
var base="C:/Users/josec/Desktop/Imagenes_pacman/";
var logf=new File(base+"scripts/log_end.txt"); logf.open("w");
function log(s){logf.writeln(s);}
function rgb(h){var c=new RGBColor();c.red=parseInt(h.substr(1,2),16);c.green=parseInt(h.substr(3,2),16);c.blue=parseInt(h.substr(5,2),16);return c;}
try{
 log("inicio");
 app.userInteractionLevel=UserInteractionLevel.DONTDISPLAYALERTS;
 var df=new File(base+"scripts/end_data.js"); df.open("r"); eval(df.read()); df.close();
 for(var i=0;i<app.documents.length;i++){ if(app.documents[i].name=="pacman_end.ai"){app.documents[i].close(SaveOptions.DONOTSAVECHANGES); break;} }
 var names=["end_background_gameover","end_background_victory","title_game_over","title_victory"];
 var doc=app.documents.add(DocumentColorSpace.RGB,1480,900);
 doc.rasterEffectSettings.resolution=72;
 var lay=doc.layers[0]; lay.name="Pixel art";
 var offX=[0,1600,0,1000], offY=[0,0,1000,1000];
 for(var n=0;n<names.length;n++){
  var d=END_DATA[names[n]];
  var ab = (n==0)? doc.artboards[0] : doc.artboards.add([offX[n],-offY[n],offX[n]+d.w,-(offY[n]+d.h)]);
  ab.name=names[n]; ab.artboardRect=[offX[n],-offY[n],offX[n]+d.w,-(offY[n]+d.h)];
  var g=lay.groupItems.add(); g.name=names[n];
  var cs=d.cell, rs=d.rects;
  for(var k=0;k<rs.length;k++){
   var r=rs[k];
   var it=g.pathItems.rectangle(-(offY[n]+r[1]*cs), offX[n]+r[0]*cs, r[2]*cs, r[3]*cs);
   it.stroked=false; it.filled=true; it.fillColor=rgb(r[4]);
  }
  log(names[n]+" "+rs.length);
 }
 doc.saveAs(new File(base+"pacman_end.ai"));
 log("guardado");
 var ex=new Folder(base+"_export_end"); if(!ex.exists) ex.create();
 var o=new ExportForScreensOptionsPNG24();
 o.antiAliasing=AntiAliasingMethod.ARTOPTIMIZED; o.scaleType=ExportForScreensScaleType.SCALEBYFACTOR; o.scaleTypeValue=1; o.transparency=true;
 doc.exportForScreens(ex,ExportForScreensType.SE_PNG24,o);
 log("fin ok");
}catch(e){log("ERR "+e+" line "+e.line);}
logf.close();

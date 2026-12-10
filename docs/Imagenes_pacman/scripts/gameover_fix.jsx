#target illustrator
var base="C:/Users/josec/Desktop/Imagenes_pacman/";
var logf=new File(base+"scripts/log_gofix.txt"); logf.open("w");
function log(s){logf.writeln(s);}
function rgb(h){var c=new RGBColor();c.red=parseInt(h.substr(1,2),16);c.green=parseInt(h.substr(3,2),16);c.blue=parseInt(h.substr(5,2),16);return c;}
try{
 app.userInteractionLevel=UserInteractionLevel.DONTDISPLAYALERTS;
 var df=new File(base+"scripts/gofix_data.js"); df.open("r"); eval(df.read()); df.close();
 for(var i=0;i<app.documents.length;i++){ if(app.documents[i].name=="pacman_game_over_edit.ai"){app.documents[i].close(SaveOptions.DONOTSAVECHANGES); break;} }
 var doc=app.documents.add(DocumentColorSpace.RGB,1480,900);
 doc.rasterEffectSettings.resolution=72;
 doc.artboards[0].name="screen_game_over"; doc.artboards[0].artboardRect=[0,0,1480,-900];
 var lay=doc.layers[0]; lay.name="Pantalla";
 var pi=lay.placedItems.add(); pi.file=new File(base+"maquetas/screen_game_over_editado_usuario.png");
 pi.position=[0,0]; log("base "+pi.width+"x"+pi.height+" pos "+pi.position);
 try{pi.embed();}catch(e1){log("embed ERR "+e1);}
 function R(g,x,y,w,h,col){var p=g.pathItems.rectangle(-y,x,w,h);p.filled=true;p.fillColor=rgb(col);p.stroked=false;return p;}
 var g=lay.groupItems.add(); g.name="pacman_pixelado";
 var P=GOFIX.patch; R(g,P[0],P[1],P[2],P[3],"#000000");
 for(var q=0;q<GOFIX.cells.length;q++){var r=GOFIX.cells[q]; R(g,r[0],r[1],r[2],r[3],r[4]);}
 doc.saveAs(new File(base+"pacman_game_over_edit.ai"));
 var ex=new Folder(base+"maquetas/_gofix_tmp"); if(!ex.exists) ex.create();
 var o=new ExportForScreensOptionsPNG24();
 o.antiAliasing=AntiAliasingMethod.ARTOPTIMIZED; o.scaleType=ExportForScreensScaleType.SCALEBYFACTOR; o.scaleTypeValue=1; o.transparency=false;
 doc.exportForScreens(ex,ExportForScreensType.SE_PNG24,o);
 log("fin ok");
}catch(e){log("ERR "+e+" line "+e.line);}
logf.close();

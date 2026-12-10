#target illustrator
var base="C:/Users/josec/Desktop/Imagenes_pacman/";
var logf=new File(base+"scripts/log_screens.txt"); logf.open("w");
function log(s){logf.writeln(s);}
function rgb(h){var c=new RGBColor();c.red=parseInt(h.substr(1,2),16);c.green=parseInt(h.substr(3,2),16);c.blue=parseInt(h.substr(5,2),16);return c;}
try{
 log("inicio");
 app.userInteractionLevel=UserInteractionLevel.DONTDISPLAYALERTS;
 var df=new File(base+"scripts/screens_data.js"); df.open("r"); eval(df.read()); df.close();
 for(var i=0;i<app.documents.length;i++){ if(app.documents[i].name=="pacman_screens.ai"){app.documents[i].close(SaveOptions.DONOTSAVECHANGES); break;} }
 var W=1480,H=900,GAP=100;
 var doc=app.documents.add(DocumentColorSpace.RGB,W,H);
 doc.rasterEffectSettings.resolution=72;
 var names=["screen_game_over","screen_victory","screen_highscores"], keys=["game_over","victory","highscores"];
 var RING=["#C8F4FF","#A3E9FF","#78CBEB","#4496BE","#3278A1","#275F89","#1F4B73","#193A61","#142C51","#102042","#0D1736","#0A0F2C"];
 function R(g,ox,x,y,w,h,col){var p=g.pathItems.rectangle(-y,ox+x,w,h);p.filled=true;p.fillColor=rgb(col);p.stroked=false;return p;}
 function blur(item,r){try{item.applyEffect('<LiveEffect name="Adobe PSL Gaussian Blur"><Dict data="R blur '+r+' "/></LiveEffect>');}catch(e){log("blur ERR "+e);}}
 var lay=doc.layers[0]; lay.name="Pantallas";
 for(var n=0;n<3;n++){
  var ox=n*(W+GAP);
  var ab=(n==0)?doc.artboards[0]:doc.artboards.add([ox,0,ox+W,-H]);
  ab.name=names[n]; ab.artboardRect=[ox,0,ox+W,-H];
  var d=SCREENS[keys[n]], C=SCREENS.cell;
  var g=lay.groupItems.add(); g.name=names[n];
  var gc=g.groupItems.add(); gc.name="cielo_y_arte";
  for(var q=0;q<d.cells.length;q++){var r=d.cells[q]; R(gc,ox,r[0]*C,r[1]*C,r[2]*C,r[3]*C,r[4]);}
  // cartel: sombra + marco
  var f=d.frame, gf=g.groupItems.add(); gf.name="cartel_marco";
  var s=gf.pathItems.roundedRectangle(-(f.y+8),ox+f.x+8,f.w,f.h,10,10);
  s.filled=true;s.fillColor=rgb("#000000");s.stroked=false;s.opacity=60; blur(s,5.5);
  for(var k=0;k<RING.length;k++){
   var rad=Math.max(0,10-k), p2;
   if(rad>0) p2=gf.pathItems.roundedRectangle(-(f.y+k),ox+f.x+k,f.w-2*k,f.h-2*k,rad,rad); else p2=gf.pathItems.rectangle(-(f.y+k),ox+f.x+k,f.w-2*k,f.h-2*k);
   p2.filled=true;p2.fillColor=rgb(RING[k]);p2.stroked=false;
  }
  var gs2=g.groupItems.add(); gs2.name="sprite_pacman";
  for(q=0;q<d.sprites.length;q++){
   var sp=d.sprites[q];
   var pi=gs2.placedItems.add(); pi.file=new File(base+"scripts/"+sp.file);
   pi.width=sp.size; pi.height=sp.size;
   pi.position=[ox+sp.cx-sp.size/2, -(sp.cy-sp.size/2)];
   pi.rotate(sp.rot);
   log("sprite "+sp.file+" "+pi.width+"x"+pi.height); try{pi.embed();}catch(ee){log("embed ERR "+ee);}
  }
  var go2=g.groupItems.add(); go2.name="disco_acrecion_frente";
  for(q=0;q<d.overlay.length;q++){r=d.overlay[q]; R(go2,ox,r[0]*C,r[1]*C,r[2]*C,r[3]*C,r[4]);}
  var gt=g.groupItems.add(); gt.name="titulo";
  for(q=0;q<d.title.length;q++){r=d.title[q]; R(gt,ox,r[0],r[1],r[2],r[3],r[4]);}
  var gb=g.groupItems.add(); gb.name="caja_texto";
  for(q=0;q<d.box.length;q++){r=d.box[q]; R(gb,ox,r[0],r[1],r[2],r[3],r[4]);}
 }
 doc.saveAs(new File(base+"pacman_screens.ai"));
 // boceto a maquetas
 var ex=new Folder(base+"maquetas/_boceto_screens"); if(!ex.exists) ex.create();
 var o=new ExportForScreensOptionsPNG24();
 o.antiAliasing=AntiAliasingMethod.ARTOPTIMIZED; o.scaleType=ExportForScreensScaleType.SCALEBYFACTOR; o.scaleTypeValue=1; o.transparency=false;
 doc.exportForScreens(ex,ExportForScreensType.SE_PNG24,o);
 log("fin ok");
}catch(e){log("ERR "+e+" line "+e.line);}
logf.close();

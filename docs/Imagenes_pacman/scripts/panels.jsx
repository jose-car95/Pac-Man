#target illustrator
var base="C:/Users/josec/Desktop/Imagenes_pacman/";
var logf=new File(base+"scripts/log_panels.txt"); logf.open("w");
function log(s){logf.writeln(s);}
function rgb(h){var c=new RGBColor();c.red=parseInt(h.substr(1,2),16);c.green=parseInt(h.substr(3,2),16);c.blue=parseInt(h.substr(5,2),16);return c;}
try{
 log("inicio");
 app.userInteractionLevel=UserInteractionLevel.DONTDISPLAYALERTS;
 var df=new File(base+"scripts/panels_data.js"); df.open("r"); eval(df.read()); df.close();
 for(var i=0;i<app.documents.length;i++){ if(app.documents[i].name=="pacman_panels_end.ai"){app.documents[i].close(SaveOptions.DONOTSAVECHANGES); break;} }
 var M=PANELS.margin, PW=PANELS.pw, PH=PANELS.ph, IW=PW+2*M, IH=PH+2*M;
 var doc=app.documents.add(DocumentColorSpace.RGB,IW,IH);
 doc.rasterEffectSettings.resolution=72;
 var layBack=doc.layers[0]; layBack.name="Fondo_boceto (ocultar al exportar)";
 var layPan=doc.layers.add(); layPan.name="Panel";
 var layGuia=doc.layers.add(); layGuia.name="Guia_texto (ocultar al exportar)";
 var NAVY="#0A0F2C";
 var RING=["#C8F4FF","#A3E9FF","#78CBEB","#4496BE","#3278A1","#275F89","#1F4B73","#193A61","#142C51","#102042","#0D1736",NAVY];
 var names=["panel_victory","panel_game_over"], keys=["victory","game_over"], offX=[0,900];
 function R(g,ox,oy,x,y,w,h,col){var p=g.pathItems.rectangle(-(oy+y),ox+x,w,h);p.filled=true;p.fillColor=rgb(col);p.stroked=false;return p;}
 function blur(item,r){try{item.applyEffect('<LiveEffect name="Adobe PSL Gaussian Blur"><Dict data="R blur '+r+' "/></LiveEffect>');}catch(e){log("blur ERR "+e);}}
 for(var n=0;n<2;n++){
  var ox=offX[n], oy=0;
  var ab=(n==0)?doc.artboards[0]:doc.artboards.add([ox,0,ox+IW,-IH]);
  ab.name=names[n]; ab.artboardRect=[ox,0,ox+IW,-IH];
  // fondo de boceto (no se exporta)
  var gb=layBack.groupItems.add(); gb.name="fondo_"+names[n];
  R(gb,ox,oy,0,0,IW,IH,"#0E1A4D");
  var gp=layPan.groupItems.add(); gp.name=names[n];
  // sombra
  var gs=gp.groupItems.add(); gs.name="sombra";
  var s=gs.pathItems.roundedRectangle(-(oy+M+8),ox+M+8,PW,PH,8,8);
  s.filled=true;s.fillColor=rgb("#000000");s.stroked=false;s.opacity=60;s.name="sombra_desenfocada"; blur(s,5.5);
  // marco
  var gm=gp.groupItems.add(); gm.name="marco";
  for(var k=0;k<RING.length;k++){
   var rad=Math.max(0,8-k), w=PW-2*k, h=PH-2*k, p2;
   if(rad>0) p2=gm.pathItems.roundedRectangle(-(oy+M+k),ox+M+k,w,h,rad,rad); else p2=gm.pathItems.rectangle(-(oy+M+k),ox+M+k,w,h);
   p2.filled=true;p2.fillColor=rgb(RING[k]);p2.stroked=false;
   p2.name=(k==RING.length-1)?"relleno":"borde_luminoso_"+k;
  }
  // decoracion
  var d=PANELS[keys[n]];
  var ga=gp.groupItems.add(); ga.name="decoracion";
  var cs=PANELS.cell;
  for(var q=0;q<d.art.length;q++){var r=d.art[q]; R(ga,ox+M,oy+M,r[0]*cs,r[1]*cs,r[2]*cs,r[3]*cs,r[4]);}
  var gt=gp.groupItems.add(); gt.name="cartel";
  var t=d.title;
  for(q=0;q<t.rects.length;q++){r=t.rects[q]; R(gt,ox+M,oy+M,t.ox+r[0]*t.cell,t.oy+r[1]*t.cell,r[2]*t.cell,r[3]*t.cell,r[4]);}
  var gz=gp.groupItems.add(); gz.name="marco_zona_texto";
  for(q=0;q<PANELS.zframe.length;q++){r=PANELS.zframe[q]; R(gz,ox+M,oy+M,r[0],r[1],r[2],r[3],r[4]);}
  // guia del texto (no se exporta)
  var gg=layGuia.groupItems.add(); gg.name="guia_"+names[n];
  var z=PANELS.zone;
  var zr=gg.pathItems.rectangle(-(oy+M+z[1]),ox+M+z[0],z[2],z[3]); zr.filled=false; zr.stroked=true; zr.strokeWidth=2; zr.strokeColor=rgb("#FF00FF"); zr.strokeDashes=[8,6];
  var lines=(n==0)?["SCORE 4250","LEVEL 3","ABEL"]:["SCORE 1230","LEVEL 2","ABEL"];
  for(q=0;q<lines.length;q++){
   var tf=gg.textFrames.add(); tf.contents=lines[q];
   try{tf.textRange.characterAttributes.textFont=app.textFonts.getByName("Consolas-Bold");}catch(e1){try{tf.textRange.characterAttributes.textFont=app.textFonts.getByName("ArialMT");}catch(e2){}}
   tf.textRange.characterAttributes.size=24; tf.textRange.characterAttributes.fillColor=rgb("#FFFFFF");
   tf.left=ox+M+z[0]+(z[2]-lines[q].length*13)/2; tf.top=-(oy+M+z[1]+20+q*46);
  }
  log(names[n]+" ok");
 }
 doc.saveAs(new File(base+"pacman_panels_end.ai"));
 log("guardado");
 log("fin ok");
}catch(e){log("ERR "+e+" line "+e.line);}
logf.close();

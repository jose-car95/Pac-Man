#target illustrator
var base="C:/Users/josec/Desktop/Imagenes_pacman/";
var logf=new File(base+"scripts/log_boceto.txt"); logf.open("w");
try{
 var doc=app.activeDocument;
 var ex=new Folder(base+"maquetas/_boceto_tmp"); if(!ex.exists) ex.create();
 var o=new ExportForScreensOptionsPNG24();
 o.antiAliasing=AntiAliasingMethod.ARTOPTIMIZED; o.scaleType=ExportForScreensScaleType.SCALEBYFACTOR; o.scaleTypeValue=1; o.transparency=true;
 doc.exportForScreens(ex,ExportForScreensType.SE_PNG24,o);
 logf.writeln("fin ok "+doc.name);
}catch(e){logf.writeln("ERR "+e);}
logf.close();

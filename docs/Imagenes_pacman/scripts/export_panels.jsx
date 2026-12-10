#target illustrator
var base="C:/Users/josec/Desktop/Imagenes_pacman/";
var logf=new File(base+"scripts/log_export_panels.txt"); logf.open("w");
try{
 var doc=app.activeDocument;
 if(doc.name!="pacman_panels_end.ai") throw new Error("documento activo: "+doc.name);
 var lb=doc.layers.getByName("Fondo_boceto (ocultar al exportar)");
 var lg=doc.layers.getByName("Guia_texto (ocultar al exportar)");
 lb.visible=false; lg.visible=false;
 var ex=new Folder(base+"_export_panels"); if(!ex.exists) ex.create();
 var o=new ExportForScreensOptionsPNG24();
 o.antiAliasing=AntiAliasingMethod.ARTOPTIMIZED; o.scaleType=ExportForScreensScaleType.SCALEBYFACTOR; o.scaleTypeValue=1; o.transparency=true;
 doc.exportForScreens(ex,ExportForScreensType.SE_PNG24,o);
 lb.visible=true; lg.visible=true;
 doc.save();
 logf.writeln("fin ok");
}catch(e){logf.writeln("ERR "+e);}
logf.close();

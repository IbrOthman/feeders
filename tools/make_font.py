from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
def conv(src,dst):
    f=TTFont(src)
    gs=f.getGlyphSet(); order=f.getGlyphOrder(); glyf={}
    for n in order:
        p=TTGlyphPen(gs); gs[n].draw(Cu2QuPen(p,1.0,reverse_direction=True)); glyf[n]=p.glyph()
    f['loca']=newTable('loca'); t=f['glyf']=newTable('glyf'); t.glyphOrder=order; t.glyphs=glyf
    del f['CFF ']
    if 'VORG' in f: del f['VORG']
    m=f['maxp']=newTable('maxp'); m.tableVersion=0x00010000
    for k in ('maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements'): setattr(m,k,0)
    m.maxZones=1; m.numGlyphs=len(order)
    f['head'].glyphDataFormat=0; f['post'].formatType=2.0; f['post'].extraNames=[]; f['post'].mapping={}; f['post'].glyphOrder=order
    f.sfntVersion='\x00\x01\x00\x00'; f.save(dst); print(dst,'saved')
conv('/usr/share/fonts/opentype/inter/Inter-Light.otf','Inter-Light.ttf')
conv('/usr/share/fonts/opentype/inter/Inter-Medium.otf','Inter-Medium.ttf')
conv('/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyreheroscn-bold.otf','TitleBold.ttf')

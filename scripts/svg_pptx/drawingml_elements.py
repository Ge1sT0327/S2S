"""DrawingML element converters."""
import html
from scripts.svg_pptx.drawingml_utils import px_to_emu, parse_color, parse_font_size, estimate_text_width_px
from scripts.svg_pptx.drawingml_styles import build_fill_xml, build_stroke_xml

def _escape_xml(text):
    return html.escape(text, quote=False)

def _parse_font_family(raw):
    if not raw: return 'Microsoft YaHei'
    return raw.split(',')[0].strip().strip(chr(34)+chr(39))

def convert_rect(elem, ctx):
    x, y = elem.get('x',0), elem.get('y',0)
    w, h = elem.get('width',0), elem.get('height',0)
    rx = elem.get('rx',0) or elem.get('ry',0)
    st = 'roundRect' if rx else 'rect'
    fh, fo = parse_color(elem.get('fill','#ffffff'))
    sh, so = parse_color(elem.get('stroke','none'))
    sw = float(elem.get('stroke-width',0))
    fx = build_fill_xml(fh, fo)
    lx = build_stroke_xml(sh, sw, so)
    nid = ctx.next_id()
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{nid}" name="r{nid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{px_to_emu(x+ctx.offset_x)}" y="{px_to_emu(y+ctx.offset_y)}"/><a:ext cx="{px_to_emu(w)}" cy="{px_to_emu(h)}"/></a:xfrm><a:prstGeom prst="{st}"><a:avLst/></a:prstGeom>{fx}{lx}</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'

def convert_text(elem, ctx):
    x = float(elem.get('x',0)); y = float(elem.get('y',0))
    fs = parse_font_size(elem.get('font-size','18px'))
    ff = _parse_font_family(elem.get('font-family','Microsoft YaHei'))
    fw = elem.get('font-weight','normal')
    ta = elem.get('text-anchor','start')
    fh, fo = parse_color(elem.get('fill','#000000'))
    tc = elem.get('_text','')
    am = {'start':'t','middle':'ctr','end':'b'}
    an = am.get(ta,'t')
    sz = int(fs*100)
    b = '1' if fw in ('bold','700','600') else '0'
    tw = estimate_text_width_px(tc, fs)
    th = fs * 1.5 * max(1, tc.count(chr(92)+'n')+1)
    le = px_to_emu(x+ctx.offset_x)
    te = px_to_emu(y+ctx.offset_y-fs*0.2)
    we = px_to_emu(max(tw+40,80))
    he = px_to_emu(max(th+10,30))
    if ta == 'middle': le = px_to_emu(x-tw/2+ctx.offset_x)
    nid = ctx.next_id()
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{nid}" name="t{nid}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{le}" y="{int(te)}"/><a:ext cx="{we}" cy="{he}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr><p:txBody><a:bodyPr anchor="{an}" vert="horz" wrap="square"/><a:lstStyle/><a:p><a:pPr marL="0" marR="0" lvl="0" indent="0" algn="l"/><a:r><a:rPr lang="zh-CN" sz="{sz}" b="{b}"><a:solidFill><a:srgbClr val="{fh.lstrip('#')}"/></a:solidFill><a:latin typeface="{ff}"/><a:ea typeface="{ff}"/></a:rPr><a:t>{html.escape(tc, quote=False)}</a:t></a:r></a:p></p:txBody></p:sp>'

def convert_image(elem, ctx):
    x, y = elem.get('x',0), elem.get('y',0)
    w, h = elem.get('width',0), elem.get('height',0)
    href = elem.get('href','')
    rid = ctx.add_image(href) if href else 'rId1'
    nid = ctx.next_id()
    return f'<p:pic><p:nvPicPr><p:cNvPr id="{nid}" name="i{nid}"/><p:cNvPicPr/><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="{rid}"/><a:srcRect/><a:stretch/></p:blipFill><p:spPr><a:xfrm><a:off x="{px_to_emu(x+ctx.offset_x)}" y="{px_to_emu(y+ctx.offset_y)}"/><a:ext cx="{px_to_emu(w)}" cy="{px_to_emu(h)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr></p:pic>'

def convert_circle(elem, ctx):
    cx, cy = elem.get('cx',0), elem.get('cy',0)
    r = elem.get('r',0)
    fh, fo = parse_color(elem.get('fill','#ffffff'))
    sh, so = parse_color(elem.get('stroke','none'))
    sw = float(elem.get('stroke-width',0))
    fx = build_fill_xml(fh, fo)
    lx = build_stroke_xml(sh, sw, so)
    nid = ctx.next_id()
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{nid}" name="c{nid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{px_to_emu(cx-r+ctx.offset_x)}" y="{px_to_emu(cy-r+ctx.offset_y)}"/><a:ext cx="{px_to_emu(r*2)}" cy="{px_to_emu(r*2)}"/></a:xfrm><a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>{fx}{lx}</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'

ELEMENT_CONVERTERS = {
    'rect': convert_rect, 'text': convert_text, 'image': convert_image,
    'circle': convert_circle, 'ellipse': convert_circle, 'line': convert_circle,
}

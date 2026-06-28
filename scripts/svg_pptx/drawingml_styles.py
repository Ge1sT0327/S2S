"""DrawingML style builders — fill, stroke, effect XML."""
from __future__ import annotations
from typing import Optional, Tuple
from scripts.svg_pptx.drawingml_utils import parse_color

def build_solid_fill(hex_color: str, opacity: float = 1.0) -> str:
    """<a:solidFill> with optional alpha."""
    c = hex_color.lstrip('#')
    parts = []
    parts.append(f'<a:solidFill>')
    parts.append(f'<a:srgbClr val="{c}">')
    if opacity < 1.0:
        alpha_pct = int(round(opacity * 100000))
        parts.append(f'<a:alpha val="{alpha_pct}"/>')
    parts.append('</a:srgbClr>')
    parts.append('</a:solidFill>')
    return ''.join(parts)

def build_gradient_fill(gradient_data: dict) -> str:
    """Build <a:gradFill> from gradient dict."""
    gtype = gradient_data.get('type', 'linear')
    stops = gradient_data.get('stops', [])
    angle = gradient_data.get('angle', 0)
    gtype_map = {'linear': 'linear', 'radial': 'circle'}
    dml_type = gtype_map.get(gtype, 'linear')

    parts = ['<a:gradFill>']
    parts.append(f'<a:gsLst>')
    for stop in stops:
        c = parse_color(stop.get('color', '#000'))[0].lstrip('#')
        pos = int(stop.get('offset', 0) * 1000)
        parts.append(f'<a:gs pos="{pos}">')
        parts.append(f'<a:srgbClr val="{c}"/>')
        parts.append('</a:gs>')
    parts.append('</a:gsLst>')

    if dml_type == 'linear':
        angle_emu = int(angle * 60000)
        parts.append(f'<a:lin ang="{angle_emu}"/>')
    else:
        parts.append('<a:path path="circle">')
        parts.append('<a:fillToRect/>')
        parts.append('</a:path>')
    parts.append('</a:gradFill>')
    return ''.join(parts)

def build_fill_xml(fill_color: str, fill_opacity: float = 1.0) -> str:
    """Build complete fill XML."""
    if not fill_color or fill_color == 'none' or fill_opacity == 0:
        return '<a:noFill/>'
    return build_solid_fill(fill_color, fill_opacity)

def build_stroke_xml(stroke_color: str, stroke_width: float = 1.0,
                     stroke_opacity: float = 1.0,
                     stroke_dasharray: str = "") -> str:
    """Build <a:ln> stroke XML."""
    if not stroke_color or stroke_color == 'none' or stroke_opacity == 0:
        return '<a:ln w="0"><a:noFill/></a:ln>'
    c = stroke_color.lstrip('#')
    w_emu = int(round(stroke_width * 12700))
    parts = [f'<a:ln w="{w_emu}">']
    parts.append(f'<a:solidFill><a:srgbClr val="{c}">')
    if stroke_opacity < 1.0:
        alpha_pct = int(round(stroke_opacity * 100000))
        parts.append(f'<a:alpha val="{alpha_pct}"/>')
    parts.append('</a:srgbClr></a:solidFill>')
    if stroke_dasharray:
        parts.append('<a:prstDash val="dash"/>')
    parts.append('</a:ln>')
    return ''.join(parts)

def build_effect_xml(effect_type: str, params: dict) -> str:
    """Build <a:effectLst> for shadow/glow."""
    if effect_type == 'shadow':
        dx = params.get('dx', 0)
        dy = params.get('dy', 6)
        blur = params.get('blur', 8)
        opacity = params.get('opacity', 0.15)
        color = params.get('color', '#000000').lstrip('#')
        alpha_pct = int(round(opacity * 100000))
        return (
            f'<a:effectLst>'
            f'<a:outerShdw blurRad="{int(blur * 12700)}" dist="{int(abs(dy) * 12700)}" '
            f'dir="{2700000 if dy > 0 else 900000}" algn="ctr">'
            f'<a:srgbClr val="{color}"><a:alpha val="{alpha_pct}"/></a:srgbClr>'
            f'</a:outerShdw>'
            f'</a:effectLst>'
        )
    if effect_type == 'glow':
        blur = params.get('blur', 8)
        color = params.get('color', '#6c5ce7').lstrip('#')
        alpha_pct = int(round(params.get('opacity', 0.4) * 100000))
        return (
            f'<a:effectLst>'
            f'<a:glow rad="{int(blur * 12700)}">'
            f'<a:srgbClr val="{color}"><a:alpha val="{alpha_pct}"/></a:srgbClr>'
            f'</a:glow>'
            f'</a:effectLst>'
        )
    if effect_type == 'reflection':
        alpha_pct = int(round(params.get('opacity', 0.25) * 100000))
        return (
            f'<a:effectLst>'
            f'<a:reflection blurRad="0.5" stA="0" endA="{alpha_pct}" '
            f'endPos="47000" stPos="0" dist="0" dir="5400000"/>'
            f'</a:effectLst>'
        )
    return ''

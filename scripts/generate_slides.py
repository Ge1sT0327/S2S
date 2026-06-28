"""根据 JSON 描述生成 PPT（支持模板填充和 SVG 设计两种模式）。

此模块已重构为模块化结构，核心逻辑位于 scripts/ppt_processing/ 子包中。
本文件保留为向后兼容的入口点和 CLI 接口。
"""

import argparse
import json
import shutil
from pathlib import Path
from typing import Dict, Optional

# 从子模块导入核心功能
from scripts.ppt_processing import (
    # 主要入口函数
    render_slides,
    build_from_json,
    fill_slide,
    create_run_dir,
    # 工具函数（向后兼容导出）
    flatten_content,
    delete_empty_group_shapes,
    # 常量（向后兼容导出）
    NSMAP,
    P_NS,
    SLIDE_RE,
    TAG_RE,
    SUFFIXES,
    PLACEHOLDER_KEYWORDS,
    SUBTITLE_TEXTS,
    IGNORE_KEYWORDS,
    EXPANDABLE_KEYWORDS,
    MANUAL_NAME_MAP,
    EMU_PER_PT,
    H_PADDING,
)

# 向后兼容：导出带下划线前缀的内部函数名
_create_run_dir = create_run_dir
_fill_slide = fill_slide
_flatten_content = flatten_content
_delete_empty_group_shapes = delete_empty_group_shapes


def render_slides_svg(
    config: dict,
    run_dir: Path,
    llm,
    output_name: str = "slides.pptx",
    canvas_fmt: str = "ppt169",
    palette: str = "professional",
    industry: str = "",
    user_context: str = "",
    image_dir: Optional[Path] = None,
    brand_name: str = "",
    brand_dir: str = "",
    brand_logo: str = "",
    brand_background: str = "",
    brand_watermark: str = "",
    brand_footer: str = "",
) -> dict:
    """Generate PPTX using SVG design pipeline (LLM-driven).

    This is the new high-quality path that generates SVG slides with
    a locked design spec, then converts to native PPTX shapes.

    Args:
        config: PPT page config dict with "ppt_pages" key
        run_dir: Output directory
        llm: LLM client instance
        output_name: Output PPTX filename
        canvas_fmt: Canvas format ("ppt169" or "ppt43")
        palette: Color palette name
        industry: Industry color override
        user_context: Context string for the LLM
        image_dir: Directory containing images

    Returns:
        dict with "output_path" key
    """
    from scripts.svg_pptx.slide_designer import SlideDesigner, SpecLock
    from scripts.svg_pptx.svg_to_pptx import svg_to_pptx

    run_dir.mkdir(parents=True, exist_ok=True)

    # Build design spec
    spec = SpecLock(palette_name=palette, industry=industry, canvas_fmt=canvas_fmt)

    # Collect images
    image_paths = []
    if image_dir and image_dir.exists():
        image_paths = sorted(str(p) for p in image_dir.glob("*")
                           if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".svg"))

    # Design slides
    # Load brand profile if specified
    brand = None
    if brand_name or brand_logo or brand_background or brand_dir:
        from scripts.svg_pptx.brand_assets import load_brand
        brand = load_brand(
            name=brand_name or "generic",
            brand_dir=brand_dir,
            logo=brand_logo,
            background=brand_background,
            watermark=brand_watermark,
            footer=brand_footer,
        )
        # Override palette colors with brand colors
        if brand.primary:
            spec.colors["primary"] = brand.primary
        if brand.accent:
            spec.colors["accent"] = brand.accent
        if brand.title_font:
            spec.font_family = brand.title_font
        print(f"  [Brand] Loaded: {brand.name} logo={brand.has_logo} bg={brand.has_background}")

    designer = SlideDesigner(llm, spec, user_context=user_context, image_paths=image_paths, brand=brand)
    ppt_pages = config.get("ppt_pages", [])
    output_path = designer.design_and_export(ppt_pages, run_dir, output_name)

    return {"output_path": str(output_path)}


def main():
    """CLI 入口函数。"""
    parser = argparse.ArgumentParser(description="读取 JSON 并填充模板生成 PPT")
    parser.add_argument("--template", required=True, help="模板 PPTX 路径")
    parser.add_argument("--json", required=True, help="描述内容的 JSON 文件")
    parser.add_argument(
        "--output", default="final_output.pptx", help="输出 PPTX 文件名或路径"
    )
    parser.add_argument(
        "--run-dir", default=None, help="输出 run 目录（默认 temp/run-...）"
    )
    args = parser.parse_args()

    config = json.loads(Path(args.json).read_text(encoding="utf-8"))
    run_dir = Path(args.run_dir) if args.run_dir else None
    result = render_slides(
        Path(args.template), config, Path(args.output).name, run_dir
    )
    final_path = result["output_path"]

    if Path(args.output).is_absolute():
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(final_path, Path(args.output))
        print(f"📄 另存为：{args.output}")

    print(f"🎯 已根据内容生成 PPT：{final_path}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Composite animated cyan-blue ocean waves directly into Platane/snk SVGs and hide the progress bar."""
import re
import sys
from pathlib import Path

WAVE_DEFS_AND_BACK = """<defs>
  <linearGradient id="oceanBackGrad" x1="100%" y1="0%" x2="0%" y2="0%">
    <stop offset="0%" stop-color="#61DAFB" stop-opacity="0.28"/>
    <stop offset="50%" stop-color="#2B90FF" stop-opacity="0.34"/>
    <stop offset="100%" stop-color="#1D4ED8" stop-opacity="0.28"/>
  </linearGradient>
  <linearGradient id="oceanFrontGrad" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#1D4ED8" stop-opacity="0.62"/>
    <stop offset="50%" stop-color="#2B90FF" stop-opacity="0.68"/>
    <stop offset="100%" stop-color="#61DAFB" stop-opacity="0.62"/>
  </linearGradient>
  <linearGradient id="oceanCrestGrad" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#61DAFB" stop-opacity="0.0"/>
    <stop offset="30%" stop-color="#61DAFB" stop-opacity="0.75"/>
    <stop offset="70%" stop-color="#2B90FF" stop-opacity="0.75"/>
    <stop offset="100%" stop-color="#61DAFB" stop-opacity="0.0"/>
  </linearGradient>
</defs>
<path fill="url(#oceanBackGrad)">
  <animate attributeName="d" dur="9s" repeatCount="indefinite" values="
    M-16,96 C160,68 340,122 520,92 C680,64 780,116 864,90 L864,172 L-16,172 Z;
    M-16,86 C180,118 360,66 540,98 C700,126 790,74 864,96 L864,172 L-16,172 Z;
    M-16,96 C160,68 340,122 520,92 C680,64 780,116 864,90 L864,172 L-16,172 Z
  "/>
</path>"""

WAVE_FRONT = """<path fill="url(#oceanFrontGrad)">
  <animate attributeName="d" dur="6.5s" repeatCount="indefinite" values="
    M-16,108 C140,132 310,88 490,110 C660,134 770,92 864,108 L864,172 L-16,172 Z;
    M-16,102 C160,82 330,130 510,104 C680,82 780,128 864,104 L864,172 L-16,172 Z;
    M-16,108 C140,132 310,88 490,110 C660,134 770,92 864,108 L864,172 L-16,172 Z
  "/>
</path>
<path fill="none" stroke="url(#oceanCrestGrad)" stroke-width="2">
  <animate attributeName="d" dur="6.5s" repeatCount="indefinite" values="
    M-16,108 C140,132 310,88 490,110 C660,134 770,92 864,108;
    M-16,102 C160,82 330,130 510,104 C680,82 780,128 864,104;
    M-16,108 C140,132 310,88 490,110 C660,134 770,92 864,108
  "/>
</path>"""


def composite_svg(svg_path: Path) -> None:
    content = svg_path.read_text(encoding="utf-8")

    # Compact viewBox now that the bottom progress bar is removed (y: -32..172)
    content = re.sub(
        r'viewBox="-16 -32 880 \d+"',
        'viewBox="-16 -32 880 204"',
        content,
        count=1,
    )
    content = re.sub(
        r'height="\d+"',
        'height="204"',
        content,
        count=1,
    )

    # Match snake accent to profile ocean cyan (#38BDF8)
    content = re.sub(r"--cs:[^;}\"]+", "--cs:#38BDF8", content, count=1)

    if "</style>" not in content or "</svg>" not in content:
        raise ValueError(f"Unexpected SVG structure in {svg_path}")

    # Hide bottom progress bar cleanly via CSS + remove its <rect class="u ..."/> nodes
    content = re.sub(r'<rect class="u\b[^"]*"[^>]*/>', "", content)
    content = content.replace("</style>", f".u{{display:none!important}}</style>{WAVE_DEFS_AND_BACK}", 1)

    # Inject front translucent wave right before </svg>
    idx = content.rfind("</svg>")
    content = content[:idx] + WAVE_FRONT + content[idx:]

    svg_path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        p = Path(arg)
        composite_svg(p)
        print(f"Composited wave (progress bar hidden) into {p}")

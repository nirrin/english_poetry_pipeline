"""Generate high-resolution SVG visualization of Era Outlier & Abstention Diagnostics.
Saves to outputs/topic_discovery/era_outlier_abstention_comparison.svg and data/topics/.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def generate_era_outlier_svg():
    data_path = ROOT / "data/topics/era_author_outlier_diagnostics.json"
    with open(data_path, "r", encoding="utf-8") as f:
        diag = json.load(f)

    eras = diag["eras"]
    
    # SVG dimensions
    width = 1100
    height = 560
    
    svg = []
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" style="background:#090E1A; font-family:-apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Helvetica, Arial, sans-serif;">')
    
    # Styles
    svg.append("""
      <defs>
        <linearGradient id="bgGrad" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#0E1626" />
          <stop offset="100%" stop-color="#070B14" />
        </linearGradient>
        <linearGradient id="romanticGrad" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#38BDF8" />
          <stop offset="100%" stop-color="#0284C7" />
        </linearGradient>
        <linearGradient id="earlyVicGrad" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#34D399" />
          <stop offset="100%" stop-color="#059669" />
        </linearGradient>
        <linearGradient id="lateVicGrad" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#FBBF24" />
          <stop offset="100%" stop-color="#D97706" />
        </linearGradient>
        <linearGradient id="modernistGrad" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#F87171" />
          <stop offset="100%" stop-color="#DC2626" />
        </linearGradient>
        <filter id="cardShadow" x="-10%" y="-10%" width="120%" height="120%">
          <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.4" />
        </filter>
      </defs>
    """)
    
    # Background
    svg.append(f'<rect width="{width}" height="{height}" fill="url(#bgGrad)" />')
    
    # Header
    svg.append("""
      <g transform="translate(40, 45)">
        <text x="0" y="0" fill="#38BDF8" font-size="12" font-weight="700" letter-spacing="0.1em" text-transform="uppercase">Corpus Boundary Diagnostics &bull; 8,955 Historical Poems across 89 Authors</text>
        <text x="0" y="28" fill="#FFFFFF" font-size="22" font-weight="700">Outlier &amp; Abstention Dynamics across Four Canonical Literary Eras</text>
        <text x="0" y="48" fill="#94A3B8" font-size="13">Tracking the quantitative collapse of shared poetic conventions: Abstention rates double from 17.5% (Romantic) to 40.9% (Modernist).</text>
      </g>
    """)
    
    # Four Era Columns
    era_keys = [
        ("Romantic (1790s–1830s)", "url(#romanticGrad)", "#38BDF8", "Unified Pastoral & Sublime", "Low Idiosyncrasy & Tight Genre Adherence"),
        ("Early Victorian (1840s–1860s)", "url(#earlyVicGrad)", "#34D399", "Industrial & Monologue Rise", "Emergence of Idiosyncratic Poetic Registers"),
        ("Late Victorian / Decadence (1870s–1890s)", "url(#lateVicGrad)", "#FBBF24", "Aestheticism & Decadence", "Sustained Mid-Range Idiosyncrasy"),
        ("Modernist (1900s–1920s)", "url(#modernistGrad)", "#F87171", "Radical Thematic Collage", "Collapse of Shared Canonical Templates"),
    ]
    
    col_w = 230
    gap = 26
    start_x = 40
    start_y = 125
    
    # Max bar height for 50%
    chart_h = 160
    max_rate = 50.0
    
    for i, (k, grad, color, subhead, desc) in enumerate(era_keys):
        ed = eras[k]
        x = start_x + i * (col_w + gap)
        
        # Card Background
        svg.append(f"""
          <rect x="{x}" y="{start_y}" width="{col_w}" height="280" rx="8" fill="#0E1626" stroke="#1F2E4A" stroke-width="1" filter="url(#cardShadow)" />
          <rect x="{x}" y="{start_y}" width="{col_w}" height="4" fill="{color}" rx="2" />
        """)
        
        # Era Title
        short_name = k.split("(")[0].strip()
        dates = "(" + k.split("(")[1]
        svg.append(f"""
          <text x="{x + 14}" y="{start_y + 26}" fill="#FFFFFF" font-size="14" font-weight="700">{short_name}</text>
          <text x="{x + 14}" y="{start_y + 42}" fill="#64748B" font-size="11" font-family="monospace">{dates}</text>
          <text x="{x + 14}" y="{start_y + 60}" fill="{color}" font-size="11" font-weight="600">{subhead}</text>
        """)
        
        # Bar comparison area
        bar_base_y = start_y + 200
        
        # Abstain bar
        ab_pct = ed["abstain_pct"]
        ab_h = (ab_pct / max_rate) * chart_h
        ab_y = bar_base_y - ab_h
        
        # Outlier bar
        out_pct = ed["outlier_pct"]
        out_h = max(3, (out_pct / max_rate) * chart_h)
        out_y = bar_base_y - out_h
        
        # Grid baseline
        svg.append(f'<line x1="{x + 14}" y1="{bar_base_y}" x2="{x + col_w - 14}" y2="{bar_base_y}" stroke="#1F2E4A" stroke-width="1" />')
        
        # Bars
        svg.append(f"""
          <!-- Abstain Bar -->
          <rect x="{x + 35}" y="{ab_y}" width="65" height="{ab_h}" rx="4" fill="{grad}" />
          <text x="{x + 67}" y="{ab_y - 6}" fill="#FFFFFF" font-size="13" font-weight="700" font-family="monospace" text-anchor="middle">{ab_pct:.1f}%</text>
          <text x="{x + 67}" y="{bar_base_y + 16}" fill="#94A3B8" font-size="10" text-anchor="middle">Abstain</text>

          <!-- Outlier Bar -->
          <rect x="{x + 125}" y="{out_y}" width="45" height="{out_h}" rx="4" fill="#64748B" opacity="0.8" />
          <text x="{x + 147}" y="{out_y - 6}" fill="#CBD5E1" font-size="11" font-weight="600" font-family="monospace" text-anchor="middle">{out_pct:.1f}%</text>
          <text x="{x + 147}" y="{bar_base_y + 16}" fill="#64748B" font-size="10" text-anchor="middle">Outlier</text>
        """)
        
        # Stats summary row
        svg.append(f"""
          <g transform="translate({x + 14}, {start_y + 236})">
            <text x="0" y="0" fill="#64748B" font-size="10.5">Poems: <tspan fill="#E2E8F0" font-weight="700">{ed['n_poems']:,}</tspan></text>
            <text x="100" y="0" fill="#64748B" font-size="10.5">Entropy: <tspan fill="#E2E8F0" font-weight="700">{ed['mean_entropy']:.3f}</tspan></text>
            <text x="0" y="18" fill="#94A3B8" font-size="10">{desc}</text>
          </g>
        """)

    # Bottom Callout Grid: Canon Poets Contrast
    svg.append("""
      <g transform="translate(40, 430)">
        <rect width="1020" height="95" rx="8" fill="#0B1120" stroke="#1F2E4A" stroke-width="1" />
        
        <!-- Pillar 1: High Conformity -->
        <g transform="translate(20, 20)">
          <circle cx="6" cy="6" r="6" fill="#34D399" />
          <text x="20" y="10" fill="#34D399" font-size="12" font-weight="700">HIGH CONFORMITY (GENRE ADHERENCE)</text>
          <text x="20" y="30" fill="#CBD5E1" font-size="11.5">Bryant (14.5%) &bull; Tennyson (15.9%) &bull; Hemans (19.8%) &bull; Teasdale (23.1%)</text>
          <text x="20" y="46" fill="#64748B" font-size="10.5">Deeply anchored in canon metric, elegy, and devotional conventions.</text>
        </g>

        <!-- Pillar 2: Canonical Synthesis -->
        <g transform="translate(360, 20)">
          <circle cx="6" cy="6" r="6" fill="#60A5FA" />
          <text x="20" y="10" fill="#60A5FA" font-size="12" font-weight="700">CANONICAL SYNTHESIS (BALANCED)</text>
          <text x="20" y="30" fill="#CBD5E1" font-size="11.5">Wordsworth (25.3%) &bull; Rossetti (31.2%) &bull; Hardy (34.8%) &bull; Yeats (39.5%)</text>
          <text x="20" y="46" fill="#64748B" font-size="10.5">Mastery across multiple thematic pillars without genre repudiation.</text>
        </g>

        <!-- Pillar 3: Anti-Genre & Recovery -->
        <g transform="translate(700, 20)">
          <circle cx="6" cy="6" r="6" fill="#F87171" />
          <text x="20" y="10" fill="#F87171" font-size="12" font-weight="700">ANTI-GENRE / IDIOSYNCRATIC</text>
          <text x="20" y="30" fill="#CBD5E1" font-size="11.5">Moore (75.0%) &bull; Stevens (65.8%) &bull; Dickinson (65.5%) &bull; Eliot (51.2%)</text>
          <text x="20" y="46" fill="#64748B" font-size="10.5">Lear: 87.6% global abstain &rarr; 8.0% in isolated 19th-c. nonsense manifold.</text>
        </g>
      </g>
    """)
    
    svg.append('</svg>')
    
    svg_content = "\n".join(svg)
    
    # Save to targets
    target1 = ROOT / "outputs/topic_discovery/era_outlier_abstention_comparison.svg"
    target2 = ROOT / "data/topics/era_outlier_abstention_comparison.svg"
    
    with open(target1, "w", encoding="utf-8") as f:
        f.write(svg_content)
    with open(target2, "w", encoding="utf-8") as f:
        f.write(svg_content)
        
    print(f"Generated {target1} ({len(svg_content)} bytes)")
    print(f"Generated {target2} ({len(svg_content)} bytes)")

if __name__ == "__main__":
    generate_era_outlier_svg()

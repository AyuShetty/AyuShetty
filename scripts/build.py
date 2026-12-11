"""Build the AYU.OS GitHub profile README and its tracked visual assets.

The public README is intentionally written as normal GitHub-flavoured Markdown.
SVG is generated as standalone files and referenced with relative image links;
raw XML is never embedded in README.md because GitHub renders that as text.
"""
from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets" / "profile"
DIST_DIR = ROOT / "dist"


def load_json(path: Path) -> dict:
    """Load a JSON data file, returning an empty object when it is absent."""
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def text(value: object) -> str:
    """Escape user-controlled values for SVG text nodes."""
    return html.escape(str(value), quote=False)


def build_hero(profile: dict, meta: dict) -> str:
    """Create a static, crisp, GitHub-safe SVG hero banner."""
    name = text(profile.get("name", "Ayush N Shetty"))
    title = text(profile.get("title", "Software Engineer · Full-Stack & AI Systems"))
    subtitle_value = str(profile.get("subtitle", "Full-Stack Web · Local & Agentic AI · Ethereum Tooling"))
    subtitle = text(subtitle_value)
    location = text(profile.get("location", "Bengaluru, India"))
    website = text(str(profile.get("website", "https://ayushetty.me")).replace("https://", ""))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 250" role="img" aria-labelledby="title desc">
  <title id="title">{name} | {title}</title>
  <desc id="desc">{subtitle}</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#09090b"/>
      <stop offset="0.58" stop-color="#0f172a"/>
      <stop offset="1" stop-color="#18181b"/>
    </linearGradient>
    <linearGradient id="accent-line" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ef4444"/>
      <stop offset="0.55" stop-color="#f97316"/>
      <stop offset="1" stop-color="#f59e0b" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#ffffff" stroke-opacity="0.045" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="1200" height="250" rx="20" fill="url(#bg)"/>
  <rect width="1200" height="250" rx="20" fill="url(#grid)"/>
  <rect x="1" y="1" width="1198" height="248" rx="19" fill="none" stroke="#ffffff" stroke-opacity="0.12"/>
  <path d="M 0 210 C 260 155, 520 238, 820 175 S 1090 135, 1200 165" fill="none" stroke="url(#accent-line)" stroke-width="2" opacity="0.85"/>
  <rect x="64" y="48" width="6" height="154" rx="3" fill="#ef4444"/>
  <rect x="852" y="46" width="284" height="32" rx="16" fill="#09090b" fill-opacity="0.7" stroke="#22c55e" stroke-opacity="0.45"/>
  <circle cx="872" cy="62" r="4.5" fill="#22c55e"/>
  <text x="886" y="66" fill="#e2e8f0" font-family="Courier New, Courier, monospace" font-size="12" letter-spacing="1">OPEN TO FULL-TIME SWE ROLES</text>
  <text x="96" y="96" fill="#f8fafc" font-family="Arial, Helvetica, sans-serif" font-size="40" font-weight="700">{name}</text>
  <text x="96" y="136" fill="#fca5a5" font-family="Courier New, Courier, monospace" font-size="16" letter-spacing="0.5">{title}</text>
  <text x="96" y="172" fill="#cbd5e1" font-family="Arial, Helvetica, sans-serif" font-size="16">{subtitle}</text>
  <text x="96" y="204" fill="#94a3b8" font-family="Courier New, Courier, monospace" font-size="13">{location}  |  {website}  |  2026 B.Tech ISE</text>
</svg>
'''


def write_assets(profile: dict, meta: dict) -> None:
    """Refresh tracked SVG profile banner."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "hero.svg").write_text(build_hero(profile, meta), encoding="utf-8")


def _format_project_row(project: dict) -> str:
    title = project.get("title", project.get("name", "Project"))
    repo = project.get("repo_url", "")
    demo = project.get("demo_url", "")
    links = []
    if repo:
        links.append(f"[Repo]({repo})")
    if demo:
        links.append(f"[Live]({demo})")
    if not links:
        links.append("Private / Local")
    stack = " · ".join(f"`{item}`" for item in project.get("tech_stack", [])[:5])
    description = project.get("description", "").replace("|", "\\|")
    primary_url = demo or repo
    title_cell = f"[{title}]({primary_url})" if primary_url else title
    return f"| **{title_cell}** | {description} | {stack} | {' · '.join(links)} |"


def project_rows(projects: dict) -> list[str]:
    return [
        _format_project_row(project)
        for project in projects.get("featured", [])
        if project.get("featured", True)
    ]


def archive_project_rows(projects: dict) -> list[str]:
    return [
        _format_project_row(project)
        for project in projects.get("featured", [])
        if project.get("archive", False)
    ]


def experience_rows(experience: dict) -> list[str]:
    rows = []
    for position in experience.get("positions", []):
        start = position.get("start", "")
        end = "Present" if position.get("current") else position.get("end", "")
        period = start if start == end else f"{start} - {end}"
        company = position.get("company", "").replace("|", "\\|")
        role = position.get("role", "").replace("|", "\\|")
        summary = position.get("description", "").replace("|", "\\|")
        rows.append(f"| **{role}**<br>{company} | {period} | {summary} |")
    return rows


def build_readme(data: dict) -> str:
    profile = data["profile"]
    skills = data["skills"]
    projects = data["projects"]
    experience = data["experience"]
    stats = data["stats"]

    skill_rows = []
    for category in skills.get("categories", []):
        items = [f"`{item.get('name', '')}`" for item in category.get("items", [])]
        if items:
            skill_rows.append(f"| **{category.get('name', 'Stack')}** | {' · '.join(items)} |")

    more_projects = archive_project_rows(projects)

    public_repos = stats.get("public_repos", 27)
    total_commits = stats.get("total_commits_1y", 332)
    longest_streak = stats.get("streak_longest", 106)
    top_langs = ", ".join(
        f"{lang['language']} ({lang['percentage']}%)"
        for lang in stats.get("top_languages", [])[:4]
    ) or "TypeScript, JavaScript, Swift, Python"

    lines = [
        '<p align="center">',
        '  <a href="https://ayushetty.me">',
        '    <img src="assets/profile/hero.svg" alt="Ayush N Shetty - Software Engineer, Full-Stack and AI Systems" width="100%">',
        "  </a>",
        "</p>",
        "",
        '<p align="center">',
        '  <a href="https://ayushetty.me"><img src="https://img.shields.io/badge/Portfolio-ayushetty.me-09090b?style=for-the-badge&logo=vercel&logoColor=white" alt="Portfolio"></a>',
        '  <a href="https://linkedin.com/in/ayushetty"><img src="https://img.shields.io/badge/LinkedIn-ayushetty-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>',
        '  <a href="https://x.com/AyuShettyEth"><img src="https://img.shields.io/badge/X-@AyuShettyEth-09090b?style=for-the-badge&logo=x&logoColor=white" alt="X"></a>',
        '  <a href="mailto:ayush.avarch@gmail.com"><img src="https://img.shields.io/badge/Email-ayush.avarch@gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email"></a>',
        "</p>",
        "",
        profile.get("bio", ""),
        "",
        f"> **Status:** {profile.get('availability', 'Open to Full-Time SWE / Full-Stack / AI Systems Roles')} · **Location:** {profile.get('location', 'Bengaluru, India')} · **Portfolio:** [ayushetty.me](https://ayushetty.me)",
        "",
        "## Featured Work",
        "",
        "| Project | What it does | Stack | Links |",
        "| --- | --- | --- | --- |",
        *project_rows(projects),
        "",
    ]

    if more_projects:
        lines.extend([
            "<details>",
            "<summary>More shipped & R&D projects (Computer Vision, Web3, Collaborative Apps)</summary>",
            "",
            "| Project | What it does | Stack | Links |",
            "| --- | --- | --- | --- |",
            *more_projects,
            "",
            "</details>",
            "",
        ])

    lines.extend([
        "## Experience & Education",
        "",
        "| Role | Period | Highlights |",
        "| --- | --- | --- |",
        *experience_rows(experience),
        "",
        "## Tech Stack",
        "",
        "| Area | Technologies |",
        "| --- | --- |",
        *skill_rows,
        "",
        "## GitHub Activity",
        "",
        '<p align="center">',
        '  <picture>',
        '    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AyuShetty/AyuShetty/output/github-contribution-grid-snake-dark.svg">',
        '    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/AyuShetty/AyuShetty/output/github-contribution-grid-snake.svg">',
        '    <img alt="GitHub contribution snake" src="https://raw.githubusercontent.com/AyuShetty/AyuShetty/output/github-contribution-grid-snake-dark.svg" width="100%">',
        "  </picture>",
        "</p>",
        "",
        f"<p align=\"center\"><sub><strong>{public_repos}</strong> public repositories · <strong>{total_commits}</strong> commits (1y) · <strong>{longest_streak}-day</strong> longest streak · Top languages: {top_langs}</sub></p>",
        "",
        "---",
        "",
        '<p align="center"><sub>Built by <a href="https://ayushetty.me">Ayush N Shetty</a> · Bengaluru, India · <a href="mailto:ayush.avarch@gmail.com">ayush.avarch@gmail.com</a></sub></p>',
        "",
    ])

    return "\n".join(lines)


def main() -> None:
    profile = load_json(DATA_DIR / "profile.json")
    meta = profile.get("meta", {})
    data = {
        "profile": profile,
        "meta": meta,
        "skills": load_json(DATA_DIR / "skills.json"),
        "projects": load_json(DATA_DIR / "projects.json"),
        "experience": load_json(DATA_DIR / "experience.json"),
        "objectives": load_json(DATA_DIR / "objectives.json"),
        "contact": load_json(DATA_DIR / "contact.json"),
        "stats": load_json(DATA_DIR / "stats.json"),
    }

    write_assets(profile, meta)
    readme = build_readme(data)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "README.md").write_text(readme, encoding="utf-8")
    dist_assets = DIST_DIR / "assets" / "profile"
    if dist_assets.exists():
        shutil.rmtree(dist_assets)
    dist_assets.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ASSETS_DIR / "hero.svg", dist_assets / "hero.svg")

    print("AYU.OS profile build complete")
    print(f"  README: {ROOT / 'README.md'}")
    print(f"  Assets: {ASSETS_DIR}")
    print(f"  Version: {meta.get('version', '4.0.0')}")


if __name__ == "__main__":
    main()

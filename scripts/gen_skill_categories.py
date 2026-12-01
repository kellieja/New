"""Generate category skills in .claude/skills/category-*/SKILL.md from CATEGORIES below.

Run after adding or removing skills: python3 scripts/gen_skill_categories.py
It fails if a skill or agent is in no category, so everything new gets a home.
"""
import os, re, sys, yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", ".claude", "skills")
CATEGORIES = {
    "video-editing": (
        "Video editing",
        "Edit real footage: cut, caption, reframe, clip long videos into shorts, talking-head reels, B-roll, delivery specs.",
        "ffmpeg-skill shorts ghost-editor talking-head-b-roll talking-head caption-animation beat-sync-editing "
        "short-form-video audiogram photo-slideshow youtube-intro-outro reverse-any-video video-delivery-specs "
        "media-use agent-reach dubbing voice-isolator speech-to-text",
    ),
    "video-from-code": (
        "Videos made with code",
        "Make videos from scratch in code (HyperFrames, Remotion, cinetic, lemo-opuscar): launch films, explainers, "
        "promos, product demos, charts, maps, kinetic type, logo reveals, lower thirds.",
        "hyperframes hyperframes-cli hyperframes-registry media-use remotion-to-hyperframes slideshow style-sampling "
        "figma cinetic lemo-opuscar remotion-video explainer-video launch-video presentation-video product-demo-video "
        "promo-video testimonial-video text-message-animation countdown-video wrapped-video whiteboard-animation "
        "ad-creative-video lower-thirds tiktok-lower-thirds manim map-animation chart-animation animated-infographic "
        "diagram-animation isometric-animation javascript-animation generative-illustration kinetic-typography "
        "logo-animation remotion-best-practices gsap-core gsap-timeline gsap-plugins",
    ),
    "motion-design": (
        "Motion design craft",
        "The craft and business of motion design: timing and easing, art direction, color, composition, After Effects, "
        "Lottie, backgrounds, particles, briefs, pricing, revisions and delivery.",
        "animation-principles motion-art-direction color-motion shot-composition after-effects brand-motion-guidelines "
        "creative-brief client-revisions motion-pricing video-delivery-specs lottie-animation motion-background "
        "particle-system shader-glsl kinetic-typography logo-animation gsap-core gsap-timeline gsap-plugins gsap-utils gsap-performance review-animations improve-animations animation-vocabulary choreograph",
    ),
    "web-design": (
        "Web design and animation",
        "Websites and app UI: smooth, accessible animation (GSAP, Framer Motion, CSS, SVG, Lottie), page transitions, "
        "micro-interactions, glass effects, animated backgrounds, and de-slopping AI-looking UI.",
        "unslop 60fps-animation accessible-animation gsap-web micro-interaction page-transition-animation svg-animation "
        "lottie-animation glassmorphism ascii-animation motion-background diagram-animation web-design-guidelines core-web-vitals performance web-quality-audit review-animations emil-design-eng gestures break-ui improve-animations animation-vocabulary choreograph gsap-react gsap-core gsap-timeline gsap-plugins site-check playwright-cli",
    ),
    "threejs": (
        "Three.js and WebGL",
        "3D on the web with three.js, React Three Fiber and WebGL/WebGPU: scenes, geometry, materials, lighting, "
        "shaders, post-processing, particles, animation, assets and performance.",
        "threejs-fundamentals threejs-geometry threejs-materials threejs-lighting threejs-textures threejs-loaders "
        "threejs-animation threejs-interaction threejs-shaders threejs-postprocessing threejs-performance "
        "threejs-asset-pipeline threejs-react-three-fiber webgl-threejs-animation shader-glsl particle-system threejs-temporal-stability threejs-exposure-color-grading threejs-image-pipeline threejs-lighting-and-gi threejs-shadow-systems threejs-visual-validation threejs-reference-reading threejs-camera-direction threejs-debug-profiler site-check",
    ),
    "blender": (
        "Blender production",
        "Blender 3D production through the Blender MCP: modeling, sculpting, retopology, UVs, textures, materials, "
        "lighting, rendering, rigging, animation, simulation, VFX, scene assembly, optimization and game-engine export.",
        "blender-director blender-modeler hard-surface prop-artist vehicle-artist character-artist creature-artist "
        "environment-artist vegetation-artist sculpting retopology uv-workflow texture-workflow materials lookdev "
        "lighting rendering compositing camera-cinematography animation rigging cloth-sim physics-sim hair-groom "
        "vfx-fx geometry-nodes procedural-modeling scene-assembly set-dressing archviz asset-optimization "
        "lod-pipeline collision-proxy export-pipeline unity-export unreal-export godot-export qa-review blender-core blender-pipeline-automation blender-addon-development blender-asset-qa blender-texture-baking blender-video-editing blender-facial-shapekeys blender-weather-fx blender-export-pipelines nodebpy scenario-blender-expert scenario-blender-previs-storyboard",
    ),
    "blender-styles": (
        "Blender art styles, moods and genres",
        "Art direction for Blender scenes and game assets: visual styles, moods, horror looks, world settings, "
        "game genres and character archetypes.",
        "anime-style cartoon-style chibi-style comic-book-style manga-style hand-painted-style painterly-style "
        "stylized-style realistic-style lowpoly-style pixel-art-style voxel-style vector-style minimalist-style "
        "isometric-style hd-2d-style retro-8bit-style retro-16bit-style psx-horror-style visual-console-eras "
        "frutiger-aero-style neon-retrofuturism noir-style stop-motion-craft-style dream-weirdcore-style "
        "liminal-space-style horror-style indie-horror-aesthetics analog-found-footage-horror body-horror-style "
        "cosmic-eldritch-horror folk-horror-style mascot-puppet-horror brutalist-mood cozy-wholesome-mood "
        "dark-gritty-mood dream-surreal-mood apocalypse-worlds biome-worlds fantasy-worlds historical-worlds "
        "sci-fi-punk-worlds character-archetypes genre-action-combat genre-card-party-idle "
        "genre-metroidvania-roguelike genre-narrative-vn genre-open-world-sandbox genre-puzzle-platformer "
        "genre-racing-sports genre-rpg genre-shooter genre-soulslike genre-stealth genre-strategy-sim genre-survival blender-stylized-npr scenario-blender-grease-pencil scenario-blender-expert",
    ),
    "sound": (
        "Sound and music",
        "Sound for videos, apps and games: generated sound effects (earshot), real licensed recordings and mixing, "
        "code-made soundtracks, music, voiceover, beat sync and audiograms.",
        "earshot real-sound soundtrack media-use beat-sync-editing audiogram music sound-effects voice-changer voice-isolator speech-to-text dubbing music-production",
    ),
    "ads": (
        "Paid advertising",
        "Paid ads on Google, Meta, YouTube, LinkedIn, TikTok, Microsoft, Apple, Amazon, Reddit, Pinterest, Snapchat "
        "and X: audits, plans, budgets, tracking, creative, landing pages, tests, reports and approved changes.",
        "ads ads-setup ads-audit ads-plan ads-budget ads-math ads-attribution ads-server-side-tracking ads-landing "
        "ads-competitor ads-research ads-dna ads-create ads-creative ads-generate ads-photoshoot ads-test ads-monitor "
        "ads-optimize ads-launch ads-report ads-validate ads-google ads-meta ads-youtube ads-linkedin ads-tiktok "
        "ads-microsoft ads-apple ads-amazon ads-reddit ads-pinterest ads-snapchat ads-x ad-creative-video "
        "agent-reach cro conversion-tracking ab-testing offers marketing-psychology gtm-container-audit gtm-ga4-consent gtm-tracking-plan gtm-server-side",
    ),
    "coding": (
        "Lean coding",
        "Write, review and audit code the lean way: smallest change that works, plain-English reviews, repo audits, "
        "and tracking deliberate shortcuts.",
        "ponytail ponytail-review ponytail-audit ponytail-debt ponytail-gain ponytail-help systematic-debugging verification-before-completion using-git-worktrees finishing-a-development-branch tdd playwright-cli supply-chain-risk-auditor gha-security-review",
    ),
    "business": (
        "Business research and planning",
        "Size a market, map competitors, pressure-test a product or business idea, shape the offer and read buyer "
        "psychology, and gather posts, comments and jobs from social sites.",
        "agent-reach offers marketing-psychology cro ab-testing",
    ),
}

# Subagents (.claude/agents/<name>.md) that each category hands whole jobs to.
AGENTS = {
    "video-editing": "timestamp-precision-specialist audio-quality-controller",
    "video-from-code": "audio-quality-controller ui-visual-validator",
    "motion-design": "motion-engineer ui-visual-validator",
    "web-design": "frontend-developer accessibility-expert ui-visual-validator motion-engineer frontend-security-coder",
    "threejs": "threejs-specialist ui-visual-validator",
    "blender": "blender-specialist",
    "blender-styles": "blender-specialist",
    "sound": "audio-quality-controller",
    "ads": "audit-google audit-meta audit-youtube audit-linkedin audit-tiktok audit-microsoft audit-apple "
           "audit-amazon audit-reddit audit-pinterest audit-snapchat audit-x audit-budget audit-creative "
           "audit-tracking audit-policy-compliance audit-regulatory-compliance copy-writer creative-strategist "
           "format-adapter visual-designer research-worker source-verifier skill-reviewer release-verifier "
           "market-researcher competitive-analyst",
    "coding": "code-reviewer debugger silent-failure-hunter pr-test-analyzer comment-analyzer type-design-analyzer "
              "security-auditor frontend-security-coder docs-architect",
    "business": "market-researcher competitive-analyst project-idea-validator",
}
AGENT_DIR = os.path.join(ROOT, "..", "agents")


def agent_desc(name):
    text = open(os.path.join(AGENT_DIR, name + ".md"), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    dm = re.search(r"^description:\s*(.*?)(?=^\w[\w-]*:|\Z)", m.group(1), re.S | re.M)
    d = " ".join(dm.group(1).strip().lstrip(">|").strip().strip("'\"").split())
    d = d.split("\\n")[0].split(" Examples:")[0].split("<example>")[0]
    first = re.split(r"(?<=[.!?])\s", d, maxsplit=1)[0]
    return (first[:157] + "...") if len(first) > 160 else first


def desc_of(name):
    text = open(os.path.join(ROOT, name, "SKILL.md"), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    try:
        d = yaml.safe_load(m.group(1)).get("description", "")
    except yaml.YAMLError:  # some upstream frontmatter is loose YAML
        dm = re.search(r"^description:\s*(.*?)(?=^\w[\w-]*:|\Z)", m.group(1), re.S | re.M)
        d = dm.group(1).strip().lstrip(">|").strip().strip("'\"")
    d = " ".join(str(d).split())
    first = re.split(r"(?<=[.!?])\s", d, maxsplit=1)[0]
    return (first[:157] + "...") if len(first) > 160 else first


def main():
    existing = {n for n in os.listdir(ROOT)
                if os.path.isfile(os.path.join(ROOT, n, "SKILL.md")) and not n.startswith("categor")}
    covered = set()
    agents_covered = set()
    index_rows = []
    for slug, (title, blurb, names) in CATEGORIES.items():
        names = names.split()
        missing = [n for n in names if n not in existing]
        assert not missing, (slug, missing)
        assert len(names) == len(set(names)), slug
        covered.update(names)
        rows = "\n".join(f"- `{n}`: {desc_of(n)}" for n in names)
        agents = AGENTS.get(slug, "").split()
        missing_agents = [a for a in agents if not os.path.isfile(os.path.join(AGENT_DIR, a + ".md"))]
        assert not missing_agents, (slug, missing_agents)
        agents_covered.update(agents)
        agent_section = ""
        if agents:
            agent_rows = "\n".join(f"- `{a}`: {agent_desc(a)}" for a in agents)
            agent_section = f"""
## Agents in this category ({len(agents)})

Hand a whole self-contained job to one of these with the Agent tool (its own context; it reports back),
for example a full review, an audit or a finished build. Do the coordinating yourself and check what each
agent returns before relying on it. Use them only when the job is big enough to be worth a separate run.

{agent_rows}
"""
        body = f"""---
name: category-{slug}
description: "{title} category: {blurb} Selecting it turns on the whole {len(names)}-skill toolkit for the task."
disable-model-invocation: true
argument-hint: "[what you want to make or do]"
---

# Category: {title}

The user picked the **{title}** category instead of choosing skills one by one.
Treat every skill below as switched on for this task.

The task: $ARGUMENTS

## How to work

1. If no task was given above, ask in one line what they want to make or do, then continue.
2. Pick every skill in the list whose description fits any part of the task, not just the single best one,
   and load each with the Skill tool before you rely on it. Load them as the work reaches them rather than all
   at once, so their instructions stay in context.
3. Prefer these skills over similar skills outside this category. Use an outside skill only when nothing here
   covers that part of the task, and say so.
4. When two skills here overlap, follow the more specific one for that step (for example a platform skill over
   the general one).
5. In your first reply, say in one short line which of these skills you are using for this task.

## Skills in this category ({len(names)})

{rows}
{agent_section}"""
        d = os.path.join(ROOT, f"category-{slug}")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8").write(body)
        index_rows.append(f"| `/category-{slug}` | {title} | {len(names)} | {len(agents)} | {blurb} |")

    uncovered = sorted(existing - covered)
    assert not uncovered, uncovered
    all_agents = {f[:-3] for f in os.listdir(AGENT_DIR) if f.endswith(".md") and f != "THIRD_PARTY.md"}
    assert not all_agents - agents_covered, sorted(all_agents - agents_covered)

    index = """---
name: categories
description: "Lists the skill categories in this project and what each one turns on. Use when the user asks which categories or skill groups exist, or which category to pick."
---

# Skill categories

Each category is a slash command that switches on a whole group of skills (and the agents that go with them)
at once, so there is no need to pick
skills one by one. Type the command, then what you want, for example
`/category-video-from-code a 20-second launch video for my app`.

| Command | Category | Skills | Agents | Covers |
|---|---|---|---|---|
""" + "\n".join(index_rows) + """

Some skills sit in more than one category (for example `media-use` is in video and sound).
To see every skill in a category, open `.claude/skills/category-<name>/SKILL.md`.
"""
    os.makedirs(os.path.join(ROOT, "categories"), exist_ok=True)
    open(os.path.join(ROOT, "categories", "SKILL.md"), "w", encoding="utf-8").write(index)
    print(f"{len(CATEGORIES)} categories, {len(covered)} of {len(existing)} skills covered")
    for slug, (_, _, names) in CATEGORIES.items():
        print(slug, len(names.split()))


main()

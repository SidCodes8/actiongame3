---
name: implement-design
description: Translate visual designs, mockups, or UI descriptions into production-ready code for the Falling & Catch educational game (Django + Canvas + TailwindCSS).
---

# Skill: Implement Design for Falling & Catch Game

## Overview

This skill provides a structured workflow for translating UI designs, screenshots, mockups, or verbal descriptions into production-ready code changes in the **Falling & Catch** game. It ensures changes are consistent with the existing architecture, design tokens, and educational UX principles of the game.

## Skill Boundaries

- Use this skill when the deliverable is code changes inside this game's repository.
- If the user only wants to discuss game mechanics or algorithm changes (not UI), skip this skill.
- If the user wants to edit game *content* (add new animals, shapes, letters), focus on `game/game_config.py` instead of templates.
- If the user is adding a brand-new game screen/page, follow the **New Page Checklist** in Step 5.

---

## Project Snapshot

### Tech Stack
| Layer | Technology |
|---|---|
| Backend | Django 4.x (Python) |
| Routing | `game/urls.py` → `game/views.py` |
| Config | `game/game_config.py` (single source of truth for all game data) |
| Styling | TailwindCSS (loaded via CDN in `base.html`) + inline Canvas styles |
| Fonts | Google Fonts — **Fredoka** (headings/playful) & **Outfit** (body) |
| Canvas | HTML5 Canvas in `play.html` — game rendering is done entirely in JS |
| Icons | Font Awesome (loaded via CDN) + Emoji |
| Motion | CSS `@keyframes` in `base.html`, JS `requestAnimationFrame` in `play.html` |
| Audio | Web Speech API (`SpeechSynthesisUtterance`) |
| Hand Tracking | MediaPipe Hands via CDN |

### Template Hierarchy
```
templates/
├── base.html               ← Global styles, fonts, shared animations, nav
└── game/
    ├── home.html           ← Landing page
    ├── level_select.html   ← Mode & difficulty picker (renders GAME_MODES/LEVELS)
    ├── calibration.html    ← Hand tracking calibration screen
    └── play.html           ← Live game: Canvas + HUD + hand tracking JS
```

### URL → View → Template Map
```
/                             → home_view()         → home.html
/select/                      → level_select_view() → level_select.html (context: modes, levels)
/calibrate/                   → calibration_view()  → calibration.html
/play/<mode>/<level>/         → play_view()         → play.html (context: config_json, mode_name, level_name)
```

### Key Design Tokens (TailwindCSS/CSS)
- **Primary palette**: Purples, teals, warm accents — see `base.html` gradient definitions
- **Fonts**: `font-fredoka` for game titles/scores; `font-outfit` for instructions/UI text
- **Glassmorphism**: `backdrop-blur`, `bg-opacity-*`, `rounded-2xl`, `shadow-xl` — used on cards/modals
- **Animations defined in `base.html`**: `bounce-custom`, `pulse-glow`, `float`, `wiggle`, `shake`, `confetti-fall`
- **Canvas colors**: Basket is `#ff6b6b` (red gradient). Correct items: green bg. Wrong items: red bg.

---

## Required Workflow

**Follow these steps in order. Do not skip steps.**

### Step 1: Understand the Design Input

Identify what the user has provided:

| Input Type | Action |
|---|---|
| Screenshot / image | Inspect layout, spacing, colors, component type |
| Figma / Sketch mockup | Extract colors, font sizes, spacing values |
| Verbal description | Ask clarifying questions: which screen? what element? what state? |
| Diff / current vs target | Note exactly what changes between old and new |

**Always confirm which screen** the change targets before touching any file:
- **All screens** (global) → `base.html`
- **Landing page** → `home.html`
- **Mode/level picker** → `level_select.html`
- **Camera calibration** → `calibration.html`
- **In-game HUD, canvas, modals** → `play.html`

### Step 2: Read the Relevant Template(s)

Before writing any code, read the full relevant template file(s). Never edit based on assumptions.

```
Key files to read:
- templates/base.html           ← for global changes (colors, fonts, animations, nav)
- templates/game/play.html      ← for HUD, canvas sizing, game modals, speed slider
- templates/game/level_select.html  ← for mode cards, level buttons, selection UI
- templates/game/calibration.html   ← for camera feed, calibration UI
- game/game_config.py           ← for content/data changes (never hardcode data in templates)
```

### Step 3: Map Design to Existing Patterns

Translate the design into the project's conventions:

**Colors:**
- Do NOT hardcode hex values in templates if an equivalent Tailwind class exists.
- Match to the existing palette — check `base.html` for gradient and color definitions.
- For Canvas colors (basket, items), modify the `draw()` methods inside `play.html`'s `<script>` block.

**Typography:**
- Headings/scores/labels: `font-fredoka` (Tailwind class defined in `base.html`)
- Body/instructions: `font-outfit`
- Font sizes must be age-appropriate — avoid tiny text; this is a children's game.

**Spacing & Layout:**
- Use TailwindCSS spacing utilities (`p-4`, `gap-3`, `mx-auto`, etc.).
- Game canvas is fixed at 1200 × 600px (`CANVAS_WIDTH`, `CANVAS_HEIGHT` constants in `play.html`).
- HUD is positioned as an overlay above the canvas using absolute/relative CSS.

**Animations:**
- Prefer named CSS animations already defined in `base.html` (`bounce-custom`, `wiggle`, `shake`, etc.).
- For new animations, add `@keyframes` to `base.html`'s `<style>` block (not inline in child templates).
- Canvas animations use JS only (`requestAnimationFrame` loop in `play.html`).

**Glassmorphism cards** (level select, home, modals):
- Standard pattern: `bg-white/10 backdrop-blur-md rounded-2xl shadow-xl border border-white/20`

### Step 4: Implement the Changes

Implement changes respecting these file responsibilities:

#### `base.html` — Change when:
- Adding/modifying global fonts, color tokens, or CSS variables
- Adding new reusable CSS animations (`@keyframes`)
- Modifying the shared navigation or footer
- Changing external CDN links (Tailwind, FontAwesome, MediaPipe)

> [!IMPORTANT]
> All child templates use `{% block content %}` to inject their HTML into `base.html`. Do not duplicate `<html>`, `<head>`, or `<body>` tags in child templates.

#### `play.html` — Change when:
- Modifying the HUD (score, timer, hearts, target display)
- Updating the speed slider UI
- Changing game modals (game-over, win screen)
- Adjusting Canvas rendering (basket colors, item styles, background)
- Modifying JS game logic such as `gameState`, `FallingItem`, `drawBasket()`, `handleCatch()`

> [!IMPORTANT]
> Game config data (speeds, items, hearts) comes from Django via `{{ config_json|safe }}` injected into `const CONFIG = ...`. Do NOT hardcode game values in JS — always read from `CONFIG`.

#### `level_select.html` — Change when:
- Redesigning the mode selection cards
- Changing the level button layout or styling
- Modifying how `{{ modes }}` and `{{ levels }}` context data is rendered

#### `calibration.html` — Change when:
- Updating the camera feed container styling
- Changing calibration instruction text or step UI
- Modifying the calibration boundary display

#### `game_config.py` — Change when:
- Adding new game modes, levels, animals, shapes, or letters
- Modifying difficulty parameters (speed, hearts, spawn intervals)
- Adding phonics entries or riddle text

### Step 5: Validate & Test

After implementing, verify against this checklist:

**Visual Parity Checklist:**
- [ ] Layout matches the design (spacing, alignment, proportions)
- [ ] Typography is correct (font family, size, weight)
- [ ] Colors match — no unexpected bleed from other elements
- [ ] Glassmorphism/blur effects render correctly
- [ ] Animations play at the right speed and feel natural

**Functional Checklist:**
- [ ] TailwindCSS classes are valid (check for typos)
- [ ] Django template tags (`{% %}`, `{{ }}`) are syntactically correct
- [ ] `config_json` data is correctly read in `play.html` JS (`CONFIG.mode.*`, `CONFIG.level.*`)
- [ ] Hand tracking still initializes without JS errors after changes
- [ ] `localStorage` keys (`fallingCatch_calibration`, `fallingCatch_speed`) still work
- [ ] Canvas renders at correct size on page load
- [ ] Responsive behavior: game is playable on common screen sizes

**New Page Checklist** (when adding a new screen):
- [ ] Create template in `templates/game/<page>.html`
- [ ] Extend `base.html`: `{% extends 'base.html' %}` and use `{% block content %}`
- [ ] Add view function in `game/views.py`
- [ ] Register URL in `game/urls.py`
- [ ] Link to page from an existing screen (home or level select)

---

## Implementation Rules

### ✅ Do
- Reuse existing CSS animation class names from `base.html`
- Keep emoji and icons age-appropriate (children aged 2.5–6)
- Use `font-fredoka` for any game-facing scores or titles
- Read `game_config.py` to understand educational intent before changing UI labels
- Keep all audio cues functional — do not remove `speak()` calls from `play.html`
- Use the calibration system — `localStorage.getItem('fallingCatch_calibration')` is the hand boundary data

### ❌ Don't
- Hardcode game content (items, riddles, speeds) in templates — put it in `game_config.py`
- Add `<html>` or `<head>` tags in child templates
- Import new JS libraries without checking if MediaPipe/Tailwind CDN conflicts exist
- Break the `requestAnimationFrame` game loop in `play.html`
- Remove or rename the `gameState` JS object properties — other functions depend on them
- Resize the canvas from 1200×600 without also updating `CANVAS_WIDTH`/`CANVAS_HEIGHT` constants and all collision/spawn math

---

## Common Patterns & Examples

### Example 1: Restyling the Game-Over Modal

**Target:** `play.html` → the `#gameOverModal` div

**Steps:**
1. Read `play.html` and find `id="gameOverModal"` (or similar)
2. Identify current Tailwind classes
3. Apply new glassmorphism style: `bg-white/10 backdrop-blur-lg border border-white/30 rounded-3xl shadow-2xl`
4. Update typography: heading → `font-fredoka text-4xl`, body → `font-outfit text-lg`
5. Check modal JS: ensure `modal.classList.remove('hidden')` still works after class change

### Example 2: Adding a New Color Theme to Level Cards

**Target:** `level_select.html` → mode/level card divs

**Steps:**
1. Read `level_select.html` to find how `{% for mode_key, mode in modes.items %}` renders cards
2. Identify the current gradient/border classes
3. Map new colors to Tailwind utilities (e.g., `from-violet-500 to-indigo-600`)
4. If a per-mode color is needed, add a `color` key to each mode dict in `game_config.py` and render it in the template via `{{ mode.color }}`

### Example 3: Changing the Basket Appearance (Canvas)

**Target:** `play.html` → `drawBasket()` JS function inside `<script>`

**Steps:**
1. Find `function drawBasket()` or `drawBasket =` in `play.html`
2. Modify `ctx.fillStyle`, gradient stops, or arc parameters
3. Do NOT move basket Y position without also updating collision detection bounds (`basket.y`, `basket.height`)

### Example 4: Making the UI More Colorful / Vibrant

**Target:** `base.html` + child templates

**Steps:**
1. In `base.html`, find the `<style>` block with existing gradient and animation definitions
2. Update CSS custom properties or Tailwind `@apply` rules
3. Update background gradient in `base.html` body or `{% block content %}` wrappers
4. Verify contrast ratio stays accessible (WCAG AA) for a children's app

---

## Common Issues & Solutions

### Issue: CSS changes not reflecting in browser
**Cause:** TailwindCSS CDN only generates classes that appear in the HTML. Dynamically-built class names (via JS string concatenation) may not be generated.
**Solution:** Use complete Tailwind class names as static strings in the template. Avoid `"text-" + color`.

### Issue: Canvas elements look blurry
**Cause:** Canvas resolution vs display size mismatch.
**Solution:** Ensure `canvas.width = CANVAS_WIDTH` and `canvas.height = CANVAS_HEIGHT` are set from JS constants, not CSS sizing alone.

### Issue: `CONFIG` is undefined in `play.html`
**Cause:** The `{{ config_json|safe }}` Django template tag is not rendering.
**Solution:** Check that `play_view()` in `views.py` passes `config_json` in context and that the URL includes both `<mode>` and `<level>` parameters.

### Issue: Hand calibration breaks after layout change
**Cause:** Canvas position shifted, causing calibration boundary data in `localStorage` to be misaligned.
**Solution:** After layout changes, prompt the user to re-run calibration at `/calibrate/`.

### Issue: Game loop stops after JS error
**Cause:** Any uncaught exception in the `gameLoop()` function stops `requestAnimationFrame`.
**Solution:** Open browser DevTools → Console tab. Fix the error at the indicated line in `play.html`.

---

## Audio & Accessibility Reminders

- All in-game instructions are spoken via **Web Speech API** — preserve all `speak()` calls.
- Audio template strings come from `game_config.py` (e.g., `"Catch the letter {item}"`) — match any UI label changes to the audio template for consistency.
- Font sizes must remain legible for young children — minimum `text-lg` equivalent for any game-facing text.
- Speed slider (range 0.5x–3.0x) must remain functional for accessibility; do not remove it from `play.html`.
- Confetti (`canvas-confetti` CDN library) fires on correct catches — do not remove the `confetti()` call in `handleCatch()`.

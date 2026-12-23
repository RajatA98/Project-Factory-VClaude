---
name: motion-direction
description: Use only when setting or changing a project's motion rules in its DESIGN.md, which happens at three moments - the Project Factory Decide step after the user approves the design direction, the same step in enhance-project when new work adds or changes screens, or when the user asks for motion rules directly. Picks the motion profile that fits the product (phone-first app, desktop app or dashboard, content site, marketing site) and writes only the rules that apply. Not for building or reviewing a screen, or for making or fixing an animation, even if DESIGN.md has no motion rules.
---

# Motion Direction

Motion rules only help when they fit the product. A bottom sheet and a
parallax drill-in feel right on a phone app and wrong on a desktop dashboard.
This skill decides which rules a project gets and writes them into its
`DESIGN.md`. It does not build any animation.

## When to run

Run at one of three moments:

1. **Decide** (`/decide` Step 11, also inside `/start-project`): the user has
   approved the design direction and `DESIGN.md` is being written.
2. **Enhance** (`/enhance-project`, after its decision table is approved): the
   new work adds or changes screens and `DESIGN.md` has no Motion section.
   Read the motion the code already has first and keep what works.
3. **The user asks** to set or change the project's motion rules.

Do not run during a build. If a screen is being built and `DESIGN.md` has no
motion rules, leave `DESIGN.md` alone, build with the skill the task names,
and mention the gap in the summary. Build agents work in parallel, and design
rules need the user's approval first.

## Who owns what

- **This skill:** the project's motion profile, durations, easings and which
  navigation patterns apply. Output: the Motion section of `DESIGN.md`.
- **`emil-design-eng`:** how one element animates (easing, origin, press,
  hover, popover).
- **`choreograph`:** how several elements animate together (stagger, overlap,
  view swaps).
- **`DESIGN.md` wins** over all three once written. If a project's
  `DESIGN.md` already has a Motion section, change it only when the user asks.

## Step 1: Pick the profile

Ask, or read from the PRD and locked decisions, which of these the product
mostly is. Pick one primary profile. A second profile is allowed only for a
clearly separate surface (for example, a marketing site in front of a
dashboard), and each surface then gets its own rules.

| Profile | Signs | Motion budget |
|---|---|---|
| **Phone-first app** | Used mostly on phones; tab bar; installable web app or native | Highest in-app motion: navigation carries meaning |
| **Desktop app or dashboard** | Used at a desk; mouse and keyboard; dense data; repeat daily use | Low: speed over show; most actions do not animate |
| **Content site** | Docs, blog, help centre; people read | Minimal: almost nothing moves |
| **Marketing site** | Landing pages; first impressions; visited once or twice | Highest overall, but one signature move used everywhere |

If the product has no screens, stop: there is no Motion section to write.

## Step 2: Write the universal rules

Every project with screens gets these. Copy them into the Motion section in
the project's own words; do not paste this file.

1. **Start at once.** Feedback and motion begin within ~100ms of the tap or
   click, before data arrives. Never wait on the network to start moving.
2. **Ease out, fill while moving.** Entrances ease out (quick start, soft
   stop). Content and skeletons appear during the motion, not after it lands.
3. **Transform and opacity only.** Never animate width, height, top, left or
   margins. No layout shift.
4. **Exit faster than enter**, roughly 60–70% of the enter duration.
5. **Frequent actions do not animate.** Anything keyboard-triggered, or done
   many times a day (command palette, list rows, dropdown items, tab content
   the user flips through), appears instantly or with a fade of 150ms or less,
   and never staggers.
6. **One entrance per container.** If a panel or page animates in, its
   contents are already there. Do not also stagger the children.
7. **Never stretch motion to cover loading.** A slow screen gets a thin
   progress bar and skeletons shaped like the content, never a spinner on a
   blank page.
8. **Reserve space.** Every image and media block has its aspect ratio set
   before it loads.
9. **The shell persists.** Header, sidebar and tab bar do not remount or
   re-animate on navigation; only content changes.
10. **Back keeps state.** Returning restores query, filters, list and scroll
    position.
11. **Reduced motion.** With `prefers-reduced-motion`, everything falls back to
    a crossfade of 150ms or less, or no motion.

### Tokens

Write these as defaults; the project may change the values, but components use
tokens, never one-off numbers.

```css
:root {
  --motion-instant: 100ms;  /* press feedback, indicator moves */
  --motion-fast: 180ms;     /* popovers, dropdowns, small swaps, exits */
  --motion-base: 260ms;     /* page or panel enter */
  --motion-sheet: 360ms;    /* sheets, drawers, modals (max 500ms) */
  --motion-morph: 400ms;    /* shared-element morph in apps */
  --motion-hero: 600ms;     /* marketing reveals only (max 700ms) */

  --ease-out: cubic-bezier(0.22, 1, 0.36, 1);     /* entrances */
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);  /* morphs, on-screen moves */
  --ease-exit: cubic-bezier(0.4, 0, 1, 1);        /* exits */
}
```

Caps: ordinary UI elements stay under 300ms. Sheets, drawers and modals may go
to 500ms, app morphs to 400ms, marketing reveals to 700ms. Nothing longer.
Never linear easing for movement, never ease-in for entrances, no bounce on
page transitions. Stagger, where allowed, is 30–60ms and varied by importance,
not one fixed delay per item, and the last item starts within ~300ms.

Leave out tokens the profile never uses (a content site needs no
`--motion-sheet` or `--motion-hero`).

## Step 3: Add the profile's patterns

Write only the rows for the chosen profile, and within those only the
patterns the product actually has (no search rule for an app without search).

### Phone-first app

- **Tabs:** content swaps with a fade of 150ms or less; only the tab indicator
  moves. Tabs never slide whole pages: they are siblings, not a hierarchy.
- **Drill-in (list to detail):** new page slides in from the right; the old
  page drifts back ~30% and dims. Back is the exact mirror. 260–350ms.
- **Card or photo to detail:** shared-element morph, the tapped image grows
  into the detail header. Up to 400ms. Fade fallback where unsupported.
- **Quick tasks (filters, cart, compose):** bottom sheet over the page, max
  ~92% height, half-height for small choices, drag to dismiss. The page behind
  dims. Scaling the page behind to ~0.96 is allowed for native apps; on the web
  only after checking that text stays sharp and fixed elements stay put.
- **Search, if it has one:** opens as a sheet or overlay, never a drill-in.
  The input is in the page from the start and receives focus inside the tap
  handler itself, so the phone keyboard opens (iOS Safari ignores focus that
  happens after the animation). Recent searches are already rendered, not
  staggered in. Results show skeletons while typing; no page movement.
- **Haptics** (native only) on success and selection.

### Desktop app or dashboard

- **Route changes:** none, or a content fade with a 8px rise at
  `--motion-fast`. No slide pushes, no page scaling.
- **Popovers, menus, tooltips:** `--motion-fast`, scaling from their trigger,
  never from scale(0).
- **Modals and drawers:** `--motion-sheet`; the page behind dims.
- **Keyboard-driven UI** (command palette, shortcuts, row selection): no
  animation.
- **Data:** numbers that change in front of the user may roll to the new value;
  tables and charts update in place, never whole-page.

### Content site

- **Page changes:** none, or a crossfade of 150ms or less (View Transitions
  where supported, with no fallback needed beyond an instant swap).
- **Nothing scroll-triggered** in reading content. No stagger.
- Motion is limited to hover and press feedback on links and controls.

### Marketing site

- **One signature move** (a curtain wipe, a clip-path reveal or an image mask
  reveal), chosen once and used on every page. Not a different trick per page.
- **Hero entrance:** heading, subheading, then call to action, staggered
  40–80ms and varied, each fading with a 12–16px rise. If the signature reveal
  already moves the hero, the hero text does not also stagger.
- **Scroll reveals:** sparing, once per section, never on every paragraph.
- Durations up to `--motion-hero`; still nothing over 700ms.

## Step 4: Framework notes (only the ones that apply)

Add a line only for the stack locked in `LOCKED_DECISIONS.md`.

- **Next.js App Router:** the shell lives in `app/layout.tsx` so it never
  remounts. An enter animation in `app/template.tsx` only starts once the new
  route renders, so any route that waits on data needs a `loading.tsx`
  skeleton, or rule 1 fails. Exit animations need both pages mounted at once;
  default to enter-only.
- **Motion library (`motion/react`):** shared elements use the same `layoutId`
  in both views; reduced motion via `useReducedMotion()`.
- **View Transitions API:** same `view-transition-name` on both pages; check
  browser support at build time and keep an instant-swap fallback.

## Step 5: Add the motion QA list

End the Motion section with the checks that apply to this profile, for the
build's screenshot check to use:

- [ ] Motion and press feedback start within ~100ms, also on a throttled network.
- [ ] Only transform and opacity animate; no layout shift (check CLS).
- [ ] Durations and easings come from the tokens.
- [ ] Reduced motion gives a crossfade or nothing, everywhere.
- [ ] Back restores query, list and scroll.
- [ ] Keyboard and high-frequency actions do not animate.
- [ ] A mid-transition screenshot shows no blank frame, no muddy overlap and no
      jump at the end.
- Profile-specific checks: for example "tabs never slide" and "search opens the
  keyboard on the first tap" (phone-first), or "the signature reveal is the
  same on every page" (marketing).

## Keep it short

The Motion section should fit in about 30 lines: profile, universal rules,
tokens, the profile's patterns, any framework notes, the QA list. If it is
longer, cut patterns the product does not have.

## What this skill does not do

- It does not add product behaviour. Optimistic updates, prefetching and
  caching change how data works; they belong in the PRD and locked decisions,
  not in the Motion section.
- It does not add effects that cost frame rate on phones (backdrop blur,
  animated filters) to a phone-first profile unless the user asks and they are
  checked on a mid-range phone.

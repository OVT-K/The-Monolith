# Monolith Obsidian Design System

### 1. Overview & Creative North Star
**Creative North Star: The Sovereign Node**
Monolith Obsidian is a high-density, technical editorial system designed for peak performance orchestration. It rejects the "app-like" friendliness of consumer software in favor of a sovereign, command-line aesthetic. The system is built on **Organic Brutalism**—where raw technical data meets sophisticated editorial layouts. It breaks traditional grids through high-contrast typography scales and intentional asymmetry, prioritizing information density and rapid cognitive processing over decorative whitespace.

### 2. Colors
The palette is rooted in a deep obsidian neutral base, punctuated by high-frequency "Bio-Luminescent" accents.
- **Primary (Blue-Steel):** Used for structural indicators and secondary calls to action.
- **Tertiary (Neon Lime):** The "Pulse" color. Reserved for active states, critical status indicators, and primary action buttons.
- **The "No-Line" Rule:** Sectioning is strictly achieved through background shifts (e.g., `surface` to `surface_container_low`). Traditional 1px borders are prohibited unless they are at 10-20% opacity and serve as a "light leak" rather than a structural divider.
- **Surface Hierarchy:** Depth is created by "nesting" containers. The side navigation lives on `surface_container_low` (#131313), while main content cards float on the same tone but use `outline_variant` at 5% opacity to define their presence.
- **Signature Textures:** Use `mix-blend-mode: screen` for background data maps and subtle 0-0-4px glows (bloom effects) on Neon Lime elements to simulate a high-end hardware interface.

### 3. Typography
The system employs a dual-font strategy to balance technical precision with readability.
- **Display & Headlines (Space Grotesk):** A geometric sans-serif with a mechanical flavor. Used for data points and section titles.
- **Body & Logs (Inter):** A highly legible neutral sans-serif for long-form data streams and descriptions.
- **The Scale:** 
  - **Hero Stats:** 3rem (48px) for primary metrics.
  - **Section Titles:** 1.5rem (24px) to 2.25rem (36px).
  - **Micro-Data:** 9px to 11px uppercase with 0.2em letter spacing for "labeling" technical metadata. This creates the "editorial" feel of a high-tech blueprint.

### 4. Elevation & Depth
Elevation is expressed through tonal stacking rather than heavy shadows.
- **The Layering Principle:** The background sits at `surface` (#0e0e0e). Sidebars and dashboard cards rise to `surface_container_low` (#131313). High-intensity popovers use `surface_container_high`.
- **Ambient Shadows:** Standard components should not have shadows. Only floating system-wide status elements (like the bottom-right HUD) use a `shadow-2xl` profile—extra-diffused, simulating a floating pane.
- **Glassmorphism:** Top navigation bars use a 60% opacity background with a `backdrop-blur-md` to maintain the sense of a continuous "canvas" underneath.

### 5. Components
- **Buttons:** Primary buttons use the Tertiary (Neon Lime) background with bold Space Grotesk labels. They feature a 0.25rem (4px) corner radius for a "precision-tooled" look.
- **Status Chips:** High-contrast capsules using a 10% opacity background of the status color (e.g., Tertiary-fixed/10) with a matching solid border at 20%.
- **Input Fields:** Search bars should be pill-shaped, using `surface_container_high` with uppercase placeholder text to signify command-line intent.
- **Activity Stream:** Log items use a monospaced font for timestamps and high-contrast color coding for "Research," "Execution," or "Exception" categories.

### 6. Do's and Don'ts
- **Do:** Use tight letter spacing on large headlines and wide letter spacing on micro-labels.
- **Do:** Use background color steps of exactly one tier (e.g., from container-low to container-high) to define nested content.
- **Don't:** Use rounded corners larger than 12px (xl) except for pill-shaped status badges or search bars.
- **Don't:** Use vibrant colors for background surfaces; keep the interface "dark-mode first" to minimize eye strain during long orchestration sessions.
- **Do:** Ensure all "Neon" colors meet accessibility standards by using them primarily as accents against the obsidian background.
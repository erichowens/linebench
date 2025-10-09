# Wireframes (ASCII)

This folder contains lightweight, versioned ASCII wireframes to align on UX/IA before we build the full viewer and any supporting UI.

Conventions
- Keep wireframes simple and focused on layout and flow, not pixel-perfect fidelity.
- Annotate interactivity (toggles, sliders, tabs) with clear labels.
- Link each wireframe to its owning feature/task so CI and tests can trace coverage.

Files
- evaluation.md – single-screen layout: photo/overlay + scores table + VLM judgment
- compare.md – side-by-side model comparison view with sync and diff options
- gallery.md – grid view of results gallery with dataset/filter controls
- image_detail.md – per-image overlay view with model and threshold controls

Contributing
- Update these wireframes when behavior or layout changes.
- When implementing features, add matching tests (unit/integration/e2e) and update the README roadmap if scope changes.
- If you add a new screen, create a new Markdown file here and link it from this README.
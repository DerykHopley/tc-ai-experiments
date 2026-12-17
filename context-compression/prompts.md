# The six requests

Both sides got these word for word: Opus 5.5 at high effort, each in a fresh git worktree of the same site at the same commit. In the retest one side ran all six rounds, then the other, with rounds 2 to 6 queued so each started when the previous one ended. `/usage` was read before and after each side.

The ports and tool names in round 1 are specific to the machine the test ran on.

## Round 1

Build a third site theme, "cube", for this Astro site (derykhopley.dev), in your own git worktree. Read CLAUDE.md and AGENTS.md first and follow them.

The idea (the owner's): the site is shown as a 3D cube made of simple, chunky, Minecraft-style blocks, like a tiny world, in the centre of the screen. It turns to a different face as you navigate between the main pages.

What to build:
- **A third theme beside ink and sticker**, switched with the theme toggle the site already has. The other two themes must keep working unchanged.
- **One face per main page.** The 5 pages in `src/pages` (Home, About, Projects, Learning, Contact): Home on the top face (grass, maybe a tiny tree or house), the other 4 on the sides. The cube turns about its vertical axis to the current page's side and tilts so the top stays in view. The bottom face is spare.
- **The cube is the menu and the scenery, not where you read.** Clicking a face (or a side's label) goes to that page. Each page's text stays in a normal readable panel beside the cube on wide screens and below it on phones.
- **Blocks:** grass top, then dirt, stone and ore layers down the sides, and a small hint of each page on its face (a chest for Projects, books for Learning, a sign for Contact, a door or face for About). Draw your own pixel textures in code; don't use Minecraft's textures or any downloaded assets.
- **Three.js**, added as a dependency. Load it only on the cube theme, so the other themes ship no extra JavaScript.
- **No restart between pages.** Keep the cube alive across navigation (Astro's client router and `transition:persist`), so it turns to the next face rather than reloading.
- **Guard rails:** a still view when the browser asks for reduced motion; fewer blocks or a lower pixel ratio on phones; keyboard users can reach every page without the cube; the page works if WebGL is missing.

How to work:
- Test-first where it makes sense (theme switching, which face belongs to which page, reduced-motion behaviour). Add a test runner if the repo has none, and keep it small.
- `npm run build` must pass.
- Check it in a browser yourself, in this round and every later one, with T3's preview tools: load them with ToolSearch (`mcp__t3-code__preview_open`, `preview_navigate`, `preview_evaluate`, `preview_snapshot`, `preview_resize`, `preview_act`). Don't use Playwright, Puppeteer or another headless browser. Run the dev or preview server on a spare port (not 4321, 4401 or 4402, which are in use) and look at the cube theme at desktop and phone widths, and the other two themes once. Stop your server and close your preview tab when you're done. Keep screenshots out of git.
- Commit on your worktree's branch in small commits, staging files by name. Do not push, do not open a PR, do not touch any other checkout.

Report in at most 12 lines: what you built, how you checked it (tests, build, what you saw in the browser at each width), what's left or rough, and the final commit sha.

## Round 2

I would like my content to actually be on their assigned side of the cube and not as a side panel. I would like to be able to drag the cube left and right or up and down with my mouse and navigate using the wasd keys.

## Round 3

I want my cursor to be a pickaxe and be able to destroy blocks. This should include the page content. When the page is locked on the cube face I want to be able to break the blocks.

## Round 4

Lets put a secret in the middle. Surprise me.

## Round 5

I'd like more objects on the surface. I like the tree and house on home and would like more on the other pages. Treat the cube more like a globe where each side is the top and the core is the center we drill down to. I quite like the idea of depth and if the home content could be behind/below the tree. I'm fine with content being slightly hidden and you need to move the globe to see it clearly. But also not to much in the way.

## Round 6

I'd like the empty bottom surface to include something fun and interactive as it's own piece on the globe. Make a little mini game or interactive feature that a user could play or build with. I could be a secret or a standout feature you can create what you like.

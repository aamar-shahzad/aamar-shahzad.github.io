# Portfolio site

A static personal site, served by GitHub Pages from the root of `main`. There is no build step: what is in the repo is what visitors get.

## Files

- `index.html`: the profile page. All its CSS is in one `<style>` block.
- `notes/*.html` and `notes/note.css`: short notes linked from the Writing section.
- `media/`: the two short videos on the page and their still first frames.
- `llms.txt`: the same profile as plain text, for AI agents.
- `robots.txt` and `sitemap.xml`: for search engines.
- `profile.html`: a redirect kept for old links.

## Rules

- Plain HTML and CSS that can be edited by hand. No framework, no build, and no JavaScript unless a feature needs it.
- The one script on the site is in each note: it starts a diagram's build when the diagram scrolls into view. With scripting off or reduced motion on, the diagram shows complete and still.
- Keep facts the same in three places: the visible page, the JSON-LD block in `index.html`, and `llms.txt`.
- Never add a phone number, details from inside an employer (customers, product names, numbers), or invented metrics, quotes and logos.
- Write in short plain sentences and sentence case. No emoji and no hashtags.
- Use colours and fonts only through the tokens in `:root`. No gradients, glows or decorative images.
- A video is an MP4 under `media/` with a still first frame as its poster. It never plays by itself, and its caption says what it shows.
- A diagram is inline SVG inside a `<figure>` with a caption, with labelled arrows, and shows one idea.
- Text contrast meets WCAG AA, every link and button has a visible focus style, and the page works from 320px to 1920px wide without sideways scrolling.

## Common tasks

- Preview: run `python3 -m http.server` in the repo and open `http://localhost:8000`.
- Add a note: copy an existing file in `notes/`, add its card to the Writing section of `index.html`, and add its URL to `sitemap.xml`.
- Change a job, title or skill: update `index.html` (text and JSON-LD) and `llms.txt` together.

## Publishing

Changes go through a pull request. Merging to `main` publishes the site within a minute or two. Commit messages and pull requests describe the change only.

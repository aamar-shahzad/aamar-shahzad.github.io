# Portfolio site

A static personal site, served by GitHub Pages from the root of `main`. There is no build step: what is in the repo is what visitors get.

## Files

- `index.html`: the profile page. All its CSS is in one `<style>` block.
- `notes/*.html` and `notes/note.css`: notes linked from the Problems section. `notes/example.py` produces the measured numbers in them, on made-up data.
- `media/`: the picture shown when a link to the site is shared.
- `llms.txt`: the same profile as plain text, for AI agents.
- `robots.txt` and `sitemap.xml`: for search engines.
- `profile.html`: a redirect kept for old links.

## Rules

- Plain HTML and CSS that can be edited by hand. No framework, no build, and no JavaScript unless a feature needs it.
- `index.html` has no script. `Aamar-Shahzad-Resume.pdf` is the résumé download and holds the same facts as the page: change both together. No phone number and no company details in it. Keep it one page and one column, with no tables or right-aligned text, so hiring software reads it in order. Only use a number that is true and already public.
- Each note has one script: it starts a diagram's build when the diagram scrolls into view. With scripting off or reduced motion on, the diagram shows complete and still.
- Keep facts the same in three places: the visible page, the JSON-LD block in `index.html`, and `llms.txt`.
- Never add a phone number, details from inside an employer (customers, product names, numbers), or invented metrics, quotes and logos.
- Write in short plain sentences and sentence case. No emoji and no hashtags.
- Use colours and fonts only through the tokens in `:root`. No gradients, glows or decorative images.
- No videos.
- Large type is for what Aamar can do, in words the market knows, with the tools under it. A job title is not a skill, and job-post filler such as "clear communication" stays out. Common tools go in the small list. Add a skill only if it is true.
- Blue is the only colour: the first screen and links on hover. No slogans; the first screen is the name and one plain sentence.
- Keep the page short: skills, problems I solve (each links to a note), experience, education and contact. One line per job, plus at most five short lines on the kind of work. No projects, no case studies and no hiring call.
- About the current employer, show the job title, company name, city, years and the general kind of work any engineer could describe. Never name or describe its products, features, customers, internal systems or numbers.
- A diagram is inline SVG inside a `<figure>` with a caption, with labelled arrows, and shows one idea.
- Text contrast meets WCAG AA, every link and button has a visible focus style, and the page works from 320px to 1920px wide without sideways scrolling.

## Common tasks

- Preview: run `python3 -m http.server` in the repo and open `http://localhost:8000`.
- Add a note: copy an existing file in `notes/`, link it from a problem in `index.html`, and add its URL to `sitemap.xml`.
- Change a job, title or skill: update `index.html` (text and JSON-LD) and `llms.txt` together.

## Publishing

Changes go through a pull request. Merging to `main` publishes the site within a minute or two. Commit messages and pull requests describe the change only.

# Portfolio site

A static personal site, served by GitHub Pages from the root of `main`. What is in the repo is what visitors get.

## Files

- `profile.json`: every fact on the site: skills, tools, problems, jobs, education, certificates and résumé text. Change facts here and nowhere else.
- `tools/build.py`: builds `index.html`, `notes/index.html`, `llms.txt`, `sitemap.xml`, `feed.xml` and the résumé from `profile.json`. `tools/page.css` holds the page styles.
- `.claude/skills/edit-site/`: the steps and checks for changing the site, for Claude Code.
- `index.html`: the profile page. Built, so do not edit it by hand.
- `notes/*.html` and `notes/note.css`: notes linked from the Problems section. `notes/example.py` and `notes/tests.py` produce the measured numbers in them, on made-up data. Change the code first, then the number.
- The email is stored in two parts and joined by a small script in the page, so that simple address collectors do not find it. Do not write the full address in a page or a text file. The résumé shows it.
- `favicon.svg`, `favicon.ico` and `apple-touch-icon.png`: the same white A on blue, built from blocks with a yellow bar. It is drawn on a grid of 4 units, so it stays sharp at 16 pixels. Run the build after a change, so browsers fetch the new icon.
- `media/`: `og.png` is the picture shown when a link to the site is shared. Each note has its own cover, a field of many small marks in one deep colour, where the thing that matters is yellow (`#ffc62e`) and shows the main point of the note. It has the same name as the note: `name.jpg` is on the pages, `name-share.jpg` with the title is for shared links.
- `llms.txt`: the same profile as plain text, for AI agents.
- `robots.txt` and `sitemap.xml`: for search engines.
- `profile.html`: a redirect kept for old links.

## Rules

- Plain HTML and CSS. No framework, and no JavaScript unless a feature needs it.
- `index.html` has no script except the one line that joins the email address. The résumé is one page and one column, with no tables, icons or rating bars, so any program reads it in the right order. Dates sit at the right edge and skill names start at one fixed column. After a change, check the order with `pdftotext`. No phone number and no company details in it. Only use a number that is true and already public.
- Each note has one small script that builds a diagram when it scrolls into view. With scripting off, every diagram shows complete and still.
- Each note has a diagram the reader can change. They live in `notes/play.js`, one `lab(...)` call each, except the question circle, which is inside `notes/ask-question.html`. A figure that needs the script stays hidden without it, and the text must make sense alone. Say one clear result in a sentence under the diagram.
- Eight skill groups at most. `notes` links a group to the notes that show it; a group without a fitting note uses `see` to point to another part of the page.
- Name each skill or tool once. The build stops if one appears twice.
- Never add a phone number, details from inside an employer (customers, product names, numbers), or invented metrics, quotes and logos.
- Write in short plain sentences and sentence case. No emoji and no hashtags.
- Use colours and fonts only through the tokens in `:root`. No gradients, glows or decorative images.
- No videos.
- Large type is for what Aamar can do, in common words, with the details under it. A job title is not a skill, and filler such as "clear communication" stays out. Product names go in the tools list. Add a skill only if it is true.
- Blue is the only colour of the pages themselves: the first screen and links on hover. Covers and diagrams may use more. No slogans; the first screen is the name and one plain sentence.
- Keep the page short: skills, problems I solve (each links to a note), experience, education and contact. One line per job, plus at most five short lines on the kind of work. No projects and no case studies.
- About the current employer, show the job title, company name, city, years and the general kind of work any engineer could describe. Never name or describe its products, features, customers, internal systems or numbers.
- Each note has at least one diagram of the whole flow, with numbered steps and real contents in the labels. Made-up data says so. A measured number names its source.
- A diagram is inline SVG or plain HTML inside a `<figure>` with a caption. On a phone it stacks or turns into a numbered list.
- Text contrast meets WCAG AA, every link and button has a visible focus style, and the page works from 320px to 1920px wide without sideways scrolling.

## Common tasks

- Preview: run `python3 -m http.server` in the repo and open `http://localhost:8000`.
- Change a fact: edit `profile.json`, run `python3 tools/build.py`, look at the page, then commit. The build checks for repeated skills, broken note links and a résumé longer than one page.
- Add a note: copy a file in `notes/`, add its name to a topic in `topics` in `profile.json`, link it from a problem, and run the build.
- Every page has the same menu. Each note also has a contents list and links to the previous and the next note, in the order of `topics`.
- Run the build after any change to `note.css` or `play.js`. It puts a new version in their links, so browsers do not mix old and new files.
- Notes carry no dates: none under the title, in the page data, in the feed or in the site map.

## Publishing

A push to `main` publishes the site within a minute or two. Commit messages describe the change only.

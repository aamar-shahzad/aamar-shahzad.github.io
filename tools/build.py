"""Build the site from profile.json.

    python3 tools/build.py

Writes index.html, notes/index.html, llms.txt, sitemap.xml, feed.xml and Aamar-Shahzad-Resume.pdf.
The PDF needs tectonic (brew install tectonic). Without it, only the pages are built.
"""
import hashlib, html, json, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
p = json.loads((ROOT / "profile.json").read_text())
p["posts"] = [s for slugs in p["topics"].values() for s in slugs]
e = html.escape
url = f"https://{p['site']}/"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def stop(message):
    sys.exit(f"Not built: {message}")


# Checks -----------------------------------------------------------------
seen = {}
for group in p["skills"] + p["tools"]:
    for item in group["items"]:
        if item.lower() in seen:
            stop(f'"{item}" is in both "{seen[item.lower()]}" and "{group["name"]}". Keep one.')
        seen[item.lower()] = group["name"]
titles, minutes = {}, {}
for slug in p["posts"]:
    file = ROOT / "notes" / f"{slug}.html"
    if not file.exists():
        stop(f"the post notes/{slug}.html does not exist.")
    minutes[slug] = re.search(r"\d+ min read", file.read_text()).group(0)
    titles[slug] = html.unescape(re.sub("<[^>]+>", "", re.search(r"(?s)<h1>(.*?)</h1>", file.read_text()).group(1)))
for x in p["problems"]:
    for post in (x["post"], x.get("also")):
        if post and post not in titles:
            stop(f'the problem "{x["problem"]}" links to the unknown post "{post}".')
for g in p["skills"]:
    for post in g.get("notes", []):
        if post not in titles:
            stop(f'the skill "{g["name"]}" links to the unknown post "{post}".')
for job in p["experience"]:
    if len(job["lines"]) > 5:
        stop(f'{job["company"]} has more than five lines.')
for part, groups in (("skill_rows", "skills"), ("tool_rows", "tools")):
    used = [n for names in p["cv"][part].values() for n in names]
    missing = {g["name"] for g in p[groups]} ^ set(used)
    if missing:
        stop(f'cv.{part} does not match {groups}: {", ".join(sorted(missing))}')



def bar(up, here, notes=False):
    """The menu. The posts carry the same one."""
    links = [("Problems", here + "problems"), ("Skills", here + "skills"), ("Notes", up + "notes/"), ("Experience", here + "experience"), ("Contact", here + "contact")]
    return (f'<header class="bar"><div class="wrap"><a class="me" href="{up or "#main"}">{e(p["name"])}</a><nav aria-label="Main"><ul>'
            + "".join(f'<li><a href="{to}"{' aria-current="page"' if notes and name == "Notes" else ""}>{name}</a></li>' for name, to in links) + "</ul></nav></div></header>")


NOTES_LINE = "What I have learned about building AI agents. Each note starts with a short summary and has a diagram you can change."
# Page -------------------------------------------------------------------
items = lambda g: "".join(f"<li>{e(x)}</li>" for x in g["items"])
rows = lambda xs: "\n".join(xs)
# where a skill can be seen: its notes, or another part of the page
proof = lambda g: [(f"notes/{s}.html", titles[s]) for s in g.get("notes", [])] + ([(g["see"]["to"], g["see"]["text"])] if g.get("see") else [])
link = lambda s: f'<p class="why"><a href="notes/{s}.html">{e(titles[s])}</a> <span>{minutes[s]}</span></p>' if s else ""
skills = rows(f'<li><h3>{e(g["name"])}</h3><ul class="more">{items(g)}</ul><div>{"".join(f'<p class="why"><a href="{to}">{e(name)}</a></p>' for to, name in proof(g))}</div></li>' for g in p["skills"])
tools = rows(f'<li><span class="g">{e(g["name"])}</span><ul class="more">{items(g)}</ul></li>' for g in p["tools"])
problems = rows(
    f'<li><h3>{e(x["problem"])}</h3><p>{e(x["solution"])}</p><ol class="fl">'
    + "".join(f"<li>{e(s)}</li>" for s in x["steps"]) + f'</ol>{link(x["post"])}{link(x.get("also"))}</li>' for x in p["problems"])
jobs = rows(
    f'<li><div><h3>{e(j["title"])}</h3><p>{e(j["company"])}, {e(j["city"])}</p><p class="y">{e(j["from"])} to {e(j["to"])}</p></div>'
    + (f'<ul class="did">{"".join(f"<li>{e(x)}</li>" for x in j["lines"])}</ul>' if j["lines"] else "") + "</li>" for j in p["experience"])
education = rows(
    f'<li><div><h3>{e(x["degree"])}</h3><p>{e(x["school"])}, {e(x["city"])}</p><p class="y">{e(x["years"])}</p></div><div><p>{e(x["about"])}</p><p>{e(x["grade"])}.</p></div></li>'
    for x in p["education"])
certificates = rows(
    f'<li><div><h3>{e(x["name"])}</h3><p>{e(x["issuer"])}</p><p class="y">{e(x["date"])}</p></div><div><p>{e(x["about"])}</p><p class="why"><a href="{e(x["link"])}">See the certificate</a></p></div></li>'
    for x in p["certificates"])
contact = (f'<a class="em" data-n="{p["email"][0]}" data-d="{p["email"][1]}">{p["email"][0]} at {p["email"][1].replace(".", " dot ")}</a><a data-u="{p["linkedin"]}" href="https://{p["linkedin"]}">LinkedIn</a>'
           f'<a data-u="{p["github"]}" href="https://{p["github"]}">GitHub</a>')
city = p["city"].split(",")[0]

now = p["experience"][0]
start = now["from"].split()
college = lambda x: {"@type": "CollegeOrUniversity", "name": x["school"]}
data = {"@context": "https://schema.org", "@graph": [
    {"@type": "ProfilePage", "@id": url, "url": url, "name": p["page_title"], "inLanguage": "en",
     "mainEntity": {"@id": url + "#person"}},
    {"@type": "Person", "@id": url + "#person", "name": p["name"], "givenName": p["name"].split()[0], "familyName": p["name"].split()[-1],
     "jobTitle": p["title"], "description": p["description"], "url": url,
     "sameAs": ["https://" + p["github"], "https://" + p["linkedin"]],
     "workLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": city, "addressRegion": "ON", "addressCountry": "CA"}},
     "worksFor": {"@type": "OrganizationRole", "roleName": now["title"], "startDate": f"{start[1]}-{MONTHS.index(start[0]) + 1:02d}",
                  "worksFor": {"@type": "Organization", "name": now["company"]}},
     "alumniOf": [college(x) for x in p["education"]],
     "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": x["degree"], "credentialCategory": "degree", "recognizedBy": college(x)} for x in p["education"]]
     + [{"@type": "EducationalOccupationalCredential", "name": x["name"], "credentialCategory": "certificate", "url": x["link"],
         "recognizedBy": {"@type": "Organization", "name": x["issuer"]}} for x in p["certificates"]],
     "knowsAbout": [g["name"] for g in p["skills"]] + [x for g in p["skills"] + p["tools"] for x in g["items"]]}]}

old = (ROOT / "index.html").read_text()
head = old.split("<style>")[0]
head = re.sub(r"<title>.*?</title>", lambda m: f'<title>{e(p["page_title"])}</title>', head)
head = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m.group(1) + e(p["description"]), head)
head = re.sub(r'(?s)<script type="application/ld\+json">.*?</script>',
              lambda m: '<script type="application/ld+json">\n' + json.dumps(data, indent=1, ensure_ascii=False) + "\n</script>", head)
css = (ROOT / "tools" / "page.css").read_text().rstrip("\n")
(ROOT / "index.html").write_text(f'''{head}<style>
{css}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{bar("", "#")}
<main id="main">
<div class="hero"><div class="wrap">
<h1>{e(p["name"])}</h1>
<p class="say">{e(p["first_line"])}</p>
<p>{e(p["second_line"])}</p>
<p>{e(p["title"])} in {e(p["city"])}. In software since {p["since"]}.</p>
<div class="links">{contact}</div>
<a class="cv" href="Aamar-Shahzad-Resume.pdf" download>Download résumé (PDF, one page)</a>
</div></div>
<section id="problems"><div class="wrap"><h2>Problems I solve</h2><ul class="sk pr">
{problems}
</ul><p class="why all"><a href="notes/">All {len(p["posts"])} notes by topic</a></p></div></section>
<section id="skills"><div class="wrap"><h2>Skills</h2><ul class="sk">
{skills}
</ul><h2 class="s2">Tools</h2><ul class="st">
{tools}
</ul></div></section>
<section id="experience"><div class="wrap"><h2>Experience</h2><ul class="job">
{jobs}
</ul></div></section>
<section id="education"><div class="wrap"><h2>Education and certificates</h2><ul class="job">
{education}
{certificates}
</ul></div></section>
</main>
<footer id="contact"><div class="wrap links">{contact}</div></footer>
<script>document.querySelectorAll(".em").forEach(function (a) {{ a.textContent = a.dataset.n + "@" + a.dataset.d; a.href = "mailto:" + a.textContent; }});</script>
</body>
</html>
''')

# Notes ------------------------------------------------------------------
# A new address for each version of the styles, the script and the icons, so that no browser mixes old and new.
NOTES = ROOT / "notes"
for name in ("note.css", "play.js"):
    mark = hashlib.sha256((NOTES / name).read_bytes()).hexdigest()[:8]
    for s in p["posts"]:
        file = NOTES / f"{s}.html"
        file.write_text(re.sub(rf'"{re.escape(name)}(\?v=\w+)?"', f'"{name}?v={mark}"', file.read_text()))
for name in ("favicon.ico", "favicon.svg", "apple-touch-icon.png"):
    mark = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()[:8]
    for file in [ROOT / "index.html"] + [NOTES / f"{s}.html" for s in p["posts"]]:
        file.write_text(re.sub(rf'"((?:\.\./)?{re.escape(name)})(\?v=\w+)?"', rf'"\1?v={mark}"', file.read_text()))
about = lambda s: re.search(r'<meta name="description" content="([^"]*)"', (NOTES / f"{s}.html").read_text()).group(1)
first = (NOTES / f'{p["posts"][0]}.html').read_text()
top = re.sub(r'(?s)<script type="application/ld\+json">.*?</script>\n', "", first[:first.index("<body>")])
for old_text, new_text in ((e(titles[p["posts"][0]]), f'Notes by {e(p["name"])}'), (about(p["posts"][0]), NOTES_LINE), (f'notes/{p["posts"][0]}.html', "notes/"), (f'media/{p["posts"][0]}-share.jpg', "media/og.png")):
    top = top.replace(old_text, new_text)
lists = "\n".join(f'<section><h2>{e(topic)}</h2><ul class="all">' + "".join(
    f'<li><img src="../media/{s}.jpg" width="1200" height="480" alt="" loading="lazy"><div><a href="{s}.html">{e(titles[s])}</a><p>{about(s)}</p><span class="meta">{minutes[s]}</span></div></li>' for s in slugs) + "</ul></section>"
    for topic, slugs in p["topics"].items())
(NOTES / "index.html").write_text(f'''{top.replace('content="article"', 'content="website"')}<body>
<a class="skip" href="#main">Skip to content</a>
{bar("../", "../index.html#", True)}
<main id="main">
<article class="list">
<h1>Notes</h1>
<p>{NOTES_LINE}</p>
{lists}
</article>
</main>
</body>
</html>
''')

# Plain text and site map ------------------------------------------------
text = [f'# {p["name"]}\n\n> {p["description"]}\n', f'- Role: {p["title"]}, {p["city"]}', f'- In software since {p["since"]}', f'- Email: on {url}#contact',
        f'- [LinkedIn](https://{p["linkedin"]})', f'- [GitHub](https://{p["github"]})', "\n## Skills\n"]
text += [f'- {g["name"]}: {", ".join(g["items"])}' for g in p["skills"] + p["tools"]]
text += ["\n## Problems I solve\n"] + [f'- {x["problem"]}: {x["solution"]}' for x in p["problems"]]
text += ["\n## Experience\n"] + [f'- {j["from"]} to {j["to"]}: {j["title"]}, {j["company"]}, {j["city"]}' + "".join(f"\n  - {x}" for x in j["lines"]) for j in p["experience"]]
text += ["\n## Education\n"] + [f'- {x["years"]}: {x["degree"]}, {x["school"]}, {x["city"]}. {x["grade"]}. {x["about"]}' for x in p["education"]]
text += ["\n## Certificates\n"] + [f'- {x["date"]}: [{x["name"]}]({x["link"]}), {x["issuer"]}' for x in p["certificates"]]
text += ["\n## Notes\n"] + [f"- [{titles[s]}]({url}notes/{s}.html)" for s in p["posts"]]
(ROOT / "llms.txt").write_text("\n".join(text) + "\n")
pages = [url, url + "notes/"] + [f"{url}notes/{s}.html" for s in p["posts"]]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{x}</loc></url>\n" for x in pages) + "</urlset>\n")


(ROOT / "feed.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
<title>Notes by {e(p["name"])}</title>
<link>{url}</link>
<description>{e(p["first_line"])}</description>
''' + "".join(f'''<item><title>{e(titles[s])}</title><link>{url}notes/{s}.html</link><guid>{url}notes/{s}.html</guid><description>{about(s)}</description></item>
''' for s in p["posts"]) + "</channel></rss>\n")
print("Built index.html, llms.txt, sitemap.xml and feed.xml")

# Résumé -----------------------------------------------------------------
if not shutil.which("tectonic"):
    sys.exit("The PDF was not rebuilt, because tectonic is not installed.")


def t(s):
    return re.sub(r"([&%#_$])", r"\\\1", s)


def entry(title, place, dates, lines=()):
    body = "".join(r"\item " + t(x) for x in lines)
    return r"\entry{%s}{%s}{%s}" % (t(title), t(place), t(dates)) + (r"\begin{itemize}%s\end{itemize}" % body if body else "")


def table(part, groups):
    by = {g["name"]: g["items"] for g in p[groups]}
    return "\n".join(r"\row{%s}{%s}" % (t(name), ", ".join(t(x).replace(" ", "~") for n in names for x in by[n])) for name, names in p["cv"][part].items())


span = lambda s: s.replace(" to ", " - ").replace("now", "Present")
cv = p["cv"]
by_issuer = {}
for x in p["certificates"]:
    by_issuer.setdefault((x["issuer"], x["date"]), []).append(x)
tex = r"""\documentclass[10pt,letterpaper]{article}
\usepackage[hmargin=16mm,top=10mm,bottom=9mm]{geometry}
\usepackage{fontspec,xcolor,titlesec,enumitem}
\newcommand{\stretchby}{STRETCH}
\setmainfont{FiraSans}[Extension=.otf,UprightFont=*-Regular,BoldFont=*-SemiBold,Scale=0.88]
\newfontfamily\namefont{FiraSans}[Extension=.otf,UprightFont=*-Bold]
\definecolor{b}{HTML}{1F3FE0}\definecolor{soft}{HTML}{4A4F57}
\usepackage[hidelinks,pdftitle={NAME, TITLE, Resume},pdfauthor={NAME}]{hyperref}
\pagestyle{empty}\setlength{\parindent}{0pt}\raggedright\linespread{\stretchby}
\newlength{\gap}\setlength{\gap}{GAPpt}
\setlist[itemize]{leftmargin=12pt,labelsep=5pt,label={\color{b}\textbullet},itemsep=0.12\gap,topsep=0.25\gap,parsep=0pt,partopsep=0pt}
\titleformat{\section}{\fontsize{12.5}{14}\selectfont\bfseries\color{b}}{}{0pt}{}[{\vspace{-7pt}\color{b}\rule{\textwidth}{0.6pt}}]
\titlespacing*{\section}{0pt}{1.15\gap}{0.1\gap}
\newcommand{\entry}[3]{\par\vspace{0.5\gap}\textbf{#1}, #2\hfill{\color{soft}#3}\par}
\newlength{\lab}\setlength{\lab}{29mm}
\newcommand{\row}[2]{\par\vspace{0.2\gap}\hangindent=\lab\makebox[\lab][l]{\textbf{#1:}}#2\par}
\newcommand{\lk}[2]{\href{#1}{\color{b}#2}}
\begin{document}
{\namefont\fontsize{26}{28}\selectfont NAME}\par\vspace{4pt}
{\fontsize{12}{15}\selectfont HEADLINE}\par\vspace{3pt}
CITY | \lk{mailto:EMAIL}{EMAIL} | \lk{https://LINKEDIN}{LINKEDIN} | \lk{https://GITHUB}{GITHUB} | \lk{https://SITE}{SITE}\par
\section{Summary}
SUMMARY
\begin{itemize}PROBLEMS\end{itemize}
\section{Experience}
JOBS
\section{Skills}
SKILLROWS
\vspace{0.7\gap}
TOOLROWS
\section{Education and certifications}
SCHOOLS
\end{document}
"""
fields = {
    "SKILLROWS": table("skill_rows", "skills"), "TOOLROWS": table("tool_rows", "tools"),
    "JOBS": "\n".join(entry(j["title"], f'{j["company"]}, {j["city"]}', span(f'{j["from"]} to {j["to"]}'), j["lines"]) for j in p["experience"]),
    "SCHOOLS": "\n".join([entry(x["degree"], f'{x["school"]}, {x["city"]}. {x["grade"]}. {x["cv"]}', span(x["years"])) for x in p["education"]]
                         + [entry(" and ".join(x["name"] for x in same), who, when) for (who, when), same in by_issuer.items()]),
    "PROBLEMS": "".join(r"\item \textbf{%s:}%s" % tuple(t(y) for y in x.split(":", 1)) for x in cv["problems"]), "SUMMARY": t(cv["summary"]), "HEADLINE": t(cv["headline"]),
    "NAME": t(p["name"]), "TITLE": t(p["title"]), "CITY": t(p["city"]), "EMAIL": t("@".join(p["email"])), "LINKEDIN": p["linkedin"], "GITHUB": p["github"], "SITE": p["site"]}
for k, v in fields.items():
    tex = re.sub(rf"\b{k}\b", lambda m: v, tex)
# Use the widest spacing that still fits on one page.
with tempfile.TemporaryDirectory() as d:
    for stretch, gap in ((1.1, 9), (1.08, 8), (1.06, 7), (1.04, 6.5), (1.03, 6), (1.02, 5.5), (1.0, 5), (0.98, 4.5), (0.97, 4), (0.96, 3)):
        file = pathlib.Path(d) / "cv.tex"
        file.write_text(tex.replace("STRETCH", str(stretch)).replace("GAP", str(gap)))
        r = subprocess.run(["tectonic", "-c", "minimal", "--keep-logs", str(file)], capture_output=True, text=True)
        if r.returncode:
            sys.exit("The PDF failed:\n" + r.stderr[-1500:])
        if "(1 page" in file.with_suffix(".log").read_text(errors="ignore"):
            shutil.copy(file.with_suffix(".pdf"), ROOT / "Aamar-Shahzad-Resume.pdf")
            print(f"Built the résumé on one page (line spacing {stretch})")
            break
    else:
        sys.exit("The PDF was not rebuilt: the text no longer fits on one page. Shorten something in profile.json.")

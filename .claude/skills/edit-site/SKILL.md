---
name: edit-site
description: Use when changing this site: a skill, tool, job, certificate or résumé line, a note or its diagrams, the page layout, or the PDF. Gives the steps, the writing and diagram rules, and the checks before publishing.
---

# Edit this site

Read `CLAUDE.md` first. It lists the files and the fixed rules.

## Change a fact

1. Edit `profile.json`. Do not edit `index.html`, `llms.txt` or the PDF by hand.
2. Run `python3 tools/build.py`. Fix what it reports.
3. Open the page and the PDF and look at both.

## Write

- Short, common words. One idea per sentence. Say what was done and how.
- Cut any sentence that would fit every other site.
- No slogans, no "it is not X, it is Y", no em dashes, no words such as "seamless" or "leverage".
- Say a thing once. Before adding a line, search the site for it.
- Add only what is true and can be explained. Do not guess a number, a date or a reason.
- Check product limits on the vendor's own page, link it and tell the reader to check again. Use no dates.

## Write a note

1. Start with the problem, in the words of the person who has it.
2. Show the whole path in one diagram: who sends what to whom, with numbered steps and real example values.
3. Show it going wrong, then show the fix.
4. Compare two ways side by side, with a table or a chart.
5. Give code that was run, with its versions. Say what the reader must change.
6. End with what the idea does not solve.

Pick the form by the content: a sequence diagram for messages between parts, boxes in columns for where things run, a flow chart for decisions, bars for amounts, a table for choices. Say "made up" under made-up data and link the source of measured data.

## Lay out

- Items of the same kind use the same grid. Jobs, education and certificates share one: name, place and dates on the left, details on the right.
- Do not leave a narrow column next to an empty one.
- In a note, the menu, the text and the diagrams share one left edge. The contents list stands on the right on wide screens.
- Same gap between items of the same kind, and a larger gap between sections.
- Wide diagrams may be wider than the text. On a phone they stack or become a numbered list.

## Check before publishing

- [ ] Each page at 1200, 768, 390 and 320 px: nothing cut off, no sideways scrolling of the page
- [ ] Labels in diagrams do not touch lines or each other
- [ ] The page works with the keyboard, without scripts and with reduced motion
- [ ] Every link opens
- [ ] The PDF is one page and its text copies out in reading order
- [ ] Nothing private: search the change for names, internal terms and numbers that are not public

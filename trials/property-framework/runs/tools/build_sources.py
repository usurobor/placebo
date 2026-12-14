import re, sys, hashlib, pathlib
S = pathlib.Path(sys.argv[1]); R = pathlib.Path(sys.argv[2])
def tidy(t):
    t = re.sub(r'\|\n\n\|', '|\n|', t)      # table rows on consecutive lines
    return t
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
specs = {
 'writing': dict(file='short-simple', txt='writing.txt',
   title='Short and simple (Plain Language Guide Series, Digital.gov)',
   url='https://digital.gov/guides/plain-language/principles/short-simple',
   pub='U.S. General Services Administration, Digital.gov',
   lic='Public domain: a work of the United States Government. The site policy (https://digital.gov/policies) says "Most material on Digital.gov is free of copyright and may be copied and distributed without permission" and asks for a citation and link back. The page\'s header image is credited to a third party and is not copied here.',
   excerpt='the whole main body, from the heading "Short and simple" to the end of "Consistency counts"',
   tags=['- Consider whether you need every word.', 'Pronouns, active voice, and base verbs', 'Unnecessary words waste your audience',
         'We often use modifiers like', 'English writers love to repeat', 'You can confuse your audience if you use different terms']),
 'code-review': dict(file='looking-for.html', txt='code-review.txt',
   title="What to look for in a code review (Google's Engineering Practices documentation)",
   url='https://google.github.io/eng-practices/review/reviewer/looking-for.html',
   pub='Google',
   lic='Creative Commons Attribution 3.0 (CC BY 3.0). The project home page (https://google.github.io/eng-practices/) says "The documents in this project are licensed under the CC-By 3.0 License". Credit: Google\'s Engineering Practices documentation, by Google.',
   excerpt='four consecutive sections: Complexity, Tests, Naming, Comments',
   tags=['Is the CL more complex than it should be?', 'A particular type of complexity is over-engineering', 'Ask for unit, integration, or end-to-end tests',
         'Make sure that the tests in the CL are correct', 'Will the tests actually fail when the code is broken?', 'Remember that tests are also code',
         'Did the developer pick good names', 'Did the developer write clear comments', 'It can also be helpful to look at comments', 'Note that comments are different from documentation']),
 'data-reporting': dict(file='writing-numbers', txt='data-reporting.txt',
   title='Writing numbers (Content style guide, Office for National Statistics service manual)',
   url='https://service-manual.ons.gov.uk/content/numbers/writing-numbers',
   pub='Office for National Statistics (UK)',
   lic='Open Government Licence v3.0. The page footer says "All content is available under the Open Government Licence v3.0, except where otherwise stated". Credit: contains public sector information from the Office for National Statistics, licensed under the Open Government Licence v3.0.',
   excerpt='consecutive sections from "Overview" to the end of "Decimals" (the later sections on signs, page numbers, superscript and telephone numbers are left out)',
   tags=['Write all numbers 10 and over', 'Write numbers zero to nine as words', 'Where a range crosses the 10 boundary', 'Write out generalised numbers',
         'Write out rankings first to ninth', 'A sequence of numbers should use the same format', 'Write out and hyphenate fractions', 'Avoid using too many fractions',
         'Also avoid using large denominators', 'Write out decimal fractions as numerals', 'Write out and use lower case.', 'Do not use Roman numerals',
         'Do not use abbreviations of', 'Use commas to separate thousands', 'Avoid writing sets of numbers together', 'Do not start a sentence with a numeral',
         'Do not use a hyphen to indicate a range', 'Always use the same number of decimal places', 'Use a 0 where there is no digit']),
}
for name, s in specs.items():
    plain = tidy((S / 'fetched' / s['txt']).read_text())
    body = plain
    for i, t in enumerate(s['tags'], 1):
        assert body.count('\n' + t) == 1, (name, t, body.count('\n' + t))
        if t.startswith('- '):
            body = body.replace('\n' + t, f'\n- **R{i}.** ' + t[2:])
        else:
            body = body.replace('\n' + t, f'\n**R{i}.** ' + t)
    # check: removing the tags gives back the excerpt, word for word
    assert re.sub(r'\*\*R\d+\.\*\* ', '', body) == plain, name
    words = len(re.sub(r'^[#>|\-]+\s|\|---.*|\s\|\s|\|$', ' ', plain, flags=re.M).split())
    head = f"""# Source: {s['title']}

- URL: {s['url']}
- Publisher: {s['pub']}
- Licence: {s['lic']}
- Retrieved: 13 December 2026, 9:02 PM US Eastern, by this repository's `fetch-sources` workflow
- SHA-256 of the fetched file: `{sha(S / 'fetched' / (s['file'] + '.pdf'))}`
- SHA-256 of the excerpt below, before rule numbers were added: `{hashlib.sha256(plain.encode()).hexdigest()}`
- Excerpt: {s['excerpt']}; {words} words; {len(s['tags'])} rules
- Changes: rule numbers R1 to R{len(s['tags'])} were added in bold at the start of the paragraphs that state a rule. No word of the text was changed. HTML headings, tables and example blocks were converted to Markdown.

---

"""
    out = R / name / 'source.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head + body)
    print(name, words, 'words', len(s['tags']), 'rules')

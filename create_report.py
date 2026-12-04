from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_LINE_SPACING
from datetime import date

OUTPUT = '/home/ubuntu/phishguard/PhishGuard_Project_Report.docx'
PREVIEW_URL = 'https://8328-in8ygl2k8pxd8hkasllec-14eeafa7.us3.manus.computer'
ACCENT = '168F85'
DARK = '0B1220'
MUTED = '536072'
LIGHT = 'EEF1ED'
CYAN = '5EE7D2'
CORAL = 'EF7269'
AMBER = 'F0B24D'
MINT = '3BB695'


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:fill'), fill)


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in('w:tcBorders')
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        if edge in kwargs:
            edge_data = kwargs.get(edge)
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key in ['sz', 'val', 'color', 'space']:
                if key in edge_data:
                    element.set(qn('w:{}'.format(key)), str(edge_data[key]))


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tcMar.find(qn(f'w:{m}'))
        if node is None:
            node = OxmlElement(f'w:{m}')
            tcMar.append(node)
        node.set(qn('w:w'), str(v))
        node.set(qn('w:type'), 'dxa')


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)


def set_keep_with_next(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    keep = OxmlElement('w:keepNext')
    pPr.append(keep)


def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = ' PAGE '
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)


def add_run(paragraph, text, bold=False, italic=False, color=None, size=None):
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    if size:
        run.font.size = Pt(size)
    return run


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.12
    p.add_run(text)
    return p


def add_numbered(doc, text):
    p = doc.add_paragraph(style='List Number')
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.12
    p.add_run(text)
    return p


def add_body(doc, text, first_line=False):
    p = doc.add_paragraph(style='Normal')
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.18
    if first_line:
        p.paragraph_format.first_line_indent = Inches(0.25)
    p.add_run(text)
    return p


def add_callout(doc, label, text, fill=LIGHT, accent=ACCENT):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    cell = table.cell(0, 0)
    shade(cell, fill)
    set_cell_margins(cell, top=150, start=180, bottom=150, end=180)
    set_cell_border(cell, left={'val': 'single', 'sz': 18, 'color': accent}, top={'val': 'nil'}, bottom={'val': 'nil'}, right={'val': 'nil'})
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    add_run(p, label.upper(), bold=True, color=accent, size=9)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.15
    add_run(p2, text, size=10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    table.style = 'Table Grid'
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, head in enumerate(headers):
        cell = hdr.cells[i]
        shade(cell, DARK)
        set_cell_margins(cell, top=100, start=110, bottom=100, end=110)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(head)
        r.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
        r.font.size = Pt(9)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row_data in rows:
        row = table.add_row()
        for i, value in enumerate(row_data):
            cell = row.cells[i]
            shade(cell, 'FFFFFF' if len(table.rows) % 2 else 'F4F7F4')
            set_cell_margins(cell, top=90, start=110, bottom=90, end=110)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(value)
            r.font.size = Pt(9)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.keep_with_next = True
    return p


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.65)
section.left_margin = Inches(0.82)
section.right_margin = Inches(0.82)
section.header_distance = Inches(0.3)
section.footer_distance = Inches(0.3)

styles = doc.styles
normal = styles['Normal']
normal.font.name = 'Aptos'
normal.font.size = Pt(10.5)
normal.font.color.rgb = RGBColor.from_string(DARK)
normal.paragraph_format.line_spacing = 1.18
normal.paragraph_format.space_after = Pt(8)
for name, size, color in [('Title', 34, DARK), ('Heading 1', 20, DARK), ('Heading 2', 14, ACCENT), ('Heading 3', 11.5, DARK)]:
    st = styles[name]
    st.font.name = 'Aptos Display' if name in ('Title', 'Heading 1', 'Heading 2') else 'Aptos'
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string(color)
    st.paragraph_format.space_before = Pt(13 if name != 'Title' else 0)
    st.paragraph_format.space_after = Pt(7)
    st.paragraph_format.keep_with_next = True

# Header/footer
header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
add_run(hp, 'PHISHGUARD  /  PROJECT REPORT', bold=True, color=ACCENT, size=8)
footer = section.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_run(fp, 'PhishGuard Project Report  •  ', color=MUTED, size=8)
add_page_number(fp)
for r in fp.runs:
    r.font.color.rgb = RGBColor.from_string(MUTED)
    r.font.size = Pt(8)

# Cover page
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(36)
p.paragraph_format.space_after = Pt(22)
add_run(p, 'PHISHGUARD', bold=True, color=ACCENT, size=12)
add_run(p, '   /   PROJECT REPORT', bold=True, color=MUTED, size=9)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
p.paragraph_format.space_after = Pt(12)
r = p.add_run('Pause.\nInspect.\nDecide.')
r.bold = True
r.font.name = 'Aptos Display'
r.font.size = Pt(40)
r.font.color.rgb = RGBColor.from_string(DARK)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(28)
add_run(p, 'A technical and product report on a calm, local-first phishing detector for suspicious links, emails, and messages.', color=MUTED, size=15)

# Accent rule
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(26)
pPr = p._p.get_or_add_pPr()
pBdr = OxmlElement('w:pBdr')
bottom = OxmlElement('w:bottom')
bottom.set(qn('w:val'), 'single')
bottom.set(qn('w:sz'), '18')
bottom.set(qn('w:space'), '1')
bottom.set(qn('w:color'), CYAN)
pBdr.append(bottom)
pPr.append(pBdr)

cover_table = doc.add_table(rows=4, cols=2)
cover_table.alignment = WD_TABLE_ALIGNMENT.LEFT
cover_table.autofit = False
cover_items = [
    ('Purpose', 'Provide an explainable second opinion before a user clicks.'),
    ('Delivery model', 'Dependency-free Node.js server with a browser-only detector engine.'),
    ('Privacy posture', 'No account, no upload, no external analysis API.'),
    ('Checkpoint', 'a6c3319 - Build PhishGuard phishing detector'),
]
for i, (label, value) in enumerate(cover_items):
    cover_table.cell(i, 0).width = Inches(1.25)
    cover_table.cell(i, 1).width = Inches(5.65)
    for cell in cover_table.rows[i].cells:
        set_cell_margins(cell, top=100, start=0, bottom=100, end=120)
        set_cell_border(cell, bottom={'val': 'single', 'sz': 4, 'color': 'DCE2DD'})
    p1 = cover_table.cell(i, 0).paragraphs[0]
    add_run(p1, label.upper(), bold=True, color=ACCENT, size=8.5)
    p2 = cover_table.cell(i, 1).paragraphs[0]
    add_run(p2, value, size=10.5)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(44)
p.paragraph_format.space_after = Pt(0)
add_run(p, 'Prepared 9 November 2026', color=MUTED, size=9)

# New page
p = doc.add_paragraph()
p.add_run().add_break(WD_BREAK.PAGE)

# Contents
heading(doc, 'Contents', 1)
contents = [
    ('1', 'Executive summary'),
    ('2', 'Project objective and scope'),
    ('3', 'Solution overview'),
    ('4', 'Detection methodology'),
    ('5', 'User experience and design'),
    ('6', 'Privacy and security posture'),
    ('7', 'Validation and delivery evidence'),
    ('8', 'Limitations and responsible use'),
    ('9', 'Recommended next steps'),
    ('10', 'Conclusion'),
    ('Appendix A', 'Project structure'),
]
for number, title in contents:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.12)
    p.paragraph_format.space_after = Pt(4)
    add_run(p, f'{number}  ', bold=True, color=ACCENT, size=10)
    add_run(p, title, size=10.5)

add_callout(doc, 'Report at a glance', 'PhishGuard is intentionally a “second opinion,” not an oracle. It makes common phishing cues visible, keeps the user’s content in the browser, and recommends a safer verification path.', fill='E8F6F2', accent=ACCENT)

# 1
heading(doc, '1. Executive summary', 1)
add_body(doc, 'PhishGuard is a browser-based phishing detector designed for the moment before a user clicks. It accepts pasted URLs, email text, messages, and other suspicious content, then produces a risk score, a severity label, an evidence list, and a recommended next step. The experience is built to slow down social-engineering pressure without creating false certainty.')
add_body(doc, 'The project uses a dependency-free Node.js static server and a vanilla JavaScript detector engine. The detector runs locally in the browser, which means the pasted content is not sent to a backend or third-party service. The interface makes that privacy property visible and repeatedly frames the result as heuristic guidance rather than proof that a message is safe or malicious.')
add_table(doc, ['Dimension', 'Delivered outcome'], [
    ('Primary user need', 'A calm, explainable second opinion for suspicious content.'),
    ('Core interaction', 'Paste content → analyze locally → inspect evidence → choose a safer next step.'),
    ('Output', 'Score from 0–100, Low / Needs a look / High / Critical label, reasons, and guidance.'),
    ('Runtime', 'Node.js server on port 3000 serving a single responsive route.'),
    ('Validation', 'JavaScript syntax checks, JSON route validation, local HTTP check, public preview check, and rendered layout inspection.'),
], widths=[1.55, 5.0])

# 2
heading(doc, '2. Project objective and scope', 1)
add_body(doc, 'The project objective is to help a person make a safer decision when a message, link, or request feels unusual. Instead of hiding the reasoning behind a binary “safe” or “unsafe” answer, PhishGuard surfaces recognizable patterns such as urgency, credential requests, payment pressure, and suspicious destinations.')
heading(doc, 'In scope', 2)
for text in [
    'Free-form analysis of URLs, emails, messages, and other pasted text.',
    'A deterministic, explainable heuristic engine that works without an account.',
    'A responsive web interface with an empty state, sample cases, result readout, and education copy.',
    'Session-only recall of the last pasted input through browser storage.',
    'A route manifest and runnable Webdev project structure.'
]: add_bullet(doc, text)
heading(doc, 'Out of scope', 2)
for text in [
    'A guarantee that content is safe or malicious.',
    'Reputation lookups, sandbox execution, attachment detonation, or live threat-intelligence feeds.',
    'Automatic blocking, takedown actions, account login, or persistent user history.',
    'Server-side retention or processing of user-provided message content.'
]: add_bullet(doc, text)

# 3
heading(doc, '3. Solution overview', 1)
add_body(doc, 'The solution is intentionally small and auditable. A Node.js server exposes the static frontend over HTTP. The browser loads the semantic HTML shell, the design system, and the detector logic. No database or application server is required for the delivered experience.')
add_table(doc, ['Layer', 'Technology', 'Responsibility'], [
    ('Serving', 'Node.js HTTP server', 'Serve static assets safely from the public directory on port 3000.'),
    ('Interface', 'HTML + CSS', 'Provide the analyzer, readout, samples, education, responsive behavior, and accessible labels.'),
    ('Detection', 'Vanilla JavaScript', 'Extract URLs, match suspicious patterns, calculate a score, and render evidence.'),
    ('State', 'sessionStorage', 'Remember the most recent input only within the current browser session.'),
    ('Routing', 'manus-routes.json', 'Declare the single page route at `/` for the Webdev runtime.'),
], widths=[1.05, 1.55, 3.95])
heading(doc, 'End-to-end flow', 2)
for text in [
    'The user pastes suspicious content into the analyzer, or selects one of three representative sample cases.',
    'The browser normalizes the text and extracts recognizable URLs without making a network request.',
    'The detector evaluates content and URL signals, adds weighted points, clamps the total to 0–100, and maps the result to a severity band.',
    'The result panel renders the score, meter, evidence rows, and safer next-step recommendation.',
    'The interface preserves the most recent input in session-only browser storage and never transmits it to a service.'
]: add_numbered(doc, text)

# 4
heading(doc, '4. Detection methodology', 1)
add_body(doc, 'PhishGuard uses a deterministic ruleset. The engine does not claim to identify every phishing attempt; it checks for a focused set of common social-engineering and URL-structure indicators that are understandable to a non-specialist user.')
add_table(doc, ['Signal family', 'Examples checked', 'Typical response'], [
    ('Pressure language', '“urgent,” “immediately,” “action required,” “suspended,” “expires.”', 'Adds a pressure signal and increases the score.'),
    ('Credential request', 'Password, login, account, security code combined with “verify,” “send,” “reply,” or similar actions.', 'Flags a request for access information.'),
    ('Payment pressure', 'Fees, refunds, invoices, card details, bank details, gift cards, or transfers paired with a call to action.', 'Flags a financial request.'),
    ('Link obfuscation', 'Known URL shorteners such as bit.ly, tinyurl.com, t.co, and similar services.', 'Explains that the final destination is hidden.'),
    ('Suspicious host', 'Raw IP address, punycode, unusually long host, or deeply nested hostname.', 'Calls attention to an unusual route.'),
    ('Transport and file risk', 'HTTP links and extensions such as .zip, .exe, .scr, .js, .iso, .msi, or .bat.', 'Adds a caution about unencrypted or risky destinations.'),
    ('Behavioral combination', 'Pressure plus “click,” “reply,” “download,” “call,” or “confirm.”', 'Adds a direct call-to-action signal.'),
], widths=[1.25, 3.2, 2.1])
heading(doc, 'Scoring model', 2)
add_body(doc, 'The engine begins at zero, adds points for matched signal families, then clamps the total between 2 and 100. The bands are intentionally descriptive rather than absolute: Low risk covers a quiet signal profile; Needs a look indicates a few cues; High risk indicates multiple patterns worth treating as hostile; Critical risk indicates several strong signals stacked together.')
add_table(doc, ['Score band', 'Label', 'Interpretation'], [
    ('2–25', 'Low risk', 'No strong red flags surfaced in the patterns checked.'),
    ('26–50', 'Needs a look', 'A few signals deserve closer inspection.'),
    ('51–75', 'High risk', 'Multiple patterns are worth treating as hostile.'),
    ('76–100', 'Critical risk', 'Several strong phishing signals appear together.'),
], widths=[1.1, 1.3, 4.15])
add_callout(doc, 'Design decision', 'Evidence is shown beside the score so the user can understand why the detector reacted. This is more useful than presenting a bare probability-like number.', fill='FFF6E6', accent=AMBER)

# 5
heading(doc, '5. User experience and design', 1)
add_body(doc, 'The interface follows an editorial security-console aesthetic rather than a “hacker” visual stereotype. A warm paper background and ink navy text establish calm focus. Electric cyan identifies active and trusted states, while amber, coral, and mint are reserved for risk semantics.')
add_table(doc, ['Experience element', 'Purpose'], [
    ('“Pause. Inspect. Decide.” hero', 'Frames the product as a decision aid and creates a brief pause before action.'),
    ('Local analysis status', 'Makes the privacy model visible above the fold.'),
    ('Empty readout state', 'Explains what the result panel will provide before any content is entered.'),
    ('Risk meter and severity badge', 'Offer a fast scan while preserving the more important evidence list.'),
    ('Numbered evidence rows', 'Present the reasoning as a compact case file rather than an opaque verdict.'),
    ('Three sample case files', 'Let first-time users experience the detector without needing their own suspicious message.'),
    ('Method notes', 'Explain what the tool checks and why safe verification matters.'),
], widths=[2.0, 4.55])
heading(doc, 'Accessibility and responsive behavior', 2)
add_body(doc, 'The analyzer includes a real form label, visible focus treatment, semantic headings, live result updates, keyboard support through Command/Control + Enter, a reduced-motion media query, and responsive layouts that collapse the two-column workspace on smaller screens. The visual hierarchy is designed to remain legible when the layout becomes linear.')

# 6
heading(doc, '6. Privacy and security posture', 1)
add_body(doc, 'Privacy is a product feature rather than a legal footnote. The detector logic runs in the browser, the application has no login flow, and there is no database or external analysis API. The Node.js server only serves the application files. The most recent input is stored in sessionStorage for convenience and is not intended to be a durable history.')
add_table(doc, ['Area', 'Delivered posture', 'Implication'], [
    ('Input handling', 'Client-side analysis only.', 'Pasted content is not submitted to a backend by the application.'),
    ('Identity', 'No account or login required.', 'The detector can be used without creating a user record.'),
    ('Persistence', 'Session-only last-input recall.', 'Closing the browser session removes the convenience state in normal browser behavior.'),
    ('External calls', 'No detector API or reputation service.', 'Results are based only on the submitted text and local rules.'),
    ('Safe messaging', 'Advisory wording throughout the UI.', 'Users are told to verify through a known route instead of using the message’s link or phone number.'),
], widths=[1.25, 2.35, 2.95])
add_callout(doc, 'Important boundary', 'Heuristic analysis cannot establish sender intent, inspect a remote page, or guarantee that a low-scoring message is safe. High-consequence decisions still require independent verification.', fill='FDEDEC', accent=CORAL)

# 7
heading(doc, '7. Validation and delivery evidence', 1)
add_body(doc, 'The delivered project was checked at the source, runtime, and preview levels. The available diagnostics reported no errors for the HTML, CSS, JSON, package manifest, app configuration, and JavaScript edits. The server and client JavaScript passed syntax checks, and the route manifest passed JSON validation.')
add_table(doc, ['Check', 'Result'], [
    ('Language diagnostics', 'No errors reported for the edited HTML, CSS, JSON, JavaScript, package, and configuration files.'),
    ('JavaScript syntax', '`node --check server.js` and `node --check public/app.js` passed.'),
    ('Route manifest', '`public/manus-routes.json` parsed successfully and declares `/`.'),
    ('Local HTTP serving', 'The app shell returned successfully from port 3000.'),
    ('Preview serving', 'The active public preview returned the PhishGuard application shell.'),
    ('Visual inspection', 'A full-page desktop capture confirmed the hero, analyzer, empty state, samples, method notes, and footer layout.'),
    ('Checkpoint', 'Commit `a6c3319` is present on `main` and `origin/main`.'),
], widths=[1.65, 4.9])
heading(doc, 'Delivered preview', 2)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(8)
add_run(p, PREVIEW_URL, color=ACCENT, size=10)

# 8
heading(doc, '8. Limitations and responsible use', 1)
add_body(doc, 'Phishing is adversarial. A ruleset that is easy to explain is also easier for an attacker to evade. The current detector does not fetch or render a destination, compare a domain with a live brand registry, inspect attachments, analyze sender authentication headers, or consult a reputation database. It can produce false positives when legitimate communications use urgency, short links, or payment language, and it can miss carefully written attacks that avoid the checked cues.')
for text in [
    'Treat a Low risk result as “no strong checked signals found,” not as proof of safety.',
    'Never enter credentials, payment information, or one-time codes because a message asks for them.',
    'Verify important requests through a known website, saved contact, or independently sourced phone number.',
    'Do not paste secrets into tools unless the handling and retention model is appropriate for that content.'
]: add_bullet(doc, text)

# 9
heading(doc, '9. Recommended next steps', 1)
add_body(doc, 'The delivered project is a strong local-first prototype. The next phase should improve coverage without weakening explainability or privacy.')
add_table(doc, ['Priority', 'Recommendation', 'Value'], [
    ('1', 'Add optional URL reputation and domain-age checks behind explicit user consent.', 'Improve coverage for known malicious infrastructure while preserving a local-only default.'),
    ('2', 'Add attachment metadata inspection without uploading file contents.', 'Catch risky file types and archive nesting earlier.'),
    ('3', 'Add sender-header analysis for pasted email headers.', 'Surface SPF, DKIM, DMARC, display-name, and reply-to mismatches.'),
    ('4', 'Add a transparent rule explanation drawer and user feedback controls.', 'Make the detector easier to audit and tune.'),
    ('5', 'Add automated regression cases for representative phishing and benign messages.', 'Protect scoring behavior as the rule set grows.'),
    ('6', 'Consider a packaged browser extension only after the privacy and permission model is reviewed.', 'Reduce copy/paste friction without silently broadening data access.'),
], widths=[0.7, 3.6, 2.25])

# 10
heading(doc, '10. Conclusion', 1)
add_body(doc, 'PhishGuard delivers a focused answer to a common security moment: “This feels wrong; what should I do before I click?” Its main strength is the combination of a low-friction interface, local processing, explainable signals, and practical next-step guidance. It is deliberately modest about what heuristics can prove, which is the correct posture for a tool intended to support judgment rather than replace it.')
add_body(doc, 'The project is runnable, checkpointed, and ready for iterative expansion. Future capabilities should preserve the same core promise: make suspicious content easier to inspect, keep privacy visible, and help users choose a safer verification path.')

# Appendix
p = doc.add_paragraph()
p.add_run().add_break(WD_BREAK.PAGE)
heading(doc, 'Appendix A. Project structure', 1)
add_table(doc, ['Path', 'Role'], [
    ('server.js', 'Dependency-free Node.js static-file server with safe path handling and port configuration.'),
    ('public/index.html', 'Semantic app shell, analyzer form, readout, sample case files, method notes, and footer.'),
    ('public/styles.css', 'Editorial security-console visual system, responsive layout, status colors, and motion rules.'),
    ('public/app.js', 'Client-side detector rules, scoring, evidence rendering, samples, keyboard support, and session state.'),
    ('public/manus-routes.json', 'Webdev route declaration for the `/` page.'),
    ('app.config.ts', 'Project logo metadata for the Webdev checkpoint.'),
    ('package.json', 'Minimal package manifest with the `npm start` script.'),
    ('plan.md', 'Implementation and design decisions.'),
    ('TODO.md', 'Outcome-based delivery record with completed acceptance items.'),
], widths=[2.0, 4.55])
add_callout(doc, 'Project identity', 'PhishGuard - “A calm second opinion for suspicious messages, before you click.”', fill='E8F6F2', accent=ACCENT)

# Set core properties
props = doc.core_properties
props.title = 'PhishGuard Project Report'
props.subject = 'Technical and product report for the PhishGuard phishing detector'
props.author = 'Manus'
props.keywords = 'PhishGuard, phishing detector, cybersecurity, web application, report'
props.comments = 'Generated from the checkpointed PhishGuard project.'

doc.save(OUTPUT)
print(OUTPUT)

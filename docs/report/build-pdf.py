"""Build CO7095-group-report.pdf from the markdown.

Run from the project root:

    python docs/report/build-pdf.py

Needs the `markdown` package and Microsoft Edge, which ships with Windows. It
writes a temporary HTML file beside the report, prints it to PDF with Edge in
headless mode, deletes the HTML, then prepends the signed Academic Integrity
sheet as page 1.

Re-run this after any edit to the markdown - for example once the cover sheet
changes - so the PDF never drifts from its source.
"""
import io, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'docs', 'report', 'CO7095-group-report.md')
HTML = os.path.join(ROOT, 'docs', 'report', '_report.html')
PDF = os.path.join(ROOT, 'docs', 'report', 'CO7095-group-report.pdf')
COVER = os.path.join(ROOT, 'docs', 'report', 'AcademicIntegrity.pdf')

EDGE_CANDIDATES = [
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
]

CSS = """
@page { size: A4; margin: 20mm 18mm 18mm 18mm; }
body { font-family: "Georgia","Times New Roman",serif; font-size: 10.5pt; line-height: 1.45;
       color: #111; }
h1 { font-size: 19pt; margin: 0 0 .5em; page-break-before: always; page-break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 14pt; margin: 1.4em 0 .4em; page-break-after: avoid;
     border-bottom: 1px solid #bbb; padding-bottom: 2px; }
h3 { font-size: 11.8pt; margin: 1.1em 0 .3em; page-break-after: avoid; }
h4 { font-size: 10.8pt; margin: 1em 0 .3em; page-break-after: avoid; }
p, li { orphans: 3; widows: 3; }
table { border-collapse: collapse; width: 100%; margin: .7em 0; font-size: 8.8pt; }
tr { page-break-inside: avoid; }
th, td { border: 1px solid #999; padding: 3px 5px; text-align: left; vertical-align: top; }
th { background: #eee; font-weight: bold; }
code { font-family: "Consolas","Courier New",monospace; font-size: 9pt; background: #f4f4f4;
       padding: 0 2px; }
pre { background: #f6f6f6; border: 1px solid #ddd; padding: 6px 8px; font-size: 8.6pt;
      line-height: 1.3; white-space: pre-wrap; overflow-wrap: break-word;
      page-break-inside: avoid; }
pre code { background: none; padding: 0; }
img { max-width: 100%; height: auto; display: block; margin: .6em auto;
      page-break-inside: avoid; border: 1px solid #ccc; }
blockquote { border-left: 3px solid #bbb; margin: .7em 0; padding: .1em 0 .1em 10px; color: #333; }
hr { border: none; border-top: 1px solid #ccc; margin: 1.2em 0; }
a { color: #11397a; text-decoration: none; word-break: break-all; }
"""


def main():
    try:
        import markdown
    except ImportError:
        sys.exit("The 'markdown' package is missing. Install it with: pip install markdown")

    body = markdown.markdown(
        io.open(SRC, encoding='utf-8').read(),
        extensions=['tables', 'fenced_code', 'sane_lists', 'attr_list'],
        output_format='html5',
    )
    doc = ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
           '<title>CO7095 Group Report \u2014 CodeGauge</title>'
           '<style>%s</style></head><body>\n%s\n</body></html>\n' % (CSS, body))
    io.open(HTML, 'w', encoding='utf-8', newline='\n').write(doc)

    missing = [m for m in re.findall(r'<img[^>]+src="([^"]+)"', doc)
               if not m.startswith('http')
               and not os.path.exists(os.path.join(os.path.dirname(SRC),
                                                   m.replace('%20', ' ')))]
    if missing:
        print('WARNING - these images will not render:')
        for m in missing:
            print('   ', m)

    edge = next((p for p in EDGE_CANDIDATES if os.path.exists(p)), None)
    if edge is None:
        sys.exit('Microsoft Edge not found. Open %s in any browser and print to PDF.' % HTML)

    subprocess.run([edge, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    '--print-to-pdf-no-header', '--print-to-pdf=' + PDF,
                    'file:///' + HTML.replace('\\', '/')],
                   check=True, capture_output=True)

    if os.path.exists(HTML):
        os.remove(HTML)

    # the signed Academic Integrity sheet is page 1 of the submitted report
    if os.path.exists(COVER):
        try:
            from pypdf import PdfReader, PdfWriter
            w = PdfWriter()
            for pg in PdfReader(COVER).pages:
                w.add_page(pg)
            for pg in PdfReader(PDF).pages:
                w.add_page(pg)
            with open(PDF, 'wb') as fh:
                w.write(fh)
            print('prepended the signed cover sheet')
        except ImportError:
            print('WARNING - pypdf missing, so the signed cover sheet was NOT prepended')
    else:
        print('WARNING - AcademicIntegrity.pdf not found; no signed cover sheet')

    print('wrote %s  (%.2f MB)' % (PDF, os.path.getsize(PDF) / 1048576))


if __name__ == '__main__':
    main()

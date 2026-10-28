"""Export the canonical Markdown GDD to a reviewable PDF.

Run from any directory: python Tools/export_gdd.py
Supported source syntax: headings, paragraphs, bullets, numbered lists,
inline emphasis/links and pipe tables. No Unity or editor access is used.
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer,
    Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parents[1]
INK = colors.HexColor('#17283C')
ACCENT = colors.HexColor('#136F78')
MUTED = colors.HexColor('#536173')


def inline(text: str) -> str:
    text = text.replace('\u2014', '-').replace('\u2013', '-')
    escaped = html.escape(text)
    escaped = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',
                     r'<link href="\2" color="#136F78"><u>\1</u></link>', escaped)
    escaped = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', escaped)
    return re.sub(r'`([^`]+)`', r'<font name="Vera">\1</font>', escaped)


def make_styles():
    # Embed ReportLab's bundled fonts so rendering is independent of system fonts.
    font_dir = Path(reportlab.__file__).parent / 'fonts'
    for name, file_name in [('Vera', 'Vera.ttf'), ('VeraBold', 'VeraBd.ttf'),
                            ('VeraItalic', 'VeraIt.ttf'), ('VeraBoldItalic', 'VeraBI.ttf')]:
        pdfmetrics.registerFont(TTFont(name, str(font_dir / file_name)))
    pdfmetrics.registerFontFamily('Vera', normal='Vera', bold='VeraBold',
                                  italic='VeraItalic', boldItalic='VeraBoldItalic')
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle('GBody', fontName='Vera', fontSize=10,
                             leading=14.2, textColor=INK, spaceAfter=6))
    styles.add(ParagraphStyle('GHeading', parent=styles['GBody'], fontName='VeraBold',
                             fontSize=16, leading=20, spaceBefore=15, spaceAfter=9,
                             keepWithNext=True, textColor=ACCENT))
    styles.add(ParagraphStyle('GSub', parent=styles['GHeading'], fontSize=11.5,
                             leading=15, spaceBefore=9, spaceAfter=5, textColor=INK))
    styles.add(ParagraphStyle('GCell', parent=styles['GBody'], fontSize=8.2,
                             leading=11, spaceAfter=0))
    styles.add(ParagraphStyle('GList', parent=styles['GBody'], leftIndent=12,
                             bulletIndent=1, spaceAfter=4))
    styles.add(ParagraphStyle('GCoverTitle', parent=styles['GHeading'], fontSize=31,
                             leading=37, textColor=INK, alignment=TA_CENTER))
    styles.add(ParagraphStyle('GCover', parent=styles['GBody'], fontSize=12,
                             leading=19, alignment=TA_CENTER, textColor=MUTED))
    return styles


class GDDDocument(BaseDocTemplate):
    def __init__(self, destination: Path, version: str):
        self.gdd_version = version
        super().__init__(str(destination), pagesize=A4, rightMargin=20 * mm,
                         leftMargin=20 * mm, topMargin=20 * mm, bottomMargin=19 * mm,
                         title=f'Zona de Recuperación - GDD v{version}',
                         author='ProyectoFinal_GameDev')
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height,
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates(PageTemplate(id='GDD', frames=frame, onPage=self.page_chrome))
        self.heading_number = 0

    def beforeDocument(self):
        self.heading_number = 0

    def page_chrome(self, canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(ACCENT)
        canvas.setLineWidth(0.6)
        canvas.line(self.leftMargin, 17 * mm, A4[0] - self.rightMargin, 17 * mm)
        canvas.setFillColor(MUTED)
        canvas.setFont('Vera', 8)
        canvas.drawString(self.leftMargin, 12 * mm,
                          f'ProyectoFinal_GameDev | GDD v{self.gdd_version} | 28.10.2026')
        canvas.drawRightString(A4[0] - self.rightMargin, 12 * mm, str(doc.page))
        if doc.page > 1:
            canvas.setFont('Vera', 8)
            canvas.drawString(self.leftMargin, A4[1] - 13 * mm, 'ZONA DE RECUPERACIÓN')
            canvas.drawRightString(A4[0] - self.rightMargin, A4[1] - 13 * mm,
                                  'Propuesta para revisión')
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == 'GHeading':
            self.heading_number += 1
            bookmark = f'section-{self.heading_number}'
            self.canv.bookmarkPage(bookmark)
            text = flowable.getPlainText()
            self.canv.addOutlineEntry(text, bookmark, level=0)
            self.notify('TOCEntry', (0, text, self.page, bookmark))


def table_block(lines, styles, width):
    rows = []
    for line in lines:
        cells = [x.strip() for x in line.strip().strip('|').split('|')]
        if all(re.fullmatch(r':?-{3,}:?', cell) for cell in cells):
            continue
        rows.append([Paragraph(inline(cell), styles['GCell']) for cell in cells])
    columns = len(rows[0])
    proportions = {2: [0.27, 0.73], 3: [0.23, 0.38, 0.39],
                   4: [0.18, 0.28, 0.27, 0.27]}.get(columns, [1 / columns] * columns)
    result = Table(rows, colWidths=[width * p for p in proportions], repeatRows=1,
                   hAlign='LEFT', splitByRow=1)
    result.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E4F0F0')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F4F6F8')]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW', (0, 0), (-1, 0), 0.7, ACCENT),
        ('LEFTPADDING', (0, 0), (-1, -1), 7),
        ('RIGHTPADDING', (0, 0), (-1, -1), 7),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    return result


def export(source: Path, destination: Path):
    source_text = source.read_text(encoding='utf-8')
    match = re.search(r'^## Documento de diseño del juego - versión ([0-9.]+)$',
                      source_text, re.MULTILINE)
    if match is None:
        raise ValueError('El GDD debe declarar su versión en el encabezado.')
    version = match.group(1)
    styles = make_styles()
    destination.parent.mkdir(parents=True, exist_ok=True)
    document = GDDDocument(destination, version)
    story = [Spacer(1, 38 * mm), Paragraph('ZONA DE<br/>RECUPERACIÓN', styles['GCoverTitle']),
             Spacer(1, 12 * mm), Paragraph('Documento de diseño del juego', styles['GCover']),
             Paragraph(f'Versión {version} | 28 de octubre de 2026', styles['GCover']),
             Spacer(1, 17 * mm),
             Paragraph('Acción cooperativa 3D por misiones<br/>Windows | Unity 6', styles['GCover']),
             Spacer(1, 24 * mm),
             Paragraph('Propuesta inicial para revisión del autor y del docente.<br/>'
                       'Las cifras y decisiones de base requieren validación.<br/>'
                       'Fuente editable: Docs/GDD.md', styles['GCover']), PageBreak(),
             Paragraph('Contenido', styles['GSub']), Spacer(1, 5 * mm)]
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle('GTOC', parent=styles['GBody'], leading=16,
                                    spaceBefore=4, leftIndent=0, firstLineIndent=0)]
    story.extend([toc, PageBreak()])
    lines = source_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        # The cover replaces the Markdown title, and the generated index replaces its manual list.
        if line.startswith('# ') or line.startswith('## Documento de diseño'):
            i += 1
            continue
        if line == '## Índice':
            i += 1
            while i < len(lines) and not lines[i].startswith('## '):
                i += 1
            continue
        if line.startswith('### '):
            story.append(Paragraph(inline(line[4:]), styles['GSub']))
        elif line.startswith('## '):
            story.append(Paragraph(inline(line[3:]), styles['GHeading']))
        elif line.startswith('|'):
            group = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                group.append(lines[i])
                i += 1
            story.extend([table_block(group, styles, document.width), Spacer(1, 7)])
            continue
        elif line.startswith('- '):
            story.append(Paragraph(inline(line[2:]), styles['GList'], bulletText='\u2022'))
        else:
            paragraph = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r'^(#|\||- )', lines[i]):
                paragraph.append(lines[i].strip())
                i += 1
            story.append(Paragraph(inline(' '.join(paragraph)), styles['GBody']))
            continue
        i += 1
    document.multiBuild(story)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'Docs' / 'GDD.md')
    parser.add_argument('--output', type=Path,
                        default=ROOT / 'output' / 'pdf' / 'GDD_Zona_de_Recuperacion.pdf')
    args = parser.parse_args()
    export(args.source, args.output)
    print(f'PDF: {args.output}')


if __name__ == '__main__':
    main()

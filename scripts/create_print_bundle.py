"""Generate the five supporting documents for the hardcopy print bundle:

- 00_covering_letter.docx         : formal cover letter to CET Office, loose on top of packet
- 01_printing_instructions.docx   : one-pager for the print shop operator
- 02_hardcover_design.docx        : mockup of the hard-bound cover for the binder to foil-emboss
- 03_page_order_verification.docx : page-by-page order & position checklist for pre-binding sign-off
- 04_courier_label.docx           : A4 TO/FROM label to print, cut, and stick on the courier packet

Run from repo root:
    python3 scripts/create_print_bundle.py

Then convert each .docx to .pdf with LibreOffice and keep both in print/.
"""

import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Inches, Pt

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(REPO_ROOT, 'print')


def _set_margins(section):
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.81)
    section.right_margin = Cm(2.54)
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)


def _para(doc, text, size=12, bold=False,
          align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6, italic=False,
          underline=False, line_spacing=1.15):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.underline = underline
    return p


def build_annexure_iii():
    """Annexure III — IPR Declaration from the supervisor (Pawan sir).

    Triggered by format manual §5.3 checklist: "IPR declaration in case part
    of the thesis work carried out at the industry." The supervisor is an
    industry employee (Autodesk), so this one-page declaration closes that
    checklist item cleanly. Dated 15/12/2026 to match the supervisor's
    signature date on the Certificate and Evaluation Committee pages.
    """
    doc = Document()
    _set_margins(doc.sections[0])

    _para(doc, 'Annexure-III: Intellectual Property Rights Declaration',
          14, True, WD_ALIGN_PARAGRAPH.CENTER, 24, underline=True)

    body_align = WD_ALIGN_PARAGRAPH.JUSTIFY

    _para(doc,
          'I, Mr. Pawan Kumar Rai, Data Scientist, Autodesk, hereby declare '
          'that the thesis work carried out by Mr. Vaibhav Kumar, M.Tech. in '
          'Artificial Intelligence & Data Science Engineering (Roll No. '
          '25S08RES122), Indian Institute of Technology Patna, titled '
          '\u201cArtificial Intelligence Based Early Detection of Crop '
          'Diseases from Smartphone Images Using Few-Shot Learning\u201d, '
          'was supervised by me in my personal academic capacity during the '
          'academic year 2025-26.',
          align=body_align, space_after=12, line_spacing=1.5)

    _para(doc,
          'The thesis uses only publicly available datasets (PlantVillage) '
          'and standard open-source machine learning frameworks. No '
          'proprietary data, source code, infrastructure, or intellectual '
          'property belonging to Autodesk was used in this work.',
          align=body_align, space_after=12, line_spacing=1.5)

    _para(doc,
          'Accordingly, Autodesk has no claim over the intellectual '
          'property generated through this thesis. All rights to the thesis '
          'content vest with Mr. Vaibhav Kumar and the Indian Institute of '
          'Technology Patna, as per institute regulations.',
          align=body_align, space_after=48, line_spacing=1.5)

    # Signature block, right-aligned
    _para(doc, 'Name and Signature of Supervisor',
          12, False, WD_ALIGN_PARAGRAPH.RIGHT, 2)
    _para(doc, 'Mr. Pawan Kumar Rai',
          12, True, WD_ALIGN_PARAGRAPH.RIGHT, 2)

    # Supervisor digital signature (same PNG used elsewhere)
    _sup_sig_path = os.path.join(REPO_ROOT, 'figures', 'sig',
                                 'supervisor_sig.png')
    if os.path.isfile(_sup_sig_path):
        _sig_p = doc.add_paragraph()
        _sig_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        _sig_p.paragraph_format.space_after = Pt(2)
        _sig_p.add_run().add_picture(_sup_sig_path, width=Inches(1.4))

    _para(doc, 'Date: 15/12/2026',
          12, False, WD_ALIGN_PARAGRAPH.RIGHT, 0)

    out = os.path.join(OUT_DIR, 'Annexure - III (E-MTech Project).docx')
    doc.save(out)
    return out


def build_covering_letter():
    doc = Document()
    _set_margins(doc.sections[0])

    _para(doc, 'Date: 22 December 2026', 12, False,
          WD_ALIGN_PARAGRAPH.RIGHT, 18)

    _para(doc, 'From:', 12, True, space_after=0)
    _para(doc, 'VAIBHAV KUMAR', 12, True, space_after=0)
    _para(doc, 'Roll No. 25S08RES122', space_after=0)
    _para(doc, 'Executive M.Tech, Artificial Intelligence & Data Science '
          'Engineering', space_after=0)
    _para(doc, 'Indian Institute of Technology Patna', space_after=0)
    _para(doc, 'Email: vaibhav_25s08res122@iitp.ac.in', space_after=0)
    _para(doc, 'Phone: +91 8840916662', space_after=18)

    _para(doc, 'To:', 12, True, space_after=0)
    _para(doc, 'The Coordinator', space_after=0)
    _para(doc, 'CET Office, Academics Section', space_after=0)
    _para(doc, '301-A, 3rd Floor, Admin Block', space_after=0)
    _para(doc, 'Indian Institute of Technology Patna', space_after=0)
    _para(doc, 'Kanpa Road, Bihta, Patna, Bihar \u2014 801106', space_after=18)

    _para(doc, 'Subject: Submission of Hardcopy of M.Tech Thesis \u2014 '
          'Vaibhav Kumar (Roll No. 25S08RES122)', 12, True,
          space_after=18)

    _para(doc, 'Respected Sir/Madam,', space_after=12)

    body_align = WD_ALIGN_PARAGRAPH.JUSTIFY

    _para(doc,
          'I am submitting herewith one bound hardcopy of my Executive M.Tech '
          'thesis, titled "Artificial Intelligence Based Early Detection of '
          'Crop Diseases from Smartphone Images Using Few-Shot Learning", in '
          'partial fulfilment of the requirements for the award of the degree '
          'of Master of Technology in Artificial Intelligence and Data '
          'Science Engineering from the Indian Institute of Technology Patna.',
          align=body_align, space_after=12, line_spacing=1.3)

    _para(doc,
          'The soft copy of the same was submitted on the Moodle portal on '
          '15 December 2026, within the extended institute-wide deadline. The '
          'present hardcopy submission is in response to the CET Office email '
          'dated 22 December 2026, which called for a signed hardcopy to '
          'reach the CET Office by 10 January 2027.',
          align=body_align, space_after=12, line_spacing=1.3)

    _para(doc, 'Enclosures:', 12, True, space_after=6)
    _para(doc,
          '1. One hard-bound copy of the M.Tech thesis (38 pages), carrying '
          'signatures of the Supervisor on the Certificate page and of '
          'the Student on the Declaration page.',
          space_after=4, line_spacing=1.3)
    _para(doc,
          '2. Annexure I \u2014 Problem Statement (bound at the end of the '
          'thesis).',
          space_after=4, line_spacing=1.3)
    _para(doc,
          '3. Annexure II \u2014 Supervisor Consent, duly signed by '
          'Mr. Pawan Kumar Rai, Data Scientist, Autodesk.',
          space_after=4, line_spacing=1.3)
    _para(doc,
          '4. Annexure III \u2014 Intellectual Property Rights Declaration, '
          'signed by Mr. Pawan Kumar Rai, Data Scientist, Autodesk '
          '(per format manual \u00a75.3, for industry-supervised work).',
          space_after=18, line_spacing=1.3)

    _para(doc,
          'I kindly request you to acknowledge receipt of the hardcopy and '
          'bring it to the attention of the Evaluation Committee. Should any '
          'further document or signature be required from my side, I shall '
          'provide the same at the earliest.',
          align=body_align, space_after=12, line_spacing=1.3)

    _para(doc, 'Thank you for your time and consideration.',
          align=body_align, space_after=48, line_spacing=1.3)

    _para(doc, 'Yours sincerely,', space_after=12)

    # Student digital signature (same PNG used on the Declaration page)
    _stu_sig_path = os.path.join(REPO_ROOT, 'figures', 'sig',
                                 'student_sig.png')
    if os.path.isfile(_stu_sig_path):
        _sig_p = doc.add_paragraph()
        _sig_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _sig_p.paragraph_format.space_after = Pt(0)
        _sig_p.add_run().add_picture(_stu_sig_path, width=Inches(1.4))

    _para(doc, '(VAIBHAV KUMAR)', 12, True, space_after=0)
    _para(doc, 'Roll No. 25S08RES122', space_after=0)

    out = os.path.join(OUT_DIR, '00_covering_letter.docx')
    doc.save(out)
    return out


def build_printing_instructions():
    doc = Document()
    _set_margins(doc.sections[0])

    _para(doc, 'PRINTING INSTRUCTIONS FOR THE PRINT SHOP', 14, True,
          WD_ALIGN_PARAGRAPH.CENTER, 18, underline=True)

    _para(doc,
          'Student: Vaibhav Kumar  \u00b7  Roll No. 25S08RES122  \u00b7  '
          'M.Tech Thesis Hardcopy',
          12, True, WD_ALIGN_PARAGRAPH.CENTER, 18)

    _para(doc, 'Files to print (in this order, bound as one book):',
          12, True, space_after=6)
    _para(doc,
          '1.  25S08RES122_Vaibhav_Kumar_MTech_Thesis.pdf      (38 pages)',
          space_after=2)
    _para(doc,
          '2.  Annexure - I (E-MTech Project) (1).pdf         (1 page)',
          space_after=2)
    _para(doc,
          '3.  Annexure - II (E-MTech Project) (1) (1).pdf    (2 pages)',
          space_after=2)
    _para(doc,
          '4.  Annexure - III (E-MTech Project).pdf           (1 page)',
          space_after=18)

    _para(doc, 'Paper specification:', 12, True, space_after=6)
    _para(doc, '\u2022  A4 size (21.0 \u00d7 29.7 cm)', space_after=2)
    _para(doc, '\u2022  Acid-free bond paper, weight > 85 gsm', space_after=2)
    _para(doc, '\u2022  White, opaque (no show-through on single-sided print)',
          space_after=18)

    _para(doc, 'Print settings:', 12, True, space_after=6)
    _para(doc, '\u2022  Single-sided (one side of the paper only)',
          space_after=2)
    _para(doc, '\u2022  Full colour (title-page logo and GradCAM figures on '
          'pages 21\u201322 are in colour)', space_after=2)
    _para(doc, '\u2022  Actual size, 100 % \u2014 \u201cFit to page\u201d must '
          'be OFF (to preserve the 1.5\u2033 binding margin)', space_after=2)
    _para(doc, '\u2022  Add two blank sheets at the front and two at the back '
          'for binding tolerance', space_after=18)

    _para(doc, 'Binding (hard-bound):', 12, True, space_after=6)
    _para(doc, '\u2022  Cover: black or dark-blue cloth / leatherette',
          space_after=2)
    _para(doc, '\u2022  Spine (foil lettering, top-to-bottom):', space_after=2)
    _para(doc, '      AI-BASED EARLY DETECTION OF CROP DISEASES \u2014 '
          'VAIBHAV KUMAR \u2014 DEC 2026', 11, space_after=6)
    _para(doc, '\u2022  Front cover (foil lettering, centred): thesis title, '
          'then "VAIBHAV KUMAR", then "INDIAN INSTITUTE OF TECHNOLOGY PATNA / '
          'DECEMBER 2026"', space_after=18)

    _para(doc, 'IMPORTANT \u2014 before binding:', 12, True,
          underline=True, space_after=6)
    _para(doc,
          'Do NOT bind the printed pages until the student has collected '
          'them. Three pages require ink signatures before binding:',
          space_after=4, line_spacing=1.3)
    _para(doc, '  (a)  Certificate page (Roman ii) \u2014 Supervisor\u2019s '
          'signature', space_after=2)
    _para(doc, '  (b)  Declaration page (Roman iii) \u2014 Student\u2019s '
          'signature', space_after=2)
    _para(doc, '  (c)  Evaluation Committee page (unnumbered, p.2) \u2014 '
          'Supervisor\u2019s signature in slot 1', space_after=18)

    _para(doc,
          'The student will return with the signed pages and request binding '
          'at that point. Thank you.',
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.3)

    out = os.path.join(OUT_DIR, '01_printing_instructions.docx')
    doc.save(out)
    return out


def build_hardcover_design():
    """Mockup of the hard-bound cover for the binder.

    Layout mirrors the IIT Patna convention (see Thesis sample.pdf page 1):
    inverted-pyramid title at the top, then "A Thesis / Submitted to /
    The Academic Faculty", then "By / Name", then "In Partial Fulfilment /
    of the Requirements for the M.Tech degree", then the IIT seal, then
    the department / institute / month-year, then the copyright block.
    The binder foil-embosses this layout onto a dark cover; the sheet
    itself does not go inside the bound book.
    """
    doc = Document()
    s = doc.sections[0]
    # Use larger margins so the whole layout sits inside the cover's
    # usable area (hard covers lose a ~1 cm safe margin on each side).
    s.top_margin = Cm(2.0)
    s.bottom_margin = Cm(2.0)
    s.left_margin = Cm(2.5)
    s.right_margin = Cm(2.5)
    s.page_width = Cm(21.0)
    s.page_height = Cm(29.7)

    # Title block, inverted pyramid, 3 lines
    _para(doc, 'Artificial Intelligence Based Early Detection of',
          14, True, WD_ALIGN_PARAGRAPH.CENTER, 4, line_spacing=1.2)
    _para(doc, 'Crop Diseases from Smartphone Images',
          14, True, WD_ALIGN_PARAGRAPH.CENTER, 4, line_spacing=1.2)
    _para(doc, 'Using Few-Shot Learning',
          14, True, WD_ALIGN_PARAGRAPH.CENTER, 36, line_spacing=1.2)

    # "A Thesis / Submitted to / The Academic Faculty"
    _para(doc, 'A Thesis', 12, False, WD_ALIGN_PARAGRAPH.CENTER, 2)
    _para(doc, 'Submitted to', 12, False, WD_ALIGN_PARAGRAPH.CENTER, 2)
    _para(doc, 'The Academic Faculty', 12, False,
          WD_ALIGN_PARAGRAPH.CENTER, 24)

    # By / Name
    _para(doc, 'By', 12, False, WD_ALIGN_PARAGRAPH.CENTER, 4)
    _para(doc, 'VAIBHAV KUMAR', 14, True,
          WD_ALIGN_PARAGRAPH.CENTER, 24)

    # In Partial Fulfilment
    _para(doc, 'In Partial Fulfilment', 12, False,
          WD_ALIGN_PARAGRAPH.CENTER, 2)
    _para(doc, 'of the Requirements for the M.Tech degree',
          12, False, WD_ALIGN_PARAGRAPH.CENTER, 24)

    # IIT Patna seal
    logo_path = os.path.join(REPO_ROOT, 'figures', 'iit_patna_logo.jpg')
    logo_para = doc.add_paragraph()
    logo_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo_para.paragraph_format.space_after = Pt(18)
    logo_run = logo_para.add_run()
    if os.path.exists(logo_path):
        logo_run.add_picture(logo_path, width=Inches(1.5))

    # Department / Institute / Date
    _para(doc,
          'DEPARTMENT OF ARTIFICIAL INTELLIGENCE & '
          'DATA SCIENCE ENGINEERING',
          11, True, WD_ALIGN_PARAGRAPH.CENTER, 2)
    _para(doc, 'INDIAN INSTITUTE OF TECHNOLOGY PATNA',
          11, True, WD_ALIGN_PARAGRAPH.CENTER, 2)
    _para(doc, 'December 2026', 11, False,
          WD_ALIGN_PARAGRAPH.CENTER, 24)

    # Copyright block
    _para(doc, 'Copyright \u00a9 Vaibhav Kumar 2026', 11, False,
          WD_ALIGN_PARAGRAPH.CENTER, 2)
    _para(doc, 'All Rights Reserved', 11, False,
          WD_ALIGN_PARAGRAPH.CENTER, 0)

    out = os.path.join(OUT_DIR, '02_hardcover_design.docx')
    doc.save(out)
    return out


def _add_order_table(doc, header_rows, body_rows, col_widths_inches):
    """Helper: add a 4-col table (Position | Content | Page # | Sign?)
    with a header row and body rows. col_widths_inches is a 4-tuple."""
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    n_cols = 4
    table = doc.add_table(rows=1 + len(body_rows), cols=n_cols)
    table.style = 'Table Grid'
    table.autofit = False

    # Fixed layout with per-column dxa widths (1 inch = 1440 dxa)
    col_dxa = tuple(int(w * 1440) for w in col_widths_inches)
    tbl_pr = table._tbl.tblPr
    tbl_layout = OxmlElement('w:tblLayout')
    tbl_layout.set(qn('w:type'), 'fixed')
    tbl_pr.append(tbl_layout)
    tbl_grid = table._tbl.find(qn('w:tblGrid'))
    for gc, dxa in zip(tbl_grid.findall(qn('w:gridCol')), col_dxa):
        gc.set(qn('w:w'), str(dxa))
        gc.set(qn('w:type'), 'dxa')

    # Header row
    for i, text in enumerate(header_rows):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10)
        r.bold = True

    # Body rows
    for ri, row in enumerate(body_rows, start=1):
        for ci, text in enumerate(row):
            cell = table.rows[ri].cells[ci]
            cell.text = ''
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10)

    return table


def build_page_order_verification():
    doc = Document()
    s = doc.sections[0]
    s.top_margin = Cm(1.8)
    s.bottom_margin = Cm(1.8)
    s.left_margin = Cm(1.8)
    s.right_margin = Cm(1.8)
    s.page_width = Cm(21.0)
    s.page_height = Cm(29.7)

    _para(doc, 'PAGE ORDER & POSITION \u2014 Pre-Binding Verification',
          14, True, WD_ALIGN_PARAGRAPH.CENTER, 6, underline=True)
    _para(doc,
          'Student: Vaibhav Kumar  \u00b7  Roll No. 25S08RES122  \u00b7  '
          'Thesis hardcopy for IIT Patna CET',
          11, False, WD_ALIGN_PARAGRAPH.CENTER, 12)
    _para(doc,
          'Use this sheet to check every printed page is in the correct '
          'position and that the three ink-signature pages carry fresh ink '
          'before the pile goes to the binder.',
          10, True, WD_ALIGN_PARAGRAPH.LEFT, 12,
          line_spacing=1.25)

    # --- 0. BEFORE BINDING ---
    _para(doc, '0.  Before the binder gets the stack',
          12, True, space_after=4, underline=True)
    _para(doc, '[  ]  Hard cover layout approved against '
          '02_hardcover_design.pdf', 10, space_after=2)
    _para(doc, '[  ]  Spine lettering text confirmed: '
          'AI-BASED EARLY DETECTION OF CROP DISEASES \u2014 '
          'VAIBHAV KUMAR \u2014 DEC 2026',
          10, space_after=2)
    _para(doc, '[  ]  Paper is acid-free bond, > 85 GSM, A4, '
          'single-sided', 10, space_after=2)
    _para(doc, '[  ]  2 blank sheets added at the front for binding '
          'tolerance', 10, space_after=2)
    _para(doc, '[  ]  2 blank sheets added at the back for binding '
          'tolerance', 10, space_after=12)

    # --- 1. FRONT MATTER ---
    _para(doc, '1.  Front matter \u2014 11 pages',
          12, True, space_after=4, underline=True)
    _add_order_table(doc,
                     ['#', 'Content', 'Page No.', 'Check'],
                     [
        ('1',  'Title Page',
         '(no number)', '[  ]'),
        ('2',  'Evaluation Committee Approval  \u270d SIGN: Supervisor '
               'in slot 1',
         '(no number)', '[  ]'),
        ('3',  'Acknowledgements',
         'i',          '[  ]'),
        ('4',  'Certificate  \u270d SIGN: Supervisor (Mr. Pawan Kumar '
               'Rai)',
         'ii',         '[  ]'),
        ('5',  'Declaration  \u270d SIGN: Student (Vaibhav Kumar)',
         'iii',        '[  ]'),
        ('6',  'Table of Contents (page 1)',
         'iv',         '[  ]'),
        ('7',  'Table of Contents (page 2)',
         'v',          '[  ]'),
        ('8',  'List of Tables',
         'vi',         '[  ]'),
        ('9',  'List of Figures',
         'vii',        '[  ]'),
        ('10', 'List of Symbols and Abbreviations',
         'viii',       '[  ]'),
        ('11', 'Abstract',
         'ix',         '[  ]'),
    ], col_widths_inches=(0.35, 4.55, 1.0, 0.7))

    _para(doc, '', 8, space_after=12)  # spacer

    # --- 2. BODY CHAPTERS ---
    _para(doc, '2.  Body chapters \u2014 27 pages',
          12, True, space_after=4, underline=True)
    _add_order_table(doc,
                     ['Ch.', 'Chapter title',
                      'Pages', 'Check'],
                     [
        ('1', 'INTRODUCTION',                      '1 \u2013 2',   '[  ]'),
        ('2', 'LITERATURE REVIEW',                 '3 \u2013 6',   '[  ]'),
        ('3', 'PROPOSED METHODOLOGY',              '7 \u2013 10',  '[  ]'),
        ('4', 'EXPERIMENTS AND RESULTS',           '11 \u2013 18', '[  ]'),
        ('5', 'ABLATION STUDIES AND ANALYSIS',     '19 \u2013 24', '[  ]'),
        ('6', 'DISCUSSION',                        '25 \u2013 26', '[  ]'),
        ('7', 'CONCLUSION AND FUTURE WORK',        '27',           '[  ]'),
    ], col_widths_inches=(0.5, 4.4, 1.0, 0.7))

    _para(doc, '', 8, space_after=12)  # spacer

    # --- 3. BACK MATTER ---
    _para(doc, '3.  Back matter \u2014 4 pages in the thesis + annexures',
          12, True, space_after=4, underline=True)
    _add_order_table(doc,
                     ['#', 'Content', 'Pages', 'Check'],
                     [
        ('1', 'References (continues)',
         '28 \u2013 30', '[  ]'),
        ('2', 'List of Publications from M.Tech. Research Work',
         '31',          '[  ]'),
        ('3', 'Annexure I \u2014 Problem Statement',
         '(separate, 1 p.)',  '[  ]'),
        ('4', 'Annexure II \u2014 Supervisor Consent  \u270d already '
              'signed by Mr. Pawan Kumar Rai',
         '(separate, 2 pp.)', '[  ]'),
        ('5', 'Annexure III \u2014 IPR Declaration  \u270d already '
              'signed by Mr. Pawan Kumar Rai',
         '(separate, 1 p.)',  '[  ]'),
    ], col_widths_inches=(0.35, 4.55, 1.3, 0.4))

    _para(doc, '', 8, space_after=12)  # spacer

    # --- 4. FINAL BOOK ORDER ---
    _para(doc, '4.  Final bound-book order (top to bottom)',
          12, True, space_after=4, underline=True)
    _para(doc,
          '  Hard cover (foil-embossed, dark cloth / leatherette)',
          10, space_after=2)
    _para(doc, '    \u2193', 10, space_after=2)
    _para(doc, '  2 \u00d7 blank fly-leaves',
          10, space_after=2)
    _para(doc, '    \u2193', 10, space_after=2)
    _para(doc, '  Front matter (section 1 above, 11 pages)',
          10, space_after=2)
    _para(doc, '    \u2193', 10, space_after=2)
    _para(doc, '  Body chapters (section 2 above, 27 pages)',
          10, space_after=2)
    _para(doc, '    \u2193', 10, space_after=2)
    _para(doc, '  References + List of Publications (4 pages)',
          10, space_after=2)
    _para(doc, '    \u2193', 10, space_after=2)
    _para(doc, '  Annexure I (1 page)  +  Annexure II (2 pages)  +  '
          'Annexure III (1 page)',
          10, space_after=2)
    _para(doc, '    \u2193', 10, space_after=2)
    _para(doc, '  2 \u00d7 blank fly-leaves',
          10, space_after=2)
    _para(doc, '    \u2193', 10, space_after=2)
    _para(doc, '  Back hard cover (plain dark)',
          10, space_after=12)

    _para(doc, 'Total printed pages fed to binder:  '
          '38 (thesis) + 1 (Annexure I) + 2 (Annexure II) + 1 (Annexure III) '
          '+ 4 (blank fly-leaves) = 46 sheets.',
          10, True, space_after=12)

    # Sign-off
    _para(doc, 'Signed off by student before binding:',
          11, True, space_after=24)
    _para(doc, 'Signature: ___________________________        '
          'Date: _______________',
          11, space_after=4)
    _para(doc, 'Vaibhav Kumar  \u00b7  Roll No. 25S08RES122',
          10, False, space_after=0)

    out = os.path.join(OUT_DIR, '03_page_order_verification.docx')
    doc.save(out)
    return out


def build_courier_label():
    """One A4 sheet with a prominent TO block and a smaller FROM block,
    sized so the recipient address is unmistakable at a glance. Print,
    trim the margins if desired, and tape to the outside of the courier
    packet so the delivery agent reads it without opening the parcel."""
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()
    s = doc.sections[0]
    s.top_margin = Cm(1.5)
    s.bottom_margin = Cm(1.5)
    s.left_margin = Cm(1.8)
    s.right_margin = Cm(1.8)
    s.page_width = Cm(21.0)
    s.page_height = Cm(29.7)

    # Header banner
    _para(doc, 'M.TECH THESIS HARDCOPY \u2014 FRAGILE PAPER DOCUMENTS',
          14, True, WD_ALIGN_PARAGRAPH.CENTER, 4, underline=True)
    _para(doc, 'Please do not bend, fold, or expose to moisture',
          11, False, WD_ALIGN_PARAGRAPH.CENTER, 24, italic=True)

    # ---------- TO BLOCK (prominent) ----------
    _para(doc, 'TO:', 18, True, WD_ALIGN_PARAGRAPH.LEFT, 6, underline=True)

    # Internal routing (visible to the CET clerk at a glance)
    _para(doc, 'Attn: M.Tech Thesis Submission (M.Tech, AI & DS)',
          14, True, space_after=2, line_spacing=1.3)
    _para(doc, 'Submitted by: Vaibhav Kumar',
          13, False, space_after=2, line_spacing=1.3)
    _para(doc, 'Roll No.: 25S08RES122',
          13, False, space_after=12, line_spacing=1.3)

    _para(doc,
          '301-A, CET Office, Academics Section, 3rd Floor, Admin Block,',
          15, True, space_after=2, line_spacing=1.3)
    _para(doc,
          'IIT Patna, Kanpa Road, Bihta, Patna, Bihar - 801106, India',
          15, True, space_after=12, line_spacing=1.3)
    _para(doc, 'Phone: +91-9021156156',
          14, True, space_after=2)
    _para(doc, 'Email: info@iitp-cep.in',
          13, False, space_after=36)

    # ---------- FROM BLOCK ----------
    _para(doc, 'FROM:', 14, True, WD_ALIGN_PARAGRAPH.LEFT, 6,
          underline=True)

    _para(doc, 'Vaibhav Kumar', 13, True, space_after=2, line_spacing=1.3)
    _para(doc,
          '83/3, Shahi Majra, Industrial Area, Phase 5 (Sector 58)',
          12, False, space_after=2, line_spacing=1.3)
    _para(doc, 'Mohali, Punjab \u2013 160055',
          12, False, space_after=2, line_spacing=1.3)
    _para(doc, 'India',
          12, False, space_after=12, line_spacing=1.3)
    _para(doc, 'Phone: +91 8840916662',
          12, True, space_after=2)
    _para(doc, 'Email: vaibhav_25s08res122@iitp.ac.in',
          12, False, space_after=24)

    # ---------- CONTENTS ----------
    _para(doc, 'CONTENTS:', 12, True, underline=True, space_after=4)
    _para(doc,
          '\u2022  One (1) hard-bound M.Tech Thesis '
          '(38 pages + Annexure I + Annexure II + Annexure III, A4, '
          'single-sided)',
          12, False, space_after=2)
    _para(doc,
          '\u2022  One (1) covering letter (2 pages, loose)',
          12, False, space_after=24)

    # ---------- HANDLING INSTRUCTIONS ----------
    _para(doc,
          'HANDLE WITH CARE  \u00b7  DO NOT BEND  \u00b7  KEEP DRY',
          12, True, WD_ALIGN_PARAGRAPH.CENTER, 0,
          underline=True)

    out = os.path.join(OUT_DIR, '04_courier_label.docx')
    doc.save(out)
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    outs = [
        build_covering_letter(),
        build_printing_instructions(),
        build_hardcover_design(),
        build_page_order_verification(),
        build_courier_label(),
        build_annexure_iii(),
    ]
    for o in outs:
        print(f'wrote {o}')


if __name__ == '__main__':
    main()

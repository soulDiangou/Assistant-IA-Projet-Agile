from fpdf import FPDF
from datetime import datetime

# ── Palette ───────────────────────────────────────────────────
ACCENT   = (99, 102, 241)
DARK     = (15, 23, 42)
GRAY     = (100, 116, 139)
WHITE    = (255, 255, 255)
SUCCESS  = (22, 101, 52)
SUCCESS_L= (220, 252, 231)
ERROR    = (153, 27, 27)
ERROR_L  = (254, 226, 226)
WARNING  = (120, 53, 15)
WARNING_L= (254, 243, 199)
MUTED_L  = (241, 245, 249)
BORDER   = (203, 213, 225)


def _s(text) -> str:
    """Sanitise text to latin-1 safe characters for built-in PDF fonts."""
    MAP = {
        '—': '-', '–': '-', '‒': '-', '―': '-',
        ''': "'", ''': "'", '‛': "'",
        '"': '"', '"': '"', '„': '"',
        '•': '-', '‣': '-', '◦': '-',
        '→': '->', '←': '<-', '↑': '^', '↓': 'v',
        '…': '...', '«': '<<', '»': '>>',
        '✓': '[OK]', '✔': '[OK]', '✕': '[X]', '✖': '[X]',
        '✅': '[OK]', '❌': '[FAIL]', '🚫': '[BLOCKED]', '⏭': '[SKIP]',
        ' ': ' ',
    }
    result = []
    for ch in str(text or ''):
        if ch in MAP:
            result.append(MAP[ch])
        elif ord(ch) < 256:
            result.append(ch)
        else:
            # Try common accented chars via encode fallback
            try:
                ch.encode('latin-1')
                result.append(ch)
            except (UnicodeEncodeError, UnicodeDecodeError):
                result.append('?')
    return ''.join(result)


class PDF(FPDF):
    """Base PDF with branded header/footer."""

    def header(self):
        self.set_font('Helvetica', 'B', 9)
        self.set_text_color(*ACCENT)
        self.cell(0, 8, 'Assistant IA - Projet Agile', align='L', new_x='RIGHT', new_y='LAST')
        self.set_font('Helvetica', '', 8)
        self.set_text_color(*GRAY)
        self.cell(0, 8, datetime.now().strftime('%d/%m/%Y %H:%M'), align='R', new_x='LMARGIN', new_y='NEXT')
        self.set_draw_color(*BORDER)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-12)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(*GRAY)
        self.cell(0, 8, f'Page {self.page_no()}', align='C')

    # ── helpers ──────────────────────────────────────────────

    @property
    def _w(self):
        return self.w - self.l_margin - self.r_margin

    def _check_space(self, needed: float = 30):
        """Add a new page if less than `needed` mm remain."""
        if self.get_y() > self.h - self.b_margin - needed:
            self.add_page()

    def _h1(self, text: str):
        """Page-level title."""
        self._check_space(20)
        self.set_fill_color(*ACCENT)
        self.set_text_color(*WHITE)
        self.set_font('Helvetica', 'B', 14)
        self.set_x(self.l_margin)
        self.multi_cell(self._w, 10, _s(text), fill=True, align='L',
                        new_x='LMARGIN', new_y='NEXT')
        self.ln(4)

    def _h2(self, text: str):
        """Section title."""
        self._check_space(16)
        self.set_fill_color(*MUTED_L)
        self.set_draw_color(*BORDER)
        self.set_line_width(0.2)
        self.set_text_color(*DARK)
        self.set_font('Helvetica', 'B', 11)
        self.set_x(self.l_margin)
        self.multi_cell(self._w, 8, _s(text), fill=True, border='B', align='L',
                        new_x='LMARGIN', new_y='NEXT')
        self.ln(2)

    def _card_header(self, text: str, fill=ACCENT):
        """Card title bar."""
        self._check_space(25)
        self.set_fill_color(*fill)
        self.set_text_color(*WHITE)
        self.set_font('Helvetica', 'B', 10)
        self.set_x(self.l_margin)
        self.multi_cell(self._w, 8, _s(text), fill=True, align='L',
                        new_x='LMARGIN', new_y='NEXT')

    def _label(self, text: str):
        """Small uppercase label."""
        self.set_font('Helvetica', 'B', 8)
        self.set_text_color(*GRAY)
        self.set_x(self.l_margin)
        self.cell(0, 5, _s(text.upper()), new_x='LMARGIN', new_y='NEXT')

    def _body(self, text: str, indent: float = 0):
        """Body text, wraps properly."""
        self.set_font('Helvetica', '', 9)
        self.set_text_color(*DARK)
        self.set_x(self.l_margin + indent)
        self.multi_cell(self._w - indent, 5.5, _s(text),
                        new_x='LMARGIN', new_y='NEXT')

    def _italic(self, text: str):
        self.set_font('Helvetica', 'I', 9)
        self.set_text_color(*DARK)
        self.set_x(self.l_margin)
        self.multi_cell(self._w, 5.5, _s(text), new_x='LMARGIN', new_y='NEXT')

    def _kv(self, key: str, value: str):
        """Key + value block."""
        self._label(key)
        if value and value.strip():
            self._body(value, indent=3)
        else:
            self._body('-', indent=3)
        self.ln(1)

    def _badge_text(self, text: str, fg: tuple, bg: tuple):
        """Inline badge rendered as coloured cell."""
        self.set_font('Helvetica', 'B', 8)
        self.set_text_color(*fg)
        self.set_fill_color(*bg)
        safe = _s(text)
        w = self.get_string_width(safe) + 6
        self.set_x(self.l_margin)
        self.cell(w, 6, safe, fill=True, new_x='LMARGIN', new_y='NEXT')

    def _divider(self):
        self.set_draw_color(*BORDER)
        self.set_line_width(0.2)
        self.line(self.l_margin, self.get_y(), self.l_margin + self._w, self.get_y())
        self.ln(3)

    def _metric_row(self, label: str, value: str, fg: tuple = DARK):
        self.set_x(self.l_margin)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(*GRAY)
        self.cell(50, 6, _s(label), new_x='RIGHT', new_y='LAST')
        self.set_font('Helvetica', 'B', 9)
        self.set_text_color(*fg)
        self.cell(0, 6, _s(str(value)), new_x='LMARGIN', new_y='NEXT')


# ── Priority / status helpers ─────────────────────────────────

def _prio_colors(p: str):
    p = str(p)
    if 'Must' in p or 'Haute' in p:   return ERROR,   ERROR_L
    if 'Should' in p or 'Moyenne' in p: return WARNING, WARNING_L
    if 'Could' in p or 'Basse' in p:  return SUCCESS,  SUCCESS_L
    return GRAY, MUTED_L

def _status_colors(s: str):
    if s == 'PASS':        return SUCCESS, SUCCESS_L
    if s == 'FAIL':        return ERROR,   ERROR_L
    if s == 'BLOCKED':     return WARNING, WARNING_L
    return GRAY, MUTED_L


# ── Entry point ───────────────────────────────────────────────

def generate_pdf(kind: str, data) -> bytes:
    pdf = PDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    if kind == 'user_stories':
        _render_stories(pdf, data)
    elif kind == 'test_cases':
        _render_testcases(pdf, data)
    elif kind == 'robot':
        _render_robot(pdf, data)
    elif kind == 'report':
        _render_report(pdf, data)

    return bytes(pdf.output())


# ── Renderers ─────────────────────────────────────────────────

def _render_stories(pdf: PDF, stories: list):
    pdf._h1('User Stories')

    for i, s in enumerate(stories):
        pdf._check_space(40)
        if i > 0:
            pdf.ln(4)

        # Card header
        pdf._card_header(f"{_s(s.get('id',''))}  -  {_s(s.get('title',''))}")
        pdf.ln(2)

        # Priority badge + metadata
        fg, bg = _prio_colors(s.get('priority', ''))
        pdf._badge_text(s.get('priority', ''), fg, bg)
        pdf.ln(1)

        meta = f"Score : {s.get('score','-')}   |   Story Points : {s.get('story_points','-')}"
        pdf.set_font('Helvetica', '', 8)
        pdf.set_text_color(*GRAY)
        pdf.set_x(pdf.l_margin)
        pdf.cell(0, 5, _s(meta), new_x='LMARGIN', new_y='NEXT')
        pdf.ln(3)

        # Story statement
        pdf._label('Description')
        story_text = (
            f"En tant que {s.get('as_a','?')},\n"
            f"je veux {s.get('i_want','?')},\n"
            f"afin de {s.get('so_that','?')}."
        )
        pdf._italic(story_text)
        pdf.ln(2)

        # Acceptance criteria
        ac_list = s.get('acceptance_criteria') or []
        if ac_list:
            pdf._label("Criteres d'acceptation")
            for j, ac in enumerate(ac_list, 1):
                pdf._check_space(8)
                pdf.set_font('Helvetica', '', 9)
                pdf.set_text_color(*DARK)
                pdf.set_x(pdf.l_margin + 3)
                pdf.multi_cell(pdf._w - 3, 5.5, _s(f"{j}. {ac}"),
                               new_x='LMARGIN', new_y='NEXT')
        pdf._divider()


def _render_testcases(pdf: PDF, cases: list):
    pdf._h1('Cas de test')
    pdf.set_font('Helvetica', '', 8)
    pdf.set_text_color(*GRAY)
    pdf.set_x(pdf.l_margin)
    pdf.cell(0, 5, _s(f'{len(cases)} cas de test'), new_x='LMARGIN', new_y='NEXT')
    pdf.ln(4)

    for i, c in enumerate(cases):
        pdf._check_space(50)
        if i > 0:
            pdf.ln(3)

        # Card header
        pdf._card_header(f"{_s(c.get('id',''))}  -  {_s(c.get('title',''))}")
        pdf.ln(2)

        # Priority + type badges
        fg, bg = _prio_colors(c.get('priority', ''))
        pdf._badge_text(c.get('priority', ''), fg, bg)
        pdf.ln(1)
        pdf.set_font('Helvetica', '', 8)
        pdf.set_text_color(*GRAY)
        pdf.set_x(pdf.l_margin)
        pdf.cell(0, 5, _s(f"Type : {c.get('type','-')}"), new_x='LMARGIN', new_y='NEXT')
        pdf.ln(3)

        # Prerequisites
        prereq = c.get('prerequisites') or ''
        if prereq:
            pdf._kv('Prerequis', prereq)

        # Steps
        steps = c.get('steps') or []
        if steps:
            pdf._label('Etapes')
            for j, step in enumerate(steps, 1):
                pdf._check_space(8)
                pdf.set_font('Helvetica', '', 9)
                pdf.set_text_color(*DARK)
                pdf.set_x(pdf.l_margin + 3)
                pdf.multi_cell(pdf._w - 3, 5.5, _s(f"{j}. {step}"),
                               new_x='LMARGIN', new_y='NEXT')
            pdf.ln(1)

        # Expected result (highlighted)
        pdf._label('Resultat attendu')
        pdf.set_fill_color(*SUCCESS_L)
        pdf.set_draw_color(*BORDER)
        pdf.set_line_width(0.2)
        pdf.set_font('Helvetica', '', 9)
        pdf.set_text_color(*DARK)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(pdf._w, 5.5, _s(c.get('expected_result', '-')),
                       fill=True, new_x='LMARGIN', new_y='NEXT')

        pdf._divider()


def _render_robot(pdf: PDF, script: str):
    pdf._h1('Scripts Robot Framework')
    pdf.ln(2)

    lines = script.split('\n')
    for line in lines:
        pdf._check_space(8)
        safe = _s(line) if line.strip() else ' '

        if line.startswith('***'):
            pdf.ln(2)
            pdf.set_fill_color(*MUTED_L)
            pdf.set_font('Courier', 'B', 9)
            pdf.set_text_color(*ACCENT)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf._w, 6, safe, fill=True,
                           new_x='LMARGIN', new_y='NEXT')
            pdf.ln(1)
        elif line.strip().startswith('#'):
            pdf.set_font('Courier', 'I', 8)
            pdf.set_text_color(*GRAY)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf._w, 5, safe, new_x='LMARGIN', new_y='NEXT')
        else:
            # Detect indentation level for visual nesting
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            indent_mm = min(indent * 1.5, 20)
            pdf.set_font('Courier', '', 8)
            pdf.set_text_color(*DARK)
            pdf.set_x(pdf.l_margin + indent_mm)
            pdf.multi_cell(pdf._w - indent_mm, 5, _s(stripped) if stripped else ' ',
                           new_x='LMARGIN', new_y='NEXT')


def _render_report(pdf: PDF, report: dict):
    pdf._h1(_s(report.get('title', 'Rapport de test')))

    # ── Contexte ──
    pdf._h2('Contexte')
    pdf._body(report.get('context', '-'))
    pdf.ln(4)

    # ── Synthese ──
    pdf._h2('Synthese')
    pdf.ln(2)
    s = report.get('summary', {})
    pdf._metric_row('Total',          str(s.get('total', 0)),      DARK)
    pdf._metric_row('Passes',         str(s.get('passed', 0)),     SUCCESS)
    pdf._metric_row('Echoues',        str(s.get('failed', 0)),     ERROR)
    pdf._metric_row('Bloques',        str(s.get('blocked', 0)),    WARNING)
    pdf._metric_row('Non testes',     str(s.get('not_tested', 0)), GRAY)
    pdf.ln(1)
    pdf._divider()
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(*ACCENT)
    pdf.set_x(pdf.l_margin)
    pdf.cell(50, 8, 'Taux de reussite :', new_x='RIGHT', new_y='LAST')
    pdf.set_font('Helvetica', 'B', 13)
    pdf.cell(0, 8, _s(str(s.get('pass_rate', '0%'))), new_x='LMARGIN', new_y='NEXT')
    pdf.ln(4)

    # ── Detail par cas de test ──
    details = report.get('test_details') or []
    if details:
        pdf._h2('Detail par cas de test')
        pdf.ln(2)
        for d in details:
            pdf._check_space(12)
            status = d.get('status', '')
            fg, bg = _status_colors(status)

            # Status badge inline
            pdf.set_fill_color(*bg)
            pdf.set_text_color(*fg)
            pdf.set_font('Helvetica', 'B', 8)
            pdf.set_x(pdf.l_margin)
            badge_w = pdf.get_string_width(_s(status)) + 6
            pdf.cell(badge_w, 6, _s(status), fill=True, new_x='RIGHT', new_y='LAST')

            # ID + title on same line
            pdf.set_font('Helvetica', 'B', 9)
            pdf.set_text_color(*DARK)
            id_title = f"  {_s(d.get('id',''))} - {_s(d.get('title',''))}"
            pdf.multi_cell(pdf._w - badge_w, 6, id_title,
                           new_x='LMARGIN', new_y='NEXT')

            # Comment
            comment = d.get('comment') or ''
            if comment:
                pdf.set_font('Helvetica', 'I', 8)
                pdf.set_text_color(*GRAY)
                pdf.set_x(pdf.l_margin + badge_w + 2)
                pdf.multi_cell(pdf._w - badge_w - 2, 5, _s(comment),
                               new_x='LMARGIN', new_y='NEXT')

            pdf.set_draw_color(*BORDER)
            pdf.set_line_width(0.1)
            pdf.line(pdf.l_margin, pdf.get_y(),
                     pdf.l_margin + pdf._w, pdf.get_y())
            pdf.ln(2)
        pdf.ln(2)

    # ── Analyse ──
    pdf._h2('Analyse')
    pdf._body(report.get('analysis', '-'))
    pdf.ln(4)

    # ── Recommandations ──
    recs = report.get('recommendations') or []
    if recs:
        pdf._h2('Recommandations')
        pdf.ln(2)
        for j, rec in enumerate(recs, 1):
            pdf._check_space(8)
            pdf.set_font('Helvetica', '', 9)
            pdf.set_text_color(*DARK)
            pdf.set_x(pdf.l_margin + 2)
            pdf.multi_cell(pdf._w - 2, 5.5, _s(f"{j}. {rec}"),
                           new_x='LMARGIN', new_y='NEXT')
            pdf.ln(1)

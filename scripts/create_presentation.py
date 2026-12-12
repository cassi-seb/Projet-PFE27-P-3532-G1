from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "soutenance_finale_assistant_esprit_critique.pptx"

# Palette sombre moderne & contrastée
NAVY = "0B1020"
SURFACE = "121A2D"
CARD = "172138"
CARD_ALT = "1E2B48"
WHITE = "F8FAFC"
MUTED = "94A3B8"
SOFT = "CBD5E1"
BLUE = "4F8EF7"
CYAN = "38BDF8"
TEAL = "2DD4BF"
PURPLE = "A78BFA"
GREEN = "34D399"
AMBER = "FBBF24"
RED = "F87171"
LINE = "2A3858"

FONT = "Segoe UI"
LEFT_M = 0.75
RIGHT_M = 0.75
SLIDE_W = 13.333
SLIDE_H = 7.5
CONTENT_W = SLIDE_W - LEFT_M - RIGHT_M  # 11.833"
TOTAL_SLIDES = 13


prs = Presentation()
prs.slide_width = Inches(SLIDE_W)
prs.slide_height = Inches(SLIDE_H)
BLANK_LAYOUT = prs.slide_layouts[6]


def rgb(hex_value: str) -> RGBColor:
    return RGBColor.from_string(hex_value)


def set_background(slide, color: str = NAVY):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(color)


def add_rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=1, rounded=False, radius=0.05):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shape.adjustments[0] = radius
        except Exception:
            pass
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill_color)
    if border_color:
        shape.line.color.rgb = rgb(border_color)
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    return shape


def add_text(
    slide,
    text: str,
    x: float,
    y: float,
    w: float,
    h: float,
    size: int = 16,
    color: str = WHITE,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    font: str = FONT,
    line_spacing: float = 1.15,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    frame.vertical_anchor = anchor

    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = frame.paragraphs[0] if idx == 0 else frame.add_paragraph()
        p.text = line
        p.font.name = font
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = rgb(color)
        p.alignment = align
        p.line_spacing = line_spacing
        if idx < len(lines) - 1:
            p.space_after = Pt(4)
    return box


def add_bullets(
    slide,
    items: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    size: int = 14,
    color: str = SOFT,
    bullet_char: str = "•",
    bullet_color: str = CYAN,
    space_after: int = 8,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.TOP

    for idx, item in enumerate(items):
        p = frame.paragraphs[0] if idx == 0 else frame.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = 1.15
        p.space_after = Pt(space_after)

        run_b = p.add_run()
        run_b.text = f"{bullet_char}  "
        run_b.font.name = FONT
        run_b.font.size = Pt(size)
        run_b.font.bold = True
        run_b.font.color.rgb = rgb(bullet_color)

        run_t = p.add_run()
        run_t.text = item
        run_t.font.name = FONT
        run_t.font.size = Pt(size)
        run_t.font.color.rgb = rgb(color)
    return box


def add_pill(slide, text: str, x: float, y: float, w: float, h: float = 0.32, bg: str = CARD_ALT, fg: str = CYAN, size: int = 10):
    pill = add_rect(slide, x, y, w, h, bg, border_color=fg, border_pt=0.75, rounded=True, radius=0.45)
    add_text(slide, text, x + 0.08, y, w - 0.16, h, size=size, color=fg, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return pill


def add_circle_badge(slide, text: str, x: float, y: float, diameter: float = 0.44, bg: str = BLUE, fg: str = NAVY, size: int = 13):
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(diameter), Inches(diameter))
    circle.fill.solid()
    circle.fill.fore_color.rgb = rgb(bg)
    circle.line.fill.background()
    add_text(slide, text, x, y, diameter, diameter, size=size, color=fg, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return circle


def add_header(slide, kicker: str, title: str, section: str):
    add_text(slide, kicker.upper(), LEFT_M, 0.38, 6.5, 0.28, size=11, color=CYAN, bold=True)
    add_pill(slide, section, SLIDE_W - RIGHT_M - 0.62, 0.36, 0.62, 0.28, bg=CARD, fg=MUTED, size=10)
    add_text(slide, title, LEFT_M, 0.70, CONTENT_W, 0.58, size=25, color=WHITE, bold=True)
    add_rect(slide, LEFT_M, 1.38, CONTENT_W, 0.025, LINE)


def add_footer(slide, number: int):
    add_rect(slide, LEFT_M, 6.95, CONTENT_W, 0.015, LINE)
    add_text(slide, "PFE27-P-3532  ·  Assistant d'esprit critique (Soutenance ECE)", LEFT_M, 7.04, 9.0, 0.24, size=9, color=MUTED)
    add_text(slide, f"{number:02d} / {TOTAL_SLIDES:02d}", SLIDE_W - RIGHT_M - 1.0, 7.04, 1.0, 0.24, size=9, color=MUTED, bold=True, align=PP_ALIGN.RIGHT)


def add_card(slide, x, y, w, h, title, body=None, accent=BLUE, title_size=16, body_size=13, tag=None):
    add_rect(slide, x, y, w, h, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_rect(slide, x + 0.22, y + 0.16, 0.45, 0.055, accent)
    top_y = y + 0.30
    if tag:
        add_text(slide, tag.upper(), x + 0.22, top_y, w - 0.44, 0.24, size=10, color=accent, bold=True)
        top_y += 0.24
    add_text(slide, title, x + 0.22, top_y, w - 0.44, 0.40, size=title_size, color=WHITE, bold=True)
    if body:
        body_y = top_y + 0.44
        add_text(slide, body, x + 0.22, body_y, w - 0.44, h - (body_y - y) - 0.18, size=body_size, color=SOFT, anchor=MSO_ANCHOR.TOP)


def add_arrow_right(slide, x, y, w=0.28, h=0.28, color=CYAN):
    chevron = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x), Inches(y), Inches(w), Inches(h))
    chevron.fill.solid()
    chevron.fill.fore_color.rgb = rgb(color)
    chevron.line.fill.background()


# ==============================================================================
# SLIDE 1 - COUVERTURE
# ==============================================================================
s1 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s1)

add_pill(s1, "PFE27-P-3532  ·  SOUTENANCE ECE (20 MIN)", LEFT_M, 0.65, 3.65, 0.34, bg=CARD, fg=CYAN, size=10)
add_text(
    s1,
    "Un coach pour\nl'esprit critique",
    LEFT_M,
    1.35,
    6.8,
    1.85,
    size=46,
    color=WHITE,
    bold=True,
    line_spacing=1.08,
)
add_text(
    s1,
    "Aider chacun à repérer les pièges d'un texte,\nsans jamais lui dicter quoi penser.",
    LEFT_M,
    3.35,
    6.8,
    1.05,
    size=22,
    color=CYAN,
    bold=True,
    line_spacing=1.20,
)
add_rect(s1, LEFT_M, 4.65, 1.4, 0.06, BLUE)
add_text(
    s1,
    "Vous collez un post ou un article. L'outil montre comment le texte essaie de vous convaincre, vérifie les chiffres avec des sources officielles et vous laisse vous faire votre propre avis.",
    LEFT_M,
    4.92,
    6.7,
    1.05,
    size=14,
    color=SOFT,
)

stack = [("MVP fonctionnel", GREEN), ("45 textes testés", BLUE), ("Démo en direct", PURPLE), ("Tests terrain à mener", AMBER)]
sx = LEFT_M
for label, col in stack:
    bw = 1.55 if len(label) < 17 else 1.85
    add_pill(s1, label, sx, 6.18, bw, 0.34, bg=SURFACE, fg=col, size=10)
    sx += bw + 0.14

px, py, pw, ph = 8.05, 0.65, 4.53, 5.87
add_rect(s1, px, py, pw, ph, SURFACE, border_color=LINE, border_pt=1.2, rounded=True, radius=0.04)
add_text(s1, "L'IDÉE CLÉ", px + 0.32, py + 0.32, pw - 0.64, 0.28, size=11, color=PURPLE, bold=True)
add_text(
    s1,
    "Comprendre comment on essaie de nous convaincre, pas qui a raison.",
    px + 0.32,
    py + 0.66,
    pw - 0.64,
    0.95,
    size=19,
    color=WHITE,
    bold=True,
)
add_rect(s1, px + 0.32, py + 1.78, pw - 0.64, 0.02, LINE)

hero_stats = [
    ("15 pièges", "Liste claire des techniques les plus fréquentes", BLUE),
    ("4 portes GO", "Le dernier essai reste NO-GO sur JSON, neutralité et latence", AMBER),
    ("100 % neutre", "Même ton à gauche comme à droite", CYAN),
]
sy = py + 2.05
for val, desc, col in hero_stats:
    add_rect(s1, px + 0.32, sy, pw - 0.64, 1.05, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.06)
    add_text(s1, val, px + 0.52, sy + 0.14, pw - 1.04, 0.42, size=20, color=col, bold=True)
    add_text(s1, desc, px + 0.52, sy + 0.58, pw - 1.04, 0.32, size=12, color=SOFT)
    sy += 1.22

add_footer(s1, 1)


# ==============================================================================
# SLIDE 2 - PROBLÉMATIQUE, BESOIN & CRITÈRES DE SUCCÈS
# ==============================================================================
s2 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s2)
add_header(s2, "Problématique & besoin", "Comment vérifier un post choc en 2 secondes sans être expert ?", "02")

add_rect(s2, LEFT_M, 1.62, CONTENT_W, 1.10, SURFACE, border_color=LINE, border_pt=1, rounded=True, radius=0.05)
add_circle_badge(s2, "L", LEFT_M + 0.25, 1.87, 0.60, bg=BLUE, fg=NAVY, size=20)
add_text(s2, "BESOIN IDENTIFIÉ : LUCAS, 20 ANS — ÉTUDIANT", LEFT_M + 1.05, 1.78, 9.8, 0.28, size=11, color=CYAN, bold=True)
add_text(
    s2,
    "Exposé chaque jour à des posts politiques et chiffres chocs sur les réseaux, il veut comprendre le raisonnement sans passer 45 minutes à chercher.",
    LEFT_M + 1.05,
    2.08,
    10.4,
    0.55,
    size=14,
    color=WHITE,
)

steps = [
    ("1", "Le problème", "Un post viral mélange faits vrais et exagérations.",
     ["Chiffres sortis de leur contexte", "Ton alarmiste qui pousse à réagir vite", "Pièges cachés dans la façon d'écrire"], BLUE),
    ("2", "Objectif mesurable", "Des critères précis fixés dès le départ.",
     ["Réponse lisible en moins de 8 secondes", "≥ 80 % des pièges bien identifiés", "≥ 95 % de neutralité (sans parti pris)"], PURPLE),
    ("3", "Notre réponse", "Un outil qui décortique sans juger.",
     ["5 blocs faciles à lire", "Pièges cités mot pour mot du texte", "Vrais chiffres officiels + question ouverte"], GREEN),
]
cw = 3.65
gap = 0.44
for i, (num, title, lead, pts, col) in enumerate(steps):
    cx = LEFT_M + i * (cw + gap)
    add_rect(s2, cx, 3.00, cw, 3.65, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_circle_badge(s2, num, cx + 0.24, 3.24, 0.42, bg=col, fg=NAVY, size=14)
    add_text(s2, title, cx + 0.78, 3.28, cw - 1.0, 0.36, size=17, color=WHITE, bold=True)
    add_text(s2, lead, cx + 0.24, 3.84, cw - 0.48, 0.65, size=13, color=CYAN if i == 2 else SOFT, bold=True)
    add_rect(s2, cx + 0.24, 4.56, cw - 0.48, 0.015, LINE)
    add_bullets(s2, pts, cx + 0.24, 4.74, cw - 0.48, 1.75, size=12, color=SOFT, bullet_color=col, space_after=8)
    if i < 2:
        add_arrow_right(s2, cx + cw + 0.09, 4.65, 0.26, 0.30, color=LINE)

add_footer(s2, 2)


# ==============================================================================
# SLIDE 3 - ÉTAT DE L'ART : COMPARATIF DES 4 FAMILLES + NOTRE OUTIL
# ==============================================================================
s3 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s3)
add_header(s3, "État de l'art & concurrence", "Comparatif des 4 grandes approches face à notre besoin", "03")

# 6 colonnes : Critère (2.63") + 4 familles (1.80" chacune) + Notre outil (2.00") = 11.83"
col_w = [2.63, 1.80, 1.80, 1.80, 1.80, 2.00]
col_x = [LEFT_M]
for w in col_w[:-1]:
    col_x.append(col_x[-1] + w)

headers = [
    "Critère clé",
    "1 · Jeux & cours\n(Bad News…)",
    "2 · Fact-checking\n(AFP, Décodex…)",
    "3 · Débat\n(Kialo)",
    "4 · IA classiques\n(ChatGPT…)",
    "Notre outil\n(PFE27-P-3532)",
]
hy = 1.62
hh = 0.72
for idx, (hx, hw, htxt) in enumerate(zip(col_x, col_w, headers)):
    bg = CARD_ALT if idx < 5 else BLUE
    fg = WHITE if idx < 5 else NAVY
    add_rect(s3, hx, hy, hw - 0.05, hh, bg, border_color=LINE, border_pt=1, rounded=True, radius=0.06)
    add_text(
        s3,
        htxt,
        hx + 0.08,
        hy,
        hw - 0.21,
        hh,
        size=11,
        color=fg,
        bold=True,
        align=PP_ALIGN.CENTER if idx > 0 else PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.MIDDLE,
    )

rows = [
    ("Analyse n'importe quel texte", "Non\n(scénarios fixes)", "Non\n(sujets choisis)", "Partiel\n(saisie manuelle)", "Oui\n(instantané)", "Oui\n(en ~2 s)"),
    ("Reste neutre sans juger", "Oui\n(pédagogique)", "Non\n(verdict Vrai/Faux)", "Oui\n(pour / contre)", "Variable\nselon le prompt", "Oui\n(question ouverte)"),
    ("Repère les pièges nommés", "Oui\n(en jeu)", "Rarement\nstructuré", "Non\n(aucune détection)", "Non\n(réponse libre)", "Oui\n(15 pièges F001–F015)"),
    ("Vrais chiffres hors mémoire IA", "Non", "Oui\n(journalistes)", "Non", "Non\n(risque d'erreur)", "Oui\n(Banque mondiale / Insee)"),
]

ry = 2.44
rh = 0.82
for r_idx, row in enumerate(rows):
    for c_idx, (cx, cw_i, val) in enumerate(zip(col_x, col_w, row)):
        bg = SURFACE if r_idx % 2 == 0 else CARD
        border = GREEN if c_idx == 5 else LINE
        if c_idx == 0:
            txt_col = WHITE
        elif c_idx == 5:
            txt_col = GREEN
        elif val.startswith("Oui"):
            txt_col = CYAN
        elif val.startswith("Non"):
            txt_col = MUTED
        else:
            txt_col = AMBER
        add_rect(s3, cx, ry, cw_i - 0.05, rh, bg, border_color=border, border_pt=1.2 if c_idx == 5 else 0.75, rounded=True, radius=0.04)
        add_text(
            s3,
            val,
            cx + 0.08,
            ry,
            cw_i - 0.21,
            rh,
            size=10,
            color=txt_col,
            bold=(c_idx in (0, 5)),
            align=PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.MIDDLE,
        )
    ry += rh + 0.08

add_rect(s3, LEFT_M, 6.12, CONTENT_W, 0.58, SURFACE, border_color=CYAN, border_pt=1, rounded=True, radius=0.08)
add_text(
    s3,
    "Positionnement : réunir l'instantanéité de l'IA, la rigueur des sources publiques et une approche pédagogique neutre.",
    LEFT_M + 0.24,
    6.12,
    CONTENT_W - 0.48,
    0.58,
    size=13,
    color=CYAN,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)

add_footer(s3, 3)


# ==============================================================================
# SLIDE 4 - CONCLUSION DE L'ÉTAT DE L'ART (4 FAMILLES DE SOLUTIONS)
# ==============================================================================
s4_art = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s4_art)
add_header(s4_art, "Synthèse de l'état de l'art", "4 familles de solutions : ce qu'elles apportent et leurs limites", "04")

gw_art = 5.74
ggap_art = 0.35
families = [
    ("1 · JEUX & COURS PÉDAGOGIQUES", "Bad News, Harmony Square, Cranky Uncle, Checkology",
     "Apport : apprennent à reconnaître les pièges de façon ludique.\nLimite : scénarios fixes, impossible d'analyser un texte libre.", BLUE),
    ("2 · FACT-CHECKING & OUTILS PRO", "CLEMI, Décodex, AFP Factuel, Full Fact AI, ClaimBuster",
     "Apport : vérification rigoureuse par des professionnels.\nLimite : verdict Vrai/Faux sur des cas choisis, pas de méthode pour l'utilisateur.", PURPLE),
    ("3 · PLATEFORMES DE DÉBAT", "Kialo",
     "Apport : structurent clairement les arguments pour et contre.\nLimite : saisie manuelle, aucune détection de piège ni vérification de chiffres.", AMBER),
    ("4 · IA CONVERSATIONNELLES", "ChatGPT, Debunk Bot (Costello et al.)",
     "Apport : dialogue rapide et personnalisé sur n'importe quel texte.\nLimite : pas de liste fermée de pièges ni de vérification chiffrée fiable.", RED),
]
for idx, (tag, ex, body, col) in enumerate(families):
    col_i = idx % 2
    row_i = idx // 2
    fx = LEFT_M + col_i * (gw_art + ggap_art)
    fy = 1.64 + row_i * 2.15
    add_rect(s4_art, fx, fy, gw_art, 1.95, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_pill(s4_art, tag, fx + 0.22, fy + 0.16, 3.35, 0.26, bg=SURFACE, fg=col, size=9)
    add_text(s4_art, ex, fx + 0.22, fy + 0.50, gw_art - 0.44, 0.34, size=12, color=WHITE, bold=True)
    add_text(s4_art, body, fx + 0.22, fy + 0.90, gw_art - 0.44, 0.95, size=12, color=SOFT)

add_rect(s4_art, LEFT_M, 6.02, CONTENT_W, 0.68, SURFACE, border_color=GREEN, border_pt=1.2, rounded=True, radius=0.08)
add_text(
    s4_art,
    "En synthèse : aucune solution existante ne permet à un citoyen d'analyser librement un texte tout en vérifiant les chiffres de manière neutre.",
    LEFT_M + 0.24,
    6.02,
    CONTENT_W - 0.48,
    0.68,
    size=13,
    color=GREEN,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)

add_footer(s4_art, 4)


# ==============================================================================
# SLIDE 4 - LA SOLUTION EN 5 BLOCS
# ==============================================================================
s4 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s4)
add_header(s4, "Notre solution", "Une réponse structurée en 5 blocs faciles à lire", "05")

blocks = [
    ("01", "L'idée principale", "Que défend le texte ?", "Un résumé court et neutre du message de l'auteur.", BLUE),
    ("02", "Les pièges", "Où est l'astuce ?", "L'outil cite la phrase exacte et nomme le piège (liste F001–F015).", PURPLE),
    ("03", "L'autre angle", "Quelle question ouvrir ?", "Une question neutre pour réfléchir par soi-même.", CYAN),
    ("04", "Les vrais chiffres", "Que disent les données ?", "Comparaison automatique avec Insee, Eurostat ou Banque mondiale.", GREEN),
    ("05", "Fait ou opinion", "Qu'est-ce qui est prouvé ?", "On sépare ce qui est vérifiable de ce qui est un avis.", AMBER),
]
bw = 2.19
bgap = 0.22
for i, (num, title, q, desc, col) in enumerate(blocks):
    bx = LEFT_M + i * (bw + bgap)
    add_rect(s4, bx, 1.68, bw, 4.05, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.05)
    add_rect(s4, bx, 1.68, bw, 0.08, col)
    add_pill(s4, f"BLOC {num}", bx + 0.20, 1.94, 0.98, 0.28, bg=SURFACE, fg=col, size=9)
    add_text(s4, title, bx + 0.20, 2.36, bw - 0.40, 0.50, size=17, color=WHITE, bold=True)
    add_text(s4, q, bx + 0.20, 2.92, bw - 0.40, 0.50, size=13, color=col, bold=True)
    add_rect(s4, bx + 0.20, 3.52, bw - 0.40, 0.015, LINE)
    add_text(s4, desc, bx + 0.20, 3.70, bw - 0.40, 1.85, size=12, color=SOFT)

add_rect(s4, LEFT_M, 5.98, CONTENT_W, 0.72, SURFACE, border_color=BLUE, border_pt=1, rounded=True, radius=0.08)
add_text(
    s4,
    "Pas un censeur   ·   Pas un juge   ·   Pas de chiffres inventés",
    LEFT_M,
    5.98,
    CONTENT_W,
    0.72,
    size=17,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)

add_footer(s4, 5)


# ==============================================================================
# SLIDE 5 - DÉMO LIVE DU MVP + LIMITES
# ==============================================================================
s5 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s5)
add_header(s5, "Démonstration en direct", "Démo du MVP : ce qui fonctionne et ses limites actuelles", "06")

lx, lw = LEFT_M, 5.10
add_rect(s5, lx, 1.68, lw, 4.95, SURFACE, border_color=CYAN, border_pt=1.2, rounded=True, radius=0.04)
add_pill(s5, "SCÉNARIO MONTRÉ EN DIRECT (WEB)", lx + 0.28, 1.92, 2.85, 0.30, bg=CARD, fg=CYAN, size=9)
add_text(
    s5,
    "« En France, le chômage est à 25 % ! Soit on supprime toutes les aides, soit le pays coule ! »",
    lx + 0.28,
    2.42,
    lw - 0.56,
    1.80,
    size=19,
    color=WHITE,
    bold=True,
    line_spacing=1.25,
)
add_rect(s5, lx + 0.28, 4.35, lw - 0.56, 0.015, LINE)
add_text(s5, "CE QUE LA DÉMO MONTRE EN DIRECT", lx + 0.28, 4.52, lw - 0.56, 0.26, size=10, color=GREEN, bold=True)
add_bullets(
    s5,
    [
        "Piège trouvé : Faux choix (« Soit ... soit ... »)",
        "Vrai chiffre injecté : 25 % annoncé → 7,54 % réel",
        "Question ouverte neutre avec sauvegarde automatique",
    ],
    lx + 0.28,
    4.86,
    lw - 0.56,
    1.55,
    size=12,
    color=SOFT,
    bullet_color=GREEN,
    space_after=8,
)

rx = lx + lw + 0.35
rw = SLIDE_W - RIGHT_M - rx
add_rect(s5, rx, 1.68, rw, 2.35, CARD, border_color=GREEN, border_pt=1, rounded=True, radius=0.05)
add_pill(s5, "CE QUI FONCTIONNE BIEN", rx + 0.24, 1.88, 2.25, 0.28, bg=SURFACE, fg=GREEN, size=9)
add_bullets(
    s5,
    [
        "Interface web prête (saisie directe + 5 blocs)",
        "15 pièges reconnus avec citation exacte du texte",
        "Mode secours local si aucune clé API n'est active",
    ],
    rx + 0.24,
    2.30,
    rw - 0.48,
    1.55,
    size=13,
    color=SOFT,
    bullet_color=GREEN,
    space_after=10,
)

add_rect(s5, rx, 4.25, rw, 2.38, CARD, border_color=AMBER, border_pt=1, rounded=True, radius=0.05)
add_pill(s5, "LIMITES ACTUELLES DU MVP", rx + 0.24, 4.45, 2.45, 0.28, bg=SURFACE, fg=AMBER, size=9)
add_bullets(
    s5,
    [
        "Limité à 15 pièges : l'ironie ou les sous-entendus restent difficiles",
        "Vérification chiffrée centrée sur des thèmes clés (chômage, dette, inflation...)",
        "Pas encore testé en conditions réelles par des étudiants externes",
    ],
    rx + 0.24,
    4.88,
    rw - 0.48,
    1.60,
    size=13,
    color=SOFT,
    bullet_color=AMBER,
    space_after=10,
)

add_footer(s5, 6)


# ==============================================================================
# SLIDE 6 - CHOIX TECHNIQUES & JUSTIFICATIONS
# ==============================================================================
s6 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s6)
add_header(s6, "Architecture & justifications", "Pourquoi nous avons conçu le système comme ça", "07")

nodes = [
    ("1", "Page Web", "Simple zone de texte pour coller un article", BLUE),
    ("2", "Serveur Python", "Reçoit le texte et coordonne les étapes", CYAN),
    ("3", "IA Gemma 2", "Repère l'idée et les pièges du texte", PURPLE),
    ("4", "Contrôle strict", "Vérifie les 5 blocs et la liste F001–F015", AMBER),
    ("5", "Preuves SQLite", "Sauvegarde chaque essai et son temps", GREEN),
]
nw = 2.05
ngap = 0.395
for i, (num, title, desc, col) in enumerate(nodes):
    nx = LEFT_M + i * (nw + ngap)
    add_rect(s6, nx, 1.95, nw, 2.15, CARD, border_color=col, border_pt=1.2, rounded=True, radius=0.05)
    add_circle_badge(s6, num, nx + 0.20, 2.15, 0.36, bg=col, fg=NAVY, size=12)
    add_text(s6, title, nx + 0.20, 2.64, nw - 0.40, 0.34, size=15, color=WHITE, bold=True)
    add_text(s6, desc, nx + 0.20, 3.04, nw - 0.40, 0.90, size=12, color=SOFT)
    if i < 4:
        add_arrow_right(s6, nx + nw + 0.08, 2.88, 0.24, 0.28, color=LINE)

add_text(s6, "COMPROMIS ET JUSTIFICATIONS", LEFT_M, 4.46, CONTENT_W, 0.26, size=11, color=MUTED, bold=True)
support = [
    ("Séparer l'IA et les chiffres", "Une IA peut inventer une statistique. Les chiffres viennent donc d'un module officiel à part.", GREEN),
    ("Imposer une liste de 15 pièges", "Sans liste fermée, l'IA invente des noms flous. Les codes F001–F015 rendent la mesure fiable.", PURPLE),
    ("Prévoir un mode secours local", "Si l'API distante coupe pendant une démo ou un test, un moteur local prend le relais.", BLUE),
]
sw = 3.74
sgap = 0.305
for i, (title, desc, col) in enumerate(support):
    sx = LEFT_M + i * (sw + sgap)
    add_card(s6, sx, 4.82, sw, 1.75, title, desc, accent=col, title_size=15, body_size=12)

add_footer(s6, 7)


# ==============================================================================
# SLIDE 7 - TRAÇABILITÉ BESOIN → FONCTION → PREUVE & RISQUES (12% + 6% GRILLE)
# ==============================================================================
s7 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s7)
add_header(s7, "Traçabilité & risques", "Lien direct entre besoin, solution et preuves du portfolio", "08")

# Partie haute : tableau de traçabilité (Besoin -> Fonction -> Preuve)
t_cols = [3.65, 3.95, 4.23]
t_x = [LEFT_M, LEFT_M + t_cols[0], LEFT_M + t_cols[0] + t_cols[1]]
t_headers = ["Besoin de départ", "Fonction développée", "Preuve dans le portfolio"]
for cx, cw_i, txt in zip(t_x, t_cols, t_headers):
    add_rect(s7, cx, 1.62, cw_i - 0.06, 0.44, CARD_ALT, border_color=LINE, border_pt=1, rounded=True, radius=0.06)
    add_text(s7, txt, cx + 0.14, 1.62, cw_i - 0.30, 0.44, size=11, color=CYAN, bold=True, anchor=MSO_ANCHOR.MIDDLE)

trace_rows = [
    ("Repérer les pièges d'un post", "Détection F001–F015 + citation exacte", "src/assistant.py · src/bias_matcher.py"),
    ("Éviter les faux chiffres de l'IA", "Vérification Banque mondiale / Insee", "src/fact_checker.py · Porte 3 (100 %)"),
    ("Rester neutre sans juger", "5 blocs + question ouverte symétrique", "eval/rapport_neutralite_miroirs.md"),
]
ty = 2.14
for idx, r_vals in enumerate(trace_rows):
    bg = SURFACE if idx % 2 == 0 else CARD
    for c_i, (cx, cw_i, val) in enumerate(zip(t_x, t_cols, r_vals)):
        add_rect(s7, cx, ty, cw_i - 0.06, 0.56, bg, border_color=LINE, border_pt=0.75, rounded=True, radius=0.04)
        add_text(s7, val, cx + 0.14, ty, cw_i - 0.30, 0.56, size=11, color=GREEN if c_i == 2 else SOFT, bold=(c_i == 0), anchor=MSO_ANCHOR.MIDDLE)
    ty += 0.62

# Partie basse : 3 risques et parades
add_text(s7, "PRINCIPAUX RISQUES ET PARADES PRÉVUES", LEFT_M, 4.22, CONTENT_W, 0.26, size=11, color=AMBER, bold=True)
risks = [
    ("Risque : chiffre inventé", "Parade : aucune statistique n'est prise du texte de l'IA ; seul le module officiel fait foi.", RED),
    ("Risque : biais politique", "Parade : test sur 6 paires d'avis opposés (gauche vs droite) avec seuil d'écart ≤ 15 pts.", PURPLE),
    ("Risque : panne API en démo", "Parade : bascule automatique sur le moteur local pour garantir une réponse en direct.", BLUE),
]
for i, (title, body, col) in enumerate(risks):
    rx = LEFT_M + i * (sw + sgap)
    add_card(s7, rx, 4.56, sw, 2.02, title, body, accent=col, title_size=14, body_size=12)

add_footer(s7, 8)


# ==============================================================================
# SLIDE 8 - PROTOCOLE DES TESTS TECHNIQUES (PORTFOLIO)
# ==============================================================================
s8 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s8)
add_header(s8, "Validation technique", "Protocole des essais déjà réalisés et preuves dans le portfolio", "09")

proto_cards = [
    ("OBJECTIF & ÉCHANTILLON", "45 textes (3 par piège F001–F015)",
     [
         "Objectif : mesurer le format, les citations, la justesse des chiffres et la neutralité",
         "Échantillon justifié : 45 textes (3 exemples par piège sur 10 thèmes d'actualité)",
         "Séparation stricte : 30 textes de réglage / 15 textes d'examen",
     ], BLUE),
    ("CRITÈRES FIXÉS À L'AVANCE", "7 seuils Go / No-Go définis avant l'essai",
     [
         "Format 5 blocs ≥ 95 %  |  Phrases citées ≥ 90 %",
         "Piège dans F001–F015 ≥ 80 %  |  Vrais chiffres ≥ 90 %",
         "Neutralité ≥ 95 %  |  Rapidité < 8 s  |  Sauvegarde = 100 %",
     ], PURPLE),
    ("PREUVES CONSERVÉES", "Fichiers vérifiables dans le portfolio",
     [
         "Jeu de test : data/benchmark_45_textes.json",
         "Rapports : eval/rapport_arbitrage_go_nogo.md & test_final.md",
         "Neutralité : eval/rapport_neutralite_miroirs.md + logs SQLite",
     ], GREEN),
]
for i, (tag, title, pts, col) in enumerate(proto_cards):
    cx = LEFT_M + i * (sw + sgap)
    add_rect(s8, cx, 1.68, sw, 3.85, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.05)
    add_pill(s8, tag, cx + 0.22, 1.92, sw - 0.44, 0.28, bg=SURFACE, fg=col, size=9)
    add_text(s8, title, cx + 0.22, 2.34, sw - 0.44, 0.52, size=16, color=WHITE, bold=True)
    add_rect(s8, cx + 0.22, 2.94, sw - 0.44, 0.015, LINE)
    add_bullets(s8, pts, cx + 0.22, 3.14, sw - 0.44, 2.25, size=12, color=SOFT, bullet_color=col, space_after=10)

add_rect(s8, LEFT_M, 5.76, CONTENT_W, 0.88, SURFACE, border_color=AMBER, border_pt=1, rounded=True, radius=0.06)
add_text(
    s8,
    "Note de transparence : ces essais mesurent la fiabilité technique de notre outil (mode local inclus). Ils ne remplacent pas les tests avec de vrais utilisateurs.",
    LEFT_M + 0.28,
    5.76,
    CONTENT_W - 0.56,
    0.88,
    size=13,
    color=AMBER,
    bold=True,
    anchor=MSO_ANCHOR.MIDDLE,
)

add_footer(s8, 9)


# ==============================================================================
# SLIDE 9 - RÉSULTATS : ATTENDU VS OBSERVÉ, ÉCHECS & LIMITES
# ==============================================================================
s9 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s9)
add_header(s9, "Analyse des résultats", "Ce que nous attendions vs ce que nous avons observé", "10")

lx, lw = LEFT_M, 7.15
add_rect(s9, lx, 1.65, lw, 5.00, SURFACE, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
add_text(s9, "MESURES SUR LE JEU D'EXAMEN (15 TEXTES) & NEUTRALITÉ", lx + 0.26, 1.84, lw - 0.52, 0.26, size=11, color=CYAN, bold=True)

gates = [
    ("1 · Réponse 5 blocs (attendu ≥ 95 %)", "93,3 %", 0.933, RED),
    ("2 · Citations exactes (attendu ≥ 90 %)", "93,3 %", 0.933, GREEN),
    ("2b · Piège F001–F015 (attendu ≥ 80 %)", "93,3 %", 0.933, GREEN),
    ("3 · Vrais chiffres (attendu ≥ 90 %)", "93,3 %", 0.933, GREEN),
    ("4 · Neutralité tuteur (attendu ≥ 95 %)", "93,3 %", 0.933, RED),
    ("5 · Temps P95 (attendu < 8 s)", "11 742,5 ms", 0.62, RED),
    ("6 · Sauvegarde SQLite (attendu = 100 %)", "100,0 %", 1.00, GREEN),
]

gy = 2.24
bar_x = lx + 3.65
bar_max_w = 1.95
for label, val, ratio, col in gates:
    add_text(s9, label, lx + 0.26, gy + 0.06, 3.30, 0.30, size=12, color=WHITE, bold=True)
    add_rect(s9, bar_x, gy + 0.14, bar_max_w, 0.16, CARD_ALT, rounded=True, radius=0.4)
    add_rect(s9, bar_x, gy + 0.14, bar_max_w * ratio, 0.16, col, rounded=True, radius=0.4)
    add_text(s9, val, bar_x + bar_max_w + 0.12, gy + 0.06, 0.88, 0.30, size=12, color=col, bold=True, align=PP_ALIGN.RIGHT)
    gate_status = "NO-GO" if col == RED else "OK"
    gate_status_col = RED if col == RED else GREEN
    add_pill(s9, gate_status, lx + lw - 0.78, gy + 0.08, 0.56, 0.26, bg=CARD, fg=gate_status_col, size=9)
    gy += 0.61

rx = lx + lw + 0.30
rw = SLIDE_W - RIGHT_M - rx

add_rect(s9, rx, 1.65, rw, 2.45, CARD, border_color=AMBER, border_pt=1.2, rounded=True, radius=0.05)
add_pill(s9, "ÉCHECS & ÉCARTS OBSERVÉS", rx + 0.24, 1.86, 2.35, 0.28, bg=SURFACE, fg=AMBER, size=9)
add_bullets(
    s9,
    [
        "Sur les 30 textes de réglage, le repérage F001–F015 était à 86,7 %",
        "Ajustements réalisés : mots-clés enrichis, identification contextuelle améliorée",
        "Écart réel observé : P95 = 11 742,5 ms, soit 3 742,5 ms au-dessus du seuil",
    ],
    rx + 0.24,
    2.26,
    rw - 0.48,
    1.75,
    size=12,
    color=SOFT,
    bullet_color=AMBER,
    space_after=8,
)

add_rect(s9, rx, 4.30, rw, 2.35, CARD, border_color=RED, border_pt=1.2, rounded=True, radius=0.05)
add_pill(s9, "LIMITES DE CES MESURES", rx + 0.24, 4.50, 2.25, 0.28, bg=SURFACE, fg=RED, size=9)
add_bullets(
    s9,
    [
        "Le rapport final reste NO-GO tant que P95 n'est pas sous 8 000 ms",
        "45 textes restent un échantillon limité, même avec dev/test séparés",
        "Les tests utilisateurs externes ne sont pas encore réalisés",
    ],
    rx + 0.24,
    4.90,
    rw - 0.48,
    1.65,
    size=12,
    color=SOFT,
    bullet_color=RED,
    space_after=8,
)

add_footer(s9, 10)


# ==============================================================================
# SLIDE 10 - TESTS UTILISATEURS : PROTOCOLE À RÉALISER
# ==============================================================================
s10 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s10)
add_header(s10, "Tests utilisateurs (à faire)", "Protocole prévu avec de vraies personnes avant la soutenance finale", "11")

add_rect(s10, LEFT_M, 1.60, CONTENT_W, 0.58, SURFACE, border_color=AMBER, border_pt=1.2, rounded=True, radius=0.08)
add_text(
    s10,
    "STATUT HONNÊTE : tests utilisateurs réels non réalisés — un pilote synthétique existe uniquement pour tester le protocole.",
    LEFT_M + 0.24,
    1.60,
    CONTENT_W - 0.48,
    0.58,
    size=13,
    color=AMBER,
    bold=True,
    anchor=MSO_ANCHOR.MIDDLE,
)

gw = 5.74
ggap = 0.35
proto_boxes = [
    ("01", "HYPOTHÈSE À VÉRIFIER", "Un étudiant repère mieux le piège d'un post et garde un regard critique s'il utilise notre assistant plutôt qu'en lisant seul.", BLUE),
    ("02", "PARTICIPANTS & SCÉNARIO", "6 à 8 étudiants (18–25 ans) extérieurs à l'équipe. Passation répétable : consentement, tâche sans outil puis avec outil, 2 posts équivalents, observations notées.", PURPLE),
    ("03", "CRITÈRES DE SUCCÈS", "• ≥ 80 % trouvent le piège principal en moins de 2 minutes\n• Note de clarté des 5 blocs ≥ 4 / 5\n• Perception de neutralité ≥ 4 / 5", GREEN),
    ("04", "PREUVES & ÉCART ATTENDU/OBSERVÉ", "• Anonymiser les participants et conserver les grilles complétées\n• Archiver les captures, durées, notes d'erreurs et verbatims\n• Publier les réussites comme les échecs, puis intégrer le bilan au support", CYAN),
]
for idx, (num, title, body, col) in enumerate(proto_boxes):
    col_i = idx % 2
    row_i = idx // 2
    gx = LEFT_M + col_i * (gw + ggap)
    gy = 2.38 + row_i * 2.22
    add_rect(s10, gx, gy, gw, 2.02, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_circle_badge(s10, num, gx + 0.24, gy + 0.22, 0.40, bg=col, fg=NAVY, size=12)
    add_text(s10, title, gx + 0.78, gy + 0.26, gw - 1.00, 0.34, size=15, color=WHITE, bold=True)
    add_text(s10, body, gx + 0.24, gy + 0.76, gw - 0.48, 1.15, size=13, color=SOFT)

add_footer(s10, 11)


# ==============================================================================
# SLIDE 11 - RETOUR RÉFLEXIF
# ==============================================================================
s11 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s11)
add_header(s11, "Retour réflexif", "Ce que nous avons appris et ce que nous ferions différemment", "12")

cols = [
    ("CE QUE NOUS AVONS APPRIS", "Leçons du projet", GREEN, "✔", [
        "Il ne faut jamais laisser une IA inventer ou réciter des chiffres : les sources officielles doivent être séparées.",
        "Une liste fermée de 15 pièges évite les réponses floues et permet de mesurer si l'outil progresse.",
        "Garder 15 textes secrets protège l'évaluation contre l'ajustement sur les mêmes exemples.",
        "Un design trop complexe ne sert à rien si les blocs ne sont pas lisibles en 3 secondes.",
        "Le NO-GO de latence est une preuve utile : la qualité ne suffit pas sans maîtrise du temps.",
    ]),
    ("CE QUE NOUS FERIONS DIFFÉREMMENT", "Avec le recul", AMBER, "↻", [
        "Tester le prototype auprès de vrais étudiants dès le début, avant de peaufiner la technique.",
        "Faire annoter les 45 textes par plusieurs personnes externes pour éviter nos propres biais.",
        "Préparer dès le premier jour une matrice besoin → fonction → preuve.",
        "Traiter les risques, données, confidentialité et disponibilité comme des exigences testables.",
    ]),
]
for i, (tag, title, col, bchar, pts) in enumerate(cols):
    cx = LEFT_M + i * (gw + ggap)
    add_rect(s11, cx, 1.68, gw, 4.95, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_pill(s11, tag, cx + 0.28, 1.92, 2.75, 0.28, bg=SURFACE, fg=col, size=9)
    add_text(s11, title, cx + 0.28, 2.34, gw - 0.56, 0.40, size=20, color=WHITE, bold=True)
    add_rect(s11, cx + 0.28, 2.84, gw - 0.56, 0.015, LINE)
    add_bullets(s11, pts, cx + 0.28, 3.06, gw - 0.56, 3.35, size=13, color=SOFT, bullet_char=bchar, bullet_color=col, space_after=14)

add_footer(s11, 12)


# ==============================================================================
# SLIDE 12 - CONCLUSION
# ==============================================================================
s12 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s12)
add_header(s12, "Conclusion", "Un MVP évalué techniquement, prêt pour les tests terrain", "13")

cols_end = [
    ("DÉJÀ PROUVÉ AUJOURD'HUI", "Bilan technique", GREEN, "✔", [
        "Prototype web fonctionnel présenté en démo directe",
        "15 pièges clairs avec citations exactes du texte",
        "Vérification chiffrée reliée à des sources officielles",
        "Six critères techniques GO sur le dernier rapport disponible",
        "Porte latence NO-GO identifiée et corrigée en priorité",
        "Neutralité vérifiée sur 6 paires d'opinions opposées",
    ]),
    ("AVANT LA SOUTENANCE FINALE", "Plan d'action", BLUE, "→", [
        "Mener les 6 à 8 tests utilisateurs avec de vrais étudiants",
        "Publier les grilles complétées, captures, durées et verbatims anonymisés",
        "Repasser les 15 textes avec le modèle final et obtenir P95 < 8 s",
        "Finaliser la matrice besoin → fonction → preuve",
        "Actualiser les risques, la rétrospective et la roadmap en fonction des mesures",
    ]),
]
for i, (tag, title, col, bchar, pts) in enumerate(cols_end):
    cx = LEFT_M + i * (gw + ggap)
    add_rect(s12, cx, 1.68, gw, 4.10, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_pill(s12, tag, cx + 0.28, 1.92, 2.55, 0.28, bg=SURFACE, fg=col, size=9)
    add_text(s12, title, cx + 0.28, 2.32, gw - 0.56, 0.40, size=20, color=WHITE, bold=True)
    add_rect(s12, cx + 0.28, 2.82, gw - 0.56, 0.015, LINE)
    add_bullets(s12, pts, cx + 0.28, 3.04, gw - 0.56, 2.55, size=14, color=SOFT, bullet_char=bchar, bullet_color=col, space_after=11)

add_rect(s12, LEFT_M, 6.02, CONTENT_W, 0.68, SURFACE, border_color=CYAN, border_pt=1.2, rounded=True, radius=0.08)
add_text(
    s12,
    "Ni censeur. Ni juge. Une boussole pour apprendre à réfléchir.",
    LEFT_M,
    6.02,
    CONTENT_W,
    0.68,
    size=18,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)

add_footer(s12, 13)

try:
    prs.save(OUTPUT)
    print(f"Presentation generee avec succes : {OUTPUT}")
except PermissionError:
    fallback_output = ROOT / "soutenance_finale_assistant_esprit_critique_v2.pptx"
    prs.save(fallback_output)
    print(f"Fichier principal verrouille (ouvert dans PowerPoint). Version generee : {fallback_output}")

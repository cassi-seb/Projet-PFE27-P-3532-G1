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
    add_text(slide, title, LEFT_M, 0.70, CONTENT_W, 0.58, size=26, color=WHITE, bold=True)
    add_rect(slide, LEFT_M, 1.38, CONTENT_W, 0.025, LINE)


def add_footer(slide, number: int):
    add_rect(slide, LEFT_M, 6.95, CONTENT_W, 0.015, LINE)
    add_text(slide, "PFE27-P-3532  ·  Assistant d'esprit critique (Soutenance ECE)", LEFT_M, 7.04, 9.0, 0.24, size=9, color=MUTED)
    add_text(slide, f"{number:02d} / 10", SLIDE_W - RIGHT_M - 1.0, 7.04, 1.0, 0.24, size=9, color=MUTED, bold=True, align=PP_ALIGN.RIGHT)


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

add_pill(s1, "PFE27-P-3532  ·  SOUTENANCE BLANCHE ECE", LEFT_M, 0.65, 3.65, 0.34, bg=CARD, fg=CYAN, size=10)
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
    ("15 pièges", "Liste claire des astuces les plus fréquentes", BLUE),
    ("7 / 7 critères OK", "Mesures techniques validées sur 15 textes d'examen", GREEN),
    ("Prochaine étape", "Tests utilisateurs réels avant la soutenance finale", AMBER),
]
sy = py + 2.05
for val, desc, col in hero_stats:
    add_rect(s1, px + 0.32, sy, pw - 0.64, 1.05, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.06)
    add_text(s1, val, px + 0.52, sy + 0.14, pw - 1.04, 0.42, size=20, color=col, bold=True)
    add_text(s1, desc, px + 0.52, sy + 0.58, pw - 1.04, 0.32, size=12, color=SOFT)
    sy += 1.22

add_footer(s1, 1)


# ==============================================================================
# SLIDE 2 - PROBLÉMATIQUE & BESOIN
# ==============================================================================
s2 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s2)
add_header(s2, "Problématique & besoin", "Comment vérifier un post choc en 2 secondes sans être expert ?", "02")

add_rect(s2, LEFT_M, 1.62, CONTENT_W, 1.10, SURFACE, border_color=LINE, border_pt=1, rounded=True, radius=0.05)
add_circle_badge(s2, "L", LEFT_M + 0.25, 1.87, 0.60, bg=BLUE, fg=NAVY, size=20)
add_text(s2, "BESOIN IDENTIFIÉ : LUCAS, 20 ANS — ÉTUDIANT", LEFT_M + 1.05, 1.78, 9.8, 0.28, size=11, color=CYAN, bold=True)
add_text(
    s2,
    "Chaque jour, il voit passer des chiffres chocs et des discours tranchés sur les réseaux sociaux, mais n'a ni le temps ni la méthode pour les vérifier.",
    LEFT_M + 1.05,
    2.08,
    10.4,
    0.55,
    size=14,
    color=WHITE,
)

steps = [
    ("1", "Le problème", "Un post viral mélange souvent des faits vrais et des exagérations.",
     ["Chiffres sortis de leur contexte", "Ton alarmiste qui pousse à réagir vite", "Pièges cachés dans la façon d'écrire"], BLUE),
    ("2", "L'impasse actuelle", "Aujourd'hui, les outils existants ne règlent pas le problème.",
     ["Chercher soi-même prend 30 à 45 minutes", "Les IA classiques donnent parfois leur avis", "Ou inventent des chiffres faux"], RED),
    ("3", "Notre réponse", "Un outil qui décortique le texte sans juger l'auteur.",
     ["5 blocs simples à lire", "Pièges cités mot pour mot", "Vrais chiffres officiels + question ouverte"], GREEN),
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
# SLIDE 3 - LA SOLUTION EN 5 BLOCS
# ==============================================================================
s3 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s3)
add_header(s3, "Notre solution", "Une réponse structurée en 5 blocs faciles à lire", "03")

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
    add_rect(s3, bx, 1.68, bw, 4.05, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.05)
    add_rect(s3, bx, 1.68, bw, 0.08, col)
    add_pill(s3, f"BLOC {num}", bx + 0.20, 1.94, 0.98, 0.28, bg=SURFACE, fg=col, size=9)
    add_text(s3, title, bx + 0.20, 2.36, bw - 0.40, 0.50, size=17, color=WHITE, bold=True)
    add_text(s3, q, bx + 0.20, 2.92, bw - 0.40, 0.50, size=13, color=col, bold=True)
    add_rect(s3, bx + 0.20, 3.52, bw - 0.40, 0.015, LINE)
    add_text(s3, desc, bx + 0.20, 3.70, bw - 0.40, 1.85, size=12, color=SOFT)

add_rect(s3, LEFT_M, 5.98, CONTENT_W, 0.72, SURFACE, border_color=BLUE, border_pt=1, rounded=True, radius=0.08)
add_text(
    s3,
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

add_footer(s3, 3)


# ==============================================================================
# SLIDE 4 - DÉMO LIVE DU MVP + LIMITES
# ==============================================================================
s4 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s4)
add_header(s4, "Démonstration en direct", "Démo du MVP : ce qui fonctionne et ses limites actuelles", "04")

lx, lw = LEFT_M, 5.10
add_rect(s4, lx, 1.68, lw, 4.95, SURFACE, border_color=CYAN, border_pt=1.2, rounded=True, radius=0.04)
add_pill(s4, "SCÉNARIO MONTRE EN DIRECT (WEB)", lx + 0.28, 1.92, 2.85, 0.30, bg=CARD, fg=CYAN, size=9)
add_text(
    s4,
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
add_rect(s4, lx + 0.28, 4.35, lw - 0.56, 0.015, LINE)
add_text(s4, "CE QUE LA DÉMO MONTRE EN DIRECT", lx + 0.28, 4.52, lw - 0.56, 0.26, size=10, color=GREEN, bold=True)
add_bullets(
    s4,
    [
        "Piège trouvé : Faux choix (« Soit ... soit ... »)",
        "Vrai chiffre injecté : 25 % annoncé → 7,54 % réel",
        "Question ouverte neutre + sauvegarde automatique",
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
add_rect(s4, rx, 1.68, rw, 2.35, CARD, border_color=GREEN, border_pt=1, rounded=True, radius=0.05)
add_pill(s4, "CE QUI FONCTIONNE BIEN", rx + 0.24, 1.88, 2.25, 0.28, bg=SURFACE, fg=GREEN, size=9)
add_bullets(
    s4,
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

add_rect(s4, rx, 4.25, rw, 2.38, CARD, border_color=AMBER, border_pt=1, rounded=True, radius=0.05)
add_pill(s4, "LIMITES ACTUELLES DU MVP", rx + 0.24, 4.45, 2.45, 0.28, bg=SURFACE, fg=AMBER, size=9)
add_bullets(
    s4,
    [
        "Limité à 15 pièges : les textes très implicites ou ironiques sont plus difficiles",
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

add_footer(s4, 4)


# ==============================================================================
# SLIDE 5 - POURQUOI CES CHOIX ? (ARCHITECTURE SIMPLE)
# ==============================================================================
s5 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s5)
add_header(s5, "Nos choix techniques", "Pourquoi nous avons conçu le système comme ça", "05")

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
    add_rect(s5, nx, 1.95, nw, 2.15, CARD, border_color=col, border_pt=1.2, rounded=True, radius=0.05)
    add_circle_badge(s5, num, nx + 0.20, 2.15, 0.36, bg=col, fg=NAVY, size=12)
    add_text(s5, title, nx + 0.20, 2.64, nw - 0.40, 0.34, size=15, color=WHITE, bold=True)
    add_text(s5, desc, nx + 0.20, 3.04, nw - 0.40, 0.90, size=12, color=SOFT)
    if i < 4:
        add_arrow_right(s5, nx + nw + 0.08, 2.88, 0.24, 0.28, color=LINE)

add_text(s5, "POURQUOI CES 3 CHOIX SONT IMPORTANTS", LEFT_M, 4.46, CONTENT_W, 0.26, size=11, color=MUTED, bold=True)
support = [
    ("Séparer l'IA et les chiffres", "Une IA peut inventer une statistique. Les chiffres viennent donc d'un module officiel à part.", GREEN),
    ("Imposer une liste de 15 pièges", "Sans liste fermée, l'IA invente des noms flous. Les codes F001–F015 rendent la mesure fiable.", PURPLE),
    ("Prévoir un mode secours local", "Si l'API distante coupe pendant une démo ou un test, un moteur local prend le relais.", BLUE),
]
sw = 3.74
sgap = 0.305
for i, (title, desc, col) in enumerate(support):
    sx = LEFT_M + i * (sw + sgap)
    add_card(s5, sx, 4.82, sw, 1.75, title, desc, accent=col, title_size=15, body_size=12)

add_footer(s5, 5)


# ==============================================================================
# SLIDE 6 - PROTOCOLE DES TESTS TECHNIQUES (PORTFOLIO)
# ==============================================================================
s6 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s6)
add_header(s6, "Validation technique", "Protocole des essais déjà réalisés et preuves dans le portfolio", "06")

proto_cards = [
    ("OBJECTIF & CONDITIONS", "Vérifier automatiquement la fiabilité",
     [
         "Objectif : mesurer le format, les citations, la justesse des chiffres et la neutralité",
         "Conditions : 45 textes d'actualité en français sur 10 thèmes",
         "Séparation stricte : 30 textes de réglage / 15 textes d'examen",
     ], BLUE),
    ("CRITÈRES DÉFINIS À L'AVANCE", "7 seuils Go / No-Go fixés avant l'essai",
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
    add_rect(s6, cx, 1.68, sw, 3.85, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.05)
    add_pill(s6, tag, cx + 0.22, 1.92, sw - 0.44, 0.28, bg=SURFACE, fg=col, size=9)
    add_text(s6, title, cx + 0.22, 2.34, sw - 0.44, 0.52, size=16, color=WHITE, bold=True)
    add_rect(s6, cx + 0.22, 2.94, sw - 0.44, 0.015, LINE)
    add_bullets(s6, pts, cx + 0.22, 3.14, sw - 0.44, 2.25, size=12, color=SOFT, bullet_color=col, space_after=10)

add_rect(s6, LEFT_M, 5.76, CONTENT_W, 0.88, SURFACE, border_color=AMBER, border_pt=1, rounded=True, radius=0.06)
add_text(
    s6,
    "Note de transparence : ces essais mesurent le comportement technique de notre pipeline (mode local inclus). Ils ne remplacent pas les tests avec de vrais utilisateurs.",
    LEFT_M + 0.28,
    5.76,
    CONTENT_W - 0.56,
    0.88,
    size=13,
    color=AMBER,
    bold=True,
    anchor=MSO_ANCHOR.MIDDLE,
)

add_footer(s6, 6)


# ==============================================================================
# SLIDE 7 - RÉSULTATS : ATTENDU VS OBSERVÉ, ÉCHECS & LIMITES
# ==============================================================================
s7 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s7)
add_header(s7, "Analyse des résultats", "Ce que nous attendions vs ce que nous avons observé", "07")

lx, lw = LEFT_M, 7.15
add_rect(s7, lx, 1.65, lw, 5.00, SURFACE, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
add_text(s7, "MESURES SUR LE JEU D'EXAMEN (15 TEXTES) & NEUTRALITÉ", lx + 0.26, 1.84, lw - 0.52, 0.26, size=11, color=CYAN, bold=True)

gates = [
    ("1 · Réponse 5 blocs (attendu ≥ 95 %)", "100,0 %", 1.00, GREEN),
    ("2 · Citations exactes (attendu ≥ 90 %)", "100,0 %", 1.00, GREEN),
    ("2b · Piège F001–F015 (86,7 % sur dev → test)", "100,0 %", 1.00, GREEN),
    ("3 · Vrais chiffres (attendu ≥ 90 %)", "100,0 %", 1.00, GREEN),
    ("4 · Neutralité tuteur (attendu ≥ 95 %)", "100,0 %", 1.00, GREEN),
    ("5 · Temps P95 (mode local, attendu < 8 s)", "118,7 ms", 0.98, TEAL),
    ("6 · Sauvegarde SQLite (attendu = 100 %)", "100,0 %", 1.00, GREEN),
]

gy = 2.24
bar_x = lx + 3.65
bar_max_w = 1.95
for label, val, ratio, col in gates:
    add_text(s7, label, lx + 0.26, gy + 0.06, 3.30, 0.30, size=12, color=WHITE, bold=True)
    add_rect(s7, bar_x, gy + 0.14, bar_max_w, 0.16, CARD_ALT, rounded=True, radius=0.4)
    add_rect(s7, bar_x, gy + 0.14, bar_max_w * ratio, 0.16, col, rounded=True, radius=0.4)
    add_text(s7, val, bar_x + bar_max_w + 0.12, gy + 0.06, 0.88, 0.30, size=12, color=col, bold=True, align=PP_ALIGN.RIGHT)
    add_pill(s7, "OK", lx + lw - 0.64, gy + 0.08, 0.42, 0.26, bg=CARD, fg=GREEN, size=9)
    gy += 0.61

rx = lx + lw + 0.30
rw = SLIDE_W - RIGHT_M - rx

add_rect(s7, rx, 1.65, rw, 2.45, CARD, border_color=AMBER, border_pt=1.2, rounded=True, radius=0.05)
add_pill(s7, "ÉCHECS & ÉCARTS OBSERVÉS", rx + 0.24, 1.86, 2.35, 0.28, bg=SURFACE, fg=AMBER, size=9)
add_bullets(
    s7,
    [
        "Sur les 30 textes de réglage (dev), le repérage F001–F015 a chuté à 86,7 % (4 échecs, ex. DEV-18)",
        "Cause : formulations nouvelles non prévues dans nos mots-clés",
        "Neutralité : 100 % de symétrie sur 6 paires (écart de ton 7,8 pts)",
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

add_rect(s7, rx, 4.30, rw, 2.35, CARD, border_color=RED, border_pt=1.2, rounded=True, radius=0.05)
add_pill(s7, "LIMITES DE CES MESURES", rx + 0.24, 4.50, 2.25, 0.28, bg=SURFACE, fg=RED, size=9)
add_bullets(
    s7,
    [
        "La vitesse de 118,7 ms est mesurée en mode local (une API distante prend 1 à 2 s)",
        "45 textes restent un petit échantillon écrit par l'équipe",
        "Les vrais retours humains manquent encore",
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

add_footer(s7, 7)


# ==============================================================================
# SLIDE 8 - TESTS UTILISATEURS : PROTOCOLE À RÉALISER
# ==============================================================================
s8 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s8)
add_header(s8, "Tests utilisateurs (à faire)", "Protocole prévu avec de vraies personnes avant la soutenance finale", "08")

add_rect(s8, LEFT_M, 1.60, CONTENT_W, 0.58, SURFACE, border_color=AMBER, border_pt=1.2, rounded=True, radius=0.08)
add_text(
    s8,
    "STATUT HONNÊTE : tests utilisateurs non encore réalisés — aucune donnée simulée n'est présentée.",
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
    ("02", "PARTICIPANTS & SCÉNARIO", "6 à 8 étudiants (18–25 ans) extérieurs à l'équipe. Session de 10 min : lire 2 posts (un sans outil, un avec l'outil), répondre à 3 questions courtes.", PURPLE),
    ("03", "CRITÈRES DE SUCCÈS", "• ≥ 80 % trouvent le piège principal en moins de 2 minutes\n• Note de clarté des 5 blocs ≥ 4 / 5\n• Perception de neutralité ≥ 4 / 5", GREEN),
    ("04", "CALENDRIER RÉALISTE", "• Semaine 1 : recrutement et grille d'observation\n• Semaine 2 : passage des 6 à 8 tests + notes/captures\n• Semaine 3 : bilan ajouté au portfolio pour la finale", CYAN),
]
for idx, (num, title, body, col) in enumerate(proto_boxes):
    col_i = idx % 2
    row_i = idx // 2
    gx = LEFT_M + col_i * (gw + ggap)
    gy = 2.38 + row_i * 2.22
    add_rect(s8, gx, gy, gw, 2.02, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_circle_badge(s8, num, gx + 0.24, gy + 0.22, 0.40, bg=col, fg=NAVY, size=12)
    add_text(s8, title, gx + 0.78, gy + 0.26, gw - 1.00, 0.34, size=15, color=WHITE, bold=True)
    add_text(s8, body, gx + 0.24, gy + 0.76, gw - 0.48, 1.15, size=13, color=SOFT)

add_footer(s8, 8)


# ==============================================================================
# SLIDE 9 - RETOUR RÉFLEXIF
# ==============================================================================
s9 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s9)
add_header(s9, "Retour réflexif", "Ce que nous avons appris et ce que nous ferions différemment", "09")

cols = [
    ("CE QUE NOUS AVONS APPRIS", "Leçons du projet", GREEN, "✔", [
        "Il ne faut jamais laisser une IA inventer ou réciter des chiffres : les sources officielles doivent être séparées.",
        "Une liste fermée de 15 pièges évite les réponses floues et permet de mesurer si l'outil progresse.",
        "Garder 15 textes secrets pour l'examen final nous a évité de tricher sur nos propres scores.",
        "Un design trop complexe ne sert à rien si les blocs ne sont pas lisibles en 3 secondes.",
    ]),
    ("CE QUE NOUS FERIONS DIFFÉREMMENT", "Avec le recul", AMBER, "↻", [
        "Tester le prototype auprès de vrais étudiants dès le début, avant de peaufiner la technique.",
        "Faire annoter les 45 textes par plusieurs personnes externes pour éviter nos propres biais.",
        "Préparer dès le premier jour un dossier de preuves clair pour le portfolio.",
        "Concentrer nos efforts sur 2 ou 3 cas d'usage très simples avant d'élargir le catalogue.",
    ]),
]
for i, (tag, title, col, bchar, pts) in enumerate(cols):
    cx = LEFT_M + i * (gw + ggap)
    add_rect(s9, cx, 1.68, gw, 4.95, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_pill(s9, tag, cx + 0.28, 1.92, 2.75, 0.28, bg=SURFACE, fg=col, size=9)
    add_text(s9, title, cx + 0.28, 2.34, gw - 0.56, 0.40, size=20, color=WHITE, bold=True)
    add_rect(s9, cx + 0.28, 2.84, gw - 0.56, 0.015, LINE)
    add_bullets(s9, pts, cx + 0.28, 3.06, gw - 0.56, 3.35, size=13, color=SOFT, bullet_char=bchar, bullet_color=col, space_after=14)

add_footer(s9, 9)


# ==============================================================================
# SLIDE 10 - CONCLUSION
# ==============================================================================
s10 = prs.slides.add_slide(BLANK_LAYOUT)
set_background(s10)
add_header(s10, "Conclusion", "Un MVP évalué techniquement, prêt pour les tests terrain", "10")

cols_end = [
    ("DÉJÀ PROUVÉ AUJOURD'HUI", "Bilan technique", GREEN, "✔", [
        "Prototype web fonctionnel présenté en démo directe",
        "15 pièges clairs avec citations exactes du texte",
        "Vérification chiffrée reliée à des sources officielles",
        "7 / 7 critères techniques validés sur les 15 textes d'examen",
        "Neutralité vérifiée sur 6 paires d'opinions opposées",
    ]),
    ("AVANT LA SOUTENANCE FINALE", "Plan d'action", BLUE, "→", [
        "Mener les 6 à 8 tests utilisateurs avec de vrais étudiants",
        "Recueillir leurs retours réels et ajuster l'interface",
        "Mesurer le temps réel avec l'API Gemma 2 en ligne",
        "Enrichir le portfolio avec les comptes-rendus des essais",
        "Préparer l'analyse finale des retours utilisateurs",
    ]),
]
for i, (tag, title, col, bchar, pts) in enumerate(cols_end):
    cx = LEFT_M + i * (gw + ggap)
    add_rect(s10, cx, 1.68, gw, 4.10, CARD, border_color=LINE, border_pt=1, rounded=True, radius=0.04)
    add_pill(s10, tag, cx + 0.28, 1.92, 2.55, 0.28, bg=SURFACE, fg=col, size=9)
    add_text(s10, title, cx + 0.28, 2.32, gw - 0.56, 0.40, size=20, color=WHITE, bold=True)
    add_rect(s10, cx + 0.28, 2.82, gw - 0.56, 0.015, LINE)
    add_bullets(s10, pts, cx + 0.28, 3.04, gw - 0.56, 2.55, size=14, color=SOFT, bullet_char=bchar, bullet_color=col, space_after=11)

add_rect(s10, LEFT_M, 6.02, CONTENT_W, 0.68, SURFACE, border_color=CYAN, border_pt=1.2, rounded=True, radius=0.08)
add_text(
    s10,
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

add_footer(s10, 10)

try:
    prs.save(OUTPUT)
    print(f"Presentation generee avec succes : {OUTPUT}")
except PermissionError:
    fallback_output = ROOT / "soutenance_finale_assistant_esprit_critique_v2.pptx"
    prs.save(fallback_output)
    print(f"Fichier principal verrouille (ouvert dans PowerPoint). Version generee : {fallback_output}")

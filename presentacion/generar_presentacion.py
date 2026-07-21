from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


OUT = "Presentacion_SQL_Injection.pptx"

W = 13.333
H = 7.5

BG = RGBColor(11, 16, 32)
PANEL = RGBColor(20, 28, 49)
PANEL_2 = RGBColor(26, 37, 63)
WHITE = RGBColor(245, 248, 252)
MUTED = RGBColor(166, 181, 204)
CYAN = RGBColor(40, 193, 255)
ORANGE = RGBColor(255, 184, 77)
RED = RGBColor(255, 107, 107)
GREEN = RGBColor(87, 210, 156)
PURPLE = RGBColor(157, 125, 255)
LINE = RGBColor(55, 70, 101)


def rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return RGBColor.from_string(hex_color)


def set_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG
    # Decorative grid-like accents, kept as native shapes for compatibility.
    for x in (0.35, 12.95):
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(0.35), Inches(0.03), Inches(6.8))
        line.fill.solid()
        line.fill.fore_color.rgb = LINE
        line.line.fill.background()


def add_text(slide, text, x, y, w, h, size=18, color=WHITE, bold=False,
             font="Arial", align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
             margin=0.06, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return box


def add_rich_text(slide, runs, x, y, w, h, size=18, color=WHITE, font="Arial", margin=0.08):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    p = tf.paragraphs[0]
    for item in runs:
        run = p.add_run()
        run.text = item[0]
        run.font.name = item[3] if len(item) > 3 else font
        run.font.size = Pt(item[1] if len(item) > 1 else size)
        run.font.bold = item[2] if len(item) > 2 else False
        run.font.color.rgb = item[4] if len(item) > 4 else color
    return box


def rect(slide, x, y, w, h, fill, radius=True, line_color=None, line_width=1):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line_color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_width)
    return shape


def line(slide, x1, y1, x2, y2, color=LINE, width=1.5, dash=None):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = color
    shape.line.width = Pt(width)
    if dash:
        shape.line.dash_style = dash
    return shape


def pill(slide, text, x, y, w, color=CYAN, text_color=BG):
    rect(slide, x, y, w, 0.34, color, radius=True)
    add_text(slide, text, x, y + 0.01, w, 0.28, size=10, color=text_color, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def title(slide, eyebrow, heading, subheading=None):
    add_text(slide, eyebrow.upper(), 0.65, 0.45, 3.2, 0.28, size=10, color=CYAN, bold=True)
    add_text(slide, heading, 0.65, 0.78, 12.0, 0.65, size=28, color=WHITE, bold=True)
    if subheading:
        add_text(slide, subheading, 0.67, 1.49, 11.7, 0.42, size=13, color=MUTED)


def footer(slide, number):
    line(slide, 0.65, 7.05, 12.65, 7.05, LINE, 0.8)
    add_text(slide, "SEGURIDAD DE APLICACIONES  /  DEMO EDUCATIVA", 0.65, 7.12, 5.8, 0.18, size=8, color=MUTED, bold=True)
    add_text(slide, f"{number:02d}", 12.1, 7.1, 0.55, 0.22, size=9, color=CYAN, bold=True, align=PP_ALIGN.RIGHT)


def code_box(slide, code, x, y, w, h, accent=CYAN, label=None, code_size=12):
    rect(slide, x, y, w, h, PANEL, radius=True, line_color=LINE, line_width=1)
    rect(slide, x, y, 0.07, h, accent, radius=False)
    if label:
        add_text(slide, label.upper(), x + 0.25, y + 0.15, w - 0.5, 0.22, size=9, color=accent, bold=True)
        code_y = y + 0.48
        code_h = h - 0.58
    else:
        code_y = y + 0.16
        code_h = h - 0.25
    add_text(slide, code, x + 0.25, code_y, w - 0.45, code_h, size=code_size, color=WHITE, font="Courier New", margin=0.02)


def bullet(slide, text, x, y, w, color=WHITE, dot=CYAN, size=15, h=0.48):
    rect(slide, x, y + 0.09, 0.12, 0.12, dot, radius=True)
    add_text(slide, text, x + 0.25, y, w - 0.25, h, size=size, color=color)


def add_number(slide, number, x, y, color=CYAN):
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(0.36), Inches(0.36))
    circle.fill.solid()
    circle.fill.fore_color.rgb = color
    circle.line.fill.background()
    add_text(slide, str(number), x, y + 0.01, 0.36, 0.31, size=11, color=BG, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def build():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    blank = prs.slide_layouts[6]

    # 1. Cover
    slide = prs.slides.add_slide(blank)
    set_bg(slide)
    rect(slide, 0.65, 0.7, 0.16, 1.25, CYAN, radius=False)
    add_text(slide, "PRESENTACIÓN BREVE", 1.05, 0.78, 3.2, 0.3, size=11, color=CYAN, bold=True)
    add_text(slide, "SQL\nInjection", 1.0, 1.2, 7.0, 1.65, size=40, color=WHITE, bold=True)
    add_text(slide, "Cómo funciona, cómo demostrarlo\ny cómo prevenirlo", 1.05, 3.08, 6.0, 0.82, size=21, color=MUTED)
    pill(slide, "DEMO CONTROLADA · ENTORNO LOCAL", 1.05, 4.35, 3.05, ORANGE, BG)
    add_text(slide, "Aseguramiento de la calidad / Seguridad de aplicaciones", 1.05, 6.35, 6.4, 0.3, size=11, color=MUTED)
    # Abstract database / query visual
    rect(slide, 8.55, 1.15, 3.35, 4.55, PANEL, radius=True, line_color=LINE)
    for yy in (1.62, 2.7, 3.78, 4.86):
        line(slide, 9.02, yy, 11.4, yy, LINE, 1)
    for yy, color in ((1.45, CYAN), (2.53, ORANGE), (3.61, RED), (4.69, GREEN)):
        rect(slide, 9.15, yy, 1.92, 0.42, color, radius=True)
        add_text(slide, "input → query", 9.15, yy + 0.04, 1.92, 0.28, size=10, color=BG, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "API", 11.35, 2.44, 0.45, 0.25, size=10, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "DB", 11.35, 3.52, 0.45, 0.25, size=10, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)
    footer(slide, 1)

    # 2. Concept
    slide = prs.slides.add_slide(blank)
    set_bg(slide)
    title(slide, "01 / Concepto", "La idea en 20 segundos", "Una aplicación toma datos del usuario y los usa para consultar una base de datos.")
    cards = [
        ("01", "Entrada", "El formulario recibe\nusuario y contraseña.", CYAN),
        ("02", "Consulta", "La API construye\nuna sentencia SQL.", ORANGE),
        ("03", "Resultado", "La base de datos\nresponde a la API.", GREEN),
    ]
    x_positions = (0.8, 4.6, 8.4)
    for (num, head, body, color), x in zip(cards, x_positions):
        rect(slide, x, 2.35, 3.1, 2.35, PANEL, radius=True, line_color=LINE)
        add_text(slide, num, x + 0.27, 2.66, 0.45, 0.25, size=12, color=color, bold=True)
        add_text(slide, head, x + 0.27, 3.03, 2.45, 0.35, size=20, color=WHITE, bold=True)
        add_text(slide, body, x + 0.27, 3.65, 2.52, 0.65, size=14, color=MUTED)
    line(slide, 3.95, 3.52, 4.45, 3.52, CYAN, 2)
    line(slide, 7.75, 3.52, 8.25, 3.52, ORANGE, 2)
    rect(slide, 0.8, 5.25, 10.7, 0.77, RGBColor(49, 36, 41), radius=True, line_color=RED)
    add_rich_text(slide, [("Vulnerabilidad: ", 14, True, "Arial", RED), ("la entrada del usuario se interpreta como parte del código SQL.", 14, False, "Arial", WHITE)], 1.08, 5.43, 10.1, 0.32)
    footer(slide, 2)

    # 3. Vulnerable query
    slide = prs.slides.add_slide(blank)
    set_bg(slide)
    title(slide, "02 / El error", "Mezclar código y datos", "El problema aparece cuando se concatena texto recibido desde el formulario.")
    code_box(slide, "query = \"SELECT * FROM usuarios\"\n        + \" WHERE usuario='\" + user\n        + \"' AND password='\" + pwd + \"'\"", 0.8, 2.2, 5.65, 2.45, RED, "Código vulnerable", 12)
    code_box(slide, "SELECT * FROM usuarios\nWHERE usuario='ana'\n  AND password='secreto'", 6.9, 2.2, 5.55, 2.45, CYAN, "Consulta esperada", 13)
    add_text(slide, "El servidor no distingue entre una instrucción y un dato.", 0.88, 5.15, 11.0, 0.35, size=17, color=WHITE, bold=True)
    bullet(slide, "Confiar en la concatenación abre la puerta a alterar la lógica de la consulta.", 0.9, 5.72, 11.0, color=MUTED, dot=RED, size=14, h=0.38)
    footer(slide, 3)

    # 4. Controlled demo
    slide = prs.slides.add_slide(blank)
    set_bg(slide)
    title(slide, "03 / Demostración", "Una prueba controlada", "Veremos qué se escribe, qué recibe el servidor y por qué cambia la lógica de la consulta.")
    # Form mockup
    rect(slide, 0.8, 2.1, 4.15, 3.55, PANEL, radius=True, line_color=LINE)
    add_text(slide, "LOGIN · LABORATORIO", 1.12, 2.42, 3.35, 0.25, size=10, color=CYAN, bold=True)
    add_text(slide, "Usuario", 1.12, 2.92, 3.3, 0.2, size=11, color=MUTED)
    rect(slide, 1.1, 3.18, 3.55, 0.5, PANEL_2, radius=True, line_color=LINE)
    add_text(slide, "admin' OR '1'='1' -- ", 1.28, 3.3, 3.2, 0.23, size=12, color=ORANGE, font="Courier New")
    add_text(slide, "Contraseña", 1.12, 3.95, 3.3, 0.2, size=11, color=MUTED)
    rect(slide, 1.1, 4.2, 3.55, 0.5, PANEL_2, radius=True, line_color=LINE)
    add_text(slide, "cualquier texto", 1.28, 4.32, 3.2, 0.23, size=13, color=MUTED, font="Courier New")
    rect(slide, 1.1, 4.98, 3.55, 0.46, CYAN, radius=True)
    add_text(slide, "Enviar", 1.1, 5.08, 3.55, 0.22, size=12, color=BG, bold=True, align=PP_ALIGN.CENTER)
    # Server interpretation panel
    rect(slide, 5.55, 2.1, 6.9, 3.55, PANEL, radius=True, line_color=LINE)
    add_text(slide, "CONSULTA QUE RECIBE EL SERVIDOR", 5.9, 2.42, 4.9, 0.25, size=10, color=ORANGE, bold=True)
    code_box(slide, "SELECT * FROM usuarios\nWHERE usuario='admin' OR '1'='1' -- '\n  AND password='cualquier texto'", 5.9, 2.78, 5.95, 1.22, ORANGE, "Consulta resultante", 9)
    bullet(slide, "La comilla cierra el valor original de usuario.", 5.9, 4.15, 5.95, dot=ORANGE, size=11, h=0.28)
    bullet(slide, "OR '1'='1' agrega una condición verdadera.", 5.9, 4.48, 5.95, dot=ORANGE, size=11, h=0.28)
    bullet(slide, "-- convierte el resto de la línea en comentario.", 5.9, 4.81, 5.95, dot=ORANGE, size=11, h=0.28)
    rect(slide, 5.9, 5.13, 5.95, 0.4, RGBColor(37, 61, 61), radius=True, line_color=GREEN)
    add_rich_text(slide, [("Resultado: ", 11, True, "Arial", GREEN), ("la contraseña queda fuera de la evaluación.", 11, True, "Arial", WHITE)], 6.08, 5.24, 5.6, 0.2)
    add_text(slide, "Solo realizar esta prueba en un entorno propio y autorizado.", 0.85, 6.15, 9.0, 0.3, size=12, color=ORANGE, italic=True)
    footer(slide, 4)

    # 5. Impact
    slide = prs.slides.add_slide(blank)
    set_bg(slide)
    title(slide, "04 / Impacto", "¿Qué puede ocurrir?", "El alcance depende de los permisos de la cuenta que usa la aplicación.")
    impact = [
        ("01", "Bypass de login", "Entrar sin credenciales válidas.", RED),
        ("02", "Exposición de datos", "Leer registros que no correspondían.", ORANGE),
        ("03", "Alteración", "Modificar o eliminar si existen permisos.", PURPLE),
    ]
    for (num, head, body, color), y in zip(impact, (2.2, 3.42, 4.64)):
        add_number(slide, num, 0.95, y + 0.1, color)
        add_text(slide, head, 1.55, y, 2.95, 0.32, size=18, color=WHITE, bold=True)
        add_text(slide, body, 4.65, y, 5.8, 0.32, size=14, color=MUTED)
        line(slide, 0.95, y + 0.68, 11.9, y + 0.68, LINE, 0.8)
    rect(slide, 10.35, 2.15, 1.95, 3.15, PANEL, radius=True, line_color=LINE)
    add_text(slide, "PRINCIPIO", 10.65, 2.52, 1.35, 0.22, size=9, color=CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "mínimo\nprivilegio", 10.58, 3.02, 1.5, 0.8, size=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, "La aplicación no debería tener más permisos de los necesarios.", 10.6, 4.22, 1.45, 0.65, size=11, color=MUTED, align=PP_ALIGN.CENTER)
    footer(slide, 5)

    # 6. Prevention
    slide = prs.slides.add_slide(blank)
    set_bg(slide)
    title(slide, "05 / Defensa", "La solución: parametrizar", "Los valores se envían separados de la instrucción SQL.")
    code_box(slide, "query = (\"SELECT * FROM usuarios\"\n         \" WHERE usuario=?\"\n         \" AND password=?\")\ndb.execute(query, (user, pwd))", 0.8, 2.15, 6.0, 2.75, GREEN, "Consulta parametrizada", 12)
    rect(slide, 7.25, 2.15, 5.1, 2.75, PANEL, radius=True, line_color=LINE)
    add_text(slide, "Qué cambia", 7.62, 2.5, 2.4, 0.3, size=17, color=GREEN, bold=True)
    bullet(slide, "El SQL conserva su estructura.", 7.62, 3.05, 4.25, dot=GREEN, size=13, h=0.3)
    bullet(slide, "La entrada se trata como dato.", 7.62, 3.55, 4.25, dot=GREEN, size=13, h=0.3)
    bullet(slide, "El payload deja de cambiar la lógica.", 7.62, 4.05, 4.25, dot=GREEN, size=13, h=0.3)
    rect(slide, 0.8, 5.4, 11.55, 0.65, RGBColor(28, 49, 52), radius=True, line_color=GREEN)
    add_text(slide, "Regla de oro: nunca concatenar entrada del usuario dentro de una consulta SQL.", 1.08, 5.59, 10.9, 0.25, size=15, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    footer(slide, 6)

    # 7. Demo flow
    slide = prs.slides.add_slide(blank)
    set_bg(slide)
    title(slide, "06 / Guion", "Flujo para exponerlo rápido", "Una secuencia de cinco pasos permite mostrar el problema y la corrección sin perder tiempo.")
    steps = [
        ("1", "Login normal", "Falla con datos válidos no registrados.", CYAN),
        ("2", "Prueba local", "Se introduce el ejemplo controlado.", ORANGE),
        ("3", "Observación", "La app vulnerable concede acceso.", RED),
        ("4", "Corrección", "Se cambia a consulta parametrizada.", GREEN),
        ("5", "Repetición", "La entrada vuelve a ser solo un dato.", PURPLE),
    ]
    for i, (num, head, body, color) in enumerate(steps):
        x = 0.8 + (i % 3) * 4.0
        y = 2.3 + (i // 3) * 1.65
        rect(slide, x, y, 3.35, 1.18, PANEL, radius=True, line_color=LINE)
        add_number(slide, num, x + 0.25, y + 0.25, color)
        add_text(slide, head, x + 0.78, y + 0.2, 2.25, 0.25, size=15, color=WHITE, bold=True)
        add_text(slide, body, x + 0.78, y + 0.58, 2.25, 0.42, size=11, color=MUTED)
    rect(slide, 0.8, 5.75, 11.35, 0.55, RGBColor(37, 42, 68), radius=True, line_color=PURPLE)
    add_text(slide, "Cierre: el mismo formulario, la misma entrada, pero una consulta segura.", 1.1, 5.91, 10.75, 0.2, size=14, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    footer(slide, 7)

    # 8. Takeaway / references
    slide = prs.slides.add_slide(blank)
    set_bg(slide)
    title(slide, "07 / Cierre", "La idea clave", "SQL Injection no se evita ocultando el formulario: se evita separando código y datos.")
    rect(slide, 0.8, 2.1, 7.4, 2.45, CYAN, radius=True)
    add_text(slide, "Entrada del usuario ≠ código SQL", 1.2, 2.72, 6.55, 0.75, size=27, color=BG, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, "Parametrizar + mínimo privilegio + pruebas", 1.2, 3.7, 6.55, 0.3, size=14, color=BG, bold=True, align=PP_ALIGN.CENTER)
    rect(slide, 8.65, 2.1, 3.65, 2.45, PANEL, radius=True, line_color=LINE)
    add_text(slide, "PARA RECORDAR", 9.02, 2.45, 2.9, 0.25, size=10, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)
    bullet(slide, "La vulnerabilidad está en la concatenación.", 9.0, 3.02, 2.85, dot=ORANGE, size=12, h=0.4)
    bullet(slide, "La defensa principal son los parámetros.", 9.0, 3.62, 2.85, dot=GREEN, size=12, h=0.4)
    add_text(slide, "Preguntas", 0.8, 5.35, 2.4, 0.45, size=25, color=WHITE, bold=True)
    add_text(slide, "Referencias: OWASP Top 10 A03:2021 Injection · OWASP SQL Injection Prevention Cheat Sheet", 0.82, 6.12, 11.6, 0.3, size=10, color=MUTED)
    footer(slide, 8)

    prs.core_properties.title = "SQL Injection: demostración y prevención"
    prs.core_properties.subject = "Presentación breve de seguridad de aplicaciones"
    prs.core_properties.author = "Equipo de exposición"
    prs.core_properties.keywords = "SQL Injection, seguridad, API, parametrización, OWASP"
    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()

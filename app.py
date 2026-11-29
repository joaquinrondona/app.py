import random
from datetime import date, timedelta

import streamlit as st
from tinydb import TinyDB, Query

st.set_page_config(page_title="DigiBalance", layout="centered")

db = TinyDB("digibalance_web.json")
usuarios = db.table("usuarios")
evaluaciones = db.table("evaluaciones")
retos = db.table("retos")
Q = Query()

PUNTOS_RETO = 10
PUNTOS_POR_NIVEL = 50

SVG = {
    "movil": '<rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/>',
    "objetivo": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "chip": '<rect x="4" y="4" width="16" height="16" rx="2" ry="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/>',
    "libro": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    "estrella": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "rayo": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "premio": '<circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/>',
    "subida": '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>',
    "check": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "bandera": '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/>',
}

ICONOS = {
    "Redes sociales": "movil",
    "Concentración": "objetivo",
    "Uso responsable de IA": "chip",
    "Uso académico": "libro",
}


def icono(nombre, tam=18):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tam}" height="{tam}" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round">{SVG[nombre]}</svg>'
    )


PREGUNTAS = [
    {
        "texto": "¿Cuánto tiempo al día usas redes sociales?",
        "area": "Redes sociales",
        "opciones": [
            ("Menos de 1 hora", 100),
            ("Entre 1 y 3 horas", 70),
            ("Entre 3 y 5 horas", 35),
            ("Más de 5 horas", 0),
        ],
    },
    {
        "texto": "¿Revisas redes sociales mientras estudias?",
        "area": "Concentración",
        "opciones": [
            ("Nunca", 100),
            ("A veces", 65),
            ("Casi siempre", 30),
            ("Siempre", 0),
        ],
    },
    {
        "texto": "¿Usas IA para que te haga las tareas completas?",
        "area": "Uso responsable de IA",
        "opciones": [
            ("Nunca, la uso solo para dudas o ideas", 100),
            ("A veces la uso para partes de la tarea", 60),
            ("Casi siempre", 25),
            ("Siempre", 0),
        ],
    },
    {
        "texto": "¿Compruebas que la información de internet sea confiable?",
        "area": "Uso académico",
        "opciones": [
            ("Siempre, comparo varias fuentes", 100),
            ("A veces", 60),
            ("Casi nunca", 25),
            ("Nunca", 0),
        ],
    },
    {
        "texto": "¿Te cuesta dejar el celular cuando quieres?",
        "area": "Redes sociales",
        "opciones": [
            ("No me cuesta", 100),
            ("Un poco", 65),
            ("Bastante", 30),
            ("Muchísimo", 0),
        ],
    },
    {
        "texto": "¿Usas dispositivos cuando deberías estar estudiando?",
        "area": "Concentración",
        "opciones": [
            ("Nunca", 100),
            ("A veces", 65),
            ("Casi siempre", 30),
            ("Siempre", 0),
        ],
    },
]

RETOS = {
    "Concentración": [
        "Estudia 30 minutos sin revisar redes sociales",
        "Deja el celular en otra habitación mientras haces una tarea",
        "Activa el modo No molestar durante tu hora de estudio",
    ],
    "Uso académico": [
        "Contrasta un dato de tu tarea con 2 fuentes distintas",
        "Resume con tus propias palabras lo que estudiaste hoy",
        "Anota la fuente de cada dato que uses en un trabajo",
    ],
    "Redes sociales": [
        "Pasa 1 hora sin abrir redes sociales",
        "Desactiva las notificaciones de una app por hoy",
        "Ponle un límite de tiempo diario a tu red más usada",
    ],
    "Uso responsable de IA": [
        "Haz una tarea tú solo y usa la IA solo para revisarla",
        "Escribe tu propia respuesta antes de preguntarle a la IA",
        "Pídele a la IA una explicación, no la respuesta final",
    ],
}


# ---------- Lógica ----------
def nivel(indice):
    if indice < 40:
        return "Necesita mejorar"
    if indice < 70:
        return "En desarrollo"
    if indice < 90:
        return "Responsable"
    return "Excelente"


def mensaje(indice):
    if indice < 40:
        return "Tienes mucho por ganar. Empieza con un reto pequeño hoy."
    if indice < 70:
        return "Vas por buen camino. Con unos retos más subes de nivel."
    if indice < 90:
        return "Tus hábitos son sólidos. Pule los detalles que te faltan."
    return "Excelente equilibrio digital. Sigue así."


def calcular_resultados(puntajes):
    por_area = {}
    for area, puntaje in puntajes:
        por_area.setdefault(area, []).append(puntaje)
    areas = {a: round(sum(p) / len(p)) for a, p in por_area.items()}
    indice = round(sum(p for _, p in puntajes) / len(puntajes))
    return indice, areas


def obtener_usuario(nombre):
    user = usuarios.get(Q.nombre == nombre)
    if user is None:
        usuarios.insert({"nombre": nombre, "puntos": 0, "racha": 0, "ultimo_dia": None})
        user = usuarios.get(Q.nombre == nombre)
    return user


def asignar_retos(nombre, areas):
    retos.remove((Q.nombre == nombre) & (Q.estado == "pendiente"))
    mas_debiles = sorted(areas, key=areas.get)[:2]
    for area in mas_debiles:
        for texto in random.sample(RETOS[area], 2):
            retos.insert({
                "nombre": nombre,
                "area": area,
                "texto": texto,
                "puntos": PUNTOS_RETO,
                "estado": "pendiente",
            })
    return mas_debiles


def completar_reto(nombre, reto):
    hoy = date.today()
    retos.update(
        {"estado": "completado", "fecha": hoy.isoformat()},
        doc_ids=[reto.doc_id],
    )
    user = obtener_usuario(nombre)
    if user["ultimo_dia"] == hoy.isoformat():
        racha = user["racha"]
    elif user["ultimo_dia"] == (hoy - timedelta(days=1)).isoformat():
        racha = user["racha"] + 1
    else:
        racha = 1
    usuarios.update(
        {
            "puntos": user["puntos"] + reto["puntos"],
            "racha": racha,
            "ultimo_dia": hoy.isoformat(),
        },
        doc_ids=[user.doc_id],
    )


# ---------- Diseño ----------
def color_puntaje(p):
    if p >= 70:
        return "#2FD0C0"  # turquesa
    if p >= 40:
        return "#F5B83D"  # ámbar
    return "#FF6B81"  # coral


ESTILO = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stMarkdown, .stMarkdown p, label, button, input, h1, h2, h3 { font-family: 'Plus Jakarta Sans', sans-serif; }
.stApp { background: #050507; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { max-width: 680px; padding-top: 1.5rem; padding-bottom: 4rem; }
h2, h3 { color: #F5F6FA; font-weight: 800; letter-spacing: -0.02em; }
.hero { display: flex; align-items: center; gap: 16px; background: #111117; border: 1px solid #23232D; border-radius: 24px; padding: 20px 22px; margin-bottom: 1rem; }
.logo { flex: none; width: 64px; height: 64px; border-radius: 18px; background: linear-gradient(135deg, #4C74FF 0%, #2FD0C0 100%); display: flex; align-items: center; justify-content: center; font-family: 'Courier New', monospace; font-weight: 700; font-size: 1.7rem; color: #0B0F1A; }
.hero h1 { color: #F5F6FA; margin: 0; padding: 0; font-size: 1.9rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1; }
.hero p { color: #9AA0B4; margin: 6px 0 0 0; font-size: .98rem; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 1rem 0; }
.stat { background: #111117; border: 1px solid #23232D; border-radius: 999px; padding: 6px 14px; font-weight: 700; font-size: .9rem; color: #F5F6FA; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; background: #111117; padding: 5px; border-radius: 14px; border: 1px solid #23232D; }
.stTabs [data-baseweb="tab"] { border-radius: 10px; padding: 8px 14px; height: auto; font-weight: 600; color: #9AA0B4; }
.stTabs [aria-selected="true"] { background: #1F1F2A; color: #FFFFFF; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
[data-testid="stBaseButton-primary"], button[kind="primary"] { background: linear-gradient(135deg, #4C74FF 0%, #2FD0C0 100%) !important; border: none !important; border-radius: 14px; padding: .75rem 1rem; }
[data-testid="stBaseButton-primary"] p, button[kind="primary"] p { color: #0B0F1A; font-weight: 800; }
[data-testid="stBaseButton-primary"]:hover, button[kind="primary"]:hover { filter: brightness(1.08); }
[data-testid="stBaseButton-secondary"], button[kind="secondary"] { background: #111117 !important; border: 1.5px solid #2A2A36 !important; border-radius: 16px; padding: .85rem 1rem; }
[data-testid="stBaseButton-secondary"] p, button[kind="secondary"] p { color: #F5F6FA; font-weight: 600; font-size: 1rem; }
[data-testid="stBaseButton-secondary"]:hover, button[kind="secondary"]:hover { border-color: #4C74FF !important; background: #171724 !important; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 18px; border: 1px solid #23232D; background: #111117; }
[data-testid="stMetric"] { background: #111117; border: 1px solid #23232D; border-radius: 16px; padding: 14px 16px; }
[data-baseweb="input"] { border-radius: 12px; background: #111117; border: 1px solid #2A2A36; }
[data-baseweb="input"] input { color: #F5F6FA; }
.chip { display: inline-flex; align-items: center; gap: 6px; background: rgba(76,116,255,.16); color: #8FA8FF; padding: 4px 12px; border-radius: 999px; font-size: .85rem; font-weight: 700; }
.chip svg { flex: none; }
.qlabel { font-size: .85rem; color: #9AA0B4; font-weight: 600; }
.qprog { height: 8px; background: #23232D; border-radius: 999px; overflow: hidden; margin: 6px 0 16px 0; }
.qprog > div { height: 100%; background: linear-gradient(90deg, #4C74FF, #2FD0C0); border-radius: 999px; }
.qtexto { font-size: 1.45rem; font-weight: 800; color: #F5F6FA; letter-spacing: -0.02em; line-height: 1.25; margin: 12px 0 18px 0; }
.intro { background: #111117; border: 1px solid #23232D; border-radius: 22px; padding: 22px; margin-bottom: 14px; }
.intro b { color: #F5F6FA; font-size: 1.15rem; }
.intro p { color: #9AA0B4; margin: 8px 0 0 0; }
.res-hero { background: linear-gradient(135deg, #4C74FF 0%, #2FD0C0 100%); border-radius: 28px; padding: 28px 22px; text-align: center; margin: 6px 0 14px 0; }
.anillo { position: relative; width: 170px; height: 170px; margin: 0 auto; }
.anillo-arco { position: absolute; inset: 0; border-radius: 50%; -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 18px), #000 calc(100% - 17px)); mask: radial-gradient(farthest-side, transparent calc(100% - 18px), #000 calc(100% - 17px)); }
.anillo-centro { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.anillo-centro .num { font-size: 3.2rem; font-weight: 800; line-height: 1; color: #0B0F1A; }
.anillo-centro .de { font-size: .85rem; color: rgba(11,15,26,.75); font-weight: 600; }
.res-nivel { display: inline-block; background: #0B0F1A; color: #FFFFFF; padding: 6px 16px; border-radius: 999px; font-weight: 800; margin-top: 18px; }
.res-msg { color: #0B0F1A; margin: 12px 0 0 0; font-size: 1rem; font-weight: 600; }
.fila { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
.etq { padding: 6px 12px; border-radius: 999px; font-size: .85rem; font-weight: 700; }
.etq-ok { background: rgba(47,208,192,.15); color: #2FD0C0; }
.etq-mal { background: rgba(255,107,129,.15); color: #FF6B81; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px; }
.acard { background: #111117; border: 1px solid #23232D; border-radius: 20px; padding: 16px; }
.aicon { color: #8FA8FF; }
.aname { font-weight: 700; color: #F5F6FA; font-size: .92rem; margin: 8px 0 2px 0; }
.ascore { font-size: 1.8rem; font-weight: 800; line-height: 1.1; margin-bottom: 10px; }
.ascore span { font-size: .8rem; color: #9AA0B4; font-weight: 600; }
.barra-fondo { height: 10px; background: #23232D; border-radius: 999px; overflow: hidden; }
.barra-relleno { height: 100%; border-radius: 999px; }
.reto-texto { font-size: 1.05rem; color: #F5F6FA; margin: 10px 0 6px 0; font-weight: 500; }
.nivel-card { background: #111117; border: 1px solid #23232D; border-radius: 20px; padding: 18px; margin-bottom: 14px; }
.nivel-top { display: flex; justify-content: space-between; font-weight: 800; color: #F5F6FA; margin-bottom: 10px; }
.nivel-sub { font-size: .85rem; color: #9AA0B4; margin-top: 8px; }
.insig-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 14px; }
.insig { background: #111117; border: 1px solid #23232D; border-radius: 18px; padding: 16px 8px; text-align: center; }
.insig .ico { color: #2FD0C0; display: flex; justify-content: center; }
.insig.off { opacity: .35; }
.insig.off .ico { color: #9AA0B4; }
.insig .nom { font-size: .78rem; font-weight: 700; color: #F5F6FA; margin-top: 8px; line-height: 1.2; }
</style>"""
st.markdown(ESTILO, unsafe_allow_html=True)


def anillo(indice):
    return (
        '<div class="anillo">'
        f'<div class="anillo-arco" style="background: conic-gradient(#0B0F1A {indice * 3.6}deg, rgba(11,15,26,.2) 0deg);"></div>'
        f'<div class="anillo-centro"><span class="num">{indice}</span>'
        '<span class="de">de 100</span></div></div>'
    )


def render_resultado(indice, areas):
    fuerte = max(areas, key=areas.get)
    debil = min(areas, key=areas.get)
    hero = (
        '<div class="res-hero">'
        + anillo(indice)
        + f'<div class="res-nivel">{nivel(indice)}</div>'
        + f'<p class="res-msg">{mensaje(indice)}</p></div>'
    )
    etiquetas = ""
    if fuerte != debil:
        etiquetas = (
            '<div class="fila">'
            f'<span class="etq etq-ok">Punto fuerte: {fuerte}</span>'
            f'<span class="etq etq-mal">A mejorar: {debil}</span></div>'
        )
    tarjetas = "".join(
        f'<div class="acard"><div class="aicon">{icono(ICONOS[a], 24)}</div>'
        f'<div class="aname">{a}</div>'
        f'<div class="ascore" style="color:{color_puntaje(p)};">{p}<span>/100</span></div>'
        f'<div class="barra-fondo"><div class="barra-relleno" '
        f'style="width:{p}%; background:{color_puntaje(p)};"></div></div></div>'
        for a, p in areas.items()
    )
    st.markdown(hero + etiquetas + f'<div class="grid">{tarjetas}</div>', unsafe_allow_html=True)


def terminar_evaluacion():
    indice, areas = calcular_resultados(st.session_state["q_resp"])
    evaluaciones.insert({
        "nombre": nombre,
        "fecha": date.today().isoformat(),
        "indice": indice,
        "areas": areas,
    })
    st.session_state["aviso"] = asignar_retos(nombre, areas)
    st.session_state["fase"] = "inicio"
    st.session_state["q_idx"] = 0
    st.session_state["q_resp"] = []


def pantalla_quiz():
    i = st.session_state["q_idx"]
    total = len(PREGUNTAS)
    p = PREGUNTAS[i]
    st.markdown(
        f'<div class="qlabel">Pregunta {i + 1} de {total}</div>'
        f'<div class="qprog"><div style="width:{i / total * 100}%;"></div></div>'
        f'<span class="chip">{icono(ICONOS[p["area"]])} {p["area"]}</span>'
        f'<div class="qtexto">{p["texto"]}</div>',
        unsafe_allow_html=True,
    )
    for j, (texto, puntaje) in enumerate(p["opciones"]):
        if st.button(texto, key=f"op_{i}_{j}", use_container_width=True):
            st.session_state["q_resp"].append((p["area"], puntaje))
            if i + 1 < total:
                st.session_state["q_idx"] = i + 1
            else:
                terminar_evaluacion()
            st.rerun()
    if i > 0:
        if st.button("Volver", key=f"volver_{i}"):
            st.session_state["q_resp"].pop()
            st.session_state["q_idx"] = i - 1
            st.rerun()


for clave, valor in {"fase": "inicio", "q_idx": 0, "q_resp": []}.items():
    st.session_state.setdefault(clave, valor)

# ---------- Interfaz ----------
st.markdown(
    '<div class="hero"><div class="logo">DB</div><div><h1>DigiBalance</h1>'
    "<p>Mide tus hábitos digitales y mejóralos con retos cortos.</p></div></div>",
    unsafe_allow_html=True,
)

nombre = st.text_input("¿Cómo te llamas?", placeholder="Escribe tu nombre").strip()
if not nombre:
    st.info("Escribe tu nombre para empezar.")
    st.stop()

user = obtener_usuario(nombre)
niv = user["puntos"] // PUNTOS_POR_NIVEL + 1
st.markdown(
    f'<div class="chips"><span class="stat">{user["puntos"]} puntos</span>'
    f'<span class="stat">Racha: {user["racha"]} día(s)</span>'
    f'<span class="stat">Nivel {niv}</span></div>',
    unsafe_allow_html=True,
)

tab_eval, tab_retos, tab_progreso = st.tabs(["Evaluación", "Retos", "Progreso"])

# --- Evaluación ---
with tab_eval:
    if st.session_state["fase"] == "quiz":
        pantalla_quiz()
    else:
        previas = evaluaciones.search(Q.nombre == nombre)
        if st.session_state.get("aviso"):
            st.success(
                f"Tus áreas más débiles son {' y '.join(st.session_state['aviso'])}. "
                "Ya tienes 4 retos nuevos en la pestaña Retos."
            )
        if previas:
            ultima = previas[-1]
            st.subheader("Tu último resultado")
            render_resultado(ultima["indice"], ultima["areas"])
            texto_boton = "Repetir la evaluación"
        else:
            st.markdown(
                '<div class="intro"><b>Evaluación de 6 preguntas</b>'
                "<p>Te toma menos de un minuto. Al terminar recibes tu índice de 0 a 100 "
                "y 4 retos para mejorar tus áreas más débiles.</p></div>",
                unsafe_allow_html=True,
            )
            texto_boton = "Empezar evaluación"
        if st.button(texto_boton, type="primary", use_container_width=True, key="empezar"):
            st.session_state["fase"] = "quiz"
            st.session_state["q_idx"] = 0
            st.session_state["q_resp"] = []
            st.session_state["aviso"] = None
            st.rerun()

# --- Retos ---
with tab_retos:
    pendientes = retos.search((Q.nombre == nombre) & (Q.estado == "pendiente"))
    if not pendientes:
        st.info(
            "Aún no tienes retos. Haz la evaluación y te asignamos 4 "
            "según tus áreas más débiles."
        )
    else:
        st.subheader("Tus retos")
        for r in pendientes:
            with st.container(border=True):
                st.markdown(
                    f'<span class="chip">{icono(ICONOS[r["area"]])} {r["area"]}</span>',
                    unsafe_allow_html=True,
                )
                st.markdown(f'<p class="reto-texto">{r["texto"]}</p>', unsafe_allow_html=True)
                if st.button(
                    f"Lo hice (+{r['puntos']} pts)",
                    key=f"reto_{r.doc_id}",
                    type="primary",
                    use_container_width=True,
                ):
                    completar_reto(nombre, r)
                    st.toast(f"Reto completado: +{r['puntos']} puntos")
                    st.rerun()

# --- Progreso ---
with tab_progreso:
    user = obtener_usuario(nombre)
    historial = [e["indice"] for e in evaluaciones.search(Q.nombre == nombre)]
    completados = len(retos.search((Q.nombre == nombre) & (Q.estado == "completado")))
    niv = user["puntos"] // PUNTOS_POR_NIVEL + 1
    xp = user["puntos"] % PUNTOS_POR_NIVEL

    st.markdown(
        f'<div class="nivel-card"><div class="nivel-top"><span>Nivel {niv}</span>'
        f'<span>{xp}/{PUNTOS_POR_NIVEL} pts</span></div>'
        f'<div class="barra-fondo"><div class="barra-relleno" '
        f'style="width:{xp / PUNTOS_POR_NIVEL * 100}%; '
        f'background: linear-gradient(90deg, #4C74FF, #2FD0C0);"></div></div>'
        f'<div class="nivel-sub">Cada reto suma {PUNTOS_RETO} puntos. '
        f'Cada {PUNTOS_POR_NIVEL} puntos subes de nivel.</div></div>',
        unsafe_allow_html=True,
    )

    if historial:
        c1, c2 = st.columns(2)
        c1.metric("Puntuación inicial", historial[0])
        c2.metric("Puntuación actual", historial[-1], historial[-1] - historial[0])
        if len(historial) > 1:
            st.write("Evolución: " + " → ".join(str(h) for h in historial))
            st.line_chart(historial, color="#2FD0C0")
    else:
        st.info("Aún no has hecho ninguna evaluación.")

    st.metric("Retos completados", completados)

    st.subheader("Insignias")
    mejor = max(historial) if historial else 0
    mejoro = len(historial) > 1 and historial[-1] > historial[0]
    insignias = [
        ("bandera", "Primera evaluación", len(historial) >= 1),
        ("check", "Primer reto", completados >= 1),
        ("rayo", "Racha de 3 días", user["racha"] >= 3),
        ("premio", "5 retos completados", completados >= 5),
        ("estrella", "Índice de 70 o más", mejor >= 70),
        ("subida", "Mejoraste tu índice", mejoro),
    ]
    html = "".join(
        f'<div class="insig{"" if ok else " off"}"><div class="ico">{icono(ic, 28)}</div>'
        f'<div class="nom">{nom}</div></div>'
        for ic, nom, ok in insignias
    )
    st.markdown(f'<div class="insig-grid">{html}</div>', unsafe_allow_html=True)

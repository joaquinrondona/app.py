import random
from datetime import date, timedelta

import streamlit as st
from tinydb import TinyDB, Query

st.set_page_config(page_title="DigiBalance", page_icon="📱", layout="centered")

db = TinyDB("digibalance_web.json")
usuarios = db.table("usuarios")
evaluaciones = db.table("evaluaciones")
retos = db.table("retos")
Q = Query()

PUNTOS_RETO = 10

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
        return "#17B39A"  # turquesa-verde
    if p >= 40:
        return "#E8A317"  # ámbar
    return "#E5556A"  # coral


ESTILO = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stMarkdown, .stMarkdown p, label, button, input, h1, h2, h3 { font-family: 'Plus Jakarta Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { max-width: 680px; padding-top: 1.5rem; padding-bottom: 4rem; }
h2, h3 { color: #14213D; font-weight: 800; letter-spacing: -0.02em; }
.hero { display: flex; align-items: center; gap: 16px; background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 24px; padding: 20px 22px; margin-bottom: 1.2rem; }
.logo { flex: none; width: 64px; height: 64px; border-radius: 18px; background: linear-gradient(135deg, #3F66F2 0%, #2FC8B9 100%); display: flex; align-items: center; justify-content: center; font-family: 'Courier New', monospace; font-weight: 700; font-size: 1.7rem; color: #14213D; }
.hero h1 { color: #14213D; margin: 0; padding: 0; font-size: 1.9rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1; }
.hero p { color: #5B6B85; margin: 6px 0 0 0; font-size: .98rem; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; background: #E3EEF3; padding: 5px; border-radius: 14px; }
.stTabs [data-baseweb="tab"] { border-radius: 10px; padding: 8px 14px; height: auto; font-weight: 600; color: #5B6B85; }
.stTabs [aria-selected="true"] { background: #FFFFFF; color: #3F66F2; box-shadow: 0 1px 4px rgba(20,33,61,.12); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stButton > button, .stFormSubmitButton > button { background: linear-gradient(135deg, #3F66F2 0%, #2FC8B9 100%); border: none; border-radius: 12px; padding: .65rem 1rem; }
.stButton > button p, .stFormSubmitButton > button p { color: #FFFFFF; font-weight: 700; }
.stButton > button:hover, .stFormSubmitButton > button:hover { filter: brightness(.93); }
[data-testid="stForm"] { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 20px; padding: 20px; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 18px; border: 1px solid #DCE8F0; background: #FFFFFF; }
[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 16px; padding: 14px 16px; }
[data-baseweb="input"] { border-radius: 12px; }
.stRadio > label p { font-weight: 700; color: #14213D; font-size: 1.02rem; }
.resultado { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 24px; padding: 26px 22px; margin: 10px 0 14px 0; }
.anillo { width: 170px; height: 170px; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto; }
.anillo-centro { width: 134px; height: 134px; border-radius: 50%; background: #FFFFFF; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.anillo-centro .num { font-size: 3rem; font-weight: 800; line-height: 1; color: #14213D; }
.anillo-centro .de { font-size: .8rem; color: #5B6B85; }
.nivel { width: fit-content; margin: 14px auto 22px auto; padding: 6px 16px; border-radius: 999px; font-weight: 700; font-size: .95rem; }
.barra { margin-bottom: 14px; }
.barra-top { display: flex; justify-content: space-between; font-size: .95rem; color: #14213D; margin-bottom: 6px; font-weight: 600; }
.barra-fondo { height: 10px; background: #E3EEF3; border-radius: 999px; overflow: hidden; }
.barra-relleno { height: 100%; border-radius: 999px; }
.chip { display: inline-block; background: #E4ECFF; color: #3F66F2; padding: 4px 12px; border-radius: 999px; font-size: .85rem; font-weight: 700; }
.reto-texto { font-size: 1.05rem; color: #14213D; margin: 10px 0 6px 0; font-weight: 500; }
</style>"""
st.markdown(ESTILO, unsafe_allow_html=True)


def anillo(indice):
    c = color_puntaje(indice)
    return (
        f'<div class="anillo" style="background: conic-gradient({c} {indice * 3.6}deg, #E3EEF3 0deg);">'
        f'<div class="anillo-centro"><span class="num">{indice}</span>'
        f'<span class="de">de 100</span></div></div>'
    )


def barra(area, puntaje):
    c = color_puntaje(puntaje)
    return (
        f'<div class="barra"><div class="barra-top"><span>{area}</span><b>{puntaje}</b></div>'
        f'<div class="barra-fondo"><div class="barra-relleno" '
        f'style="width:{puntaje}%; background:{c};"></div></div></div>'
    )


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
tab_eval, tab_retos, tab_progreso = st.tabs(["Evaluación", "Retos", "Progreso"])

# --- Evaluación ---
with tab_eval:
    with st.form("form_evaluacion"):
        elecciones = []
        for i, p in enumerate(PREGUNTAS):
            textos = [t for t, _ in p["opciones"]]
            elec = st.radio(p["texto"], textos, index=None, key=f"pregunta_{i}")
            elecciones.append((p["area"], elec, dict(p["opciones"])))
        enviado = st.form_submit_button("Calcular mi índice", use_container_width=True)

    if enviado:
        if any(elec is None for _, elec, _ in elecciones):
            st.warning("Responde todas las preguntas para calcular tu índice.")
        else:
            puntajes = [(area, mapa[elec]) for area, elec, mapa in elecciones]
            indice, areas = calcular_resultados(puntajes)
            evaluaciones.insert({
                "nombre": nombre,
                "fecha": date.today().isoformat(),
                "indice": indice,
                "areas": areas,
            })
            debiles = asignar_retos(nombre, areas)
            st.session_state["ultimo"] = (nombre, indice, areas, debiles)

    ultimo = st.session_state.get("ultimo")
    if ultimo and ultimo[0] == nombre:
        _, indice, areas, debiles = ultimo
        c = color_puntaje(indice)
        st.subheader("Tu resultado")
        st.markdown(
            '<div class="resultado">'
            + anillo(indice)
            + f'<div class="nivel" style="background:{c}22; color:{c};">{nivel(indice)}</div>'
            + "".join(barra(a, p) for a, p in areas.items())
            + "</div>",
            unsafe_allow_html=True,
        )
        st.caption("100 es el hábito más responsable.")
        st.success(
            f"Tus áreas más débiles son {' y '.join(debiles)}. "
            "Ya tienes 4 retos nuevos en la pestaña Retos."
        )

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
                st.markdown(f'<span class="chip">{r["area"]}</span>', unsafe_allow_html=True)
                st.markdown(f'<p class="reto-texto">{r["texto"]}</p>', unsafe_allow_html=True)
                if st.button(f"Lo hice (+{r['puntos']} pts)", key=f"reto_{r.doc_id}"):
                    completar_reto(nombre, r)
                    st.toast(f"¡Reto completado! +{r['puntos']} puntos", icon="🎉")
                    st.rerun()

# --- Progreso ---
with tab_progreso:
    user = obtener_usuario(nombre)
    historial = [e["indice"] for e in evaluaciones.search(Q.nombre == nombre)]
    completados = len(retos.search((Q.nombre == nombre) & (Q.estado == "completado")))

    if historial:
        c1, c2 = st.columns(2)
        c1.metric("Puntuación inicial", historial[0])
        c2.metric("Puntuación actual", historial[-1], historial[-1] - historial[0])
        if len(historial) > 1:
            st.write("Evolución: " + " → ".join(str(h) for h in historial))
            st.line_chart(historial, color="#3F66F2")
    else:
        st.info("Aún no has hecho ninguna evaluación.")

    c3, c4, c5 = st.columns(3)
    c3.metric("Retos completados", completados)
    c4.metric("Puntos", user["puntos"])
    c5.metric("Días seguidos", user["racha"])

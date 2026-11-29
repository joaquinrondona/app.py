gimport random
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
PUNTOS_POR_NIVEL = 50

ICONOS = {
    "Redes sociales": "📱",
    "Concentración": "🎯",
    "Uso responsable de IA": "🤖",
    "Uso académico": "📚",
}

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
.hero { display: flex; align-items: center; gap: 16px; background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 24px; padding: 20px 22px; margin-bottom: 1rem; }
.logo { flex: none; width: 64px; height: 64px; border-radius: 18px; background: linear-gradient(135deg, #3F66F2 0%, #2FC8B9 100%); display: flex; align-items: center; justify-content: center; font-family: 'Courier New', monospace; font-weight: 700; font-size: 1.7rem; color: #14213D; }
.hero h1 { color: #14213D; margin: 0; padding: 0; font-size: 1.9rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1; }
.hero p { color: #5B6B85; margin: 6px 0 0 0; font-size: .98rem; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 1rem 0; }
.stat { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 999px; padding: 6px 14px; font-weight: 700; font-size: .9rem; color: #14213D; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; background: #E3EEF3; padding: 5px; border-radius: 14px; }
.stTabs [data-baseweb="tab"] { border-radius: 10px; padding: 8px 14px; height: auto; font-weight: 600; color: #5B6B85; }
.stTabs [aria-selected="true"] { background: #FFFFFF; color: #3F66F2; box-shadow: 0 1px 4px rgba(20,33,61,.12); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
[data-testid="stBaseButton-primary"], button[kind="primary"] { background: linear-gradient(135deg, #3F66F2 0%, #2FC8B9 100%) !important; border: none !important; border-radius: 14px; padding: .75rem 1rem; }
[data-testid="stBaseButton-primary"] p, button[kind="primary"] p { color: #FFFFFF; font-weight: 700; }
[data-testid="stBaseButton-primary"]:hover, button[kind="primary"]:hover { filter: brightness(.93); }
[data-testid="stBaseButton-secondary"], button[kind="secondary"] { background: #FFFFFF !important; border: 1.5px solid #DCE8F0 !important; border-radius: 16px; padding: .85rem 1rem; }
[data-testid="stBaseButton-secondary"] p, button[kind="secondary"] p { color: #14213D; font-weight: 600; font-size: 1rem; }
[data-testid="stBaseButton-secondary"]:hover, button[kind="secondary"]:hover { border-color: #3F66F2 !important; background: #F3F7FF !important; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 18px; border: 1px solid #DCE8F0; background: #FFFFFF; }
[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 16px; padding: 14px 16px; }
[data-baseweb="input"] { border-radius: 12px; }
.chip { display: inline-block; background: #E4ECFF; color: #3F66F2; padding: 4px 12px; border-radius: 999px; font-size: .85rem; font-weight: 700; }
.qlabel { font-size: .85rem; color: #5B6B85; font-weight: 600; }
.qprog { height: 8px; background: #E3EEF3; border-radius: 999px; overflow: hidden; margin: 6px 0 16px 0; }
.qprog > div { height: 100%; background: linear-gradient(90deg, #3F66F2, #2FC8B9); border-radius: 999px; }
.qtexto { font-size: 1.45rem; font-weight: 800; color: #14213D; letter-spacing: -0.02em; line-height: 1.25; margin: 12px 0 18px 0; }
.intro { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 22px; padding: 22px; margin-bottom: 14px; }
.intro b { color: #14213D; font-size: 1.15rem; }
.intro p { color: #5B6B85; margin: 8px 0 0 0; }
.res-hero { background: linear-gradient(135deg, #3F66F2 0%, #2FC8B9 100%); border-radius: 28px; padding: 28px 22px; text-align: center; margin: 6px 0 14px 0; }
.anillo { position: relative; width: 170px; height: 170px; margin: 0 auto; }
.anillo-arco { position: absolute; inset: 0; border-radius: 50%; -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 18px), #000 calc(100% - 17px)); mask: radial-gradient(farthest-side, transparent calc(100% - 18px), #000 calc(100% - 17px)); }
.anillo-centro { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.anillo-centro .num { font-size: 3.2rem; font-weight: 800; line-height: 1; color: #0B0F1A; }
.anillo-centro .de { font-size: .85rem; color: rgba(11,15,26,.75); font-weight: 600; }
.res-nivel { display: inline-block; background: #0B0F1A; color: #FFFFFF; padding: 6px 16px; border-radius: 999px; font-weight: 800; margin-top: 18px; }
.res-msg { color: #0B0F1A; margin: 12px 0 0 0; font-size: 1rem; font-weight: 600; }
.res-nivel { display: inline-block; background: #FFFFFF; color: #14213D; padding: 6px 16px; border-radius: 999px; font-weight: 800; margin-top: 18px; }
.res-msg { color: #FFFFFF; margin: 12px 0 0 0; font-size: 1rem; font-weight: 500; }
.fila { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
.etq { padding: 6px 12px; border-radius: 999px; font-size: .85rem; font-weight: 700; }
.etq-ok { background: #DDF6F1; color: #0E8A75; }
.etq-mal { background: #FFE6EA; color: #C03550; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px; }
.acard { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 20px; padding: 16px; }
.aicon { font-size: 1.5rem; }
.aname { font-weight: 700; color: #14213D; font-size: .92rem; margin: 6px 0 2px 0; }
.ascore { font-size: 1.8rem; font-weight: 800; line-height: 1.1; margin-bottom: 10px; }
.ascore span { font-size: .8rem; color: #5B6B85; font-weight: 600; }
.barra-fondo { height: 10px; background: #E3EEF3; border-radius: 999px; overflow: hidden; }
.barra-relleno { height: 100%; border-radius: 999px; }
.reto-texto { font-size: 1.05rem; color: #14213D; margin: 10px 0 6px 0; font-weight: 500; }
.nivel-card { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 20px; padding: 18px; margin-bottom: 14px; }
.nivel-top { display: flex; justify-content: space-between; font-weight: 800; color: #14213D; margin-bottom: 10px; }
.nivel-sub { font-size: .85rem; color: #5B6B85; margin-top: 8px; }
.insig-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 14px; }
.insig { background: #FFFFFF; border: 1px solid #DCE8F0; border-radius: 18px; padding: 14px 8px; text-align: center; }
.insig.off { opacity: .4; filter: grayscale(1); }
.insig .ico { font-size: 1.8rem; }
.insig .nom { font-size: .78rem; font-weight: 700; color: #14213D; margin-top: 6px; line-height: 1.2; }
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
        f'<div class="acard"><div class="aicon">{ICONOS[a]}</div>'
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
        f'<span class="chip">{ICONOS[p["area"]]} {p["area"]}</span>'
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
    f'<div class="chips"><span class="stat">⭐ {user["puntos"]} pts</span>'
    f'<span class="stat">🔥 {user["racha"]} día(s)</span>'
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
                    f'<span class="chip">{ICONOS[r["area"]]} {r["area"]}</span>',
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
                    st.toast(f"¡Reto completado! +{r['puntos']} puntos", icon="🎉")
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
        f'background: linear-gradient(90deg, #3F66F2, #2FC8B9);"></div></div>'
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
            st.line_chart(historial, color="#3F66F2")
    else:
        st.info("Aún no has hecho ninguna evaluación.")

    st.metric("Retos completados", completados)

    st.subheader("Insignias")
    mejor = max(historial) if historial else 0
    mejoro = len(historial) > 1 and historial[-1] > historial[0]
    insignias = [
        ("🚀", "Primera evaluación", len(historial) >= 1),
        ("🎯", "Primer reto", completados >= 1),
        ("🔥", "Racha de 3 días", user["racha"] >= 3),
        ("🏅", "5 retos completados", completados >= 5),
        ("🌟", "Índice de 70 o más", mejor >= 70),
        ("📈", "Mejoraste tu índice", mejoro),
    ]
    html = "".join(
        f'<div class="insig{"" if ok else " off"}"><div class="ico">{ico}</div>'
        f'<div class="nom">{nom}</div></div>'
        for ico, nom, ok in insignias
    )
    st.markdown(f'<div class="insig-grid">{html}</div>', unsafe_allow_html=True)

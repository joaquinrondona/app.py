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


# ---------- Interfaz ----------
st.title("📱 DigiBalance")
st.caption("Evalúa tus hábitos digitales y mejora con retos.")

nombre = st.text_input("¿Cómo te llamas?", placeholder="Escribe tu nombre").strip()
if not nombre:
    st.info("Escribe tu nombre para empezar.")
    st.stop()

user = obtener_usuario(nombre)
tab_eval, tab_retos, tab_progreso = st.tabs(["📝 Evaluación", "🎯 Retos", "📈 Progreso"])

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
        st.divider()
        st.subheader("Tu Índice de Uso Digital Responsable")
        st.metric("Índice general", f"{indice}/100", nivel(indice))
        for area, puntaje in areas.items():
            st.write(f"**{area}**: {puntaje}/100")
            st.progress(int(puntaje))
        st.success(
            f"Tus áreas más débiles son {' y '.join(debiles)}. "
            "Ve a la pestaña Retos: ya tienes 4 retos nuevos."
        )

# --- Retos ---
with tab_retos:
    pendientes = retos.search((Q.nombre == nombre) & (Q.estado == "pendiente"))
    if not pendientes:
        st.info("No tienes retos pendientes. Haz una evaluación para recibir retos.")
    else:
        st.subheader("Tus retos")
        for r in pendientes:
            with st.container(border=True):
                st.write(f"**{r['area']}**")
                st.write(r["texto"])
                if st.button(f"Completado (+{r['puntos']} pts)", key=f"reto_{r.doc_id}"):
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
            st.line_chart(historial)
    else:
        st.info("Aún no has hecho ninguna evaluación.")

    c3, c4, c5 = st.columns(3)
    c3.metric("Retos completados", completados)
    c4.metric("Puntos", user["puntos"])
    c5.metric("Días seguidos", user["racha"])

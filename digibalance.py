import random
from datetime import date, timedelta
from tinydb import TinyDB, Query

db = TinyDB("digibalance.json")
usuarios = db.table("usuario")
evaluaciones = db.table("evaluaciones")
retos = db.table("retos")
Reto = Query()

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


def pedir_opcion(maximo, minimo=1, mensaje="Tu respuesta: "):
    while True:
        eleccion = input(mensaje)
        if eleccion.isdigit() and minimo <= int(eleccion) <= maximo:
            return int(eleccion)
        print(f"Escribe un número entre {minimo} y {maximo}.")


def preguntar(pregunta):
    print("\n" + pregunta["texto"])
    for i, (texto, _) in enumerate(pregunta["opciones"], start=1):
        print(f"  {i}. {texto}")
    eleccion = pedir_opcion(len(pregunta["opciones"]))
    return pregunta["opciones"][eleccion - 1][1]


def calcular_resultados(respuestas):
    por_area = {}
    for area, puntaje in respuestas:
        por_area.setdefault(area, []).append(puntaje)
    areas = {a: round(sum(p) / len(p)) for a, p in por_area.items()}
    indice = round(sum(p for _, p in respuestas) / len(respuestas))
    return indice, areas


def nivel(indice):
    if indice < 40:
        return "Necesita mejorar"
    if indice < 70:
        return "En desarrollo"
    if indice < 90:
        return "Responsable"
    return "Excelente"


def mostrar_resultados(indice, areas):
    print("\n===== TU ÍNDICE DE USO DIGITAL RESPONSABLE =====")
    print(f"Índice general: {indice}/100  ->  {nivel(indice)}\n")
    for area, puntaje in areas.items():
        barra = "█" * (puntaje // 10) + "░" * (10 - puntaje // 10)
        print(f"{area:<24} {barra} {puntaje}/100")


def obtener_usuario():
    if not usuarios.all():
        nombre = input("¿Cómo te llamas? ").strip() or "Jugador"
        usuarios.insert({"nombre": nombre, "puntos": 0, "racha": 0, "ultimo_dia": None})
    return usuarios.all()[0]


def asignar_retos(areas):
    retos.remove(Reto.estado == "pendiente")  # borra los retos pendientes anteriores
    mas_debiles = sorted(areas, key=areas.get)[:2]
    print("\nTus áreas más débiles:", " y ".join(mas_debiles))
    for area in mas_debiles:
        for texto in random.sample(RETOS[area], 2):
            retos.insert({
                "area": area,
                "texto": texto,
                "puntos": PUNTOS_RETO,
                "estado": "pendiente",
            })
    print("Se te asignaron 4 retos nuevos. Míralos en la opción 2.")


def hacer_evaluacion():
    respuestas = [(p["area"], preguntar(p)) for p in PREGUNTAS]
    indice, areas = calcular_resultados(respuestas)
    evaluaciones.insert({
        "fecha": date.today().isoformat(),
        "indice": indice,
        "areas": areas,
    })
    mostrar_resultados(indice, areas)
    asignar_retos(areas)


def completar_reto(reto):
    hoy = date.today()
    retos.update(
        {"estado": "completado", "fecha": hoy.isoformat()},
        doc_ids=[reto.doc_id],
    )
    user = obtener_usuario()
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
    print(f"\n¡Reto completado! +{reto['puntos']} puntos. Racha: {racha} día(s).")


def ver_retos():
    pendientes = retos.search(Reto.estado == "pendiente")
    if not pendientes:
        print("\nNo tienes retos pendientes. Haz una evaluación para recibir retos.")
        return
    print("\n===== TUS RETOS =====")
    for i, r in enumerate(pendientes, start=1):
        print(f"{i}. [{r['area']}] {r['texto']} (+{r['puntos']} pts)")
    eleccion = pedir_opcion(
        len(pendientes), minimo=0, mensaje="¿Cuál completaste? (0 para volver): "
    )
    if eleccion != 0:
        completar_reto(pendientes[eleccion - 1])


def ver_progreso():
    user = obtener_usuario()
    historial = [e["indice"] for e in evaluaciones.all()]
    completados = len(retos.search(Reto.estado == "completado"))
    print(f"\n===== PROGRESO DE {user['nombre'].upper()} =====")
    if historial:
        print(f"Puntuación inicial: {historial[0]}")
        print(f"Puntuación actual: {historial[-1]}")
        print("Evolución: " + " → ".join(str(h) for h in historial))
    else:
        print("Aún no has hecho ninguna evaluación.")
    print(f"Retos completados: {completados}")
    print(f"Puntos: {user['puntos']}")
    print(f"Días consecutivos: {user['racha']}")


def main():
    user = obtener_usuario()
    print(f"\nBienvenido a DigiBalance, {user['nombre']}")
    while True:
        print("\n1. Hacer evaluación")
        print("2. Mis retos")
        print("3. Mi progreso")
        print("4. Salir")
        opcion = pedir_opcion(4, mensaje="Elige una opción: ")
        if opcion == 1:
            hacer_evaluacion()
        elif opcion == 2:
            ver_retos()
        elif opcion == 3:
            ver_progreso()
        else:
            print("¡Hasta la próxima!")
            break


if __name__ == "__main__":
    main()
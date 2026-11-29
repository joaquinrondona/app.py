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


from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, unquote
import socket
import os
import html
import json
import mimetypes

# =========================================================
# CONFIGURACIÓN GENERAL
# =========================================================

CARPETA = Path(__file__).resolve().parent
CARPETA_IMAGENES = CARPETA / "imagenes"
PUERTO = int(os.environ.get("PORT", "8000"))

MAGENTA = "#e5007d"
AZUL = "#079ed8"

# =========================================================
# FOTOGRAFÍAS DE ECOS
#
# Para cambiar una fotografía, modifica solamente el nombre
# del archivo que aparece entre comillas.
#
# Ejemplo:
# "inicio": "mi-fotografia-del-lago.jpg"
#
# La fotografía debe estar dentro de la carpeta imagenes.
# =========================================================

IMAGENES = {
    "inicio": "inicio.jpg",
    "territorio": "territorio.jpg",
    "mapa": "mapa.jpg",
    "cultura": "cultura.JPG",
    "experiencias": "experiencias.jpg",
    "servicios": "servicios.jpg",
    "nosotros": "nosotros.jpg",
}

# =========================================================
# CONTENIDO DEMOSTRATIVO
# =========================================================

LUGARES = [
    {
        "nombre": "Lago de Tota",
        "categoria": "Naturaleza",
        "ubicacion": "Aquitania, Boyacá",
        "descripcion": "Un paisaje que reúne agua, montaña y las historias de las comunidades que habitan sus alrededores.",
        "imagen": "territorio",
    },
    {
        "nombre": "Historias del territorio",
        "categoria": "Historia",
        "ubicacion": "Aquitania y alrededores",
        "descripcion": "Relatos y memorias que ayudan a comprender la identidad de este territorio.",
        "imagen": "cultura",
    },
    {
        "nombre": "Tradiciones vivas",
        "categoria": "Cultura",
        "ubicacion": "Provincia de Sugamuxi",
        "descripcion": "Costumbres, expresiones y conocimientos transmitidos entre generaciones.",
        "imagen": "cultura",
    },
    {
        "nombre": "Sabores de Boyacá",
        "categoria": "Gastronomía",
        "ubicacion": "Boyacá, Colombia",
        "descripcion": "Una invitación a conocer la cocina regional y los sabores del territorio.",
        "imagen": "experiencias",
    },
    {
        "nombre": "Servicios para viajeros",
        "categoria": "Servicios",
        "ubicacion": "Lago de Tota",
        "descripcion": "Información útil para organizar una visita y preparar la estadía.",
        "imagen": "servicios",
    },
    {
        "nombre": "Paisajes por descubrir",
        "categoria": "Naturaleza",
        "ubicacion": "Boyacá, Colombia",
        "descripcion": "Lugares y escenarios naturales que invitan a recorrer el territorio con otros ojos.",
        "imagen": "territorio",
    },
]


def imagen(nombre):
    """Devuelve la dirección local de una fotografía."""
    archivo = IMAGENES.get(nombre, IMAGENES["territorio"])
    return "/imagenes/" + archivo


def texto_seguro(valor):
    return html.escape(str(valor))


# =========================================================
# INFORMACIÓN DE LAS PÁGINAS
# =========================================================

PAGINAS = {
    "/inicio": (
        "Inicio",
        "Hay mucho más<br><span>por descubrir.</span>",
        "Conoce los lugares, las historias y las tradiciones que hacen único al territorio. Explora más allá de lo que ves con ECOS."
    ),
    "/mapa": (
        "Mapa",
        "Ubica tu próxima<br><span>historia.</span>",
        "Explora el Lago de Tota y sus alrededores. Encuentra lugares, reconoce el territorio y prepara tu recorrido."
    ),
    "/cultura": (
        "Cultura e historia",
        "Un territorio.<br><span>Muchas historias.</span>",
        "Conoce las memorias, tradiciones y expresiones culturales que dan identidad a Aquitania y al Lago de Tota."
    ),
    "/experiencias": (
        "Experiencias",
        "No solo visites.<br><span>Vívelo.</span>",
        "Descubre maneras de acercarte al paisaje, la cultura y las personas que hacen parte del territorio."
    ),
    "/servicios": (
        "Servicios",
        "Prepara tu<br><span>recorrido.</span>",
        "Encuentra información útil para organizar tu visita y disfrutar tu experiencia."
    ),
    "/buscar": (
        "Buscar",
        "¿Qué quieres<br><span>descubrir?</span>",
        "Busca lugares, historias, experiencias y servicios relacionados con el territorio."
    ),
        "/perfil": (
        "Mi perfil",
        "Tu viaje.<br><span>Tu manera de descubrir.</span>",
        "Personaliza tu espacio, guarda tus rutas favoritas y organiza tus próximos descubrimientos."
    ),
    "/nosotros": (
        "Nosotros",
        "Más allá<br><span>de un destino.</span>",
        "ECOS busca conectar a los visitantes con la identidad cultural y natural de los territorios."
    ),
}


# =========================================================
# ESTILOS
# =========================================================

ESTILOS = r"""
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap');
:root {
    --magenta: #e5007d;
    --azul: #079ed8;
    --tinta: #101018;
    --papel: #fff8fb;
    --rosa: #ffe0ef;
    --celeste: #dff6ff;
    --gris: #656575;
    }
    
    /* PERFIL ECOS */

.profile-hero {
    background: var(--rosa);
    padding: 55px 0;
    border-bottom: 2px solid var(--tinta);
}

.profile-heading {
    display: flex;
    align-items: center;
    gap: 25px;
}

.profile-avatar {
    width: 105px;
    height: 105px;
    flex-shrink: 0;
    display: grid;
    place-items: center;
    border: 3px solid var(--tinta);
    border-radius: 50%;
    background: var(--magenta);
    color: white;
    font-size: 38px;
    font-weight: 1000;
    box-shadow: 5px 5px 0 var(--tinta);
}

.profile-heading h1 {
    font-size: clamp(35px, 6vw, 65px);
    line-height: 1;
    text-transform: uppercase;
    letter-spacing: -2px;
}

.profile-heading p {
    margin-top: 10px;
    color: var(--gris);
}

.profile-grid {
    display: grid;
    grid-template-columns: .85fr 1.15fr;
    gap: 25px;
    align-items: start;
}

.profile-card {
    background: white;
    border: 2px solid var(--tinta);
    padding: 25px;
    box-shadow: 5px 5px 0 var(--tinta);
}

.profile-card h2 {
    font-size: 25px;
    margin-bottom: 18px;
}

.profile-field {
    margin-bottom: 17px;
}

.profile-field label {
    display: block;
    font-size: 12px;
    font-weight: 900;
    text-transform: uppercase;
    margin-bottom: 7px;
}

.profile-field input,
.profile-field textarea,
.profile-field select {
    width: 100%;
    padding: 12px;
    border: 2px solid var(--tinta);
    background: var(--papel);
    border-radius: 0;
}

.profile-field textarea {
    min-height: 95px;
    resize: vertical;
}

.profile-save {
    width: 100%;
    padding: 14px;
    background: var(--magenta);
    color: white;
    border: 2px solid var(--tinta);
    font-weight: 1000;
    text-transform: uppercase;
    cursor: pointer;
    box-shadow: 4px 4px 0 var(--tinta);
}

.profile-save:hover {
    transform: translate(2px, 2px);
    box-shadow: 2px 2px 0 var(--tinta);
}

.profile-interests {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 12px 0 20px;
}

.profile-interest {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px;
    border: 1px solid var(--tinta);
    background: var(--papel);
    font-size: 13px;
    font-weight: 700;
}

.profile-interest input {
    accent-color: var(--magenta);
}

.favorite-list {
    display: grid;
    gap: 14px;
}

.favorite-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
    padding: 17px;
    border: 2px solid var(--tinta);
    background: var(--celeste);
}

.favorite-item h3 {
    font-size: 17px;
}

.favorite-item p {
    font-size: 12px;
    color: var(--gris);
}

.favorite-remove {
    border: 2px solid var(--tinta);
    background: white;
    padding: 8px 10px;
    font-size: 11px;
    font-weight: 900;
    cursor: pointer;
}

.favorite-add {
    display: flex;
    gap: 10px;
    margin: 18px 0;
}

.favorite-add select {
    flex: 1;
    min-width: 0;
    padding: 11px;
    border: 2px solid var(--tinta);
    background: white;
}

.favorite-add button {
    padding: 10px 14px;
    background: var(--azul);
    border: 2px solid var(--tinta);
    font-weight: 900;
    cursor: pointer;
}

.profile-stats {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
    margin-top: 20px;
}

.profile-stat {
    padding: 16px;
    background: var(--tinta);
    color: white;
}

.profile-stat strong {
    display: block;
    color: var(--azul);
    font-size: 30px;
}

.profile-stat span {
    font-size: 11px;
    text-transform: uppercase;
    font-weight: 900;
}

.profile-message {
    min-height: 22px;
    margin-top: 12px;
    color: var(--magenta);
    font-size: 13px;
    font-weight: 800;
}

@media(max-width: 760px) {
    .profile-heading {
        align-items: flex-start;
        gap: 17px;
    }

    .profile-avatar {
        width: 75px;
        height: 75px;
        font-size: 27px;
    }

    .profile-grid {
        grid-template-columns: 1fr;
    }

    .profile-card {
        padding: 19px;
    }

    .favorite-add {
        flex-direction: column;
    }

    .favorite-add button {
        min-height: 44px;
    }
}


* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

html { scroll-behavior: smooth; }

body {
    font-family: 'Montserrat', sans-serif;
    color: var(--tinta);
    background: var(--papel);
    line-height: 1.5;
}
/* ESPACIADO DE TIPOGRAFÍA */
h1, h2, h3 {
    letter-spacing: -0.5px;
}

h1 {
    letter-spacing: -1px;
}

h2 {
    letter-spacing: -0.7px;
}

h3 {
    letter-spacing: -0.3px;
}
a { color: inherit; text-decoration: none; }

button, input, select { font: inherit; }

img {
    max-width: 100%;
    display: block;
}

.wrap {
    width: min(1180px, 92%);
    margin: auto;
}

.topline {
    height: 8px;
    background: linear-gradient(90deg, var(--magenta) 0 50%, var(--azul) 50%);
}

/* ACCESO */

.access-page {
    min-height: 100vh;
    display: grid;
    grid-template-columns: 1.05fr .95fr;
    background: var(--papel);
}

.access-art {
    background: var(--magenta);
    color: white;
    padding: 55px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
}

.access-art:after {
    content: "";
    position: absolute;
    width: 330px;
    height: 330px;
    border: 42px solid var(--azul);
    border-radius: 50%;
    right: -130px;
    bottom: -100px;
}

.access-logo {
    width: 125px;
    max-height: 80px;
    object-fit: contain;
    background: white;
    padding: 8px;
}

.access-art h1 {
    font-size: clamp(55px, 7vw, 105px);
    line-height: .95;
    letter-spacing: -4px;
    text-transform: uppercase;
    max-width: 650px;
    position: relative;
    z-index: 1;
}

.access-art h1 span { color: var(--tinta); }

.access-art p {
    max-width: 430px;
    font-size: 17px;
    font-weight: 600;
    margin-top: 22px;
    position: relative;
    z-index: 1;
}

.access-bottom {
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 2px;
    position: relative;
    z-index: 1;
}

.access-panel {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 35px;
}

.access-box {
    width: min(420px, 100%);
}

.access-box .eyebrow {
    color: var(--magenta);
    font-size: 12px;
    font-weight: 1000;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.access-box h2 {
    font-size: clamp(34px, 5vw, 52px);
    line-height: 1;
    text-transform: uppercase;
    margin: 13px 0;
}

.access-description {
    color: var(--gris);
    font-size: 14px;
    margin-bottom: 25px;
}

.access-tabs {
    grid-template-columns: repeat(3, 1fr);
    border-bottom: 2px solid var(--tinta);
    margin-bottom: 24px;
}

.access-tabs button {
    background: transparent;
    border: 0;
    padding: 13px 8px;
    font-weight: 900;
    text-transform: uppercase;
    cursor: pointer;
    color: var(--gris);
}

.access-tabs button.active {
    color: var(--magenta);
    border-bottom: 5px solid var(--magenta);
}

.field {
    margin-bottom: 16px;
}

.field label {
    display: block;
    font-size: 11px;
    font-weight: 1000;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 7px;
}

.field input {
    width: 100%;
    border: 2px solid var(--tinta);
    background: white;
    padding: 15px;
    outline-color: var(--magenta);
    border-radius: 0;
}

.access-button {
    width: 100%;
    border: 2px solid var(--tinta);
    background: var(--magenta);
    color: white;
    padding: 16px;
    font-size: 13px;
    font-weight: 1000;
    text-transform: uppercase;
    cursor: pointer;
    box-shadow: 5px 5px 0 var(--tinta);
    margin-top: 7px;
}

.access-button:hover {
    transform: translate(2px, 2px);
    box-shadow: 3px 3px 0 var(--tinta);
}

.guest-button {
    width: 100%;
    background: transparent;
    border: 0;
    border-bottom: 1px solid var(--tinta);
    padding: 15px;
    margin-top: 13px;
    font-weight: 900;
    text-transform: uppercase;
    cursor: pointer;
}

.access-message {
    min-height: 22px;
    margin-top: 15px;
    color: var(--magenta);
    font-size: 13px;
    font-weight: 700;
}

.access-legal {
    color: var(--gris);
    font-size: 11px;
    margin-top: 20px;
}

/* ENCABEZADO */

header {
    background: var(--papel);
    border-bottom: 2px solid var(--tinta);
}

.header-inner {
    min-height: 78px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
}

.logo img {
    width: 110px;
    max-height: 60px;
    object-fit: contain;
}

.nav {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 5px;
}

.nav a {
    font-size: 11px;
    font-weight: 900;
    text-transform: uppercase;
    padding: 10px;
    border: 2px solid transparent;
}

.nav a:hover, .nav a.active {
    color: var(--magenta);
    border-color: var(--tinta);
    box-shadow: 3px 3px 0 var(--tinta);
}

.logout-button {
    border: 2px solid var(--tinta);
    background: var(--azul);
    padding: 9px 12px;
    font-size: 10px;
    font-weight: 1000;
    text-transform: uppercase;
    cursor: pointer;
}

/* PORTADA */

.hero {
    background: var(--magenta);
    color: white;
    padding: clamp(42px, 7vw, 92px) 0 58px;
    position: relative;
    overflow: hidden;
}

.hero:after {
    content: "";
    position: absolute;
    width: 300px;
    height: 300px;
    border: 38px solid var(--azul);
    border-radius: 50%;
    right: -115px;
    top: -130px;
}

.hero-grid {
    display: grid;
    grid-template-columns: 1.05fr .95fr;
    gap: 38px;
    align-items: center;
    position: relative;
    z-index: 1;
}

.kicker, .eyebrow {
    display: inline-block;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 17px;
}

.hero h1 {
    font-size: clamp(48px, 8vw, 105px);
    line-height: 1.08;
    letter-spacing: -3px;
    text-transform: uppercase;
    font-weight: 1000;
    padding: 8px 0;
}

.hero h1 span { color: var(--tinta); }

.hero p {
    max-width: 540px;
    margin: 22px 0 28px;
    font-size: 17px;
    font-weight: 600;
}

.actions {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}

.btn {
    display: inline-block;
    border: 2px solid var(--tinta);
    padding: 13px 18px;
    font-size: 12px;
    font-weight: 1000;
    text-transform: uppercase;
    box-shadow: 4px 4px 0 var(--tinta);
    transition: .18s;
}

.btn:hover {
    transform: translate(2px, 2px);
    box-shadow: 2px 2px 0 var(--tinta);
}

.btn.dark { background: var(--tinta); color: white; }
.btn.light { background: white; color: var(--tinta); }

.hero-art {
    min-height: 330px;
    position: relative;
    display: grid;
    place-items: center;
}

.hero-photo {
    width: 100%;
    height: 360px;
    object-fit: cover;
    border: 3px solid var(--tinta);
    box-shadow: 12px 12px 0 var(--tinta);
    transform: rotate(2deg);
}

.sticker {
    position: absolute;
    background: var(--azul);
    color: var(--tinta);
    border: 3px solid var(--tinta);
    padding: 12px 15px;
    font-size: 15px;
    font-weight: 1000;
    text-transform: uppercase;
    box-shadow: 4px 4px 0 var(--tinta);
}

.sticker.one { left: -10px; top: 12px; transform: rotate(-7deg); }
.sticker.two {
    right: -5px;
    bottom: 5px;
    background: var(--papel);
    transform: rotate(5deg);
}

/* ENCABEZADOS INTERIORES */

.page-hero {
    background: var(--azul);
    color: var(--tinta);
    padding: clamp(45px, 7vw, 85px) 0;
    border-bottom: 2px solid var(--tinta);
}

.page-hero h1 {
    font-size: clamp(45px, 8vw, 90px);
    line-height: 1.12;
    letter-spacing: -3px;
    text-transform: uppercase;
    font-weight: 1000;
    padding: 8px 0;
}

.page-hero h1 span { color: white; }

.page-hero p {
    max-width: 620px;
    font-size: 17px;
    font-weight: 600;
    margin-top: 16px;
}

.page-hero-line {
    width: 90px;
    height: 9px;
    background: var(--magenta);
    margin-top: 28px;
    border: 1px solid var(--tinta);
}


/* DETALLES GRAFICOS DE LAS PAGINAS ECOS */

.page-hero {
    position: relative;
    overflow: hidden;
    min-height: 310px;
}

.page-hero .wrap {
    position: relative;
    z-index: 2;
}



/* DETALLES GRAFICOS DE LAS PAGINAS ECOS */

.page-hero {
    position: relative;
    overflow: hidden;
    min-height: 410px;
    border-bottom: none;
}

.page-hero .wrap {
    position: relative;
    z-index: 2;
    padding-right: 230px;
}

/* PERSONAJE */
.page-hero-mascot {
    position: absolute;
    width: clamp(260px, 23vw, 320px);
    height: auto;
    right: 25px;
    bottom: -5px;
    z-index: 1;
    mix-blend-mode: normal;
    pointer-events: none;
}

/* CELULARES */
@media (max-width: 760px) {

    .page-hero {
        min-height: 370px;
        padding: 38px 0 125px;
    }

    
.page-hero .wrap {
    padding-right: 0;
}

/* TEXTO MAS ESTRECHO EN CELULARES */
.page-hero .kicker,
.page-hero h1,
.page-hero p,
.page-hero-line {
    max-width: 72%;
}

.page-hero h1 {
    font-size: clamp(36px, 9vw, 52px);
    line-height: 1.08;
}

.page-hero p {
    font-size: 15px;
}

    .page-hero h1 {
        max-width: 100%;
        font-size: clamp(38px, 10vw, 58px);
    }

    .page-hero p {
        max-width: 100%;
        font-size: 15px;
    }

    .page-hero-mascot {
        width: 155px;
        right: 5px;
        bottom: -5px;
    }

    .page-hero-cue {
        height: 85px;
    }

    .page-hero-cue img {
        width: 72px;
        height: 72px;
    }
}


/* TICKER */

.ticker {
    background: var(--azul);
    border-top: 2px solid var(--tinta);
    border-bottom: 2px solid var(--tinta);
    overflow: hidden;
    white-space: nowrap;
    padding: 11px 0;
    font-size: 16px;
    font-weight: 1000;
    letter-spacing: 2px;
}

.ticker span { display: inline-block; padding: 0 26px; }

/* SECCIONES */

.section { padding: clamp(48px, 7vw, 88px) 0; }
.section.pink { background: var(--rosa); }
.section.blue { background: var(--celeste); }

.section-head {
    display: flex;
    justify-content: space-between;
    align-items: end;
    gap: 20px;
    margin-bottom: 28px;
}

.eyebrow { color: var(--magenta); }

.section h2 {
    font-size: clamp(32px, 5vw, 58px);
    line-height: 1.12;
    letter-spacing: -1.5px;
    text-transform: uppercase;
    margin-top: 12px;
    padding: 5px 0;
}

.section-intro {
    color: var(--gris);
    max-width: 480px;
    font-size: 15px;
}

/* CONTENIDO DIVIDIDO */

.split {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 34px;
    align-items: center;
}

.photo-block { position: relative; }

.photo-block img {
    width: 100%;
    height: 390px;
    object-fit: cover;
    border: 3px solid var(--tinta);
    box-shadow: 9px 9px 0 var(--azul);
}

.photo-block:after {
    content: "ECOS";
    position: absolute;
    right: -8px;
    bottom: -18px;
    background: var(--magenta);
    color: white;
    border: 2px solid var(--tinta);
    padding: 8px 14px;
    font-weight: 1000;
    transform: rotate(-5deg);
}

.copy h3 {
    font-size: clamp(25px, 3vw, 38px);
    line-height: 1.05;
    text-transform: uppercase;
    margin-bottom: 16px;
}

.copy p { color: #454552; margin: 0 0 15px; }

/* TARJETAS */

.cards {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
}

.card {
    background: white;
    border: 2px solid var(--tinta);
    box-shadow: 5px 5px 0 var(--tinta);
    overflow: hidden;
}

.card img {
    width: 100%;
    height: 205px;
    object-fit: cover;
}

.card-body { padding: 19px; }

.tag {
    color: var(--magenta);
    font-size: 11px;
    font-weight: 1000;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.card h3 {
    font-size: 21px;
    line-height: 1.05;
    text-transform: uppercase;
    margin: 8px 0;
}

.card p { color: var(--gris); font-size: 14px; }

.text-link {
    display: inline-block;
    margin-top: 14px;
    color: var(--magenta);
    font-size: 12px;
    font-weight: 1000;
    text-transform: uppercase;
    border-bottom: 2px solid var(--magenta);
}

/* FRANJA OSCURA */

.big-band {
    background: var(--tinta);
    color: white;
    padding: 35px 0;
}

.big-band-inner {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 24px;
}

.big-band h2 {
    font-size: clamp(28px, 4vw, 48px);
    line-height: .98;
    text-transform: uppercase;
}

.big-band p { max-width: 420px; color: #ddd; }

/* MAPA Y BUSCADOR */

.map-panel {
    background: var(--celeste);
    border: 2px solid var(--tinta);
    padding: clamp(22px, 5vw, 48px);
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 24px;
    align-items: center;
}

.map-mark { font-size: 90px; line-height: 1; }

.notice {
    margin-top: 22px;
    padding: 15px 18px;
    background: white;
    border-left: 6px solid var(--azul);
    font-size: 13px;
    color: #454552;
}

.searchbar {
    display: grid;
    grid-template-columns: 1fr 230px;
    gap: 12px;
    margin: 26px 0;
}

.searchbar input, .searchbar select {
    width: 100%;
    padding: 15px;
    border: 2px solid var(--tinta);
    background: white;
    outline-color: var(--magenta);
}

.empty { padding: 20px 0; color: var(--gris); }

/* PIE Y NAVEGACIÓN */

footer {
    background: var(--tinta);
    color: white;
    padding: 34px 0 90px;
}

.footer-inner {
    display: flex;
    justify-content: space-between;
    gap: 20px;
    align-items: center;
}

footer p { color: #c9c9d2; font-size: 13px; }

.mobile-nav { display: none; }

/* RESPONSIVE */

@media(max-width: 760px) {
    .access-page {
        grid-template-columns: 1fr;
        min-height: 100vh;
    }

    .access-art {
        min-height: 220px;
        padding: 25px 7%;
    }

    .access-logo { width: 85px; max-height: 48px; }

    .access-art h1 {
        font-size: clamp(43px, 12vw, 65px);
        letter-spacing: -2px;
        margin-top: 28px;
    }

    .access-art p { font-size: 14px; margin-top: 10px; }
    .access-bottom { display: none; }

    .access-panel { padding: 32px 7% 45px; }
    .access-box h2 { font-size: 38px; }

    .header-inner { min-height: 65px; }
    .logo img { width: 90px; }
    .nav { display: none; }
    .logout-button { font-size: 9px; padding: 8px; }

    .hero-grid, .split { grid-template-columns: 1fr; }

    .hero h1 {
        font-size: clamp(42px, 12vw, 76px);
        line-height: 1.12;
        letter-spacing: -2px;
    }

    .hero-art { min-height: 260px; margin: 8px 8px 12px; }
    .hero-photo { height: 270px; }

    .page-hero h1 {
        font-size: clamp(39px, 11vw, 65px);
        line-height: 1.12;
        letter-spacing: -1.5px;
    }

    .page-hero p { font-size: 15px; }

    .section-head { display: block; }
    .section-intro { margin-top: 13px; }

    .section h2 {
        font-size: clamp(30px, 9vw, 48px);
        line-height: 1.12;
        letter-spacing: -1px;
    }

    .cards { grid-template-columns: 1fr; }
    .card img { height: 220px; }
    .map-panel { grid-template-columns: 1fr; }
    .map-mark { font-size: 60px; }
    .searchbar { grid-template-columns: 1fr; }

    .big-band-inner, .footer-inner { display: block; }
    .big-band p { margin: 14px 0 20px; }

    .mobile-nav {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        position: fixed;
        z-index: 100;
        bottom: 0;
        left: 0;
        width: 100%;
        background: white;
        border-top: 2px solid var(--tinta);
        padding: 7px 5px calc(7px + env(safe-area-inset-bottom));
        box-shadow: 0 -4px 12px rgba(0,0,0,.08);
        row-gap: 4px;
    }

    .mobile-nav a {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        min-height: 42px;
        font-size: 10px;
        font-weight: 1000;
        text-transform: uppercase;
        padding: 4px 2px;
        border: 1px solid transparent;
    }

    .mobile-nav a span {
        display: block;
        font-size: 18px;
        line-height: 1.2;
        margin-bottom: 2px;
    }

    .mobile-nav a.active {
        color: var(--magenta);
        background: var(--rosa);
        border-color: var(--magenta);
    }

    footer { padding-bottom: 145px; }
}
/* BARRA SUPERIOR DE LA PANTALLA DE ACCESO */

.access-topbar {
    width: 100%;
    height: 78px;
    background: #ffffff;
    display: flex;
    align-items: center;
    padding: 8px 5%;
    border-bottom: 2px solid #101018;
    position: relative;
    z-index: 10;
}

.access-topbar .access-logo {
    display: block;
    width: 125px;
    height: auto;
    max-height: 60px;
    object-fit: contain;
    background: transparent;
    padding: 0;
    border: none;
    box-shadow: none;
}

.access-page {
    min-height: calc(100vh - 78px);
}

.access-art,
.access-panel {
    min-height: calc(100vh - 78px);
}

@media (max-width: 760px) {
    .access-topbar {
        height: 68px;
        padding: 7px 20px;
    }

    .access-topbar .access-logo {
        width: 105px;
        max-height: 52px;
    }

    .access-page {
        min-height: calc(100vh - 68px);
    }

    .access-art,
    .access-panel {
        min-height: auto;
    }
}

/* =====================================================
   EXPLORADOR INTERACTIVO ECOS
===================================================== */

.explorer-heading {
    margin-bottom: 28px;
}

.explorer-heading h2 {
    font-size: clamp(30px, 5vw, 55px);
    text-transform: uppercase;
    line-height: 1.05;
    margin: 10px 0;
}

.explorer-heading p {
    color: var(--gris);
}

.route-planner {
    background: var(--rosa);
    border: 2px solid var(--tinta);
    padding: 22px;
    margin-bottom: 22px;
}

.route-fields {
    display: grid;
    grid-template-columns: 1fr 1fr auto;
    gap: 13px;
    align-items: end;
}

.route-field label {
    display: block;
    font-size: 11px;
    font-weight: 900;
    text-transform: uppercase;
    margin-bottom: 7px;
}

.route-field input {
    width: 100%;
    min-width: 0;
    padding: 14px;
    border: 2px solid var(--tinta);
    background: white;
}

.route-button {
    min-height: 48px;
    padding: 12px 18px;
    background: var(--magenta);
    color: white;
    border: 2px solid var(--tinta);
    box-shadow: 4px 4px 0 var(--tinta);
    font-weight: 900;
    cursor: pointer;
}

.route-button:disabled {
    opacity: .6;
    cursor: wait;
}

.map-filters {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 9px;
    margin-top: 18px;
}

.map-filters span {
    font-size: 12px;
    font-weight: 900;
    text-transform: uppercase;
}

.map-filters button {
    background: white;
    border: 1px solid var(--tinta);
    padding: 7px 12px;
    font-size: 12px;
    font-weight: 800;
    cursor: pointer;
}

.map-layout {
    display: grid;
    grid-template-columns: minmax(0, 1.6fr) minmax(260px, .7fr);
    gap: 20px;
    align-items: stretch;
}

#ecosMap {
    width: 100%;
    height: 560px;
    min-height: 380px;
    border: 3px solid var(--tinta);
    z-index: 1;
}

.route-results {
    background: var(--celeste);
    border: 2px solid var(--tinta);
    padding: 22px;
    min-width: 0;
}

.route-results h3 {
    font-size: 27px;
    text-transform: uppercase;
    margin-bottom: 12px;
}

.route-status {
    font-size: 14px;
    color: var(--gris);
    margin-bottom: 18px;
}

.route-details {
    display: grid;
    gap: 12px;
    margin-bottom: 20px;
}

.route-metric {
    background: white;
    border: 1px solid var(--tinta);
    padding: 15px;
}

.route-metric strong {
    display: block;
    font-size: 27px;
    color: var(--magenta);
}

.route-metric span {
    font-size: 11px;
    font-weight: 900;
    text-transform: uppercase;
}

.route-note,
.map-attribution {
    font-size: 11px;
    color: var(--gris);
}

.route-google {
    display: block;
    text-align: center;
    margin-top: 14px;
}

.route-results .profile-save:disabled {
    opacity: .5;
    cursor: not-allowed;
}

.map-attribution {
    margin-top: 18px;
}

@media(max-width: 760px) {
    .route-planner {
        padding: 15px;
    }

    .route-fields {
        grid-template-columns: 1fr;
    }

    .route-button {
        width: 100%;
    }

    .map-filters {
        align-items: stretch;
    }

    .map-filters span {
        width: 100%;
    }

    .map-layout {
        grid-template-columns: 1fr;
    }

    #ecosMap {
        height: 390px;
        min-height: 320px;
    }

    .route-results {
        padding: 18px;
    }
}

/* CORRECCION DEFINITIVA DEL TEXTO EN MOVIL */

@media screen and (max-width: 760px) {

    .page-hero .wrap {
        width: 92% !important;
        padding-right: 0 !important;
    }

    .page-hero .kicker,
    .page-hero h1,
    .page-hero p {
        width: 68% !important;
        max-width: 68% !important;
    }

    .page-hero h1 {
        font-size: clamp(34px, 8.5vw, 48px) !important;
        line-height: 1.08 !important;
    }

    .page-hero p {
        font-size: 14px !important;
    }

    .page-hero-mascot {
        width: 155px !important;
        right: 5px !important;
    }
}


/* TITULO NOSOTROS EN MOVIL */
@media (max-width: 760px) {
    .page-hero h1.titulo-nosotros {
        width: 100% !important;
        max-width: 100% !important;
        font-size: clamp(30px, 8vw, 42px) !important;
    }
}

"""


# =========================================================
# PANTALLA DE ACCESO
# =========================================================



def pagina_acceso():
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="{MAGENTA}">
<title>Bienvenido a ECOS</title>
<style>{ESTILOS}</style>
</head>
<body>
<div class="topline"></div>

<header class="access-topbar">
    <img class="access-logo" src="/logo.png" alt="ECOS">
</header>

<main class="access-page">
    <section class="access-art">
        <div>
            <h1>Más allá<br>de lo que <span>ves.</span></h1>
            <p>
                Descubre los lugares, las historias y las personas
                que hacen único al territorio.
            </p>
        </div>

        <div class="access-bottom">
            AQUITANIA · LAGO DE TOTA · BOYACÁ · COLOMBIA
        </div>
    </section>

    <section class="access-panel">
        <div class="access-box">
            <span class="eyebrow">Bienvenido a ECOS</span>
            <h2 id="accessTitle">Descubre el territorio.</h2>

            <p class="access-description" id="accessDescription">
                Inicia sesión para continuar explorando.
            </p>

            <div class="access-tabs">
                <button type="button" id="tabLogin" class="active"
                    onclick="mostrarFormulario('login')">
                    Iniciar sesión
                </button>

                <button type="button" id="tabRegister"
                    onclick="mostrarFormulario('register')">
                    Registrarme
                </button>

                <button type="button" id="tabDelete"
                    onclick="mostrarFormulario('delete')">
                    Eliminar cuenta
                </button>
            </div>

            <form id="accessForm">
                <div class="field" id="nameField" style="display:none">
                    <label for="userName">¿Cómo te llamas?</label>
                    <input id="userName" type="text"
                        placeholder="Tu nombre" autocomplete="name">
                </div>

                <div class="field">
                    <label for="userEmail">Correo electrónico</label>
                    <input id="userEmail" type="email"
                        placeholder="tucorreo@ejemplo.com"
                        autocomplete="email" required>
                </div>

                <button class="access-button" id="submitAccess" type="submit">
                    Entrar a ECOS
                </button>
            </form>

            <div id="deletePanel" style="display:none">
                <div class="field">
                    <label for="deleteName">Nombre de tu cuenta</label>
                    <input id="deleteName" type="text"
                        placeholder="Escribe tu nombre"
                        autocomplete="name">
                </div>

                <div class="field">
                    <label for="deleteEmail">Correo electrónico</label>
                    <input id="deleteEmail" type="email"
                        placeholder="tucorreo@ejemplo.com"
                        autocomplete="email">
                </div>

                <button class="access-button" type="button"
                    id="deleteAccountButton"
                    style="background:#b00045"
                    onclick="eliminarCuenta()">
                    Eliminar mi cuenta
                </button>
            </div>

            <button class="guest-button" type="button"
                id="guestButton" onclick="entrarInvitado()">
                Continuar como invitado ↗
            </button>

            <p class="access-message" id="accessMessage"
                aria-live="polite"></p>

            <p class="access-legal">
                Esta es una versión inicial de ECOS. Los perfiles se guardan
                localmente en este navegador y no constituyen cuentas seguras.
            </p>
        </div>
    </section>
</main>

<script>
const KEY_USERS = "ecos_usuarios";
const KEY_SESSION = "ecos_sesion";
let modo = "login";

function obtenerUsuarios() {{
    try {{
        return JSON.parse(localStorage.getItem(KEY_USERS) || "{{}}");
    }} catch (error) {{
        return {{}};
    }}
}}

function mostrarFormulario(nuevoModo) {{
    modo = nuevoModo;

    const registro = modo === "register";
    const eliminar = modo === "delete";

    document.getElementById("tabLogin").classList.toggle(
        "active", modo === "login"
    );

    document.getElementById("tabRegister").classList.toggle(
        "active", registro
    );

    document.getElementById("tabDelete").classList.toggle(
        "active", eliminar
    );

    document.getElementById("accessForm").style.display =
        eliminar ? "none" : "block";

    document.getElementById("deletePanel").style.display =
        eliminar ? "block" : "none";

    document.getElementById("nameField").style.display =
        registro ? "block" : "none";

    document.getElementById("guestButton").style.display =
        eliminar ? "none" : "block";

    document.getElementById("accessTitle").textContent =
        eliminar
        ? "¿Quieres eliminar tu cuenta?"
        : registro
            ? "Crea tu perfil."
            : "Descubre el territorio.";

    document.getElementById("accessDescription").textContent =
        eliminar
        ? "Escribe el nombre y correo de tu perfil para solicitar su eliminación."
        : registro
            ? "Regístrate para guardar tu perfil en este dispositivo."
            : "Ingresa con el correo que utilizaste al registrarte.";

    document.getElementById("submitAccess").textContent =
        registro ? "Crear mi perfil" : "Iniciar sesión";

    document.getElementById("accessMessage").textContent = "";
}}

document.getElementById("accessForm").addEventListener(
    "submit", function(event) {{
        event.preventDefault();

        const email = document.getElementById("userEmail").value
            .trim().toLowerCase();

        const name = document.getElementById("userName").value.trim();
        const usuarios = obtenerUsuarios();
        const mensaje = document.getElementById("accessMessage");

        if (!email) {{
            mensaje.textContent =
                "Escribe un correo electrónico válido.";
            return;
        }}

        if (modo === "register") {{
            if (!name) {{
                mensaje.textContent =
                    "Escribe tu nombre para crear el perfil.";
                return;
            }}

            if (usuarios[email]) {{
                mensaje.textContent =
                    "Ese correo ya tiene un perfil. Inicia sesión.";
                return;
            }}

            usuarios[email] = {{
                nombre: name,
                correo: email
            }};

            localStorage.setItem(
                KEY_USERS,
                JSON.stringify(usuarios)
            );

            localStorage.setItem(
                KEY_SESSION,
                JSON.stringify(usuarios[email])
            );

            window.location.href = "/inicio";
            return;
        }}

        if (!usuarios[email]) {{
            mensaje.textContent =
                "No encontramos ese perfil. Puedes registrarte.";
            return;
        }}

        localStorage.setItem(
            KEY_SESSION,
            JSON.stringify(usuarios[email])
        );

        window.location.href = "/inicio";
    }}
);

function eliminarCuenta() {{
    const nombre = document.getElementById("deleteName")
        .value.trim();

    const correo = document.getElementById("deleteEmail")
        .value.trim().toLowerCase();

    const mensaje = document.getElementById("accessMessage");

    const usuarios = obtenerUsuarios();

    if (!nombre || !correo) {{
        mensaje.textContent =
            "Debes escribir tu nombre y correo electrónico.";
        return;
    }}

    const usuario = usuarios[correo];

    if (!usuario) {{
        mensaje.textContent =
            "No encontramos una cuenta con ese correo.";
        return;
    }}

    if (
        String(usuario.nombre || "").trim().toLowerCase()
        !== nombre.toLowerCase()
    ) {{
        mensaje.textContent =
            "El nombre no coincide con el registrado en esa cuenta.";
        return;
    }}

    const confirmar = window.confirm(
        "¿Estás seguro de eliminar tu cuenta ECOS? " +
        "Se borrarán tu perfil y tus recorridos favoritos " +
        "guardados en este navegador. Esta acción no se puede deshacer."
    );

    if (!confirmar) {{
        return;
    }}

    delete usuarios[correo];

    localStorage.setItem(
        KEY_USERS,
        JSON.stringify(usuarios)
    );

    // Eliminar los datos del perfil y sus recorridos favoritos
    localStorage.removeItem("ecos_perfil_" + correo);

    // Cerrar sesión si corresponde a la cuenta eliminada
    try {{
        const sesion = JSON.parse(
            localStorage.getItem(KEY_SESSION) || "{{}}"
        );

        if (
            (sesion.correo || "").trim().toLowerCase() === correo
        ) {{
            localStorage.removeItem(KEY_SESSION);
        }}
    }} catch (error) {{
        localStorage.removeItem(KEY_SESSION);
    }}

    mensaje.textContent =
        "La cuenta y sus datos locales fueron eliminados correctamente.";

    document.getElementById("deleteName").value = "";
    document.getElementById("deleteEmail").value = "";

    document.getElementById("accessTitle").textContent =
        "Cuenta eliminada.";

    document.getElementById("accessDescription").textContent =
        "Puedes continuar explorando ECOS como invitado o crear otro perfil.";
}}

function entrarInvitado() {{
    localStorage.setItem(KEY_SESSION, JSON.stringify({{
        nombre: "Invitado",
        correo: ""
    }}));

    window.location.href = "/inicio";
}}

if (localStorage.getItem(KEY_SESSION)) {{
    window.location.replace("/inicio");
}}
</script>

</body>
</html>"""


# =========================================================
# TARJETAS
# =========================================================

def tarjeta(lugar):
    nombre = texto_seguro(lugar["nombre"])
    categoria = texto_seguro(lugar["categoria"])
    ubicacion = texto_seguro(lugar["ubicacion"])
    descripcion = texto_seguro(lugar["descripcion"])
    foto = imagen(lugar["imagen"])

    return f"""
    <article class="card">
        <img src="{foto}" alt="{nombre}" loading="lazy">
        <div class="card-body">
            <span class="tag">{categoria} · {ubicacion}</span>
            <h3>{nombre}</h3>
            <p>{descripcion}</p>
        </div>
    </article>
    """


# =========================================================
# ESTRUCTURA GENERAL
# =========================================================

def layout(ruta, contenido):
    nombre = PAGINAS.get(ruta, ("ECOS",))[0]

    enlaces = [
        ("/inicio", "Inicio"),
        ("/mapa", "Mapa"),
        ("/cultura", "Cultura"),
        ("/servicios", "Servicios"),
        ("/buscar", "Buscar"),
        ("/nosotros", "Nosotros"),
        ("/perfil", "Perfil"),
    ]

    nav = "".join(
        f'<a class="{"active" if ruta == url else ""}" href="{url}">{texto}</a>'
        for url, texto in enlaces
    )

    mobile = "".join(
        f'<a class="{"active" if ruta == url else ""}" href="{url}">'
        f'<span>{simbolo}</span>{texto}</a>'
        for url, texto, simbolo in [
            ("/inicio", "Inicio", "⌂"),
            ("/mapa", "Mapa", "⌖"),
            ("/cultura", "Cultura", "✳"),
            ("/servicios", "Servicios", "✧"),
            ("/buscar", "Buscar", "⌕"),
            ("/nosotros", "Nosotros", "◎"),
            ("/perfil", "Perfil", "☺"),
        ]
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="{MAGENTA}">
<meta name="description" content="ECOS: descubre la cultura, historia y naturaleza de Aquitania y el Lago de Tota.">
<title>{texto_seguro(nombre)} | ECOS</title>
<style>{ESTILOS}</style>
</head>
<body>
<div class="topline"></div>

<header>
    <div class="wrap header-inner">
        <a class="logo" href="/inicio">
            <img src="/logo.png" alt="ECOS">
        </a>

        <nav class="nav" aria-label="Navegación principal">
            {nav}
        </nav>

        <button class="logout-button" onclick="cerrarSesion()">
            Salir
        </button>
    </div>
</header>

{contenido}

<footer>
    <div class="wrap footer-inner">
        <div>
            <strong>ECOS · MÁS ALLÁ DE LO QUE VES</strong>
            <p>Turismo cultural para descubrir y valorar el territorio.</p>
        </div>
        <p>Proyecto demostrativo · Aquitania, Boyacá</p>
    </div>
</footer>

<nav class="mobile-nav" aria-label="Navegación móvil">
    {mobile}
</nav>

<script>
(function() {{
    const sesion = localStorage.getItem("ecos_sesion");

    if (!sesion) {{
        window.location.replace("/");
    }}
}})();

function cerrarSesion() {{
    localStorage.removeItem("ecos_sesion");
    window.location.href = "/";
}}
</script>
</body>
</html>"""


# =========================================================
# PORTADAS
# =========================================================



def hero(ruta, nombre_imagen):
    titulo, encabezado, descripcion = PAGINAS[ruta]

    if ruta == "/inicio":
        return f"""
        <section class="hero">
            <div class="wrap hero-grid">
                <div>
                    <span class="kicker">ECOS · Turismo · Cultura · Territorio</span>
                    <h1>{encabezado}</h1>
                    <p>{texto_seguro(descripcion)}</p>

                    <div class="actions">
                        <a class="btn dark" href="/mapa">Explorar territorio ↗</a>
                        <a class="btn light" href="/cultura">Conocer sus historias</a>
                    </div>
                </div>

                <div class="hero-art">
                    <img class="hero-photo" src="{imagen(nombre_imagen)}"
                        alt="Paisaje del territorio">
                    <span class="sticker one">Descubre</span>
                    <span class="sticker two">Boyacá · Colombia</span>
                </div>
            </div>
        </section>

        <div class="ticker">
            <span>DESCUBRE · CONOCE · RECORRE · COMPARTE · </span>
            <span>DESCUBRE · CONOCE · RECORRE · COMPARTE · </span>
        </div>
        """

    return f"""
    <section class="page-hero">

        <img
            class="page-hero-mascot"
            src="/imagenes/personaje.png"
            alt="Personaje de ECOS"
        >

        <div class="wrap">
            <span class="kicker">ECOS · {texto_seguro(titulo)}</span>
            <h1 class="titulo-{ruta.strip('/')}">{encabezado}</h1>
            <p>{texto_seguro(descripcion)}</p>
            <div class="page-hero-line"></div>
        </div>

    </section>

    """

# =========================================================
# INICIO
# =========================================================

def pagina_inicio():
    contenido = hero("/inicio", "inicio")

    contenido += f"""
    <section class="section">
        <div class="wrap split">
            <div class="photo-block">
                <img src="{imagen('territorio')}" alt="Paisaje natural">
            </div>

            <div class="copy">
                <span class="eyebrow">Más allá del paisaje</span>
                <h3>Un lugar se conoce cuando descubres lo que lo hace único.</h3>
                <p>
                    ECOS es una invitación a mirar con más atención:
                    reconocer las historias, las tradiciones y las personas
                    que construyen la identidad de un territorio.
                </p>
                <a class="btn dark" href="/nosotros">Conoce ECOS ↗</a>
            </div>
        </div>
    </section>

    <section class="section pink">
        <div class="wrap">
            <div class="section-head">
                <div>
                    <span class="eyebrow">Empieza a explorar</span>
                    <h2>Elige tu camino.</h2>
                </div>
                <p class="section-intro">
                    Encuentra distintas formas de acercarte a Aquitania
                    y al Lago de Tota.
                </p>
            </div>

            <div class="cards">
                <article class="card">
                    <img src="{imagen('mapa')}" alt="Territorio">
                    <div class="card-body">
                        <span class="tag">01 · Territorio</span>
                        <h3>Explora el mapa</h3>
                        <p>Ubica lugares y prepara tu recorrido.</p>
                        <a class="text-link" href="/mapa">Abrir mapa ↗</a>
                    </div>
                </article>

                <article class="card">
                    <img src="{imagen('cultura')}" alt="Cultura">
                    <div class="card-body">
                        <span class="tag">02 · Memoria</span>
                        <h3>Conoce sus historias</h3>
                        <p>Acércate a la cultura y la memoria local.</p>
                        <a class="text-link" href="/cultura">Descubrir ↗</a>
                    </div>
                </article>

                <article class="card">
                    <img src="{imagen('servicios')}" alt="Viaje">
                    <div class="card-body">
                        <span class="tag">03 · Planifica</span>
                        <h3>Prepara tu visita</h3>
                        <p>Consulta información útil para viajar.</p>
                        <a class="text-link" href="/servicios">Ver servicios ↗</a>
                    </div>
                </article>
            </div>
        </div>
    </section>

    <section class="big-band">
        <div class="wrap big-band-inner">
            <h2>Hay más por conocer<br>de lo que imaginas.</h2>
            <div>
                <p>
                    El viaje no termina en el paisaje.
                    Empieza cuando descubres todo lo que hay detrás.
                </p>
                <a class="btn light" href="/buscar">Buscar en ECOS ↗</a>
            </div>
        </div>
    </section>
    """

    return layout("/inicio", contenido)


# =========================================================
# MAPA
# =========================================================


def pagina_mapa():
    contenido = hero("/mapa", "mapa")

    contenido += """
    <link rel="stylesheet"
        href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
        crossorigin="">

    <section class="section">
        <div class="wrap">
            <div class="explorer-heading">
                <span class="eyebrow">EXPLORADOR ECOS · COLOMBIA</span>
                <h2>Tu próximo destino está aquí.</h2>
                <p>Busca un lugar, organiza tu recorrido y guarda tus rutas favoritas.</p>
            </div>

            <div class="route-planner">
                <div class="route-fields">
                    <div class="route-field">
                        <label for="routeOrigin">Punto de partida</label>
                        <input id="routeOrigin" type="text"
                            value="Aquitania, Boyacá, Colombia"
                            placeholder="Ej. Aquitania, Boyacá">
                    </div>

                    <div class="route-field">
                        <label for="routeDestination">¿A dónde quieres ir?</label>
                        <input id="routeDestination" type="search"
                            placeholder="Ej. Playa Blanca, Lago de Tota">
                    </div>

                    <button type="button" class="route-button"
                        id="searchRouteButton" onclick="buscarRecorrido()">
                        Buscar recorrido ↗
                    </button>
                </div>

                <div class="map-filters">
                    <span>Explorar:</span>
                    <button type="button" onclick="buscarCategoria('naturaleza')">Naturaleza</button>
                    <button type="button" onclick="buscarCategoria('cultura')">Cultura</button>
                    <button type="button" onclick="buscarCategoria('gastronomía')">Gastronomía</button>
                    <button type="button" onclick="buscarCategoria('turismo')">Turismo</button>
                </div>
            </div>

            <div class="map-layout">
                <div id="ecosMap" aria-label="Mapa interactivo de Colombia"></div>

                <aside class="route-results">
                    <span class="eyebrow">PLANEA TU VIAJE</span>
                    <h3>Tu recorrido</h3>
                    <p id="routeStatus" class="route-status">
                        Busca un destino para consultar cómo llegar desde tu punto de partida.
                    </p>

                    <div id="routeDetails" class="route-details"></div>

                    <button type="button" id="saveRouteButton"
                        class="profile-save" disabled onclick="guardarRutaMapa()">
                        ♡ Guardar en mi perfil
                    </button>

                    <a id="googleMapsLink" class="btn dark route-google"
                        href="https://www.google.com/maps"
                        target="_blank" rel="noopener">
                        Abrir Google Maps ↗
                    </a>

                    <p class="map-attribution">
                        Mapa © OpenStreetMap · Rutas calculadas mediante OSRM.
                    </p>
                </aside>
            </div>

            <div class="notice">
                <strong>Importante:</strong> los resultados dependen de la cobertura
                de los servicios cartográficos. Las rutas son orientativas; verifica
                el estado de las vías y las condiciones locales antes de viajar.
            </div>
        </div>
    </section>

    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
        crossorigin=""></script>

    <script>
    const ecosMap = L.map("ecosMap").setView([5.58, -72.88], 10);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(ecosMap);

    let routeLayer = null;
    let originMarker = null;
    let destinationMarker = null;
    let currentRoute = null;

    const routeStatus = document.getElementById("routeStatus");
    const routeDetails = document.getElementById("routeDetails");
    const saveRouteButton = document.getElementById("saveRouteButton");
    const googleMapsLink = document.getElementById("googleMapsLink");

    async function geocodificar(lugar) {
        const url = "https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=co&q="
            + encodeURIComponent(lugar);

        const response = await fetch(url, {
            headers: {"Accept": "application/json"}
        });

        if (!response.ok) {
            throw new Error("No fue posible consultar el buscador de lugares.");
        }

        const resultados = await response.json();

        if (!resultados.length) {
            throw new Error("No encontramos ese lugar. Prueba con el municipio y departamento.");
        }

        return {
            lat: Number(resultados[0].lat),
            lon: Number(resultados[0].lon),
            nombre: resultados[0].display_name
        };
    }

    async function buscarRecorrido() {
        const origenTexto = document.getElementById("routeOrigin").value.trim();
        const destinoTexto = document.getElementById("routeDestination").value.trim();

        if (!origenTexto || !destinoTexto) {
            routeStatus.textContent = "Escribe un punto de partida y un destino.";
            return;
        }

        const boton = document.getElementById("searchRouteButton");
        boton.disabled = true;
        boton.textContent = "Buscando...";
        routeStatus.textContent = "Estamos buscando los lugares y calculando el recorrido.";
        routeDetails.replaceChildren();
        saveRouteButton.disabled = true;
        currentRoute = null;

        try {
            const [origen, destino] = await Promise.all([
                geocodificar(origenTexto),
                geocodificar(destinoTexto)
            ]);

            const url = "https://router.project-osrm.org/route/v1/driving/"
                + origen.lon + "," + origen.lat + ";"
                + destino.lon + "," + destino.lat
                + "?overview=full&geometries=geojson&alternatives=true&steps=true";

            const response = await fetch(url);

            if (!response.ok) {
                throw new Error("No fue posible calcular la ruta.");
            }

            const data = await response.json();

            if (data.code !== "Ok" || !data.routes || !data.routes.length) {
                throw new Error("No encontramos una ruta disponible entre esos lugares.");
            }

            const ruta = data.routes[0];
            const km = (ruta.distance / 1000).toFixed(1);
            const minutos = Math.round(ruta.duration / 60);

            if (routeLayer) ecosMap.removeLayer(routeLayer);
            if (originMarker) ecosMap.removeLayer(originMarker);
            if (destinationMarker) ecosMap.removeLayer(destinationMarker);

            routeLayer = L.geoJSON(ruta.geometry, {
                style: {
                    color: "#e5007d",
                    weight: 6,
                    opacity: 0.85
                }
            }).addTo(ecosMap);

            originMarker = L.marker([origen.lat, origen.lon])
                .addTo(ecosMap)
                .bindPopup("Punto de partida: " + origenTexto);

            destinationMarker = L.marker([destino.lat, destino.lon])
                .addTo(ecosMap)
                .bindPopup("Destino: " + destinoTexto);

            ecosMap.fitBounds(routeLayer.getBounds(), {padding: [30, 30]});

            currentRoute = {
                nombre: origenTexto + " → " + destinoTexto,
                origen: origenTexto,
                destino: destinoTexto,
                distancia: km + " km",
                duracion: minutos + " minutos"
            };

            routeStatus.textContent = "¡Encontramos un recorrido!";
            routeDetails.innerHTML =
                "<div class='route-metric'><strong>" + km +
                " km</strong><span>Distancia aproximada</span></div>" +
                "<div class='route-metric'><strong>" + minutos +
                " min</strong><span>Tiempo estimado en automóvil</span></div>" +
                "<p class='route-note'>Se encontraron " + data.routes.length +
                " alternativa(s) de ruta. Se muestra la primera opción.</p>";

            googleMapsLink.href =
                "https://www.google.com/maps/dir/?api=1&origin="
                + encodeURIComponent(origenTexto)
                + "&destination=" + encodeURIComponent(destinoTexto)
                + "&travelmode=driving";

            saveRouteButton.disabled = false;

        } catch (error) {
            routeStatus.textContent = error.message
                || "Ocurrió un problema al buscar el recorrido.";
        } finally {
            boton.disabled = false;
            boton.textContent = "Buscar recorrido ↗";
        }
    }

    function buscarCategoria(categoria) {
        const consultas = {
            naturaleza: "atractivos naturales",
            cultura: "lugares culturales",
            gastronomía: "restaurantes",
            turismo: "lugares turísticos"
        };

        document.getElementById("routeDestination").value =
            consultas[categoria] + " en Aquitania Boyacá";

        buscarRecorrido();
    }

    function guardarRutaMapa() {
    if (!currentRoute) {
        routeStatus.textContent =
            "Primero debes calcular un recorrido en el mapa.";
        return;
    }

    try {
        const sesion = JSON.parse(
            localStorage.getItem("ecos_sesion") ||
            '{"nombre":"Invitado","correo":""}'
        );

        const correo = (sesion.correo || "invitado")
            .trim()
            .toLowerCase();

        const profileKey = "ecos_perfil_" + correo;

        const perfil = JSON.parse(
            localStorage.getItem(profileKey) || "{}"
        );

        if (!Array.isArray(perfil.favoritos)) {
            perfil.favoritos = [];
        }

        const yaExiste = perfil.favoritos.some(ruta =>
            typeof ruta === "object" &&
            ruta !== null &&
            ruta.origen === currentRoute.origen &&
            ruta.destino === currentRoute.destino
        );

        if (yaExiste) {
            routeStatus.textContent =
                "Este recorrido ya está guardado en tu perfil.";
            return;
        }

        perfil.favoritos.push({
            nombre: currentRoute.nombre,
            origen: currentRoute.origen,
            destino: currentRoute.destino,
            distancia: currentRoute.distancia,
            duracion: currentRoute.duracion
        });

        localStorage.setItem(
            profileKey,
            JSON.stringify(perfil)
        );

        routeStatus.textContent =
            "¡Recorrido guardado! Ya puedes encontrarlo en Mis rutas favoritas.";

    } catch (error) {
        console.error("Error al guardar la ruta:", error);

        routeStatus.textContent =
            "No se pudo guardar el recorrido. Inténtalo de nuevo.";
    }
}

    
document.getElementById("routeDestination").addEventListener("keydown", event => {
    if (event.key === "Enter") buscarRecorrido();
});

// RECIBIR DESTINO DESDE EL BUSCADOR ECOS
const parametrosMapa = new URLSearchParams(window.location.search);

const destinoRecibido = parametrosMapa.get("destino");
const origenRecibido = parametrosMapa.get("origen");

if (destinoRecibido) {
    document.getElementById("routeDestination").value =
        destinoRecibido;
}

if (origenRecibido) {
    document.getElementById("routeOrigin").value =
        origenRecibido;
}

// Si viene una ruta guardada, calcularla automáticamente.
// Si solo viene un destino, dejarlo escrito para que el
// visitante decida cuándo calcular el recorrido.
if (destinoRecibido && origenRecibido) {
    setTimeout(() => buscarRecorrido(), 500);
}

setTimeout(() => ecosMap.invalidateSize(), 300);

    </script>
    """

    return layout("/mapa", contenido)


# =========================================================
# CULTURA
# =========================================================


def pagina_cultura():
    contenido = hero("/cultura", "cultura")

    contenido += """
    <section class="section">
        <div class="wrap split">
            <div class="copy">
                <span class="eyebrow">Memoria viva · ECOS</span>
                <h3>Hay historias que merecen ser contadas.</h3>
                <p>
                    Aquitania y el Lago de Tota guardan memorias,
                    experiencias y conocimientos que forman parte
                    de su identidad.
                </p>
                <p>
                    En ECOS queremos escuchar a quienes viven el
                    territorio y compartir sus historias para que
                    más personas puedan conocerlo desde sus propias voces.
                </p>
            </div>

            <div class="photo-block">
                <img src="/imagenes/cultura.jpg"
                    alt="Cultura y memoria del territorio">
            </div>
        </div>
    </section>

    <section class="section pink">
        <div class="wrap">
            <div class="section-head">
                <div>
                    <span class="eyebrow">Historias de nuestra gente</span>
                    <h2>Voces del territorio.</h2>
                </div>
                <p class="section-intro">
                    Relatos que nos acercan a las personas,
                    los lugares y las experiencias que hacen
                    único este territorio.
                </p>
            </div>

            <div class="cards">

                <article class="card">
                    <div class="card-body">
                        <span class="tag">Gastronomía · Memoria</span>
                        <h3>Pueblito Viejo</h3>
                        <p>
                            Siete relatos relacionados con el
                            Restaurante Pueblito Viejo y las
                            experiencias de quienes hacen parte
                            de este lugar.
                        </p>
                        <span class="text-link">
                            Relatos en preparación
                        </span>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">Territorio · Comunidad</span>
                        <h3>Isla San Pedro</h3>
                        <p>
                            Un espacio para conocer las historias,
                            experiencias y memorias relacionadas
                            con la Isla San Pedro y el Lago de Tota.
                        </p>
                        <span class="text-link">
                            Relato en preparación
                        </span>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">Identidad · Tradición</span>
                        <h3>Saberes que permanecen</h3>
                        <p>
                            Un espacio para reunir las costumbres,
                            conocimientos y tradiciones transmitidos
                            entre generaciones.
                        </p>
                        <span class="text-link">
                            Próximamente
                        </span>
                    </div>
                </article>

            </div>
        </div>
    </section>

    <section class="section blue">
        <div class="wrap">
            <div class="section-head">
                <div>
                    <span class="eyebrow">Nuestra memoria</span>
                    <h2>Las voces construyen identidad.</h2>
                </div>
            </div>

            <div class="copy">
                <p>
                    Cada persona tiene una historia que contar.
                    Cada recuerdo permite descubrir una nueva
                    manera de comprender el territorio.
                </p>
                <p>
                    Este espacio busca reconocer el valor de
                    las experiencias locales y conservar la
                    memoria de quienes hacen parte de Aquitania
                    y el Lago de Tota.
                </p>
            </div>
        </div>
    </section>
    """

    return layout("/cultura", contenido)



# =========================================================
# EXPERIENCIAS
# =========================================================

def pagina_experiencias():
    contenido = hero("/experiencias", "experiencias")

    contenido += f"""
    <section class="section">
        <div class="wrap">
            <div class="section-head">
                <div>
                    <span class="eyebrow">Formas de vivir el territorio</span>
                    <h2>Conecta con el lugar.</h2>
                </div>
                <p class="section-intro">
                    Una visita puede convertirse en una experiencia
                    cuando conocemos el entorno y nos acercamos a sus historias.
                </p>
            </div>

            <div class="cards">
                {tarjeta(LUGARES[0])}
                {tarjeta(LUGARES[2])}
                {tarjeta(LUGARES[3])}
            </div>

            <div class="notice">
                Estas tarjetas son ejemplos de categorías y no representan
                actividades, operadores ni recorridos confirmados.
            </div>
        </div>
    </section>
    """

    return layout("/experiencias", contenido)


# =========================================================
# SERVICIOS
# =========================================================


def pagina_servicios():
    contenido = hero("/servicios", "servicios")

    contenido += """
    <section class="section">
        <div class="wrap">

            <div class="section-head">
                <div>
                    <span class="eyebrow">Guía para viajeros · ECOS</span>
                    <h2>Prepara tu próximo destino.</h2>
                </div>

                <p class="section-intro">
                    Encuentra información de servicios turísticos
                    y recomendaciones para organizar tu visita
                    por esta región de Boyacá.
                </p>
            </div>

            <div class="cards">

                <a class="card" href="#tota">
                    <div class="card-body">
                        <span class="tag">Destino 01</span>
                        <h3>Tota</h3>
                        <p>
                            Conoce las opciones de servicios y la
                            información útil para visitar el municipio.
                        </p>
                        <strong>Explorar destino ↗</strong>
                    </div>
                </a>

                <a class="card" href="#aquitania">
                    <div class="card-body">
                        <span class="tag">Destino 02</span>
                        <h3>Aquitania</h3>
                        <p>
                            Organiza tu visita y descubre los servicios
                            disponibles en los alrededores del Lago de Tota.
                        </p>
                        <strong>Explorar destino ↗</strong>
                    </div>
                </a>

                <a class="card" href="#sogamoso">
                    <div class="card-body">
                        <span class="tag">Destino 03</span>
                        <h3>Sogamoso</h3>
                        <p>
                            Encuentra información para planear tu paso
                            por uno de los principales centros urbanos
                            de la región.
                        </p>
                        <strong>Explorar destino ↗</strong>
                    </div>
                </a>

            </div>
        </div>
    </section>

    <!-- TOTA -->
    <section class="section pink" id="tota">
        <div class="wrap">
            <span class="eyebrow">Destino 01 · Boyacá</span>
            <h2>Tota</h2>

            <p class="section-intro">
                Un espacio para reunir información de los servicios
                turísticos y las alternativas disponibles para los viajeros.
            </p>

            <div class="cards">
                <article class="card"><div class="card-body">
                    <span class="tag">Hospedaje</span>
                    <h3>¿Dónde alojarse?</h3>
                    <p>Información de hoteles, hospedajes y alojamientos.</p>
                </div></article>

                <article class="card"><div class="card-body">
                    <span class="tag">Gastronomía</span>
                    <h3>¿Dónde comer?</h3>
                    <p>Restaurantes, cafeterías y propuestas gastronómicas.</p>
                </div></article>

                <article class="card"><div class="card-body">
                    <span class="tag">Turismo</span>
                    <h3>Servicios turísticos</h3>
                    <p>Actividades, recorridos y servicios para visitantes.</p>
                </div></article>
            </div>
        </div>
    </section>

    <!-- AQUITANIA -->
    <section class="section" id="aquitania">
        <div class="wrap">
            <span class="eyebrow">Destino 02 · Boyacá</span>
            <h2>Aquitania</h2>

            <p class="section-intro">
                Descubre información útil para disfrutar Aquitania
                y conocer los servicios que acompañan la visita al Lago de Tota.
            </p>

            <div class="cards">
                <article class="card"><div class="card-body">
                    <span class="tag">Hospedaje</span>
                    <h3>Alojamientos</h3>
                    <p>Opciones para descansar y organizar tu estadía.</p>
                </div></article>

                <article class="card"><div class="card-body">
                    <span class="tag">Gastronomía</span>
                    <h3>Restaurantes</h3>
                    <p>Alternativas para disfrutar la gastronomía local.</p>
                </div></article>

                <article class="card"><div class="card-body">
                    <span class="tag">Movilidad</span>
                    <h3>Transporte y recorridos</h3>
                    <p>Información para desplazarte por el municipio y sus alrededores.</p>
                </div></article>
            </div>
        </div>
    </section>

    <!-- SOGAMOSO -->
    <section class="section blue" id="sogamoso">
        <div class="wrap">
            <span class="eyebrow">Destino 03 · Boyacá</span>
            <h2>Sogamoso</h2>

            <p class="section-intro">
                Una referencia para quienes desean conocer la ciudad,
                organizar su estadía o continuar su recorrido por Boyacá.
            </p>

            <div class="cards">
                <article class="card"><div class="card-body">
                    <span class="tag">Hospedaje</span>
                    <h3>Hoteles y alojamientos</h3>
                    <p>Alternativas para planear dónde pasar la noche.</p>
                </div></article>

                <article class="card"><div class="card-body">
                    <span class="tag">Gastronomía</span>
                    <h3>Restaurantes y cafés</h3>
                    <p>Información de lugares para comer y compartir.</p>
                </div></article>

                <article class="card"><div class="card-body">
                    <span class="tag">Movilidad</span>
                    <h3>Transporte</h3>
                    <p>Información útil para organizar desplazamientos y conexiones.</p>
                </div></article>
            </div>
        </div>
    </section>

    <!-- RECOMENDACIONES -->
    <section class="section">
        <div class="wrap">

            <div class="section-head">
                <div>
                    <span class="eyebrow">Antes de salir</span>
                    <h2>Viaja preparado.</h2>
                </div>
                <p class="section-intro">
                    Algunas recomendaciones generales para disfrutar
                    tu recorrido con tranquilidad y responsabilidad.
                </p>
            </div>

            <div class="cards">

                <article class="card">
                    <div class="card-body">
                        <span class="tag">01 · Planeación</span>
                        <h3>Organiza tu recorrido</h3>
                        <p>
                            Consulta las distancias, los tiempos de
                            desplazamiento y las condiciones de las vías
                            antes de iniciar tu viaje.
                        </p>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">02 · Clima</span>
                        <h3>Prepárate para el clima</h3>
                        <p>
                            Lleva ropa abrigada, impermeable y calzado
                            cómodo. Las condiciones del clima pueden cambiar.
                        </p>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">03 · Cuidado</span>
                        <h3>Respeta el entorno</h3>
                        <p>
                            Evita dejar residuos, cuida las fuentes de agua
                            y respeta los espacios naturales y comunitarios.
                        </p>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">04 · Servicios</span>
                        <h3>Confirma antes de viajar</h3>
                        <p>
                            Verifica horarios, tarifas, disponibilidad
                            y datos de contacto directamente con cada establecimiento.
                        </p>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">05 · Equipaje</span>
                        <h3>Lleva lo necesario</h3>
                        <p>
                            Ten a mano agua, documentos, protección solar
                            y los elementos que puedas necesitar durante el recorrido.
                        </p>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">06 · Comunidad</span>
                        <h3>Valora lo local</h3>
                        <p>
                            Apoya los emprendimientos de la región,
                            conoce sus costumbres y trata con respeto
                            a quienes habitan cada lugar.
                        </p>
                    </div>
                </article>

            </div>
        </div>
    </section>

    <section class="section pink">
        <div class="wrap">
            <div class="notice">
                ECOS es una guía informativa en construcción.
                Los establecimientos, servicios, tarifas y contactos
                se incorporarán a medida que se recopile y verifique
                la información de cada destino.
            </div>
        </div>
    </section>
    """

    return layout("/servicios", contenido)


# =========================================================
# BÚSQUEDA
# =========================================================


def pagina_buscar():
    contenido = hero("/buscar", "territorio")

    lugares = [
        {
            "nombre": "Lago de Tota",
            "municipio": "Aquitania y alrededores",
            "categoria": "Naturaleza",
            "descripcion": "Descubre el lago y sus paisajes.",
            "palabras": ["lago", "tota", "laguna", "agua"]
        },
        {
            "nombre": "Aquitania",
            "municipio": "Aquitania, Boyacá",
            "categoria": "Municipio",
            "descripcion": "Explora el municipio y sus alrededores.",
            "palabras": ["aquitania", "pueblo", "municipio"]
        },
        {
            "nombre": "Tota",
            "municipio": "Tota, Boyacá",
            "categoria": "Municipio",
            "descripcion": "Conoce este destino de la región.",
            "palabras": ["tota", "municipio"]
        },
        {
            "nombre": "Sogamoso",
            "municipio": "Sogamoso, Boyacá",
            "categoria": "Municipio",
            "descripcion": "Consulta este punto de conexión para recorrer Boyacá.",
            "palabras": ["sogamoso", "ciudad"]
        },
        {
            "nombre": "Playa Blanca",
            "municipio": "Lago de Tota, Boyacá",
            "categoria": "Lugar turístico",
            "descripcion": "Encuentra este destino junto al Lago de Tota.",
            "palabras": ["playa", "playa blanca", "playablanca"]
        },
        {
            "nombre": "Isla San Pedro",
            "municipio": "Lago de Tota, Boyacá",
            "categoria": "Lugar turístico",
            "descripcion": "Explora este lugar del Lago de Tota.",
            "palabras": ["isla", "san pedro", "isla san pedro"]
        },
        {
            "nombre": "Pueblito Viejo",
            "municipio": "Lago de Tota, Boyacá",
            "categoria": "Gastronomía",
            "descripcion": "Encuentra este establecimiento y su entorno.",
            "palabras": ["pueblito", "pueblito viejo", "restaurante"]
        }
    ]

    datos_json = json.dumps(lugares, ensure_ascii=False).replace("</", "<\\/")

    contenido += f"""
    <section class="section">
        <div class="wrap">

            <div class="section-head">
                <div>
                    <span class="eyebrow">Buscador inteligente ECOS</span>
                    <h2>¿Qué quieres descubrir?</h2>
                </div>

                <p class="section-intro">
                    Busca municipios, lugares turísticos o recorridos
                    que hayas guardado en tu perfil.
                </p>
            </div>

            <div class="searchbar">
                <input
                    id="ecosSearch"
                    type="search"
                    placeholder="Ej. Playa Blanca, Aquitania, Isla San Pedro..."
                    aria-label="Buscar un lugar o recorrido"
                    autocomplete="off">
            </div>

            <p id="searchStatus" class="empty" aria-live="polite">
                Escribe el nombre de un destino para comenzar.
            </p>

            <div class="cards" id="searchResults"></div>

        </div>
    </section>

    <script>
    const lugaresECOS = {datos_json};

    const buscador = document.getElementById("ecosSearch");
    const resultados = document.getElementById("searchResults");
    const estadoBusqueda = document.getElementById("searchStatus");

    function normalizar(texto) {{
        return String(texto || "")
            .normalize("NFD")
            .replace(/[\\u0300-\\u036f]/g, "")
            .toLowerCase()
            .trim();
    }}

    function escaparHTML(texto) {{
        return String(texto || "").replace(/[&<>"']/g, letra => ({{
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        }}[letra]));
    }}

    function obtenerRutasGuardadas() {{
        try {{
            const sesion = JSON.parse(
                localStorage.getItem("ecos_sesion") || "{{}}"
            );

            const correo = (sesion.correo || "invitado")
                .trim()
                .toLowerCase();

            const perfil = JSON.parse(
                localStorage.getItem("ecos_perfil_" + correo) || "{{}}"
            );

            return Array.isArray(perfil.favoritos)
                ? perfil.favoritos.filter(r =>
                    typeof r === "object" && r !== null
                )
                : [];

        }} catch (error) {{
            return [];
        }}
    }}

    function buscarECOS() {{
        const consulta = normalizar(buscador.value);

        resultados.innerHTML = "";

        if (!consulta) {{
            estadoBusqueda.textContent =
                "Escribe el nombre de un destino para comenzar.";
            return;
        }}

        const encontrados = lugaresECOS.filter(lugar => {{
            const texto = normalizar(
                lugar.nombre + " " +
                lugar.municipio + " " +
                lugar.categoria + " " +
                lugar.descripcion + " " +
                lugar.palabras.join(" ")
            );

            return texto.includes(consulta) ||
                consulta.split(" ").every(palabra =>
                    texto.includes(palabra)
                );
        }});

        const rutas = obtenerRutasGuardadas();

        const rutasEncontradas = rutas.filter(ruta => {{
            const texto = normalizar(
                (ruta.nombre || "") + " " +
                (ruta.origen || "") + " " +
                (ruta.destino || "")
            );

            return texto.includes(consulta) ||
                consulta.split(" ").every(palabra =>
                    texto.includes(palabra)
                );
        }});

        encontrados.forEach(lugar => {{
            const tarjeta = document.createElement("article");
            tarjeta.className = "card";

            const destino = encodeURIComponent(lugar.nombre);

            tarjeta.innerHTML = `
                <div class="card-body">
                    <span class="tag">${{escaparHTML(lugar.categoria)}} · ${{escaparHTML(lugar.municipio)}}</span>
                    <h3>${{escaparHTML(lugar.nombre)}}</h3>
                    <p>${{escaparHTML(lugar.descripcion)}}</p>
                    <a class="btn dark" href="/mapa?destino=${{destino}}">
                        Ver en el mapa ↗
                    </a>
                </div>
            `;

            resultados.appendChild(tarjeta);
        }});

        rutasEncontradas.forEach(ruta => {{
            const tarjeta = document.createElement("article");
            tarjeta.className = "card";

            const origen = encodeURIComponent(ruta.origen || "");
            const destino = encodeURIComponent(ruta.destino || "");

            tarjeta.innerHTML = `
                <div class="card-body">
                    <span class="tag">Ruta guardada · Mi perfil</span>
                    <h3>${{escaparHTML(ruta.nombre || "Mi recorrido")}}</h3>
                    <p>Desde: ${{escaparHTML(ruta.origen)}}</p>
                    <p>Hasta: ${{escaparHTML(ruta.destino)}}</p>
                    <a class="btn dark"
                        href="/mapa?origen=${{origen}}&destino=${{destino}}">
                        Volver a este recorrido ↗
                    </a>
                </div>
            `;

            resultados.appendChild(tarjeta);
        }});

        const total = encontrados.length + rutasEncontradas.length;

        estadoBusqueda.textContent = total
            ? "Encontramos " + total + " resultado(s)."
            : "No encontramos coincidencias. Prueba con otro nombre o palabra clave.";
    }}

    buscador.addEventListener("input", buscarECOS);

    </script>
    """

    return layout("/buscar", contenido)


# =========================================================
# PERFIL DEL VIAJERO
# =========================================================

def pagina_perfil():
    contenido = """
    <section class="profile-hero">
        <div class="wrap profile-heading">
            <div class="profile-avatar" id="profileAvatar">E</div>
            <div>
                <span class="eyebrow">MI ESPACIO ECOS</span>
                <h1>Hola, <span id="profileGreeting">viajero.</span></h1>
                <p>Este es tu rincón para guardar lo que quieres descubrir.</p>
            </div>
        </div>
    </section>

    <section class="section">
        <div class="wrap profile-grid">

            <div>
                <div class="profile-card">
                    <span class="eyebrow">Tu identidad viajera</span>
                    <h2>Personaliza tu perfil.</h2>

                    <form id="profileForm">
                        <div class="profile-field">
                            <label for="profileName">Tu nombre</label>
                            <input id="profileName" type="text"
                                maxlength="45" placeholder="¿Cómo te llamas?">
                        </div>

                        <div class="profile-field">
                            <label for="profileBio">Sobre ti</label>
                            <textarea id="profileBio" maxlength="180"
                                placeholder="Cuéntanos qué te gusta descubrir..."></textarea>
                        </div>

                        <div class="profile-field">
                            <label for="profileColor">Color de tu perfil</label>
                            <select id="profileColor">
                                <option value="#e5007d">Magenta ECOS</option>
                                <option value="#079ed8">Azul ECOS</option>
                                <option value="#101018">Negro</option>
                                <option value="#e6a700">Amarillo</option>
                                <option value="#43865a">Verde naturaleza</option>
                            </select>
                        </div>

                        <div class="profile-field">
                            <label>¿Qué te gusta explorar?</label>
                            <div class="profile-interests">
                                <label class="profile-interest">
                                    <input type="checkbox" name="interest"
                                        value="Naturaleza">
                                    Naturaleza
                                </label>
                                <label class="profile-interest">
                                    <input type="checkbox" name="interest"
                                        value="Cultura">
                                    Cultura
                                </label>
                                <label class="profile-interest">
                                    <input type="checkbox" name="interest"
                                        value="Gastronomía">
                                    Gastronomía
                                </label>
                                <label class="profile-interest">
                                    <input type="checkbox" name="interest"
                                        value="Aventura">
                                    Aventura
                                </label>
                                <label class="profile-interest">
                                    <input type="checkbox" name="interest"
                                        value="Historia">
                                    Historia
                                </label>
                                <label class="profile-interest">
                                    <input type="checkbox" name="interest"
                                        value="Fotografía">
                                    Fotografía
                                </label>
                            </div>
                        </div>

                        <button class="profile-save" type="submit">
                            Guardar mi perfil
                        </button>
                        <p class="profile-message" id="profileMessage"
                            aria-live="polite"></p>
                    </form>
                </div>

                <div class="profile-stats">
                    <div class="profile-stat">
                        <strong id="favoriteCount">0</strong>
                        <span>Rutas favoritas</span>
                    </div>
                    <div class="profile-stat">
                        <strong id="interestCount">0</strong>
                        <span>Intereses</span>
                    </div>
                </div>
            </div>

            <div class="profile-card">
                <span class="eyebrow">Tu próxima aventura</span>
                <h2>Mis rutas favoritas.</h2>
                <p>
                    Guarda los recorridos que te gustaría realizar
                    y vuelve a ellos cuando quieras.
                </p>

                <p class="favorite-hint">
                    Los recorridos que guardes desde el mapa aparecerán aquí.
                </p>

                <div class="favorite-list" id="favoriteList"></div>

                <p class="profile-message" id="favoriteMessage"
                    aria-live="polite"></p>

                <div class="notice" style="margin-top:22px">
                    <strong>Un consejo ECOS:</strong>
                    guarda los lugares que más te llamen la atención.
                    Así podrás organizar poco a poco tu propio recorrido
                    por Aquitania y el Lago de Tota.
                </div>
            </div>

        </div>
    </section>

    <script>
    const sessionData = JSON.parse(
        localStorage.getItem("ecos_sesion") || '{"nombre":"Invitado","correo":""}'
    );

    const profileEmail = (sessionData.correo || "invitado")
    .trim()
    .toLowerCase();

const profileKey = "ecos_perfil_" + profileEmail;

const defaultProfile = {
        nombre: sessionData.nombre || "Viajero",
        bio: "",
        color: "#e5007d",
        intereses: [],
        favoritos: []
    };

    let profileData = cargarPerfil();

    
function cargarPerfil() {
    try {
        const saved = JSON.parse(localStorage.getItem(profileKey) || "null");

        if (!saved || typeof saved !== "object") {
            return {...defaultProfile};
        }

        return {
            ...defaultProfile,
            ...saved,
            nombre: (saved.nombre || sessionData.nombre || "Viajero").trim(),
            bio: saved.bio || "",
            color: saved.color || "#e5007d",
            intereses: Array.isArray(saved.intereses) ? saved.intereses : [],
            favoritos: Array.isArray(saved.favoritos) ? saved.favoritos : []
        };
    } catch (error) {
        return {...defaultProfile};
    }
}

    
function guardarDatosPerfil() {
    try {
        localStorage.setItem(profileKey, JSON.stringify(profileData));
        return true;
    } catch (error) {
        console.error("Error guardando el perfil:", error);
        document.getElementById("profileMessage").textContent =
            "No se pudo guardar. Revisa el almacenamiento del navegador.";
        return false;
    }
}

    function actualizarPerfilVisual() {
        const nombre = profileData.nombre || "Viajero";
        const inicial = nombre.trim().charAt(0).toUpperCase() || "E";

        document.getElementById("profileGreeting").textContent = nombre;
        document.getElementById("profileAvatar").textContent = inicial;
        document.getElementById("profileAvatar").style.background =
            profileData.color;

        document.getElementById("favoriteCount").textContent =
            profileData.favoritos.length;

        document.getElementById("interestCount").textContent =
            profileData.intereses.length;
    }

    function cargarFormularioPerfil() {
        document.getElementById("profileName").value = profileData.nombre;
        document.getElementById("profileBio").value = profileData.bio;
        document.getElementById("profileColor").value = profileData.color;

        document.querySelectorAll('input[name="interest"]').forEach(input => {
            input.checked = profileData.intereses.includes(input.value);
        });

        actualizarPerfilVisual();
        mostrarFavoritos();
    }

    document.getElementById("profileForm").addEventListener("submit", function(event) {
        event.preventDefault();

        const nombre = document.getElementById("profileName").value.trim();

        if (!nombre) {
            document.getElementById("profileMessage").textContent =
                "Escribe tu nombre antes de guardar.";
            return;
        }

        profileData.nombre = nombre;
        profileData.bio = document.getElementById("profileBio").value.trim();
        profileData.color = document.getElementById("profileColor").value;

        profileData.intereses = Array.from(
            document.querySelectorAll('input[name="interest"]:checked')
        ).map(input => input.value);

        guardarDatosPerfil();
        actualizarPerfilVisual();

        document.getElementById("profileMessage").textContent =
            "¡Tu perfil ECOS se guardó correctamente!";
    });

    function eliminarFavorito(ruta) {
    profileData.favoritos = profileData.favoritos.filter(
        item => item !== ruta
    );

    guardarDatosPerfil();
    mostrarFavoritos();

    document.getElementById("favoriteMessage").textContent =
        "Ruta eliminada de tus favoritos.";
}

    
function mostrarFavoritos() {
    const lista = document.getElementById("favoriteList");
    lista.replaceChildren();

    if (profileData.favoritos.length === 0) {
        const vacio = document.createElement("p");
        vacio.className = "empty";
        vacio.textContent =
            "Todavía no tienes rutas guardadas. ¡Agrega tu primera aventura!";
        lista.appendChild(vacio);
    }

    profileData.favoritos.forEach((ruta, indice) => {
        const item = document.createElement("article");
        item.className = "favorite-item";

        const info = document.createElement("div");
        const titulo = document.createElement("h3");
        const descripcion = document.createElement("p");

        if (typeof ruta === "string") {
            titulo.textContent = ruta;
            descripcion.textContent = "Ruta guardada en tu perfil ECOS";
        } else {
            titulo.textContent = ruta.nombre || "Mi recorrido";

            descripcion.textContent =
                "Desde: " + (ruta.origen || "No especificado") +
                " · Hasta: " + (ruta.destino || "No especificado") +
                " · " + (ruta.distancia || "");
        }

        info.append(titulo, descripcion);

// Contenedor de acciones
const acciones = document.createElement("div");
acciones.style.display = "flex";
acciones.style.gap = "10px";
acciones.style.alignItems = "center";
acciones.style.flexWrap = "wrap";

// Botón para abrir la ruta
if (typeof ruta === "object" && ruta !== null &&
    ruta.origen && ruta.destino) {

    const abrir = document.createElement("a");

    abrir.className = "favorite-remove";
    abrir.textContent = "Abrir recorrido ↗";
    abrir.href =
        "https://www.google.com/maps/dir/?api=1&origin=" +
        encodeURIComponent(ruta.origen) +
        "&destination=" +
        encodeURIComponent(ruta.destino) +
        "&travelmode=driving";

    abrir.target = "_blank";
    abrir.rel = "noopener noreferrer";

    abrir.style.textDecoration = "none";
    abrir.style.display = "inline-block";

    acciones.appendChild(abrir);
}

// Botón para quitar la ruta
const boton = document.createElement("button");
boton.className = "favorite-remove";
boton.type = "button";
boton.textContent = "Quitar";

boton.addEventListener("click", () => {
    profileData.favoritos.splice(indice, 1);
    guardarDatosPerfil();
    mostrarFavoritos();

    document.getElementById("favoriteMessage").textContent =
        "Ruta eliminada de tus favoritos.";
});

acciones.appendChild(boton);

item.append(info, acciones);
lista.appendChild(item);
        });

    actualizarPerfilVisual();
}

cargarFormularioPerfil();
</script>
    """

    return layout("/perfil", contenido)
# =========================================================
# NOSOTROS
# =========================================================


def pagina_nosotros():
    contenido = hero("/nosotros", "nosotros")

    contenido += f"""
    <section class="section">
        <div class="wrap split">
            <div class="photo-block">
                <img src="{imagen('nosotros')}" alt="Paisaje del territorio">
            </div>

            <div class="copy">
                <span class="eyebrow">¿Qué es ECOS?</span>
                <h3>Una invitación a descubrir lo que no siempre se ve.</h3>

                <p>
                    Cuando llegamos a Aquitania podemos reconocer fácilmente
                    sus paisajes, el Lago de Tota, la cebolla y la trucha.
                    Sin embargo, durante nuestra investigación encontramos
                    que hay mucho más detrás de lo que el turista alcanza a ver.
                </p>

                <p>
                    Descubrimos diferentes historias que hacen parte de la
                    memoria del municipio, como relatos muiscas, tradiciones
                    religiosas, historias sobre la trucha y, especialmente,
                    la leyenda del Monstruo del Lago de Tota o Diablo Ballena.
                </p>

                <p>
                    Esta historia llamó nuestra atención porque genera
                    misterio y curiosidad. Nos hizo pensar que, si una persona
                    conoce esta leyenda, puede comenzar a preguntarse:
                </p>

                <blockquote>
                    <strong>¿Qué otras historias existen en Aquitania?</strong>
                </blockquote>

                <p>
                    A partir de esta pregunta nace ECOS, una aplicación de
                    turismo y cultura que convierte esa curiosidad en una
                    forma de explorar el territorio.
                </p>
            </div>
        </div>
    </section>

    <section class="section blue">
        <div class="wrap">
            <div class="cards">

                <article class="card">
                    <div class="card-body">
                        <span class="tag">Propósito</span>
                        <h3>Conectar</h3>
                        <p>
                            Acercar a los visitantes a la riqueza cultural
                            y natural del territorio.
                        </p>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">Misión</span>
                        <h3>Compartir</h3>
                        <p>
                            Crear una experiencia digital que permita a los
                            visitantes conocer las historias, tradiciones y
                            cultura de Aquitania de una manera sencilla,
                            atractiva e interactiva.
                        </p>
                    </div>
                </article>

                <article class="card">
                    <div class="card-body">
                        <span class="tag">Visión</span>
                        <h3>Valorar</h3>
                        <p>
                            Ser una herramienta que ayude a dar a conocer
                            y valorar las historias que hacen parte de la
                            identidad cultural de Aquitania.
                        </p>
                    </div>
                </article>

            </div>
        </div>
    </section>
    """

    return layout("/nosotros", contenido)


# =========================================================
# CONECTAR DIRECCIONES CON PÁGINAS
# =========================================================
def obtener_pagina(ruta):
    funciones = {
        "/inicio": pagina_inicio,
        "/mapa": pagina_mapa,
        "/cultura": pagina_cultura,
        "/experiencias": pagina_experiencias,
        "/servicios": pagina_servicios,
        "/buscar": pagina_buscar,
        "/nosotros": pagina_nosotros,
        "/perfil": pagina_perfil,
    }

    return funciones.get(ruta, pagina_inicio)()


# =========================================================
# SERVIDOR
# =========================================================

class PaginaECOS(BaseHTTPRequestHandler):

    def responder(self, codigo, contenido, tipo):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(contenido)

    def do_GET(self):
        ruta = unquote(urlparse(self.path).path)

        # Pantalla de acceso
        if ruta == "/":
            self.responder(
                200,
                pagina_acceso().encode("utf-8"),
                "text/html; charset=utf-8"
            )
            return

        # Logo
        if ruta == "/logo.png":
            archivo = CARPETA / "logo.png"
            if archivo.is_file():
                self.responder(200, archivo.read_bytes(), "image/png")
            else:
                self.responder(404, b"No se encontro logo.png", "text/plain")
            return

        # Fotografías locales
        if ruta.startswith("/imagenes/"):
            nombre = ruta.removeprefix("/imagenes/")
            archivo = (CARPETA_IMAGENES / nombre).resolve()

            try:
                archivo.relative_to(CARPETA_IMAGENES.resolve())
            except ValueError:
                self.responder(403, b"Acceso no permitido", "text/plain")
                return

            if archivo.is_file() and archivo.suffix.lower() in {
                ".jpg", ".jpeg", ".png", ".webp", ".gif"
            }:
                tipo, _ = mimetypes.guess_type(str(archivo))
                self.responder(
                    200,
                    archivo.read_bytes(),
                    tipo or "application/octet-stream"
                )
            else:
                self.responder(404, b"Imagen no encontrada", "text/plain")
            return

        # Páginas del proyecto
        if ruta in PAGINAS:
            pagina = obtener_pagina(ruta)
            self.responder(
                200,
                pagina.encode("utf-8"),
                "text/html; charset=utf-8"
            )
            return

        # Página no encontrada
        pagina_error = layout(
            "/inicio",
            """
            <section class="section">
                <div class="wrap">
                    <span class="eyebrow">Error 404</span>
                    <h1>Esta ruta no existe.</h1>
                    <p>Vuelve al inicio para seguir explorando ECOS.</p>
                    <br>
                    <a class="btn dark" href="/inicio">Ir al inicio ↗</a>
                </div>
            </section>
            """
        )

        self.responder(
            404,
            pagina_error.encode("utf-8"),
            "text/html; charset=utf-8"
        )

    def log_message(self, formato, *args):
        pass


# =========================================================
# OBTENER IP DEL COMPUTADOR
# =========================================================

def obtener_ip_local():
    conexion = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        conexion.connect(("8.8.8.8", 80))
        return conexion.getsockname()[0]
    except OSError:
        return "No disponible"
    finally:
        conexion.close()


# =========================================================
# INICIAR ECOS
# =========================================================

if __name__ == "__main__":
    CARPETA_IMAGENES.mkdir(exist_ok=True)

    servidor = ThreadingHTTPServer(
        ("0.0.0.0", PUERTO),
        PaginaECOS
    )

    print("\n================================")
    print("          ECOS ESTA ACTIVO")
    print("================================")
    print(f"Puerto: {PUERTO}")
    print("Servidor iniciado correctamente.")
    print("================================\n")

    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando ECOS...")
    finally:
        servidor.server_close()

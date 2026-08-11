from pathlib import Path
import math
import re

import altair as alt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# ------------------------------------------------------------
# Configuración general
# ------------------------------------------------------------

st.set_page_config(
    page_title="Campañas de corta para la Armada española",
    page_icon="🌲",
    layout="wide",
    initial_sidebar_state="collapsed"
)

alt.data_transformers.disable_max_rows()


# ------------------------------------------------------------
# Identidad visual
# ------------------------------------------------------------

st.html(
    """
    <style>
    :root {
        --marfil: #F7F3EA;
        --papel: #FFFDF8;
        --verde: #20362D;
        --verde-medio: #51685C;
        --salvia: #AAB9A5;
        --salvia-clara: #E7E8DE;
        --terracota: #A65A3A;
        --terracota-clara: #E7C8B8;
        --linea: #D8D4C8;
        --texto: #28332E;
    }

    .stApp {
        background:
            radial-gradient(
                circle at 92% 2%,
                rgba(166, 90, 58, 0.08),
                transparent 25rem
            ),
            var(--marfil);
        color: var(--texto);
    }

    .block-container {
        max-width: 1280px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3, h4 {
        color: var(--verde) !important;
        letter-spacing: -0.02em;
    }

    div[data-testid="stSelectbox"] label,
    div[data-testid="stSlider"] label {
        color: var(--verde) !important;
        font-weight: 650 !important;
    }

    div[data-baseweb="select"] > div {
        background: var(--papel);
        border-color: var(--linea);
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 2.4rem 2.6rem 2.2rem;
        margin-bottom: 2.2rem;
        border: 1px solid #CDD2C7;
        border-top: 5px solid var(--terracota);
        border-radius: 12px;
        background:
            linear-gradient(
                115deg,
                rgba(255, 253, 248, 0.98),
                rgba(231, 232, 222, 0.92)
            );
        box-shadow: 0 12px 30px rgba(32, 54, 45, 0.08);
    }

    .hero::after {
        content: "";
        position: absolute;
        width: 230px;
        height: 230px;
        right: -80px;
        top: -105px;
        border: 32px solid rgba(166, 90, 58, 0.10);
        border-radius: 50%;
    }

    .hero-kicker {
        margin-bottom: 0.65rem;
        color: var(--terracota);
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }

    .hero h1 {
        margin: 0;
        color: var(--verde);
        font-family: Georgia, "Times New Roman", serif;
        font-size: clamp(2.25rem, 5vw, 4.25rem);
        font-weight: 600;
        line-height: 1.02;
    }

    .hero-subtitle {
        max-width: 850px;
        margin: 0.8rem 0 1rem;
        color: var(--verde-medio);
        font-size: 1.15rem;
        font-weight: 650;
    }

    .hero-text {
        max-width: 900px;
        margin: 0;
        color: #394740;
        font-size: 1rem;
        line-height: 1.65;
    }

    .section-heading {
        display: grid;
        grid-template-columns: auto 1fr;
        gap: 1rem;
        align-items: start;
        margin: 3rem 0 1.15rem;
    }

    .section-number {
        display: grid;
        place-items: center;
        width: 2.55rem;
        height: 2.55rem;
        border-radius: 50%;
        background: var(--terracota);
        color: white;
        font-weight: 800;
        box-shadow: 0 5px 12px rgba(166, 90, 58, 0.18);
    }

    .section-eyebrow {
        margin-bottom: 0.18rem;
        color: var(--terracota);
        font-size: 0.74rem;
        font-weight: 800;
        letter-spacing: 0.13em;
        text-transform: uppercase;
    }

    .section-title {
        color: var(--verde);
        font-family: Georgia, "Times New Roman", serif;
        font-size: clamp(1.65rem, 3vw, 2.3rem);
        font-weight: 600;
        line-height: 1.15;
    }

    .section-text {
        max-width: 940px;
        margin: 0 0 1.15rem 3.55rem;
        color: #46534C;
        line-height: 1.65;
    }

    .context-box,
    .transition-box,
    .closing-box {
        padding: 0.9rem 1.05rem;
        border-radius: 7px;
        line-height: 1.55;
    }

    .context-box {
        margin: 0.4rem 0 1rem;
        border-left: 4px solid var(--salvia);
        background: rgba(231, 232, 222, 0.72);
        color: #35443D;
    }

    .transition-box {
        margin: 2.8rem 0 0.2rem;
        border-left: 4px solid var(--terracota);
        background: rgba(231, 200, 184, 0.22);
        color: #4B403A;
        font-family: Georgia, "Times New Roman", serif;
        font-size: 1.05rem;
    }

    .closing-box {
        margin-top: 3rem;
        border: 1px solid #C8D0C5;
        background:
            linear-gradient(
                120deg,
                var(--salvia-clara),
                var(--papel)
            );
        color: var(--verde);
        font-family: Georgia, "Times New Roman", serif;
        font-size: 1.08rem;
    }

    .small-note {
        color: #617067;
        font-size: 0.88rem;
        line-height: 1.5;
    }

    div[data-testid="stDataFrame"] {
        overflow: hidden;
        border: 1px solid var(--linea);
        border-radius: 6px;
    }

    hr {
        border-color: var(--linea) !important;
    }

    @media (max-width: 760px) {
        .hero {
            padding: 1.7rem 1.25rem;
        }

        .section-text {
            margin-left: 0;
        }
    }
    </style>
    """
)


# ------------------------------------------------------------
# Rutas y archivos
# ------------------------------------------------------------

ruta_app = Path(__file__).resolve().parent
ruta_datos = ruta_app / "data"

archivos = {
    "registros":
        "registros.csv",
    "especies":
        "registro_especie.csv",
    "lugares":
        "registro_lugar.csv",
    "propiedad":
        "registro_propiedad.csv"
}

filas_esperadas = {
    "registros": 697,
    "especies": 728,
    "lugares": 734,
    "propiedad": 705
}

columnas_requeridas = {
    "registros": {
        "id_registro",
        "intervalo_cronologico_registro",
        "periodo_historico",
        "metodo_suministro",
        "nombre_agente",
        "numero_total_arboles"
    },
    "especies": {
        "id_registro",
        "especie_designacion_vernacular",
        "numero_arboles_especie",
        "familia_botanica",
        "genero_botanico",
        "especie_botanica"
    },
    "lugares": {
        "id_registro",
        "toponimo_fuente",
        "lugar_mtn25",
        "municipio_actual",
        "provincia_actual",
        "categoria_paisaje_historico"
    },
    "propiedad": {
        "id_registro",
        "tipo_propiedad",
        "nombre_propietario"
    }
}


# ------------------------------------------------------------
# Carga validada del modelo relacional
# ------------------------------------------------------------

@st.cache_data(
    show_spinner=False
)
def cargar_datos():
    tablas = {}

    for clave, nombre_archivo in (
        archivos.items()
    ):
        ruta_archivo = (
            ruta_datos
            / nombre_archivo
        )

        if not ruta_archivo.exists():
            raise FileNotFoundError(
                "No se encuentra "
                f"{ruta_archivo.as_posix()}."
            )

        tabla = pd.read_csv(
            ruta_archivo,
            encoding="utf-8-sig"
        )

        columnas_ausentes = (
            columnas_requeridas[clave]
            - set(tabla.columns)
        )

        if columnas_ausentes:
            raise KeyError(
                f"Faltan columnas en {nombre_archivo}: "
                f"{', '.join(sorted(columnas_ausentes))}."
            )

        if len(tabla) != filas_esperadas[clave]:
            raise ValueError(
                f"{nombre_archivo}: se esperaban "
                f"{filas_esperadas[clave]} filas "
                f"y se encontraron {len(tabla)}."
            )

        tabla["id_registro"] = (
            pd.to_numeric(
                tabla["id_registro"],
                errors="raise"
            )
            .astype(int)
        )

        tablas[clave] = tabla

    tablas["registros"][
        "numero_total_arboles"
    ] = pd.to_numeric(
        tablas["registros"][
            "numero_total_arboles"
        ],
        errors="coerce"
    )

    tablas["especies"][
        "numero_arboles_especie"
    ] = pd.to_numeric(
        tablas["especies"][
            "numero_arboles_especie"
        ],
        errors="coerce"
    )

    return tablas


try:
    tablas = cargar_datos()

except (
    FileNotFoundError,
    KeyError,
    ValueError
) as error:
    st.error(
        "No fue posible cargar el "
        f"modelo relacional: {error}"
    )
    st.stop()


registros = tablas["registros"]
registro_especie = tablas["especies"]
registro_lugar = tablas["lugares"]
registro_propiedad = tablas["propiedad"]


# ------------------------------------------------------------
# Funciones generales
# ------------------------------------------------------------

def lista_ordenada(
    serie
):
    return sorted(
        serie
        .dropna()
        .astype(str)
        .unique()
        .tolist(),
        key=str.casefold
    )


def normalizar_texto(
    serie,
    valor_ausente
):
    return (
        serie
        .astype("string")
        .str.strip()
        .replace(
            r"^\s*$",
            pd.NA,
            regex=True
        )
        .fillna(
            valor_ausente
        )
    )


def formatear_entero(
    valor
):
    if pd.isna(valor):
        return "—"

    return (
        f"{float(valor):,.0f}"
        .replace(",", ".")
    )


def encabezado_seccion(
    numero,
    eje,
    titulo
):
    st.html(
        f"""
        <div class="section-heading">
            <div class="section-number">
                {numero}
            </div>

            <div>
                <div class="section-eyebrow">
                    {eje}
                </div>

                <div class="section-title">
                    {titulo}
                </div>
            </div>
        </div>
        """
    )


# ------------------------------------------------------------
# Cabecera y contexto histórico
# ------------------------------------------------------------

st.html(
    """
    <div class="hero">
        <div class="hero-kicker">Visualización de datos históricos</div>
        <h1>Campañas de corta para la Armada española</h1>
        <div class="hero-subtitle">
            Maderas andaluzas para la construcción, reparación y mantenimiento
            de embarcaciones de guerra · Departamento Marítimo de Cádiz, 1717–1759
        </div>

        <p class="hero-text">
            Durante los reinados de Felipe V y Fernando VI, las primeras reformas
            borbónicas de la Armada impulsaron la centralización de la administración
            naval, la creación de los Departamentos Marítimos y el desarrollo de
            arsenales capaces de sostener una fuerza permanente. Desde 1717, Cádiz y
            el Arsenal de La Carraca se consolidaron como un complejo naval destinado
            a la construcción de buques de guerra y embarcaciones auxiliares, así como
            a la carena, reparación y mantenimiento de las unidades que operaban en el
            Atlántico y el Mediterráneo.
        </p>

        <p class="hero-text" style="margin-top: 0.9rem;">
            Para atender esas necesidades, los montes andaluces se convirtieron en una
            reserva regional estratégica de madera. Este dashboard analiza las campañas
            de corta documentadas entre 1717 y 1759 para el Departamento Marítimo de
            Cádiz, organizadas mediante administración directa, asientos y comisiones de
            servicio. El objeto inmediato son las cortas registradas —no la totalidad del
            sistema de abastecimiento— y las frecuencias documentales no equivalen por sí
            solas al volumen extraído ni a la intensidad efectiva de la explotación.
        </p>
    </div>
    """
)

st.html(
    """
    <div class="context-box small-note">
        <p style="margin: 0 0 0.65rem;">
            <strong>Procedencia del conjunto de datos.</strong>
            Los datos fueron compilados originalmente para la tesis doctoral de
            Ana Rita Trindade, <em>Forests, War and Reforms: Management and
            Exploitation of Andalusian Timber Resources for the Spanish Navy in the
            Early Bourbon Period (Cádiz, 1717–1759)</em>, defendida en 2023 en la
            Universidad Pablo de Olavide. El corpus reúne correspondencia oficial,
            informes técnicos, expedientes administrativos y documentación contable.
        </p>

        <details>
            <summary><strong>Referencias documentales completas</strong></summary>
            <p style="margin: 0.65rem 0 0;">
                Archivo General de Simancas, Secretaría de Marina: Arsenales
                (303–307, 311, 313, 315, 317–320, 326–328), Montes y sus Incidencias
                (552, 553, 558–559) y Asientos (599, 604, 608); Tribunal Mayor de
                Cuentas (4058, 4059, 4063, 4070, 4084, 4087, 4091, 4095, 4101, 4104,
                4105, 4108, 4109, 4112 y 4113); Archivo General de Indias,
                Contratación (4720). La normalización toponímica se apoyó en el
                Mapa Topográfico Nacional 1:25.000 (MTN25) del Instituto Geográfico Nacional.
            </p>
        </details>
    </div>
    """
)





# ============================================================
# Preparación de la visualización 1A
# ============================================================

ORDEN_PERIODOS_1A = [
    "1716–1736",
    "1737–1747",
    "1748–1754",
    "1755–1758"
]

ORDEN_PROVINCIAS = [
    "Cádiz",
    "Granada",
    "Huelva",
    "Málaga",
    "Sevilla"
]

ORDEN_ESPECIES_1A = [
    "Pino",
    "Encina",
    "Roble",
    "Quejigo",
    "No identificada",
    "Nogal",
    "Álamo negro",
    "Alcornoque",
    "Aliso",
    "Chopo",
    "Acebuche",
    "Pinsapo",
    "Álamo blanco"
]

ORDEN_METODOS_1A = [
    "Administración directa",
    "Contrato (asiento)",
    "Administración directa / contrato (asiento)",
    "Comisión de servicio"
]

COLORES_METODOS_1A = [
    "#3B6FB6",
    "#E07A1F",
    "#8E5AA9",
    "#2A9D8F"
]

FORMAS_METODOS_1A = [
    "circle",
    "square",
    "diamond",
    "triangle-up"
]


COLUMNAS_DOCUMENTALES_1A = [
    "id_registro",
    "intervalo_cronologico_registro",
    "periodo_historico",
    "metodo_suministro",
    "nombre_agente",
    "numero_total_arboles",
    "especie_designacion_vernacular",
    "numero_arboles_especie",
    "familia_botanica",
    "genero_botanico",
    "especie_botanica",
    "toponimo_fuente",
    "lugar_mtn25",
    "municipio_actual",
    "provincia_actual",
    "categoria_paisaje_historico",
    "tipo_propiedad",
    "nombre_propietario"
]


ETIQUETAS_DOCUMENTALES_1A = {
    "id_registro":
        "ID",
    "intervalo_cronologico_registro":
        "Intervalo cronológico",
    "periodo_historico":
        "Periodo histórico",
    "metodo_suministro":
        "Método de suministro",
    "nombre_agente":
        "Agente responsable",
    "numero_total_arboles":
        "Total de árboles",
    "especie_designacion_vernacular":
        "Especie forestal",
    "numero_arboles_especie":
        "Árboles por especie",
    "familia_botanica":
        "Familia botánica",
    "genero_botanico":
        "Género botánico",
    "especie_botanica":
        "Especie botánica",
    "toponimo_fuente":
        "Topónimo en la fuente",
    "lugar_mtn25":
        "Lugar MTN25",
    "municipio_actual":
        "Municipio actual",
    "provincia_actual":
        "Provincia actual",
    "categoria_paisaje_historico":
        "Paisaje histórico",
    "tipo_propiedad":
        "Tipo de propiedad",
    "nombre_propietario":
        "Propietario"
}


# ------------------------------------------------------------
# Base analítica y tabla documental
# ------------------------------------------------------------

@st.cache_data(
    show_spinner=False
)
def preparar_pregunta_1(
    registros,
    especies,
    lugares,
    propiedad
):
    base = (
        registros[
            [
                "id_registro",
                "intervalo_cronologico_registro",
                "periodo_historico",
                "metodo_suministro",
                "nombre_agente",
                "numero_total_arboles"
            ]
        ]
        .drop_duplicates()
        .merge(
            especies[
                [
                    "id_registro",
                    "especie_designacion_vernacular"
                ]
            ].drop_duplicates(),
            on="id_registro",
            how="left",
            validate="one_to_many"
        )
        .merge(
            lugares[
                [
                    "id_registro",
                    "provincia_actual"
                ]
            ].drop_duplicates(),
            on="id_registro",
            how="left",
            validate="many_to_many"
        )
        .drop_duplicates()
        .reset_index(
            drop=True
        )
    )

    base["periodo_corto_1a"] = (
        base[
            "periodo_historico"
        ]
        .astype("string")
        .str.extract(
            r"^(\d{4}[–-]\d{4})",
            expand=False
        )
    )

    def agrupar_dimension(
        tabla,
        columnas
    ):
        auxiliar = (
            tabla[
                [
                    "id_registro",
                    *columnas
                ]
            ]
            .drop_duplicates()
            .copy()
        )

        def unir_valores(
            serie
        ):
            valores = []

            for valor in serie:
                if pd.isna(valor):
                    texto = "—"

                elif (
                    isinstance(
                        valor,
                        (
                            float,
                            np.floating
                        )
                    )
                    and float(valor).is_integer()
                ):
                    texto = str(
                        int(valor)
                    )

                else:
                    texto = str(
                        valor
                    )

                if texto not in valores:
                    valores.append(
                        texto
                    )

            return "\n".join(
                valores
            )

        return (
            auxiliar
            .groupby(
                "id_registro",
                as_index=False,
                sort=False
            )
            .agg(
                {
                    columna:
                        unir_valores
                    for columna
                    in columnas
                }
            )
        )

    especies_documentales = (
        agrupar_dimension(
            especies,
            [
                "especie_designacion_vernacular",
                "numero_arboles_especie",
                "familia_botanica",
                "genero_botanico",
                "especie_botanica"
            ]
        )
    )

    lugares_documentales = (
        agrupar_dimension(
            lugares,
            [
                "toponimo_fuente",
                "lugar_mtn25",
                "municipio_actual",
                "provincia_actual",
                "categoria_paisaje_historico"
            ]
        )
    )

    propiedad_documental = (
        agrupar_dimension(
            propiedad,
            [
                "tipo_propiedad",
                "nombre_propietario"
            ]
        )
    )

    tabla_documental = (
        registros
        .merge(
            especies_documentales,
            on="id_registro",
            how="left",
            validate="one_to_one"
        )
        .merge(
            lugares_documentales,
            on="id_registro",
            how="left",
            validate="one_to_one"
        )
        .merge(
            propiedad_documental,
            on="id_registro",
            how="left",
            validate="one_to_one"
        )[
            COLUMNAS_DOCUMENTALES_1A
        ]
        .sort_values(
            "id_registro"
        )
        .reset_index(
            drop=True
        )
    )

    return (
        base,
        tabla_documental
    )


DATOS_P1, TABLA_DOCUMENTAL_1A = (
    preparar_pregunta_1(
        registros,
        registro_especie,
        registro_lugar,
        registro_propiedad
    )
)


# ------------------------------------------------------------
# Filtros
# ------------------------------------------------------------

def filtrar_p1(
    datos,
    provincia,
    agente,
    especie
):
    resultado = (
        datos.copy()
    )

    if provincia != "Todas":
        resultado = resultado.loc[
            resultado[
                "provincia_actual"
            ].eq(
                provincia
            )
        ]

    if agente != "Todos":
        resultado = resultado.loc[
            resultado[
                "nombre_agente"
            ].eq(
                agente
            )
        ]

    if especie != "Todas":
        resultado = resultado.loc[
            resultado[
                "especie_designacion_vernacular"
            ].eq(
                especie
            )
        ]

    return resultado


# ------------------------------------------------------------
# Gráfico de pequeños múltiplos
# ------------------------------------------------------------

def crear_visualizacion_1a(
    datos
):
    agregados = (
        datos
        .groupby(
            [
                "periodo_historico",
                "periodo_corto_1a",
                "provincia_actual",
                "especie_designacion_vernacular",
                "metodo_suministro"
            ],
            as_index=False,
            dropna=False
        )
        .agg(
            numero_registros_1a=(
                "id_registro",
                "nunique"
            )
        )
    )

    seleccion = (
        alt.selection_point(
            name="Seleccion_1A",
            fields=[
                "periodo_corto_1a",
                "provincia_actual",
                "especie_designacion_vernacular",
                "metodo_suministro"
            ],
            on="click",
            clear="dblclick",
            toggle=False,
            resolve="global"
        )
    )

    puntos = (
        alt.Chart(
            agregados
        )
        .mark_point(
            filled=True,
            stroke="white",
            strokeWidth=1.1
        )
        .encode(
            x=alt.X(
                "provincia_actual:N",
                title="Provincia",
                sort=ORDEN_PROVINCIAS,
                scale=alt.Scale(
                    padding=0.35
                ),
                axis=alt.Axis(
                    labelAngle=0,
                    labelFontSize=12,
                    titleFontSize=13,
                    labelPadding=8,
                    titlePadding=9,
                    grid=True,
                    gridColor="#E1DED4",
                    gridOpacity=0.55
                )
            ),

            xOffset=alt.XOffset(
                "metodo_suministro:N",
                sort=ORDEN_METODOS_1A
            ),

            y=alt.Y(
                "especie_designacion_vernacular:N",
                title=None,
                sort=ORDEN_ESPECIES_1A,
                scale=alt.Scale(
                    padding=0.65
                ),
                axis=alt.Axis(
                    labelFontSize=12,
                    labelLimit=190,
                    labelPadding=8,
                    grid=True,
                    gridColor="#E1DED4",
                    gridOpacity=0.55
                )
            ),

            color=alt.Color(
                "metodo_suministro:N",
                title="Método de suministro",
                sort=ORDEN_METODOS_1A,
                scale=alt.Scale(
                    domain=
                        ORDEN_METODOS_1A,
                    range=
                        COLORES_METODOS_1A
                ),
                legend=alt.Legend(
                    orient="bottom",
                    direction="horizontal",
                    columns=2,
                    labelFontSize=12,
                    titleFontSize=13,
                    labelLimit=380,
                    symbolSize=135
                )
            ),

            shape=alt.Shape(
                "metodo_suministro:N",
                sort=ORDEN_METODOS_1A,
                scale=alt.Scale(
                    domain=
                        ORDEN_METODOS_1A,
                    range=
                        FORMAS_METODOS_1A
                ),
                legend=None
            ),

            size=alt.Size(
                "numero_registros_1a:Q",
                title=
                    "Registros documentales",
                scale=alt.Scale(
                    type="sqrt",
                    range=[
                        55,
                        500
                    ],
                    zero=False
                ),
                legend=alt.Legend(
                    orient="bottom",
                    direction="horizontal",
                    titleFontSize=13,
                    labelFontSize=12,
                    format="d"
                )
            ),

            opacity=alt.condition(
                seleccion,
                alt.value(0.98),
                alt.value(0.30)
            ),

            tooltip=[
                alt.Tooltip(
                    "periodo_historico:N",
                    title=
                        "Periodo histórico"
                ),
                alt.Tooltip(
                    "provincia_actual:N",
                    title=
                        "Provincia"
                ),
                alt.Tooltip(
                    "especie_designacion_vernacular:N",
                    title=
                        "Especie forestal"
                ),
                alt.Tooltip(
                    "metodo_suministro:N",
                    title=
                        "Método de suministro"
                ),
                alt.Tooltip(
                    "numero_registros_1a:Q",
                    title=
                        "Registros distintos",
                    format="d"
                )
            ]
        )
        .add_params(
            seleccion
        )
        .properties(
            width=490,
            height=335
        )
    )

    return (
        puntos
        .facet(
            facet=alt.Facet(
                "periodo_corto_1a:N",
                title=None,
                sort=ORDEN_PERIODOS_1A,
                header=alt.Header(
                    labelFontSize=15,
                    labelFontWeight="bold",
                    labelPadding=13,
                    labelColor="#20362D"
                )
            ),
            columns=2,
            spacing=38
        )
        .resolve_scale(
            x="shared",
            y="shared",
            color="shared",
            shape="shared",
            size="shared"
        )
        .configure_view(
            stroke="#CFCCC1",
            strokeWidth=1
        )
        .configure_axis(
            domainColor="#AAA79E",
            tickColor="#AAA79E",
            labelColor="#303A35",
            titleColor="#20362D"
        )
        .configure_legend(
            labelColor="#303A35",
            titleColor="#20362D",
            padding=8
        )
    )


# ------------------------------------------------------------
# Recuperación de la selección
# ------------------------------------------------------------

def extraer_punto_altair(
    evento
):
    """
    Normaliza los posibles formatos de selección
    devueltos por Streamlit y Vega-Lite.
    """

    try:
        seleccion = (
            evento[
                "selection"
            ]
            .get(
                "Seleccion_1A",
                []
            )
        )

    except (
        KeyError,
        TypeError,
        AttributeError
    ):
        return None

    if (
        isinstance(
            seleccion,
            list
        )
        and seleccion
    ):
        if isinstance(
            seleccion[0],
            dict
        ):
            return seleccion[0]

        return None

    if (
        not isinstance(
            seleccion,
            dict
        )
        or not seleccion
    ):
        return None

    for clave in [
        "values",
        "value",
        "points"
    ]:
        valores = (
            seleccion.get(
                clave
            )
        )

        if (
            isinstance(
                valores,
                list
            )
            and valores
            and isinstance(
                valores[0],
                dict
            )
        ):
            return valores[0]

    punto_vega = (
        seleccion.get(
            "vlPoint"
        )
    )

    if isinstance(
        punto_vega,
        dict
    ):
        alternativas = (
            punto_vega.get(
                "or",
                []
            )
        )

        if (
            alternativas
            and isinstance(
                alternativas[0],
                dict
            )
        ):
            return alternativas[0]

    campos = [
        "periodo_corto_1a",
        "provincia_actual",
        "especie_designacion_vernacular",
        "metodo_suministro"
    ]

    if all(
        campo in seleccion
        for campo in campos
    ):
        return {
            campo: (
                seleccion[campo][0]
                if (
                    isinstance(
                        seleccion[campo],
                        list
                    )
                    and seleccion[campo]
                )
                else seleccion[campo]
            )
            for campo in campos
        }

    return None


def registros_seleccionados_1a(
    datos_filtrados,
    punto
):
    campos = [
        "periodo_corto_1a",
        "provincia_actual",
        "especie_designacion_vernacular",
        "metodo_suministro"
    ]

    if (
        not punto
        or any(
            campo not in punto
            for campo in campos
        )
    ):
        return pd.DataFrame(
            columns=
                COLUMNAS_DOCUMENTALES_1A
        )

    mascara = pd.Series(
        True,
        index=
            datos_filtrados.index
    )

    for campo in campos:
        mascara &= (
            datos_filtrados[
                campo
            ]
            .eq(
                punto[campo]
            )
        )

    identificadores = (
        datos_filtrados
        .loc[
            mascara,
            "id_registro"
        ]
        .drop_duplicates()
    )

    return (
        TABLA_DOCUMENTAL_1A
        .loc[
            TABLA_DOCUMENTAL_1A[
                "id_registro"
            ].isin(
                identificadores
            ),
            COLUMNAS_DOCUMENTALES_1A
        ]
        .sort_values(
            "id_registro"
        )
        .reset_index(
            drop=True
        )
    )


# ============================================================
# Bloque 1 del dashboard: Tiempo
# ============================================================

encabezado_seccion(
    "1",
    "Tiempo",
    "Evolución histórica de las campañas de corta"
)

st.html(
    """
    <p class="section-text">
        La secuencia temporal sitúa las campañas de
        corta documentadas en cuatro periodos históricos
        y permite comparar las provincias, las especies
        forestales y los métodos de suministro asociados.
        El tamaño de las marcas representa el número de
        registros documentales distintos, no el volumen de
        madera extraída ni la intensidad real de las cortas.
    </p>
    """
)


columnas_filtros_1a = (
    st.columns(
        [
            1,
            1.7,
            1.2
        ]
    )
)


with columnas_filtros_1a[0]:
    provincia_1a = (
        st.selectbox(
            "Provincia",
            [
                "Todas",
                *ORDEN_PROVINCIAS
            ],
            key="provincia_1a"
        )
    )


with columnas_filtros_1a[1]:
    agente_1a = (
        st.selectbox(
            "Agente responsable",
            [
                "Todos",
                *lista_ordenada(
                    DATOS_P1[
                        "nombre_agente"
                    ]
                )
            ],
            key="agente_1a"
        )
    )


with columnas_filtros_1a[2]:
    especie_1a = (
        st.selectbox(
            "Especie forestal",
            [
                "Todas",
                *lista_ordenada(
                    DATOS_P1[
                        "especie_designacion_vernacular"
                    ]
                )
            ],
            key="especie_1a"
        )
    )


datos_1a_filtrados = (
    filtrar_p1(
        DATOS_P1,
        provincia_1a,
        agente_1a,
        especie_1a
    )
)


st.html(
    f"""
    <div class="context-box">
        <strong>
            {
                datos_1a_filtrados[
                    "id_registro"
                ].nunique()
            }
        </strong>
        registros documentales ·

        <strong>
            {
                datos_1a_filtrados[
                    "provincia_actual"
                ].nunique()
            }
        </strong>
        provincias ·

        <strong>
            {
                datos_1a_filtrados[
                    "especie_designacion_vernacular"
                ].nunique()
            }
        </strong>
        especies forestales
    </div>
    """
)


if datos_1a_filtrados.empty:
    st.warning(
        "La combinación actual de filtros "
        "no contiene datos."
    )

    evento_1a = None

else:
    evento_1a = (
        st.altair_chart(
            crear_visualizacion_1a(
                datos_1a_filtrados
            ),
            key=
                "grafico_temporal_1a",
            on_select=
                "rerun",
            selection_mode=[
                "Seleccion_1A"
            ],
            theme=None
        )
    )


# ------------------------------------------------------------
# Lectura cercana
# ------------------------------------------------------------

st.markdown(
    "#### Lectura cercana · "
    "registros documentales"
)


punto_1a = (
    extraer_punto_altair(
        evento_1a
    )
    if evento_1a is not None
    else None
)


tabla_seleccion_1a = (
    registros_seleccionados_1a(
        datos_1a_filtrados,
        punto_1a
    )
)


if punto_1a is None:
    st.info(
        "Seleccione una marca para consultar "
        "los registros asociados. Haga doble "
        "clic sobre el gráfico para eliminar "
        "la selección."
    )

elif tabla_seleccion_1a.empty:
    st.info(
        "La selección actual no contiene "
        "registros."
    )

else:
    st.markdown(
        f"**{len(tabla_seleccion_1a)} registros** · "
        f"{punto_1a['periodo_corto_1a']} · "
        f"{punto_1a['provincia_actual']} · "
        f"{punto_1a['especie_designacion_vernacular']} · "
        f"{punto_1a['metodo_suministro']}"
    )

    tabla_visible_1a = (
        tabla_seleccion_1a
        .rename(
            columns=
                ETIQUETAS_DOCUMENTALES_1A
        )
    )

    st.dataframe(
        tabla_visible_1a,
        hide_index=True,
        width="stretch",
        height=min(
            420,
            68
            + 35
            * len(
                tabla_visible_1a
            )
        )
    )


# ------------------------------------------------------------
# Transición hacia el bloque territorial
# ------------------------------------------------------------

st.html(
    """
    <div class="transition-box">
        Las campañas de corta no se desarrollaron en
        abstracto. Su organización se apoyó en una
        geografía concreta, formada por provincias,
        municipios y lugares de explotación forestal
        cuya presencia documental varía según las especies
        y los métodos de suministro.
    </div>
    """
)





# ============================================================
# Preparación de la visualización 2B
# ============================================================

import html


METRICAS_P2 = {
    "Frecuencia documental":
        "numero_registros",
    "Número de árboles documentados":
        "numero_arboles_documentados"
}


@st.cache_data(
    show_spinner=False
)
def preparar_pregunta_2(
    registros,
    especies,
    lugares,
    propiedad
):
    registros_p2 = (
        registros[
            [
                "id_registro",
                "metodo_suministro"
            ]
        ]
        .drop_duplicates()
    )

    especies_p2 = (
        especies[
            [
                "id_registro",
                "especie_designacion_vernacular",
                "numero_arboles_especie"
            ]
        ]
        .drop_duplicates()
    )

    # Varias líneas de lugar pueden pertenecer
    # a una misma provincia. Se conserva una sola
    # relación id_registro–provincia.
    lugares_p2 = (
        lugares[
            [
                "id_registro",
                "provincia_actual"
            ]
        ]
        .drop_duplicates()
    )

    # La propiedad se mantiene separada porque
    # algunos registros contienen más de un tipo.
    propiedades_p2 = (
        propiedad[
            [
                "id_registro",
                "tipo_propiedad"
            ]
        ]
        .drop_duplicates()
    )

    datos = (
        registros_p2
        .merge(
            especies_p2,
            on="id_registro",
            how="left",
            validate="one_to_many"
        )
        .merge(
            lugares_p2,
            on="id_registro",
            how="left",
            validate="many_to_one"
        )
        .drop_duplicates()
        .reset_index(
            drop=True
        )
    )

    return (
        datos,
        propiedades_p2
    )


DATOS_P2, PROPIEDADES_P2 = (
    preparar_pregunta_2(
        registros,
        registro_especie,
        registro_lugar,
        registro_propiedad
    )
)


ORDEN_ESPECIES_P2 = (
    DATOS_P2
    .groupby(
        "especie_designacion_vernacular"
    )[
        "id_registro"
    ]
    .nunique()
    .sort_values(
        ascending=False
    )
    .index
    .tolist()
)


# ------------------------------------------------------------
# Filtros y agregación
# ------------------------------------------------------------

def filtrar_p2(
    metodo,
    propiedad
):
    resultado = (
        DATOS_P2.copy()
    )

    if metodo != "Todos":
        resultado = resultado.loc[
            resultado[
                "metodo_suministro"
            ].eq(
                metodo
            )
        ]

    if propiedad != "Todos":
        identificadores = (
            PROPIEDADES_P2
            .loc[
                PROPIEDADES_P2[
                    "tipo_propiedad"
                ].eq(
                    propiedad
                ),
                "id_registro"
            ]
            .drop_duplicates()
        )

        resultado = resultado.loc[
            resultado[
                "id_registro"
            ].isin(
                identificadores
            )
        ]

    return (
        resultado.copy()
    )


def agregar_p2(
    datos
):
    if datos.empty:
        return pd.DataFrame(
            columns=[
                "provincia_actual",
                "especie_designacion_vernacular",
                "numero_registros",
                "numero_arboles_documentados",
                "registros_con_cantidad"
            ]
        )

    return (
        datos
        .groupby(
            [
                "provincia_actual",
                "especie_designacion_vernacular"
            ],
            as_index=False,
            dropna=False
        )
        .agg(
            numero_registros=(
                "id_registro",
                "nunique"
            ),

            numero_arboles_documentados=(
                "numero_arboles_especie",
                lambda serie:
                    serie.sum(
                        min_count=1
                    )
            ),

            registros_con_cantidad=(
                "numero_arboles_especie",
                "count"
            )
        )
    )


# ------------------------------------------------------------
# Funciones de formato
# ------------------------------------------------------------

def formatear_porcentaje_2b(
    valor
):
    if pd.isna(valor):
        return "—"

    return (
        f"{float(valor) * 100:.1f}%"
        .replace(
            ".",
            ","
        )
    )


def ordenar_presentes_2b(
    valores,
    orden_general
):
    presentes = {
        str(valor)
        for valor in valores
        if pd.notna(valor)
    }

    ordenados = [
        valor
        for valor in orden_general
        if valor in presentes
    ]

    restantes = sorted(
        presentes.difference(
            ordenados
        ),
        key=str.casefold
    )

    return (
        ordenados
        + restantes
    )


def crear_marcas_color_2b(
    valor_maximo,
    maximo_marcas=6
):
    valor_maximo = float(
        valor_maximo
    )

    if valor_maximo <= 0:
        return (
            [0],
            ["0"]
        )

    candidatos = {
        0.0,
        valor_maximo
    }

    potencia = 0

    while (
        10 ** potencia
        <= valor_maximo
    ):
        for factor in [
            1,
            2,
            5
        ]:
            valor = (
                factor
                * 10 ** potencia
            )

            if (
                0
                < valor
                < valor_maximo
            ):
                candidatos.add(
                    float(valor)
                )

        potencia += 1

        if potencia > 12:
            break

    marcas = sorted(
        candidatos
    )

    if len(marcas) > maximo_marcas:
        indices = (
            np.linspace(
                0,
                len(marcas) - 1,
                maximo_marcas
            )
            .round()
            .astype(int)
        )

        marcas = [
            marcas[indice]
            for indice
            in sorted(
                set(indices)
            )
        ]

        marcas[-1] = (
            valor_maximo
        )

    posiciones = [
        float(
            np.log1p(valor)
        )
        for valor in marcas
    ]

    etiquetas = [
        formatear_entero(
            valor
        )
        for valor in marcas
    ]

    return (
        posiciones,
        etiquetas
    )


# ------------------------------------------------------------
# Preparación de la matriz
# ------------------------------------------------------------

def preparar_matriz_2b(
    datos,
    nombre_metrica
):
    if nombre_metrica not in METRICAS_P2:
        raise KeyError(
            "Métrica no reconocida: "
            f"{nombre_metrica}"
        )

    columna_metrica = (
        METRICAS_P2[
            nombre_metrica
        ]
    )

    es_frecuencia = (
        columna_metrica
        == "numero_registros"
    )

    datos_visualizacion = (
        datos.copy()
    )

    for columna in [
        "provincia_actual",
        "especie_designacion_vernacular"
    ]:
        datos_visualizacion[
            columna
        ] = normalizar_texto(
            datos_visualizacion[
                columna
            ],
            "No identificado"
        )

    agregados = (
        agregar_p2(
            datos_visualizacion
        )
    )

    if agregados.empty:
        return None

    provincias = (
        ordenar_presentes_2b(
            agregados[
                "provincia_actual"
            ].unique(),
            ORDEN_PROVINCIAS
        )
    )

    especies = (
        ordenar_presentes_2b(
            agregados[
                "especie_designacion_vernacular"
            ].unique(),
            ORDEN_ESPECIES_P2
        )
    )

    if (
        not provincias
        or not especies
    ):
        return None

    indice_completo = (
        pd.MultiIndex
        .from_product(
            [
                provincias,
                especies
            ],
            names=[
                "provincia_actual",
                "especie_designacion_vernacular"
            ]
        )
    )

    matriz_larga = (
        agregados
        .set_index(
            [
                "provincia_actual",
                "especie_designacion_vernacular"
            ]
        )[
            [
                "numero_registros",
                "numero_arboles_documentados",
                "registros_con_cantidad"
            ]
        ]
        .reindex(
            indice_completo
        )
        .reset_index()
    )

    # La falta de una combinación equivale
    # a cero presencias documentales.
    matriz_larga[
        "numero_registros"
    ] = (
        pd.to_numeric(
            matriz_larga[
                "numero_registros"
            ],
            errors="coerce"
        )
        .fillna(0)
    )

    matriz_larga[
        "registros_con_cantidad"
    ] = (
        pd.to_numeric(
            matriz_larga[
                "registros_con_cantidad"
            ],
            errors="coerce"
        )
        .fillna(0)
    )

    # Las cantidades no documentadas
    # permanecen como valores ausentes.
    matriz_larga[
        "numero_arboles_documentados"
    ] = pd.to_numeric(
        matriz_larga[
            "numero_arboles_documentados"
        ],
        errors="coerce"
    )

    matriz_larga[
        "valor_2b"
    ] = pd.to_numeric(
        matriz_larga[
            columna_metrica
        ],
        errors="coerce"
    )

    if es_frecuencia:
        matriz_larga[
            "valor_2b"
        ] = (
            matriz_larga[
                "valor_2b"
            ]
            .fillna(0)
        )

        etiqueta_metrica = (
            "Frecuencia documental"
        )

        unidad_color = (
            "Presencias"
        )

        representables = (
            matriz_larga[
                "numero_registros"
            ].gt(0)
        )

    else:
        etiqueta_metrica = (
            "Árboles documentados"
        )

        unidad_color = (
            "Árboles"
        )

        representables = (
            matriz_larga[
                "numero_registros"
            ].gt(0)
            & matriz_larga[
                "valor_2b"
            ].notna()
            & matriz_larga[
                "valor_2b"
            ].gt(0)
        )

    if not representables.any():
        return None

    valor_maximo = float(
        matriz_larga
        .loc[
            representables,
            "valor_2b"
        ]
        .max()
    )

    if valor_maximo <= 0:
        return None

    totales_provincia = (
        matriz_larga
        .groupby(
            "provincia_actual"
        )[
            "valor_2b"
        ]
        .sum(
            min_count=1
        )
    )

    totales_especie = (
        matriz_larga
        .groupby(
            "especie_designacion_vernacular"
        )[
            "valor_2b"
        ]
        .sum(
            min_count=1
        )
    )

    def convertir_en_matriz(
        columna
    ):
        return (
            matriz_larga
            .pivot(
                index=
                    "provincia_actual",
                columns=
                    "especie_designacion_vernacular",
                values=
                    columna
            )
            .reindex(
                index=
                    provincias,
                columns=
                    especies
            )
            .to_numpy()
        )

    valores = (
        convertir_en_matriz(
            "valor_2b"
        )
        .astype(float)
    )

    presencias = (
        convertir_en_matriz(
            "numero_registros"
        )
        .astype(float)
    )

    arboles = (
        convertir_en_matriz(
            "numero_arboles_documentados"
        )
        .astype(float)
    )

    con_cantidad = (
        convertir_en_matriz(
            "registros_con_cantidad"
        )
        .astype(float)
    )

    if es_frecuencia:
        z_principal = np.where(
            presencias > 0,
            np.log1p(
                valores
            ),
            np.nan
        )

    else:
        z_principal = np.where(
            pd.notna(
                valores
            ),
            np.log1p(
                valores
            ),
            np.nan
        )

    z_sin_presencia = np.where(
        presencias == 0,
        1.0,
        np.nan
    )

    if es_frecuencia:
        z_sin_cantidad = (
            np.full(
                valores.shape,
                np.nan
            )
        )

    else:
        z_sin_cantidad = (
            np.where(
                (
                    presencias > 0
                )
                & pd.isna(
                    valores
                ),
                1.0,
                np.nan
            )
        )

    textos = []

    datos_tooltip = np.empty(
        (
            len(provincias),
            len(especies),
            11
        ),
        dtype=object
    )

    for indice_provincia, provincia in enumerate(
        provincias
    ):
        fila_textos = []

        total_provincia = (
            totales_provincia
            .get(
                provincia,
                np.nan
            )
        )

        for indice_especie, especie in enumerate(
            especies
        ):
            valor = valores[
                indice_provincia,
                indice_especie
            ]

            numero_presencias = presencias[
                indice_provincia,
                indice_especie
            ]

            numero_arboles = arboles[
                indice_provincia,
                indice_especie
            ]

            numero_con_cantidad = con_cantidad[
                indice_provincia,
                indice_especie
            ]

            total_especie = (
                totales_especie
                .get(
                    especie,
                    np.nan
                )
            )

            cobertura = (
                numero_con_cantidad
                / numero_presencias
                if numero_presencias > 0
                else np.nan
            )

            porcentaje_provincia = (
                valor
                / total_provincia
                if (
                    pd.notna(valor)
                    and pd.notna(
                        total_provincia
                    )
                    and total_provincia > 0
                )
                else np.nan
            )

            porcentaje_especie = (
                valor
                / total_especie
                if (
                    pd.notna(valor)
                    and pd.notna(
                        total_especie
                    )
                    and total_especie > 0
                )
                else np.nan
            )

            if es_frecuencia:
                if numero_presencias > 0:
                    texto_celda = (
                        formatear_entero(
                            valor
                        )
                    )

                    valor_tooltip = (
                        texto_celda
                    )

                    estado = (
                        "Presencia documentada"
                    )

                else:
                    texto_celda = "—"

                    valor_tooltip = (
                        "Sin presencia documental"
                    )

                    estado = (
                        "Sin presencia documental"
                    )

            else:
                if numero_presencias == 0:
                    texto_celda = "—"

                    valor_tooltip = (
                        "Sin presencia documental"
                    )

                    estado = (
                        "Sin presencia documental"
                    )

                elif pd.isna(valor):
                    texto_celda = "s/d"

                    valor_tooltip = (
                        "Cantidad no documentada"
                    )

                    estado = (
                        "Especie documentada sin "
                        "cantidad discriminada"
                    )

                else:
                    texto_celda = (
                        formatear_entero(
                            valor
                        )
                    )

                    valor_tooltip = (
                        texto_celda
                    )

                    estado = (
                        "Cantidad documentada"
                    )

            fila_textos.append(
                texto_celda
            )

            datos_tooltip[
                indice_provincia,
                indice_especie
            ] = [
                provincia,
                especie,
                etiqueta_metrica,
                valor_tooltip,
                formatear_entero(
                    numero_presencias
                ),
                formatear_entero(
                    numero_arboles
                ),
                formatear_entero(
                    numero_con_cantidad
                ),
                formatear_porcentaje_2b(
                    cobertura
                ),
                formatear_porcentaje_2b(
                    porcentaje_provincia
                ),
                formatear_porcentaje_2b(
                    porcentaje_especie
                ),
                estado
            ]

        textos.append(
            fila_textos
        )

    posiciones_color, etiquetas_color = (
        crear_marcas_color_2b(
            valor_maximo
        )
    )

    return {
        "provincias":
            provincias,
        "especies":
            especies,
        "valores":
            valores,
        "z_principal":
            z_principal,
        "z_sin_presencia":
            z_sin_presencia,
        "z_sin_cantidad":
            z_sin_cantidad,
        "textos":
            textos,
        "datos_tooltip":
            datos_tooltip.tolist(),
        "maximo_color":
            float(
                np.log1p(
                    valor_maximo
                )
            ),
        "posiciones_color":
            posiciones_color,
        "etiquetas_color":
            etiquetas_color,
        "es_frecuencia":
            es_frecuencia,
        "etiqueta_metrica":
            etiqueta_metrica,
        "unidad_color":
            unidad_color
    }


# ------------------------------------------------------------
# Construcción del mapa de calor
# ------------------------------------------------------------

def crear_visualizacion_2b(
    datos,
    nombre_metrica,
    metodo,
    propiedad
):
    preparacion = (
        preparar_matriz_2b(
            datos,
            nombre_metrica
        )
    )

    if preparacion is None:
        return None

    provincias = (
        preparacion[
            "provincias"
        ]
    )

    especies = (
        preparacion[
            "especies"
        ]
    )

    posiciones_x = list(
        range(
            len(especies)
        )
    )

    posiciones_y = list(
        range(
            len(provincias)
        )
    )

    hover_2b = (
        "<b>%{customdata[0]} · "
        "%{customdata[1]}</b><br>"
        "%{customdata[2]}: "
        "%{customdata[3]}<br>"
        "Presencias documentales: "
        "%{customdata[4]}<br>"
        "Árboles documentados: "
        "%{customdata[5]}<br>"
        "Presencias con cantidad: "
        "%{customdata[6]}<br>"
        "Cobertura cuantitativa: "
        "%{customdata[7]}<br>"
        "Peso dentro de la provincia: "
        "%{customdata[8]}<br>"
        "Parte de la especie localizada "
        "en esta provincia: "
        "%{customdata[9]}<br>"
        "Estado: %{customdata[10]}"
        "<extra></extra>"
    )

    escala_color = [
        [
            0.00,
            "#EFF6FF"
        ],
        [
            0.15,
            "#DBEAFE"
        ],
        [
            0.35,
            "#93C5FD"
        ],
        [
            0.58,
            "#3B82F6"
        ],
        [
            0.80,
            "#1D4ED8"
        ],
        [
            1.00,
            "#1E3A8A"
        ]
    ]

    figura = go.Figure()

    # Capa cuantitativa.
    figura.add_trace(
        go.Heatmap(
            x=posiciones_x,
            y=posiciones_y,
            z=preparacion[
                "z_principal"
            ],
            customdata=preparacion[
                "datos_tooltip"
            ],
            colorscale=
                escala_color,
            zmin=0,
            zmax=preparacion[
                "maximo_color"
            ],
            xgap=3,
            ygap=3,
            showscale=True,
            hoverongaps=False,
            colorbar={
                "title": {
                    "text": (
                        preparacion[
                            "unidad_color"
                        ]
                        + "<br>"
                        + "<sup>"
                        + "escala log."
                        + "</sup>"
                    ),
                    "side":
                        "right"
                },
                "tickmode":
                    "array",
                "tickvals":
                    preparacion[
                        "posiciones_color"
                    ],
                "ticktext":
                    preparacion[
                        "etiquetas_color"
                    ],
                "thickness":
                    18,
                "len":
                    0.72,
                "x":
                    1.015,
                "xpad":
                    10,
                "outlinewidth":
                    0,
                "tickfont": {
                    "size":
                        11
                }
            },
            hovertemplate=
                hover_2b
        )
    )

    # Ausencia documental.
    figura.add_trace(
        go.Heatmap(
            x=posiciones_x,
            y=posiciones_y,
            z=preparacion[
                "z_sin_presencia"
            ],
            customdata=preparacion[
                "datos_tooltip"
            ],
            colorscale=[
                [
                    0,
                    "#F3F4F6"
                ],
                [
                    1,
                    "#F3F4F6"
                ]
            ],
            zmin=0,
            zmax=1,
            xgap=3,
            ygap=3,
            showscale=False,
            hoverongaps=False,
            hovertemplate=
                hover_2b
        )
    )

    # Presencia sin cantidad discriminada.
    if not preparacion[
        "es_frecuencia"
    ]:
        figura.add_trace(
            go.Heatmap(
                x=posiciones_x,
                y=posiciones_y,
                z=preparacion[
                    "z_sin_cantidad"
                ],
                customdata=preparacion[
                    "datos_tooltip"
                ],
                colorscale=[
                    [
                        0,
                        "#D1D5DB"
                    ],
                    [
                        1,
                        "#D1D5DB"
                    ]
                ],
                zmin=0,
                zmax=1,
                xgap=3,
                ygap=3,
                showscale=False,
                hoverongaps=False,
                hovertemplate=
                    hover_2b
            )
        )

    # Cifras y estados dentro de las celdas.
    for indice_provincia, provincia in enumerate(
        provincias
    ):
        for indice_especie, especie in enumerate(
            especies
        ):
            texto = preparacion[
                "textos"
            ][
                indice_provincia
            ][
                indice_especie
            ]

            valor = preparacion[
                "valores"
            ][
                indice_provincia,
                indice_especie
            ]

            if texto == "s/d":
                color_texto = (
                    "#374151"
                )

            elif texto == "—":
                color_texto = (
                    "#9CA3AF"
                )

            elif pd.notna(valor):
                intensidad = (
                    np.log1p(
                        valor
                    )
                    / preparacion[
                        "maximo_color"
                    ]
                )

                color_texto = (
                    "#FFFFFF"
                    if intensidad >= 0.58
                    else "#1F2937"
                )

            else:
                color_texto = (
                    "#1F2937"
                )

            figura.add_annotation(
                x=indice_especie,
                y=indice_provincia,
                text=texto,
                showarrow=False,
                font={
                    "family":
                        "Arial, sans-serif",
                    "size":
                        12,
                    "color":
                        color_texto
                }
            )

    texto_metodo = (
        "Todos"
        if metodo == "Todos"
        else html.escape(
            str(metodo)
        )
    )

    texto_propiedad = (
        "Todos"
        if propiedad == "Todos"
        else html.escape(
            str(propiedad)
        )
    )

    subtitulo = (
        preparacion[
            "etiqueta_metrica"
        ]
        + " · color en escala logarítmica "
        + "y cifra absoluta · Método: "
        + texto_metodo
        + " · Propiedad: "
        + texto_propiedad
    )

    if not preparacion[
        "es_frecuencia"
    ]:
        subtitulo += (
            " · Solo cantidades "
            "discriminadas por especie"
        )

    ancho_figura = min(
        1240,
        max(
            1080,
            74
            * len(especies)
            + 280
        )
    )

    alto_figura = max(
        600,
        180
        + 68
        * len(provincias)
    )

    figura.update_layout(
        title={
            "text": (
                "Matriz territorial de las "
                "especies forestales"
                "<br><sup>"
                + subtitulo
                + "</sup>"
            ),
            "x":
                0.5,
            "xanchor":
                "center",
            "y":
                0.975,
            "yanchor":
                "top",
            "font": {
                "size":
                    19
            }
        },

        width=
            ancho_figura,
        height=
            alto_figura,
        autosize=
            False,

        margin={
            "t":
                120,
            "r":
                145,
            "b":
                165,
            "l":
                150
        },

        xaxis={
            "title": {
                "text":
                    "Especie forestal",
                "standoff":
                    22
            },
            "tickmode":
                "array",
            "tickvals":
                posiciones_x,
            "ticktext":
                especies,
            "tickangle":
                -38,
            "tickfont": {
                "size":
                    12
            },
            "range": [
                -0.5,
                len(especies)
                - 0.5
            ],
            "showgrid":
                False,
            "zeroline":
                False,
            "fixedrange":
                True,
            "automargin":
                True
        },

        yaxis={
            "title": {
                "text":
                    "Provincia",
                "standoff":
                    16
            },
            "tickmode":
                "array",
            "tickvals":
                posiciones_y,
            "ticktext":
                provincias,
            "tickfont": {
                "size":
                    12
            },
            "range": [
                len(provincias)
                - 0.5,
                -0.5
            ],
            "showgrid":
                False,
            "zeroline":
                False,
            "fixedrange":
                True,
            "automargin":
                True
        },

        font={
            "family":
                "Arial, sans-serif",
            "size":
                13,
            "color":
                "#252525"
        },

        paper_bgcolor=
            "#FFFDF8",
        plot_bgcolor=
            "#FFFDF8",
        separators=
            ",.",
        showlegend=
            False,

        hoverlabel={
            "bgcolor":
                "#FFFDF8",
            "bordercolor":
                "#D1D5DB",
            "font_size":
                13,
            "font_family":
                "Arial",
            "font_color":
                "#1F2937"
        }
    )

    return figura


# ============================================================
# Bloque 2 del dashboard: Territorio
# ============================================================

encabezado_seccion(
    "2",
    "Territorio",
    "Geografía de las campañas de corta"
)

st.html(
    """
    <p class="section-text">
        La matriz compara la presencia documental de las
        especies cortadas en las cinco provincias y, cuando
        la fuente lo especifica, el número de árboles.
        Los filtros permiten examinar las campañas según el
        método de suministro y el tipo de propiedad de los
        montes.
    </p>
    """
)


columnas_filtros_2b = (
    st.columns(
        [
            1.2,
            1.1,
            1.2
        ]
    )
)


with columnas_filtros_2b[0]:
    metodo_2b = (
        st.selectbox(
            "Método de suministro",
            [
                "Todos",
                *lista_ordenada(
                    DATOS_P2[
                        "metodo_suministro"
                    ]
                )
            ],
            key="metodo_2b"
        )
    )


with columnas_filtros_2b[1]:
    propiedad_2b = (
        st.selectbox(
            "Tipo de propiedad",
            [
                "Todos",
                *lista_ordenada(
                    PROPIEDADES_P2[
                        "tipo_propiedad"
                    ]
                )
            ],
            key="propiedad_2b"
        )
    )


with columnas_filtros_2b[2]:
    metrica_2b = (
        st.selectbox(
            "Métrica",
            list(
                METRICAS_P2
            ),
            key="metrica_2b"
        )
    )


datos_2b_filtrados = (
    filtrar_p2(
        metodo_2b,
        propiedad_2b
    )
)


numero_registros_2b = (
    datos_2b_filtrados[
        "id_registro"
    ]
    .nunique()
)


numero_relaciones_2b = (
    len(
        datos_2b_filtrados
    )
)


registros_cantidad_2b = (
    datos_2b_filtrados
    .loc[
        datos_2b_filtrados[
            "numero_arboles_especie"
        ].notna(),
        "id_registro"
    ]
    .nunique()
)


cobertura_2b = (
    registros_cantidad_2b
    / numero_registros_2b
    if numero_registros_2b > 0
    else 0
)


st.html(
    f"""
    <div class="context-box">
        <strong>
            {numero_registros_2b}
        </strong>
        registros documentales ·

        <strong>
            {numero_relaciones_2b}
        </strong>
        relaciones registro–especie ·

        <strong>
            {registros_cantidad_2b}
        </strong>
        registros con cantidad discriminada ·

        cobertura:
        <strong>
            {formatear_porcentaje_2b(cobertura_2b)}
        </strong>
    </div>
    """
)


figura_2b = (
    crear_visualizacion_2b(
        datos_2b_filtrados,
        metrica_2b,
        metodo_2b,
        propiedad_2b
    )
)


if figura_2b is None:
    st.warning(
        "La combinación seleccionada no contiene "
        "valores representables para esta métrica. "
        "Seleccione otra métrica o modifique los filtros."
    )

else:
    st.plotly_chart(
        figura_2b,
        width="stretch",
        theme=None,
        config={
            "displaylogo":
                False,
            "scrollZoom":
                False,
            "modeBarButtonsToRemove": [
                "zoom2d",
                "pan2d",
                "select2d",
                "lasso2d",
                "zoomIn2d",
                "zoomOut2d",
                "autoScale2d",
                "resetScale2d"
            ],
            "toImageButtonOptions": {
                "format":
                    "png",
                "filename":
                    "visualizacion_2B_matriz_territorial",
                "scale":
                    2
            }
        }
    )


st.html(
    """
    <div class="small-note">
        <strong>Lectura:</strong>
        el color utiliza una escala logarítmica para
        evitar que los valores más altos oculten las
        diferencias entre valores bajos. Las cifras de
        las celdas y del tooltip conservan los valores
        absolutos. En la métrica cuantitativa,
        <strong>s/d</strong> indica una presencia
        documental sin cantidad discriminada y
        <strong>—</strong> indica que no existe presencia
        documental para esa combinación.
    </div>
    """
)


# ------------------------------------------------------------
# Transición hacia el bloque paisajístico
# ------------------------------------------------------------

st.html(
    """
    <div class="transition-box">
        La escala provincial permite reconocer la distribución
        territorial de las campañas y de las especies
        explotadas, pero no describe por sí sola los paisajes
        en los que se realizaron las cortas. La microtoponimia
        conserva indicios sobre la forma en que esos espacios
        fueron identificados y organizados en la documentación
        histórica.
    </div>
    """
)





# ============================================================
# Preparación de la visualización 3B
# ============================================================

import html
import re


COLUMNAS_TAXONOMICAS_P3 = [
    "familia_botanica",
    "genero_botanico",
    "especie_botanica",
    "especie_designacion_vernacular"
]


ETIQUETAS_TAXONOMICAS_P3 = {
    "familia_botanica":
        "Familia botánica",
    "genero_botanico":
        "Género botánico",
    "especie_botanica":
        "Especie botánica",
    "especie_designacion_vernacular":
        "Designación vernacular"
}


ORDEN_CATEGORIAS_P3 = [
    "Paisaje agroforestal",
    "Paisaje forestal",
    "Paisaje silvestre",
    "Paisaje orográfico/topográfico",
    "Paisaje hidrográfico",
    "Paisaje asociado a la propiedad"
]


COLORES_CATEGORIAS_P3 = {
    "Paisaje agroforestal":
        "#8C6D31",
    "Paisaje forestal":
        "#2F7D32",
    "Paisaje silvestre":
        "#6B8E23",
    "Paisaje orográfico/topográfico":
        "#8C564B",
    "Paisaje hidrográfico":
        "#2B6CB0",
    "Paisaje asociado a la propiedad":
        "#7A5195"
}


TODOS_P3 = "__TODOS__"


PALABRAS_VACIAS_P3 = {
    "a",
    "al",
    "ante",
    "bajo",
    "con",
    "contra",
    "de",
    "del",
    "desde",
    "durante",
    "el",
    "en",
    "entre",
    "hacia",
    "hasta",
    "la",
    "las",
    "los",
    "para",
    "por",
    "según",
    "sin",
    "sobre",
    "tras",
    "un",
    "una",
    "unos",
    "unas",
    "y"
}


TOPONIMOS_NO_ANALITICOS_P3 = {
    "no identificado",
    "no identificada",
    "no aplica",
    "sin información"
}


PATRON_PALABRAS_P3 = re.compile(
    r"[^\W\d_]+",
    flags=re.UNICODE
)


# ------------------------------------------------------------
# Tokenización de la microtoponimia
# ------------------------------------------------------------

def extraer_palabras_p3(
    texto
):
    palabras = (
        PATRON_PALABRAS_P3
        .findall(
            str(
                texto
            ).lower()
        )
    )

    return [
        palabra
        for palabra in palabras
        if (
            len(
                palabra
            ) > 1
            and palabra
            not in PALABRAS_VACIAS_P3
        )
    ]


# ------------------------------------------------------------
# Preparación relacional
# ------------------------------------------------------------

@st.cache_data(
    show_spinner=False
)
def preparar_pregunta_3(
    lugares,
    especies
):
    datos_lugares = (
        lugares[
            [
                "id_registro",
                "toponimo_fuente",
                "lugar_mtn25",
                "municipio_actual",
                "provincia_actual",
                "categoria_paisaje_historico"
            ]
        ]
        .drop_duplicates()
        .copy()
    )

    datos_especies = (
        especies[
            [
                "id_registro",
                *COLUMNAS_TAXONOMICAS_P3
            ]
        ]
        .drop_duplicates()
        .copy()
    )

    for columna in [
        "toponimo_fuente",
        "lugar_mtn25",
        "municipio_actual",
        "provincia_actual"
    ]:
        datos_lugares[
            columna
        ] = normalizar_texto(
            datos_lugares[
                columna
            ],
            "No identificado"
        )

    datos_lugares[
        "categoria_paisaje_historico"
    ] = normalizar_texto(
        datos_lugares[
            "categoria_paisaje_historico"
        ],
        "No clasificable"
    )

    for columna in COLUMNAS_TAXONOMICAS_P3:
        datos_especies[
            columna
        ] = normalizar_texto(
            datos_especies[
                columna
            ],
            "No identificada"
        )

    # Cada fila única de la tabla de lugares constituye
    # una relación documental registro–lugar.
    datos_lugares = (
        datos_lugares
        .reset_index(
            drop=True
        )
    )

    datos_lugares[
        "id_relacion_lugar_p3"
    ] = np.arange(
        1,
        len(
            datos_lugares
        )
        + 1
    )

    # Solo se analizan los lugares que cuentan
    # con una categoría paisajística interpretable.
    lugares_clasificados = (
        datos_lugares
        .loc[
            datos_lugares[
                "categoria_paisaje_historico"
            ].ne(
                "No clasificable"
            )
        ]
        .copy()
    )

    lugares_clasificados = (
        lugares_clasificados
        .loc[
            ~lugares_clasificados[
                "toponimo_fuente"
            ]
            .str.casefold()
            .isin(
                TOPONIMOS_NO_ANALITICOS_P3
            )
        ]
        .copy()
    )

    lugares_clasificados[
        "palabra_toponimica"
    ] = (
        lugares_clasificados[
            "toponimo_fuente"
        ]
        .apply(
            extraer_palabras_p3
        )
    )

    palabras = (
        lugares_clasificados
        .explode(
            "palabra_toponimica",
            ignore_index=True
        )
        .dropna(
            subset=[
                "palabra_toponimica"
            ]
        )
        .drop_duplicates(
            subset=[
                "id_relacion_lugar_p3",
                "palabra_toponimica"
            ]
        )
    )

    # La información taxonómica se incorpora para
    # permitir los filtros. Al calcular las frecuencias
    # se contará cada relación registro–lugar una sola vez.
    datos_p3 = (
        palabras
        .merge(
            datos_especies,
            on="id_registro",
            how="inner",
            validate="many_to_many"
        )
        .drop_duplicates(
            subset=[
                "id_relacion_lugar_p3",
                "palabra_toponimica",
                *COLUMNAS_TAXONOMICAS_P3
            ]
        )
        .reset_index(
            drop=True
        )
    )

    return datos_p3


DATOS_P3 = preparar_pregunta_3(
    registro_lugar,
    registro_especie
)


# ------------------------------------------------------------
# Filtros taxonómicos encadenados
# ------------------------------------------------------------

def opciones_taxonomicas_p3(
    datos,
    columna
):
    valores = (
        datos[
            columna
        ]
        .dropna()
        .astype(
            str
        )
        .str.strip()
    )

    valores = valores.loc[
        valores.ne(
            ""
        )
    ]

    return sorted(
        valores
        .unique()
        .tolist(),
        key=lambda valor: (
            valor.casefold()
            in {
                "no identificada",
                "no identificado"
            },
            valor.casefold()
        )
    )


def selector_taxonomico_encadenado_3b(
    datos,
    columna,
    key
):
    opciones_reales = (
        opciones_taxonomicas_p3(
            datos,
            columna
        )
    )

    opciones = [
        TODOS_P3,
        *opciones_reales
    ]

    valor_anterior = (
        st.session_state.get(
            key,
            TODOS_P3
        )
    )

    # Si un filtro anterior invalida la selección
    # actual, el nivel dependiente vuelve a quedar
    # sin restricción.
    if valor_anterior not in opciones:
        st.session_state[
            key
        ] = TODOS_P3

    valor = st.selectbox(
        ETIQUETAS_TAXONOMICAS_P3[
            columna
        ],
        opciones,
        key=key,
        format_func=lambda opcion: (
            "Sin restringir"
            if opcion == TODOS_P3
            else opcion
        )
    )

    if valor != TODOS_P3:
        datos = (
            datos
            .loc[
                datos[
                    columna
                ].eq(
                    valor
                )
            ]
            .copy()
        )

    return (
        valor,
        datos
    )


def describir_filtros_taxonomicos_3b(
    selecciones
):
    partes = []

    for columna in COLUMNAS_TAXONOMICAS_P3:
        valor = selecciones.get(
            columna,
            TODOS_P3
        )

        if valor != TODOS_P3:
            partes.append(
                (
                    ETIQUETAS_TAXONOMICAS_P3[
                        columna
                    ]
                    + ": "
                    + html.escape(
                        str(
                            valor
                        )
                    )
                )
            )

    if not partes:
        return (
            "Sin restricción botánica "
            "o taxonómica"
        )

    return " · ".join(
        partes
    )


# ------------------------------------------------------------
# Cálculo de frecuencias
# ------------------------------------------------------------

def calcular_frecuencias_p3(
    datos
):
    columnas_salida = [
        "categoria_paisaje_historico",
        "palabra_toponimica",
        "Frecuencia",
        "Registros distintos",
        "Topónimos distintos"
    ]

    if datos.empty:
        return pd.DataFrame(
            columns=
                columnas_salida
        )

    return (
        datos
        .groupby(
            [
                "categoria_paisaje_historico",
                "palabra_toponimica"
            ],
            as_index=False,
            dropna=False
        )
        .agg(
            Frecuencia=(
                "id_relacion_lugar_p3",
                "nunique"
            ),

            **{
                "Registros distintos": (
                    "id_registro",
                    "nunique"
                ),

                "Topónimos distintos": (
                    "toponimo_fuente",
                    "nunique"
                )
            }
        )
    )


def obtener_ranking_p3(
    frecuencias,
    categoria,
    maximo_palabras
):
    return (
        frecuencias
        .loc[
            frecuencias[
                "categoria_paisaje_historico"
            ].eq(
                categoria
            )
        ]
        .sort_values(
            [
                "Frecuencia",
                "palabra_toponimica"
            ],
            ascending=[
                False,
                True
            ]
        )
        .head(
            maximo_palabras
        )
        .reset_index(
            drop=True
        )
    )


# ------------------------------------------------------------
# Gráfico de barras
# ------------------------------------------------------------

def crear_ranking_3b(
    tabla,
    categoria,
    maximo_global,
    altura
):
    tabla_grafico = (
        tabla.copy()
    )

    orden_palabras = (
        tabla_grafico[
            "palabra_toponimica"
        ]
        .tolist()
    )

    limite_x = max(
        1,
        float(
            maximo_global
        )
        * 1.16
    )

    base = (
        alt.Chart(
            tabla_grafico
        )
        .encode(
            x=alt.X(
                "Frecuencia:Q",
                title=
                    "Relaciones distintas registro–lugar",
                scale=alt.Scale(
                    domain=[
                        0,
                        limite_x
                    ]
                ),
                axis=alt.Axis(
                    grid=True,
                    gridColor="#E1DED4",
                    gridOpacity=0.70,
                    tickMinStep=1,
                    labelFontSize=11,
                    titleFontSize=12,
                    titlePadding=9
                )
            ),

            y=alt.Y(
                "palabra_toponimica:N",
                title=None,
                sort=
                    orden_palabras,
                axis=alt.Axis(
                    labelLimit=190,
                    labelFontSize=11,
                    labelPadding=7,
                    ticks=False
                )
            ),

            tooltip=[
                alt.Tooltip(
                    "categoria_paisaje_historico:N",
                    title=
                        "Categoría de paisaje"
                ),
                alt.Tooltip(
                    "palabra_toponimica:N",
                    title=
                        "Palabra"
                ),
                alt.Tooltip(
                    "Frecuencia:Q",
                    title=
                        "Relaciones registro–lugar",
                    format="d"
                ),
                alt.Tooltip(
                    "Registros distintos:Q",
                    title=
                        "Registros distintos",
                    format="d"
                ),
                alt.Tooltip(
                    "Topónimos distintos:Q",
                    title=
                        "Topónimos distintos",
                    format="d"
                )
            ]
        )
    )

    barras = (
        base
        .mark_bar(
            color=
                COLORES_CATEGORIAS_P3[
                    categoria
                ],
            opacity=0.90,
            cornerRadiusEnd=3
        )
    )

    etiquetas = (
        base
        .mark_text(
            align="left",
            baseline="middle",
            dx=5,
            color="#303A35",
            fontSize=11,
            fontWeight="bold"
        )
        .encode(
            text=alt.Text(
                "Frecuencia:Q",
                format="d"
            )
        )
    )

    return (
        (
            barras
            + etiquetas
        )
        .properties(
            height=
                altura,
            title=alt.TitleParams(
                text=
                    categoria,
                anchor="start",
                color="#20362D",
                fontSize=15,
                fontWeight="bold",
                offset=11
            )
        )
        .configure_view(
            stroke=None
        )
        .configure_axis(
            domainColor="#AAA79E",
            tickColor="#AAA79E",
            labelColor="#303A35",
            titleColor="#20362D"
        )
    )


# ------------------------------------------------------------
# Tabla exacta
# ------------------------------------------------------------

def crear_tabla_exacta_3b(
    rankings,
    categorias
):
    tablas = []

    for categoria in categorias:
        tabla = (
            rankings[
                categoria
            ]
            .copy()
        )

        if tabla.empty:
            continue

        tabla.insert(
            0,
            "Categoría de paisaje",
            categoria
        )

        tabla.insert(
            1,
            "Posición",
            range(
                1,
                len(
                    tabla
                )
                + 1
            )
        )

        tablas.append(
            tabla
        )

    columnas_salida = [
        "Categoría de paisaje",
        "Posición",
        "Palabra",
        "Frecuencia",
        "Registros distintos",
        "Topónimos distintos"
    ]

    if not tablas:
        return pd.DataFrame(
            columns=
                columnas_salida
        )

    return (
        pd.concat(
            tablas,
            ignore_index=True
        )
        .rename(
            columns={
                "palabra_toponimica":
                    "Palabra"
            }
        )[
            columnas_salida
        ]
    )


# ============================================================
# Bloque 3 del dashboard: Paisaje
# ============================================================

encabezado_seccion(
    "3",
    "Paisaje",
    "Microtoponimia y paisaje histórico"
)


st.html(
    """
    <p class="section-text">
        Los rankings muestran las palabras más frecuentes de
        la microtoponimia de los lugares de corta, previamente
        normalizada y clasificada en categorías de paisaje
        histórico. Los filtros taxonómicos restringen los
        registros considerados y permiten observar cómo varía
        el vocabulario documentado según las especies forestales
        asociadas a cada campaña.
    </p>
    """
)


# ------------------------------------------------------------
# Controles generales
# ------------------------------------------------------------

controles_generales_3b = (
    st.columns(
        [
            1.35,
            1
        ]
    )
)


with controles_generales_3b[0]:
    vista_3b = st.selectbox(
        "Categoría de paisaje",
        [
            "Todas las categorías",
            *ORDEN_CATEGORIAS_P3
        ],
        key="vista_3b"
    )


with controles_generales_3b[1]:
    maximo_palabras_3b = st.slider(
        "Máximo de palabras por categoría",
        min_value=5,
        max_value=25,
        value=15,
        step=5,
        key="maximo_palabras_3b"
    )


# ------------------------------------------------------------
# Controles taxonómicos encadenados
# ------------------------------------------------------------

columnas_filtros_taxonomicos_3b = (
    st.columns(
        [
            1.05,
            1,
            1.15,
            1.35
        ]
    )
)


datos_taxonomicos_3b = (
    DATOS_P3.copy()
)


selecciones_taxonomicas_3b = {}


for contenedor, columna in zip(
    columnas_filtros_taxonomicos_3b,
    COLUMNAS_TAXONOMICAS_P3
):
    with contenedor:
        (
            seleccion,
            datos_taxonomicos_3b
        ) = (
            selector_taxonomico_encadenado_3b(
                datos_taxonomicos_3b,
                columna,
                key=
                    f"filtro_3b_{columna}"
            )
        )

        selecciones_taxonomicas_3b[
            columna
        ] = seleccion


# ------------------------------------------------------------
# Aplicación de la vista
# ------------------------------------------------------------

if vista_3b == "Todas las categorías":
    datos_vista_3b = (
        datos_taxonomicos_3b.copy()
    )

    categorias_3b = (
        ORDEN_CATEGORIAS_P3.copy()
    )

else:
    datos_vista_3b = (
        datos_taxonomicos_3b
        .loc[
            datos_taxonomicos_3b[
                "categoria_paisaje_historico"
            ].eq(
                vista_3b
            )
        ]
        .copy()
    )

    categorias_3b = [
        vista_3b
    ]


frecuencias_3b = (
    calcular_frecuencias_p3(
        datos_vista_3b
    )
)


rankings_3b = {
    categoria:
        obtener_ranking_p3(
            frecuencias_3b,
            categoria,
            maximo_palabras_3b
        )
    for categoria
    in categorias_3b
}


maximo_global_3b = max(
    [
        float(
            tabla[
                "Frecuencia"
            ].max()
        )
        for tabla
        in rankings_3b.values()
        if not tabla.empty
    ],
    default=1
)


descripcion_filtros_3b = (
    describir_filtros_taxonomicos_3b(
        selecciones_taxonomicas_3b
    )
)


vista_segura_3b = html.escape(
    str(
        vista_3b
    )
)


# ------------------------------------------------------------
# Contexto de la selección
# ------------------------------------------------------------

st.html(
    f"""
    <div class="context-box">
        <div>
            <strong>Vista:</strong>
            {vista_segura_3b}
            ·
            <strong>Contexto taxonómico:</strong>
            {descripcion_filtros_3b}
        </div>

        <div style="margin-top:.35rem;">
            <strong>
                {
                    datos_vista_3b[
                        "id_relacion_lugar_p3"
                    ].nunique()
                }
            </strong>
            relaciones registro–lugar ·

            <strong>
                {
                    datos_vista_3b[
                        "id_registro"
                    ].nunique()
                }
            </strong>
            registros ·

            <strong>
                {
                    datos_vista_3b[
                        "toponimo_fuente"
                    ].nunique()
                }
            </strong>
            topónimos ·

            <strong>
                {
                    datos_vista_3b[
                        "palabra_toponimica"
                    ].nunique()
                }
            </strong>
            palabras
        </div>

        <div style="margin-top:.25rem;">
            <strong>
                {
                    datos_vista_3b[
                        "familia_botanica"
                    ].nunique()
                }
            </strong>
            familias ·

            <strong>
                {
                    datos_vista_3b[
                        "genero_botanico"
                    ].nunique()
                }
            </strong>
            géneros ·

            <strong>
                {
                    datos_vista_3b[
                        "especie_botanica"
                    ].nunique()
                }
            </strong>
            especies botánicas ·

            <strong>
                {
                    datos_vista_3b[
                        "especie_designacion_vernacular"
                    ].nunique()
                }
            </strong>
            designaciones vernáculas
        </div>
    </div>
    """
)


# ------------------------------------------------------------
# Representación de los rankings
# ------------------------------------------------------------

if frecuencias_3b.empty:
    st.warning(
        "La combinación actual de filtros "
        "no contiene microtoponimia representable."
    )

else:
    if len(
        categorias_3b
    ) == 1:
        categoria = (
            categorias_3b[
                0
            ]
        )

        tabla = (
            rankings_3b[
                categoria
            ]
        )

        if tabla.empty:
            st.warning(
                "La categoría seleccionada no contiene "
                "palabras para el contexto taxonómico activo."
            )

        else:
            st.altair_chart(
                crear_ranking_3b(
                    tabla,
                    categoria,
                    maximo_global_3b,
                    max(
                        300,
                        28
                        * len(
                            tabla
                        )
                    )
                ),
                width="stretch",
                theme=None
            )

    else:
        # Los paneles se distribuyen en dos columnas.
        # Todos utilizan el mismo dominio horizontal.
        for inicio in range(
            0,
            len(
                categorias_3b
            ),
            2
        ):
            columnas_rankings_3b = (
                st.columns(
                    2
                )
            )

            categorias_fila = (
                categorias_3b[
                    inicio:
                    inicio + 2
                ]
            )

            for contenedor, categoria in zip(
                columnas_rankings_3b,
                categorias_fila
            ):
                tabla = (
                    rankings_3b[
                        categoria
                    ]
                )

                with contenedor:
                    if tabla.empty:
                        st.markdown(
                            f"**{categoria}**"
                        )

                        st.caption(
                            "Sin datos para la "
                            "selección actual."
                        )

                    else:
                        st.altair_chart(
                            crear_ranking_3b(
                                tabla,
                                categoria,
                                maximo_global_3b,
                                max(
                                    260,
                                    25
                                    * len(
                                        tabla
                                    )
                                )
                            ),
                            width="stretch",
                            theme=None
                        )


    # --------------------------------------------------------
    # Frecuencias exactas
    # --------------------------------------------------------

    tabla_exacta_3b = (
        crear_tabla_exacta_3b(
            rankings_3b,
            categorias_3b
        )
    )

    if not tabla_exacta_3b.empty:
        with st.expander(
            "Frecuencias exactas de las "
            "palabras representadas"
        ):
            st.dataframe(
                tabla_exacta_3b,
                hide_index=True,
                width="stretch",
                height=min(
                    520,
                    68
                    + 35
                    * len(
                        tabla_exacta_3b
                    )
                )
            )


# ------------------------------------------------------------
# Nota metodológica
# ------------------------------------------------------------

st.html(
    """
    <div class="small-note">
        <strong>Lectura:</strong>
        la longitud de cada barra representa el número
        de relaciones distintas <code>registro–lugar</code>
        en las que aparece la palabra. En la vista conjunta,
        todos los paneles comparten la misma escala horizontal,
        aunque cada categoría selecciona sus propias palabras
        más frecuentes. Los filtros taxonómicos restringen
        los registros considerados, pero no convierten la
        coocurrencia documental en una relación directa entre
        un topónimo y una especie forestal.
    </div>
    """
)


# ------------------------------------------------------------
# Cierre narrativo del dashboard
# ------------------------------------------------------------

st.html(
    """
    <div class="closing-box">
        Leídas conjuntamente, las visualizaciones reconstruyen
        tres dimensiones complementarias de las campañas de
        corta documentadas: su evolución histórica y administrativa,
        su distribución territorial y el vocabulario del paisaje.
        Las asociaciones entre microtoponimia y especies representan
        coocurrencias dentro de los mismos registros y deben
        contrastarse mediante la lectura cercana de las fuentes.
    </div>
    """
)


st.html(
    """
    <p class="small-note"
       style="margin-top:1.2rem;text-align:center;">
        Trabajo de Visualización de Datos en Humanidades
        Digitales · modelo relacional de campañas de corta para la Armada
    </p>
    """
)

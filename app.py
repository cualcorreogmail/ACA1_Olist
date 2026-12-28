"""Simulador de retraso al aprobar una compra. Ejecutar con streamlit run app.py."""

from pathlib import Path

import pandas as pd
import streamlit as st

from inferencia import cargar_artefactos, evaluar_pedido

RAIZ = Path(__file__).resolve().parent
st.set_page_config(
    page_title="Riesgo de entrega · Olist", page_icon="📦", layout="wide"
)
st.markdown(
    """
<style>
[data-testid="stMainBlockContainer"]{max-width:1320px;padding:2.0rem 3rem 2.5rem}
[data-testid="stHeader"]{background:transparent;height:1.5rem}
[data-testid="stToolbar"]{top:0}
[data-testid="stForm"]{background:white;border:1px solid #d7e2df;border-radius:16px;padding:1rem 1.35rem}
h1,h2,h3,.valor,.nombre{letter-spacing:-.035em}
.cab{background:#102f40;padding:25px 32px 23px;border-radius:17px;color:white;margin:0 0 6px;border-left:8px solid #58c7a7}
.cab small{color:#9fe0cf;letter-spacing:.13em;font-size:.76rem;font-weight:700}
.cab h1{color:white;font-size:clamp(2rem,4vw,3.25rem);line-height:1.08;margin:8px 0 8px;padding:0}
.cab p{color:#dbe8e8;line-height:1.4;margin:0;max-width:75ch}
.tarjeta{background:white;border:1px solid #d7e2df;border-radius:14px;padding:14px 19px;margin:8px 0}
.linea{display:flex;align-items:center;justify-content:space-between;gap:.6rem}
.nombre{font-weight:700;font-size:1.07rem;color:#153547}
.valor{font-weight:750;font-size:1.72rem;line-height:1.2;color:#103849}
.etq{font-weight:700;font-size:.76rem;border-radius:18px;padding:3px 10px;white-space:nowrap}
.alerta{background:#fbe7d9;color:#84360e}.rutina{background:#dff2ec;color:#135b4d}
.pista{background:#e3eae7;height:7px;position:relative;border-radius:8px;margin:9px 1px 7px}
.llenado{background:#088371;height:100%;border-radius:8px}
.marca{position:absolute;top:-3px;height:13px;width:2px;background:#1b3645}
.pie{font-size:.82rem;color:#46616a}.nombremod{padding-bottom:.1rem}
[data-testid="stTabs"] [role="tab"]{font-size:1rem;font-weight:650}
@media(max-width:700px){[data-testid="stMainBlockContainer"]{padding:1rem}.cab{padding:16px}.cab h1{font-size:2rem}}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def cargar():
    return cargar_artefactos(RAIZ / "artefactos")


modelos, informe = cargar()
estados = informe["estados"]
dias = informe["dias"]
ESTADOS = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AM": "Amazonas",
    "AP": "Amapá",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MG": "Minas Gerais",
    "MS": "Mato Grosso do Sul",
    "MT": "Mato Grosso",
    "PA": "Pará",
    "PB": "Paraíba",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "PR": "Paraná",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RO": "Rondônia",
    "RR": "Roraima",
    "RS": "Rio Grande do Sul",
    "SC": "Santa Catarina",
    "SE": "Sergipe",
    "SP": "São Paulo",
    "TO": "Tocantins",
}


def porcentaje(valor, decimales=1):
    return f"{valor:.{decimales}%}".replace(".", ",")


def miles(valor):
    return f"{int(valor):,}".replace(",", ".")


def nombre_estado(codigo):
    return f"{codigo} · {ESTADOS.get(codigo, codigo)}"


pedido_inicial = dict(
    origen="SP",
    destino="RJ",
    dia="Lunes",
    plazo_dias=35,
    horas_aprobacion=1.5,
    precio_brl=159.0,
    flete_brl=24.0,
    articulos=1,
    vendedores=1,
)


def mostrar_tarjeta(fila, anterior=None):
    riesgo = fila["Puntaje"]
    umbral = fila["Umbral"]
    etiqueta, clase = (
        ("Revisar", "alerta") if fila["Alerta"] else ("Seguimiento habitual", "rutina")
    )
    cambio = ""
    if anterior is not None:
        delta = 100 * (riesgo - anterior["Puntaje"])
        cambio = " · Variación " + f"{delta:+.1f}".replace(".", ",") + " puntos"
    st.markdown(
        f"""
    <div class="tarjeta"><div class="linea"><span class="nombre">{fila["Modelo"]}</span>
    <span class="etq {clase}">{etiqueta}</span></div>
    <div class="valor">{porcentaje(riesgo)}</div>
    <div class="pista"><div class="llenado" style="width:{riesgo * 100:.3f}%"></div>
    <div class="marca" style="left:{umbral * 100:.3f}%"></div></div>
    <div class="pie">Umbral de revisión {porcentaje(umbral)}{cambio}</div></div>
    """,
        unsafe_allow_html=True,
    )


st.markdown(
    '<div class="cab"><small>OLIST &nbsp; / &nbsp; LOGÍSTICA DE ENTREGAS</small>'
    "<h1>¿Llegará tarde el pedido?</h1><p>Compara tres modelos al aprobar la compra "
    "y decide qué pedido merece seguimiento.</p></div>",
    unsafe_allow_html=True,
)
simulacion, desempeno, metodo = st.tabs(
    ["Simular pedido", "Comparar resultados", "Datos y método"]
)

with simulacion:
    if "simulacion" not in st.session_state:
        st.session_state.simulacion = {
            "pedido": pedido_inicial,
            "filas": evaluar_pedido(pedido_inicial, modelos, informe),
        }
        st.session_state.anterior = None
    izquierda, derecha = st.columns([1.06, 1], gap="large")
    with izquierda:
        with st.form("pedido"):
            st.subheader("Datos al aprobar la compra")
            a, b = st.columns(2)
            origen = a.selectbox(
                "Estado de origen",
                estados,
                index=estados.index("SP"),
                format_func=nombre_estado,
                help="Si hay varios orígenes, usa el estado que aporta más artículos. En empate, el primero por código.",
            )
            destino = b.selectbox(
                "Estado de destino",
                estados,
                index=estados.index("RJ"),
                format_func=nombre_estado,
            )
            plazo = a.number_input(
                "Plazo prometido (días)",
                0,
                365,
                35,
                help="Días calendario entre aprobación y fecha prometida.",
            )
            horas = b.number_input(
                "Horas hasta la aprobación", 0.0, 1500.0, 1.5, step=0.5
            )
            precio = a.number_input("Mercancía (R$)", 0.01, 100000.0, 159.0, step=10.0)
            flete = b.number_input("Flete total (R$)", 0.0, 20000.0, 24.0, step=1.0)
            unidades = a.number_input("Número de artículos", 1, 150, 1)
            vendedores = b.number_input("Número de vendedores", 1, 150, 1)
            dia = st.selectbox("Día de aprobación", dias)
            enviar = st.form_submit_button(
                "Calcular riesgo", type="primary", width="stretch"
            )
        if enviar:
            pedido = dict(
                origen=origen,
                destino=destino,
                dia=dia,
                plazo_dias=plazo,
                horas_aprobacion=horas,
                precio_brl=precio,
                flete_brl=flete,
                articulos=unidades,
                vendedores=vendedores,
            )
            try:
                nuevo = evaluar_pedido(pedido, modelos, informe)
            except ValueError as error:
                st.error(str(error))
            else:
                st.session_state.anterior = st.session_state.simulacion
                st.session_state.simulacion = {"pedido": pedido, "filas": nuevo}
    with derecha:
        actual = st.session_state.simulacion
        anterior = st.session_state.anterior
        p = actual["pedido"]
        st.subheader("Resultado del pedido")
        st.caption(
            f"Último cálculo · {p['origen']} → {p['destino']} · {p['plazo_dias']} días prometidos · "
            f"{p['articulos']} artículo(s)."
        )
        for indice, fila in enumerate(actual["filas"]):
            previo = anterior["filas"][indice] if anterior is not None else None
            mostrar_tarjeta(fila, previo)
        st.caption(
            "La línea vertical indica el umbral de cada modelo. El puntaje orienta la revisión "
            "logística. Su calibración puede cambiar entre periodos."
        )
        fuera = any(
            not extremos["0.0"] <= p[k] <= extremos["1.0"]
            for k, extremos in informe["resumen_entradas"].items()
        )
        if fuera:
            st.warning(
                "Algún valor queda fuera del rango observado en entrenamiento. Interpreta este escenario con cautela."
            )
        if anterior is not None:
            with st.expander("Ver los dos escenarios calculados"):
                st.dataframe(
                    pd.DataFrame(
                        [anterior["pedido"], p], index=["Anterior", "Actual"]
                    ).rename(
                        columns={
                            "plazo_dias": "Plazo (días)",
                            "precio_brl": "Mercancía (R$)",
                            "flete_brl": "Flete (R$)",
                            "horas_aprobacion": "Horas para aprobar",
                        }
                    ),
                    width="stretch",
                )

with desempeno:
    st.subheader("¿Qué ocurrió con los pedidos nuevos?")
    st.write(
        "En mayo de 2018 la red neuronal ocupó el primer puesto por precisión media (AP). "
        "Los modelos y sus umbrales quedaron congelados antes de evaluar julio y agosto."
    )
    prueba = informe["periodos"][-1]
    k1, k2, k3 = st.columns(3)
    k1.metric("Pedidos de prueba", miles(prueba["Pedidos"]))
    k2.metric("Entregas tardías", miles(prueba["Retrasos"]))
    k3.metric("Retrasos en la prueba", porcentaje(prueba["Tasa"], 2))
    columnas = {
        "AP": "AP",
        "ROC_AUC": "ROC AUC",
        "precision": "Precisión de alertas",
        "sensibilidad": "Retrasos detectados",
        "F1": "F1",
        "tasa_alertas": "Pedidos con alerta",
    }
    comparacion = (
        pd.DataFrame(informe["prueba"]).T[list(columnas)].rename(columns=columnas)
    )
    st.dataframe(comparacion.map(lambda x: porcentaje(x)), width="stretch")
    st.caption(
        "AP resume la relación precisión–sensibilidad a lo largo de los umbrales. "
        "La referencia sin señal es la frecuencia de retrasos del periodo."
    )
    familia = st.selectbox(
        "Examinar los aciertos y errores de un modelo", list(modelos)
    )
    fila = informe["prueba"][familia]
    ax, bx = st.columns(2)
    ax.metric("Retrasos detectados", miles(fila["VP"]))
    bx.metric("Falsas alarmas", miles(fila["FP"]))
    ax.metric("Retrasos sin alerta", miles(fila["FN"]))
    bx.metric("Entregas a tiempo sin alerta", miles(fila["VN"]))
    st.write(
        "La regresión logística ordenó mejor los pedidos de prueba. Su umbral alertó sobre el 31,0 % "
        "de los pedidos. Para usarla en un piloto conviene contrastar ese volumen con la capacidad diaria de revisión."
    )
    with st.expander("Comparar con un cupo de revisión idéntico"):
        cupo = pd.DataFrame(informe["cupo_fijo"])
        total = int(cupo.iloc[0]["Cupo"])
        st.write(
            f"Un análisis retrospectivo permite revisar exactamente los {miles(total)} pedidos "
            "con mayor puntaje por modelo. El cupo es el 10 % de la prueba, redondeado hacia arriba."
        )
        for campo in ["Precisión", "Sensibilidad"]:
            cupo[campo] = cupo[campo].map(porcentaje)
        st.dataframe(cupo, hide_index=True, width="stretch")
    st.download_button(
        "Descargar métricas de prueba",
        (RAIZ / "artefactos/metricas_prueba.csv").read_bytes(),
        "metricas_prueba.csv",
        "text/csv",
    )

with metodo:
    st.subheader("Qué sabía logística al aprobar el pedido")
    st.write(
        "Una fila representa un pedido. Se integraron pedidos y clientes con los artículos y sus vendedores. "
        "Se sumaron precio y flete, se contaron artículos y vendedores, y se eligió el origen predominante de la cesta."
    )
    st.write(
        "La etiqueta compara fechas calendario. Una entrega el día prometido cuenta como puntual. "
        "La fecha de entrega real solo se utiliza para construir y auditar el resultado observado."
    )
    st.dataframe(
        pd.DataFrame(informe["periodos"]).assign(Tasa=lambda d: d.Tasa.map(porcentaje)),
        hide_index=True,
        width="stretch",
    )
    with st.expander("Configuración seleccionada y umbrales"):
        fichas = [
            {
                "Modelo": nombre,
                "Configuración": valores["config"],
                "AP en validación": f"{valores['ap_validacion']:.3f}",
                "Umbral": porcentaje(valores["umbral"]),
            }
            for nombre, valores in informe["ajustes"].items()
        ]
        st.dataframe(pd.DataFrame(fichas), hide_index=True, width="stretch")
    st.image(
        str(RAIZ / "figuras/exploracion.png"),
        caption="Exploración sobre pedidos de entrenamiento.",
    )
    st.write(
        "Alcance: pedidos brasileños con entrega confirmada, aprobados entre enero de 2017 y agosto de 2018. "
        "Abril y junio de 2018 separan las etapas; los datos de prueba se evalúan retrospectivamente. "
        "El comportamiento de cancelaciones, de envíos aún abiertos y del mercado actual requiere otra evaluación."
    )
    st.markdown(
        "[Fuente original de Olist en Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)"
    )
st.caption(
    "CUN · Especialización en Inteligencia Artificial · Aprendizaje Automático · Grupo 20"
)

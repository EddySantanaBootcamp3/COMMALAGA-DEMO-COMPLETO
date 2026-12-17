"""Autor, guía de exposición y acceso al código."""

import streamlit as st

REPO = "https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO"


def render():
    st.subheader("Un proyecto completo, un recorrido explicable")
    st.markdown("**Eddy Santana Batista · Versión individual**")
    st.write(
        "Málaga y Sevilla comparten un motor de datos y se estudian de principio "
        "a fin: fuentes, limpieza, EDA, indicadores, visualización, Machine Learning y pruebas."
    )
    st.markdown(
        "**Defensa · 30 minutos:** 6 min de negocio y resultados, 9 min de datos y "
        "método, 5 min de demo, 6 min de código y pruebas, 4 min de preguntas."
    )
    st.markdown(
        f"[Guion de exposición]({REPO}/blob/main/presentacion/guion.md) · "
        f"[Enlaces directos al código]({REPO}/blob/main/presentacion/enlaces_codigo.md) · "
        f"[Mapa de archivos]({REPO}/blob/main/docs/mapa_archivos.md)"
    )
    st.info(
        "Preparar la app antes de empezar. Cambiar provincia y tipo de día, "
        "abrir comparativa y ML y descargar un CSV. La instantánea evita depender de la red."
    )
    with st.expander("Origen y uso de inteligencia artificial"):
        st.write(
            "Implementación asistida por IA, revisada con datos reales y pruebas. "
            "Esta versión individual deriva de la referencia COMMALAGA-SEVILLA; "
            "el prototipo previo de Carol se cita como antecedente. No se "
            "atribuyen a Carol tareas ni aprobación de esta copia."
        )
        st.markdown(f"[Detalle del uso de IA]({REPO}/blob/main/docs/uso_ia.md)")

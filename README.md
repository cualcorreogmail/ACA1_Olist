# ¿Qué pedidos corren riesgo de llegar tarde?
**ACA 1 · Aprendizaje Automático · Grupo 20 · Especialización en Inteligencia Artificial, CUN**

Juan Daniel Pulgarín Correa, Juliana Abeba Zuluaga Navarro y Brian Alexander Salazar Eraso.  
Docente: Hamilton Rivera Flor.

## Abrir la aplicación

1. Descomprima el proyecto y abra una terminal en la carpeta que contiene `app.py`.
2. Use **Python 3.12**. Si prefiere aislar las dependencias, cree un entorno con `python -m venv .venv` y actívelo.
3. Ejecute las dos líneas siguientes. Los modelos ya están entrenados.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

En **Simular pedido**, pulse **Calcular riesgo** después de modificar los datos. El caso inicial tiene origen SP, destino RJ y un plazo de 35 días. Cambie únicamente el plazo a 14 días. Los tres modelos recalculan sus puntajes y la interfaz muestra la diferencia respecto al cálculo anterior. La marca vertical muestra el umbral fijado en validación para cada familia.

En **Comparar resultados** puede consultar las métricas, explorar la matriz de confusión de cada modelo, examinar los resultados a igual cupo de revisión y descargar la tabla de prueba. **Datos y método** documenta la población, los periodos y los gráficos exploratorios.

## Reproducir el notebook

Abra `ACA1_Olist_Grupo20.ipynb` en Jupyter o Google Colab. Ya contiene las salidas del análisis y los gráficos. El paquete incluye las cuatro tablas originales comprimidas. Si abre el cuaderno aislado en un directorio vacío, descargará el archivo oficial de Olist desde Kaggle. Cada CSV descomprimido se valida por su SHA-256.

Para reconstruir entrenamiento, validación, figuras, resultados y artefactos con el mismo intérprete:

```bash
python -m pip install -r requirements-notebook.txt
python reproducir.py
```

También puede usar **Ejecutar todas las celdas** en Jupyter. Para este proceso se recomienda disponer de 2 GB de memoria libre. El script usa IPython en un solo proceso y escribe las salidas en el notebook al terminar. Si modifica el modelo o el entorno, vuelva a verificar las pruebas y las cifras de las piezas de sustentación antes de publicar.

## Qué contiene el proyecto

| Archivo o carpeta | Propósito |
|---|---|
| ACA1_Olist_Grupo20.ipynb | Código modular ejecutado con exploración, limpieza, integración, seis configuraciones de tres familias, comparación temporal y exportación. |
| app.py | Interfaz de Streamlit con formulario, simulación y resultados. |
| inferencia.py | Carga de pipelines, verificación de integridad, validación de entradas y cálculo de los tres puntajes. |
| artefactos/ | Pipelines entrenados y serializados, resultados de validación y prueba, umbrales y tabla CSV. |
| datos/ | Cuatro tablas de Olist comprimidas para reproducir el análisis sin descargar una nueva copia. |
| figuras/ | Exploración y evaluación generadas por el notebook. |
| pruebas/ | Pruebas de paridad de predicciones, validación de entradas e interacción con Streamlit. |
| .streamlit/config.toml | Tema de la interfaz. |

## Protocolo y resultados

La unidad es un pedido entregado. Un retraso significa que el día real de entrega supera el día prometido. Solo se utilizan características conocidas o estimables al aprobar la compra. La fecha real de entrega y el estado final se utilizan para construir la etiqueta, definir la cohorte y comprobar que los resultados ya eran observables. Entrenamiento hasta marzo de 2018, validación en mayo y prueba en julio–agosto. Abril y junio dan margen de maduración a las etiquetas. Se comparan las tres familias sobre idénticos pedidos.

| Modelo | AP en validación | AP en prueba | Precisión en prueba | Sensibilidad en prueba | Retrasos detectados | Falsas alertas |
|---|---:|---:|---:|---:|---:|---:|
| Regresión logística | 0,155 | 0,138 | 9,3 % | 60,1 % | 360 | 3.521 |
| Random Forest | 0,137 | 0,053 | 4,4 % | 14,7 % | 88 | 1.933 |
| Red neuronal MLP | 0,171 | 0,055 | 5,3 % | 21,0 % | 126 | 2.268 |

La prueba tiene 12.516 pedidos y 599 retrasos. La AP de referencia es 0,048. La selección se hizo en validación y favoreció a la MLP. La regresión mostró el mejor ordenamiento en el periodo posterior. Su umbral fijo generó 3.881 alertas. Se propone evaluar un piloto con capacidad acordada y un periodo independiente antes de adoptar sus alertas.

## Comprobar las predicciones

```bash
python -m unittest discover -s pruebas -v
```

Las pruebas usan el mismo archivo de modelos que carga la app. Solo debe cargarse el archivo joblib producido por el notebook del proyecto.

## Publicación por el Grupo 20

Suban a su repositorio el contenido de esta carpeta conservando la estructura. Para el despliegue en Streamlit Community Cloud, seleccionen el repositorio, el archivo principal `app.py` y Python 3.12. Los archivos de `artefactos/` y `figuras/` deben estar en el repositorio. El despliegue de la interfaz utiliza `requirements.txt`. La carpeta de datos sirve para reproducir el notebook.

[Documentación de despliegue de Streamlit](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Fuente de datos

Olist. (2018). *Brazilian E-Commerce Public Dataset by Olist* [Conjunto de datos]. Kaggle.  
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Los datos originales y sus adaptaciones se comparten para uso académico bajo [Creative Commons Atribución-NoComercial-CompartirIgual 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Esta copia comprime cuatro CSV sin modificar sus bytes descomprimidos. Las transformaciones y agregaciones del estudio se documentan en el cuaderno. Los resultados corresponden al comercio electrónico histórico de Brasil y a pedidos con entrega confirmada.

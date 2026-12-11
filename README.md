# Clasificación de prendas con una CNN

Proyecto final de Deep Learning de la UMSS. Una red convolucional entrenada con PyTorch clasifica una imagen de 28 × 28 píxeles en una de las diez categorías de Fashion-MNIST. En las 10.000 imágenes de prueba obtuvo un **87,87 % de exactitud** y un **F1 macro de 0,8764**.

![El explorador muestra los píxeles, los pesos y la respuesta del filtro en una escena, con la predicción a su lado](demo/vista-general.png)

## Guía para entender el proyecto desde cero

La guía conecta las clases del módulo con el clasificador de ropa. Sigue dos camisas desde los píxeles hasta la entropía cruzada, reproduce el primer paso de Adam y comprueba cómo el error llega a un filtro. Incluye gráficas, la interpretación de las 16 celdas y referencias a las diapositivas. [Leer la guía ilustrada en PDF](output/pdf/Guia_del_proyecto_desde_cero.pdf)

## Informe del proyecto

El informe presenta el diseño de la CNN, la comparación de configuraciones y el análisis de errores. Las figuras 7 a 11 muestran las activaciones de las capas, las diferencias entre predicciones, el efecto de ocultar parte de una prenda y el cálculo de una convolución en el explorador. [Informe en PDF](Informe_final_clasificacion_de_prendas.pdf) · [Informe editable en Word](Informe_final_clasificacion_de_prendas.docx)

## Probar la demo

Abre `demo/Explorador_CNN.html` desde la carpeta del proyecto. **Animar la red** recorre las nueve operaciones en 21,6 segundos a 1×. La línea dorada indica el avance de la operación actual. En las capas convolucionales, la tira inferior muestra cómo se llenan los 16 o 32 mapas a la vez.

**Toca o arrastra** sobre la entrada o la salida para escoger una posición. Al soltar verás cómo se obtiene ese valor. En Conv2d, el marco celeste señala el parche y el amarillo marca su respuesta. **Ver cálculo** repite el detalle y **Continuar** retoma el recorrido donde lo dejaste. También puedes usar las flechas sobre los mapas y pulsar Intro para ver el cálculo. Para comparar filtros durante el barrido, pulsa una miniatura de la tira inferior o usa el selector **Filtro**.

El panel lateral permite elegir una prenda, revelar la etiqueta o tapar una región. **Inspeccionar una capa** abre la galería de filtros y los cálculos detallados debajo del recorrido. El explorador se puede usar sin conexión y sin instalar Python.

El video registra las nueve operaciones de la demo con una camisa. [Video del recorrido completo con la prenda 4](https://github.com/Ye-530/clasificacion-prendas-cnn/releases/latest/download/Recorrido_CNN.mp4)

Para la exposición, compara los casos **4** y **40**. Ambos tienen la etiqueta real *Camisa* y la red les asigna categorías distintas. [Guía de exposición](Guia_de_exposicion.pdf)

## Ejecutar el notebook

Para ejecutar el proyecto en una laptop, clona el repositorio y abre su carpeta.

```sh
git clone https://github.com/Ye-530/clasificacion-prendas-cnn.git
cd clasificacion-prendas-cnn
```

La carpeta puede tener cualquier nombre. El notebook, `requirements.txt` y `modelo_prendas.pt` van al mismo nivel que `datos/` y `demo/`. Las imágenes se leen de `datos/` y el explorador se escribe en `demo/Explorador_CNN.html`. Si un archivo de datos falta o está dañado, el lector intenta recuperarlo en `datos/`.

Con **Python 3.11** instalado, abre una terminal en la carpeta que contiene el notebook. Estos comandos crean el entorno dentro del proyecto e inician JupyterLab.

**Windows (PowerShell)**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab Clasificacion_de_prendas.ipynb
```

**macOS y Linux**

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m jupyterlab Clasificacion_de_prendas.ipynb
```

En VS Code también puedes abrir la carpeta del proyecto y seleccionar el intérprete de `.venv` como kernel del notebook. **Ejecutar todo** entrena y evalúa las dos CNN en CPU. Una vez instaladas las dependencias, la entrega completa funciona sin internet. Para clasificar con los pesos incluidos, las celdas **DEMO A, B, C y D** preparan el modelo, **E** realiza una predicción y **F** genera el explorador. [Notebook del proyecto](Clasificacion_de_prendas.ipynb)

## Comprobar la demo

Para repetir las pruebas de la demo desde la raíz del proyecto, instala Playwright con `python -m pip install playwright`, ejecuta `python -m playwright install chromium` y después `python -m unittest discover -s tests`. Las pruebas abren el HTML con la conexión desactivada.

## Datos y fuentes

Las imágenes y etiquetas proceden de Fashion-MNIST. El notebook identifica el laboratorio del curso del que se adaptó la arquitectura y explica las modificaciones. [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) · [Licencia del conjunto de datos](datos/LICENSE-Fashion-MNIST.txt)

# Clasificación de prendas con una CNN

Proyecto final de Deep Learning de la UMSS. Una red convolucional entrenada con PyTorch clasifica una imagen de 28 × 28 píxeles en una de las diez categorías de Fashion-MNIST. En las 10.000 imágenes de prueba obtuvo un **87,87 % de exactitud** y un **F1 macro de 0,8764**.

![El explorador muestra los píxeles, los pesos y la respuesta del filtro en una escena, con la predicción a su lado](demo/vista-general.png)

## Probar la demo

Abre `demo/Explorador_CNN.html` desde la carpeta extraída. Pulsa **Animar la red** para recorrer las nueve operaciones en unos 27 segundos a 1×. La animación llena todos los mapas de cada capa, se detiene brevemente en un cálculo real y muestra qué recibe la siguiente operación. La tira de miniaturas muestra los 16 o 32 mapas en paralelo. Al final aparecen las diez probabilidades y la clase ganadora.

**Pausar** permite leer los números del instante elegido. El deslizador sirve para explorar otra posición. Al elegir una miniatura, **Animar desde aquí** inicia esa capa por su primera posición. **Al inicio** vuelve a Conv2d 1 y **Repetir recorrido** reproduce de nuevo la inferencia completa.

El panel lateral permite elegir una prenda, revelar la etiqueta o tapar una región. **Inspeccionar una capa** abre la galería de filtros y los cálculos detallados debajo del recorrido. El explorador se puede usar sin conexión y sin instalar Python.

La entrega preparada para llevar a clase está disponible como `Entrega_Final_Prendas.zip`. [Descargar el ZIP de la entrega](https://github.com/Ye-530/clasificacion-prendas-cnn/releases/latest/download/Entrega_Final_Prendas.zip) · [Video del recorrido completo con la prenda 4](https://github.com/Ye-530/clasificacion-prendas-cnn/releases/download/v1.8/Recorrido_CNN.mp4)

Para la exposición, compara los casos **4** y **40**. Ambos tienen la etiqueta real *Camisa* y la red les asigna categorías distintas. [Guía de exposición](Guia_de_exposicion.pdf)

## Ejecutar el notebook

Desde la carpeta del proyecto, con Python 3.11 y un entorno virtual activo, ejecuta estos comandos.

```console
python -m pip install -r requirements.txt
python -m jupyterlab Clasificacion_de_prendas.ipynb
```

En Jupyter puedes elegir **Ejecutar todo** para entrenar y evaluar las dos configuraciones. Para usar el modelo guardado, ejecuta las celdas **DEMO A, B, C y D** en orden. Después usa **E** para clasificar una prenda o **F** para abrir el explorador dentro del notebook. Los datos están en `datos/` y los pesos entrenados en `modelo_prendas.pt`. [Notebook del proyecto](Clasificacion_de_prendas.ipynb)

## Comprobar la demo

Para repetir las pruebas de la demo desde la raíz del proyecto, instala Playwright con `python -m pip install playwright`, ejecuta `python -m playwright install chromium` y después `python -m unittest discover -s tests`. Las pruebas abren el HTML con la conexión desactivada.

## Datos y fuentes

Las imágenes y etiquetas proceden de Fashion-MNIST. El notebook identifica el laboratorio del curso del que se adaptó la arquitectura y explica las modificaciones. [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) · [Licencia del conjunto de datos](datos/LICENSE-Fashion-MNIST.txt)

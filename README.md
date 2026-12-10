# Clasificación de prendas con una CNN

Proyecto final de Deep Learning de la UMSS. Una red convolucional entrenada con PyTorch clasifica una imagen de 28 × 28 píxeles en una de las diez categorías de Fashion-MNIST. En las 10.000 imágenes de prueba obtuvo un **87,87 % de exactitud** y un **F1 macro de 0,8764**.

![Los mapas de cada convolución, ReLU y MaxPool, el vector y la tabla de clasificación](demo/vista-general.png)

## Probar la demo

Abre `demo/Explorador_CNN.html` desde la carpeta extraída. Las dos filas muestran las salidas reales de **Conv2d → ReLU → MaxPool2d**. En cada fila puedes elegir un filtro y comparar el mismo canal antes y después de cada operación. A la izquierda aparecen los nueve píxeles normalizados, los pesos del primer filtro y su suma con el sesgo. La segunda convolución combina todos los canales de la primera fila.

Toca la imagen o usa las flechas con el foco en ella. El marco amarillo señala regiones relacionadas y el blanco identifica el ejemplo numérico. Sigue un máximo del segundo bloque hasta su índice en **Flatten**. La tabla de la derecha muestra, para cada clase, el *logit* de **Linear** y la probabilidad obtenida con **Softmax**.

Escribe un índice de 0 a 9999 en **Prenda n.º**, usa **Animar** para mover el marco o activa **Tapar centro** para comparar el resultado con la imagen original. Las diez probabilidades y la etiqueta real se actualizan en la misma pantalla. La demo funciona sin conexión y sin instalar Python.

La entrega preparada para llevar a clase está disponible como `Entrega_Final_Prendas.zip`. [Descargar el ZIP de la entrega](https://github.com/Ye-530/clasificacion-prendas-cnn/releases/latest/download/Entrega_Final_Prendas.zip)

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

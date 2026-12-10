# Clasificación de prendas con una CNN

Proyecto final de Deep Learning de la UMSS. Una red convolucional entrenada con PyTorch clasifica una imagen de 28 × 28 píxeles en una de las diez categorías de Fashion-MNIST. En las 10.000 imágenes de prueba obtuvo un **87,87 % de exactitud** y un **F1 macro de 0,8764**.

## Probar la demo

Descarga y extrae el proyecto o clona el repositorio. Abre `demo/Explorador_CNN.html` en tu navegador y pulsa **Animar la red**. Para proyectarla, activa **Modo exposición**. Puedes pausar el filtro sobre una manga, comparar qué píxeles conserva MaxPool y tapar una zona de la prenda para ver cómo cambia la predicción. El explorador funciona sin instalar Python y sin conexión a internet.

La entrega preparada para llevar a clase está disponible como `Entrega_Final_Prendas.zip`. [Descargar el ZIP de la entrega](https://github.com/Ye-530/clasificacion-prendas-cnn/releases/latest/download/Entrega_Final_Prendas.zip)

Para la exposición, compara los casos **4** y **40**. Ambos tienen la etiqueta real *Camisa* y la red les asigna categorías distintas. [Guía de exposición](Guia_de_exposicion.pdf)

## Ejecutar el notebook

Desde la carpeta del proyecto, con Python 3.11 y un entorno virtual activo, ejecuta estos comandos.

```console
python -m pip install -r requirements.txt
python -m jupyterlab Clasificacion_de_prendas.ipynb
```

En Jupyter puedes elegir **Ejecutar todo** para entrenar y evaluar las dos configuraciones. Para usar el modelo guardado, ejecuta las celdas **DEMO A, B, C y D** en orden. Después usa **E** para clasificar una prenda o **F** para abrir el explorador dentro del notebook. Los datos están en `datos/` y los pesos entrenados en `modelo_prendas.pt`. [Notebook del proyecto](Clasificacion_de_prendas.ipynb)

## Datos y fuentes

Las imágenes y etiquetas proceden de Fashion-MNIST. El notebook identifica el laboratorio del curso del que se adaptó la arquitectura y explica las modificaciones. [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) · [Licencia del conjunto de datos](datos/LICENSE-Fashion-MNIST.txt)

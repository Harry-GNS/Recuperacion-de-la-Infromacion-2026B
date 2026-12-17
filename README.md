# Recuperación de la Información 2026-B

Repositorio de trabajo para la materia de Recuperación de la Información durante el semestre 2026-B.

Aquí se almacenan apuntes, tareas, notebooks, datasets y material adicional relacionado con la asignatura.

## Contenido actual

### Revisión de Machine Learning

El notebook [Notebooks/01_revml.ipynb](Notebooks/01_revml.ipynb) contiene una revisión práctica de fundamentos de Machine Learning utilizando el dataset Iris. El primer módulo incluye:

- Descripción de las instancias y características.
- Exploración de las clases del dataset.
- Tabla con ejemplos de flores.
- Gráfico de distribución de clases.
- Predicción inicial e interpretación de resultados.

## Estructura de carpetas

```text
.
├── Notebooks/
│   └── 01_revml.ipynb
├── data/
├── slides/
├── .gitignore
├── LICENSE
└── README.md
```

## Descripción de carpetas

- `Notebooks/`: cuadernos de trabajo, análisis, ejercicios y experimentos.
- `data/`: datasets, archivos auxiliares y recursos de entrada.
- `slides/`: diapositivas y materiales visuales de la clase.

## Ejecución de los notebooks

1. Instala Python 3 y Jupyter.
2. Instala las dependencias necesarias:

   ```bash
   pip install jupyter pandas matplotlib scikit-learn
   ```

3. Abre el notebook desde VS Code o Jupyter:

   ```bash
   jupyter notebook Notebooks/01_revml.ipynb
   ```

4. Selecciona un kernel de Python y ejecuta las celdas en orden.

## Proyecto Web Scraping

La implementación de los módulos M1-M8 se encuentra en `src/`.

```bash
pip install -r requirements.txt
pytest -q
python -m src.main crawl
```

El comando `crawl` obtiene el catálogo y las fichas, genera `data/urls.csv`,
descarga HTML en `data/raw/books/`, extrae `data/processed/books_classical.csv`
y crea una muestra reproducible de 50 fichas.

Para recuperación, cree `data/queries.csv` y
`data/gold_standard/qrels_50.csv`, luego:

```bash
python -m src.main retrieve
```

## Objetivo

El objetivo es mantener organizada la información de la asignatura para facilitar el estudio, la revisión de contenidos y la entrega de trabajos.

## Licencia

Este proyecto está disponible bajo la licencia [MIT](LICENSE).

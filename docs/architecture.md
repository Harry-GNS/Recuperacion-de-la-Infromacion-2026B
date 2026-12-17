# Arquitectura

El proyecto usa `Books to Scrape` como única fuente. Los módulos son secuenciales:
crawler -> downloader -> extractores -> validación/corpus -> recuperación -> evaluación.

## Comunicación

- `urls.csv`: `doc_id`, `source_url`, `catalogue_url`, `discovered_at`.
- HTML local: `data/raw/books/<doc_id>.html`.
- `crawl_log.csv`: estado, HTTP, latencia, bytes, SHA-256 y errores.
- CSV clásico y LLM: diez atributos literales más identificación y procedencia.
- Corpus: archivos `A.csv`, `B.csv` y `C.csv` con `doc_id,text`.

## Acceso

Se usa un User-Agent identificativo y una pausa secuencial de al menos un segundo.
No se descargan imágenes ni se recorren enlaces externos.

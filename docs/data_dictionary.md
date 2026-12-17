# Diccionario de datos

| Campo | Tipo | Significado |
|---|---|---|
| doc_id | string | Identificador estable derivado de la URL normalizada |
| book_id | string | UPC de la ficha |
| title | string | Título completo |
| category | string | Categoría específica |
| description | string o null | Descripción literal |
| price | decimal o null | Precio con impuestos |
| currency | string o null | Código ISO; `GBP` |
| rating | entero 1-5 o null | Valoración de estrellas |
| available_stock | entero no negativo o null | Unidades disponibles |
| number_of_reviews | entero no negativo o null | Cantidad de reseñas |
| image_url | URL absoluta o null | Portada sin descargar |
| source_url | URL | URL original del manifiesto |
| scraped_at | ISO-8601 UTC | Momento de procesamiento |

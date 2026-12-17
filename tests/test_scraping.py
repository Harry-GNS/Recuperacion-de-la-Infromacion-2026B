from pathlib import Path
import tempfile

from src.classical_scraper import extract_product


HTML = b"""
<html><head><title>Fixture</title></head><body>
<ul class="breadcrumb"><li><a>Home</a></li><li><a>Books</a></li><li><a>Fiction</a></li></ul>
<div class="product_main"><h1>A &amp; B: A Long Unicode Title -- </h1>
<p class="star-rating Three"></p>
</div>
<div id="product_description"></div><p>A literal description with Unicode: novela.</p>
<table class="table">
<tr><th>UPC</th><td>abc123</td></tr>
<tr><th>Price (incl. tax)</th><td>&#163;19.50</td></tr>
<tr><th>Availability</th><td>In stock (7 available)</td></tr>
<tr><th>Number of reviews</th><td>0</td></tr>
</table>
<div class="carousel-inner"><img src="../../media/cache/cover.jpg"></div>
</body></html>
"""


def test_classical_extraction():
    row = extract_product(HTML, "https://books.toscrape.com/catalogue/example_1/index.html", "doc")
    assert row["doc_id"] == "doc"
    assert row["book_id"] == "abc123"
    assert row["title"] == "A & B: A Long Unicode Title --"
    assert row["category"] == "Fiction"
    assert row["description"] == "A literal description with Unicode: novela."
    assert row["price"] == 19.5
    assert row["currency"] == "GBP"
    assert row["rating"] == 3
    assert row["available_stock"] == 7
    assert row["number_of_reviews"] == 0

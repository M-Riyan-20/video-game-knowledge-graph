# Video Game Sales Knowledge Graph

**Student:** Muhammad Riyan
**Roll No:** 20
**Course:** Knowledge Based Systems

Knowledge graph built from the Kaggle dataset **Video Game Sales** (`vgsales.csv`).
Dataset: https://www.kaggle.com/datasets/gregorut/videogamesales

## Tools
Python, pandas, rdflib, networkx, pyvis, Protege

## Ontology
- Classes: Game, Platform, Genre, Publisher
- Object properties: onPlatform, hasGenre, publishedBy
- Data properties: releaseYear, globalSales, naSales, euSales, jpSales

## SPARQL queries
1. Top 5 best-selling games
2. Top 5 publishers by number of games
3. Number of games per genre
4. Games on the PS4 platform
5. Games released after 2015

## Repository structure
- `kg_games.py`: full code
- `output/games_kg.ttl`: knowledge graph (Turtle)
- `output/games_kg.owl`: knowledge graph (OWL/RDF-XML, opens in Protege)
- `output/games_kg.html`: interactive graph visualization (open in a browser)
- `requirements.txt`: Python libraries

## How to run
1. Download `vgsales.csv` from Kaggle.
2. `pip install -r requirements.txt`
3. Change the CSV path in `kg_games.py`, then run `python kg_games.py`.

## Author
Muhammed Riyan 
The University of Agriculture Peshawa


import re, glob
import pandas as pd
import networkx as nx
from pyvis.network import Network
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, XSD

# ---------- 1. LOAD DATA ----------
path = glob.glob("/kaggle/input/**/vgsales.csv", recursive=True)[0]
df = pd.read_csv(path).dropna(subset=["Year", "Publisher"])
df["Year"] = df["Year"].astype(int)
OUT = "/kaggle/working/video-game-knowledge-graph/output/"

# ---------- 2. GRAPH ----------
EX = Namespace("http://example.org/games#")
g = Graph()
g.bind("ex", EX)
g.bind("owl", OWL)

def uri(text):
    return EX[re.sub(r"[^A-Za-z0-9]+", "_", str(text).strip()).strip("_")]

# ---------- 3. ONTOLOGY ----------
for c in ["Game", "Platform", "Genre", "Publisher"]:
    g.add((EX[c], RDF.type, OWL.Class))

props = {
    "onPlatform": ("Game", "Platform"),
    "hasGenre": ("Game", "Genre"),
    "publishedBy": ("Game", "Publisher"),
}
for p, (d, r) in props.items():
    g.add((EX[p], RDF.type, OWL.ObjectProperty))
    g.add((EX[p], RDFS.domain, EX[d]))
    g.add((EX[p], RDFS.range, EX[r]))

for p in ["releaseYear", "globalSales", "naSales", "euSales", "jpSales"]:
    g.add((EX[p], RDF.type, OWL.DatatypeProperty))

# ---------- 4. POPULATE ----------
for _, row in df.iterrows():
    game = uri(row["Name"] + "_" + str(row["Rank"]))
    g.add((game, RDF.type, EX.Game))
    g.add((game, RDFS.label, Literal(row["Name"])))
    g.add((game, EX.releaseYear, Literal(int(row["Year"]), datatype=XSD.integer)))
    g.add((game, EX.globalSales, Literal(float(row["Global_Sales"]), datatype=XSD.double)))
    g.add((game, EX.naSales, Literal(float(row["NA_Sales"]), datatype=XSD.double)))
    g.add((game, EX.euSales, Literal(float(row["EU_Sales"]), datatype=XSD.double)))
    g.add((game, EX.jpSales, Literal(float(row["JP_Sales"]), datatype=XSD.double)))

    for cls, col, prop in [(EX.Platform, "Platform", EX.onPlatform),
                           (EX.Genre, "Genre", EX.hasGenre),
                           (EX.Publisher, "Publisher", EX.publishedBy)]:
        node = uri(col + "_" + str(row[col]))
        g.add((node, RDF.type, cls))
        g.add((node, RDFS.label, Literal(str(row[col]))))
        g.add((game, prop, node))

print("Total triples:", len(g))

# ---------- 5. SAVE ----------
g.serialize(OUT + "games_kg.ttl", format="turtle")
g.serialize(OUT + "games_kg.owl", format="xml")
print("Saved games_kg.ttl and games_kg.owl")

# ---------- 6. SPARQL ----------
prefix = "PREFIX ex: <http://example.org/games#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> "

print("")
print("Q1: Top 5 best-selling games (millions)")
q1 = prefix + """
SELECT ?name ?sales WHERE {
  ?g a ex:Game . ?g rdfs:label ?name . ?g ex:globalSales ?sales .
} ORDER BY DESC(?sales) LIMIT 5"""
for r in g.query(q1):
    print(r.name, "-", r.sales)

print("")
print("Q2: Top 5 publishers by number of games")
q2 = prefix + """
SELECT ?pub (COUNT(?g) AS ?total) WHERE {
  ?g ex:publishedBy ?p . ?p rdfs:label ?pub .
} GROUP BY ?pub ORDER BY DESC(?total) LIMIT 5"""
for r in g.query(q2):
    print(r.pub, "-", r.total)

print("")
print("Q3: Number of games per genre")
q3 = prefix + """
SELECT ?genre (COUNT(?g) AS ?total) WHERE {
  ?g ex:hasGenre ?ge . ?ge rdfs:label ?genre .
} GROUP BY ?genre ORDER BY DESC(?total)"""
for r in g.query(q3):
    print(r.genre, "-", r.total)

print("")
print("Q4: Games on the PS4 platform (10)")
q4 = prefix + """
SELECT ?name WHERE {
  ?g ex:onPlatform ?p . ?p rdfs:label "PS4" . ?g rdfs:label ?name .
} LIMIT 10"""
for r in g.query(q4):
    print(r.name)

print("")
print("Q5: Games released after 2015")
q5 = prefix + """
SELECT ?name ?year WHERE {
  ?g a ex:Game . ?g rdfs:label ?name . ?g ex:releaseYear ?year .
  FILTER (?year > 2015)
} ORDER BY DESC(?year) LIMIT 10"""
for r in g.query(q5):
    print(r.name, "-", r.year)

# ---------- 7. VISUALIZE (top 40 games by sales) ----------
G = nx.DiGraph()
for _, row in df.nlargest(40, "Global_Sales").iterrows():
    t = row["Name"]
    G.add_node(t, color="#e50914")
    G.add_node(row["Platform"], color="#1f77b4"); G.add_edge(t, row["Platform"], label="onPlatform")
    G.add_node(row["Genre"], color="#ff7f0e"); G.add_edge(t, row["Genre"], label="hasGenre")
    G.add_node(row["Publisher"], color="#2ca02c"); G.add_edge(t, row["Publisher"], label="publishedBy")

net = Network(height="800px", width="100%", directed=True, notebook=False)
net.from_nx(G)
net.write_html(OUT + "games_kg.html")
print("")
print("Saved games_kg.html")

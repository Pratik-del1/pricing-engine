
import pandas as pd
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

client = chromadb.Client()
collection = client.get_or_create_collection(
    name="materials",
    embedding_function=SentenceTransformerEmbeddingFunction(model_name="BAAI/bge-small-en")
)

def ingest_materials_from_csv(csv_path):
    df = pd.read_csv(csv_path)
    df["text"] = df["material_name"] + " " + df["description"]
    documents = df["text"].tolist()
    metadatas = df.drop(columns=["material_name", "description", "text"]).to_dict(orient="records")
    ids = [str(i) for i in range(len(df))]
    collection.add(documents=documents, metadatas=metadatas, ids=ids)
    return {"status": "ingested", "count": len(documents)}

def semantic_material_search(query, region=None, unit=None, quality_score=None, top_k=5):
    filters = {}
    if region: filters["region"] = region
    if unit: filters["unit"] = unit
    if quality_score: filters["quality_score"] = quality_score

    results = collection.query(query_texts=[query], n_results=top_k, where=filters)
    docs = []
    for doc, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
        score = round(1 - dist, 2)
        confidence = "HIGH" if score > 0.85 else "MEDIUM" if score > 0.70 else "LOW"
        docs.append({
            "material_name": meta.get("material_name", ""),
            "description": doc,
            "unit_price": meta.get("unit_price"),
            "unit": meta.get("unit"),
            "region": meta.get("region"),
            "similarity_score": score,
            "confidence_tier": confidence,
            "updated_at": meta.get("updated_at"),
            "source": meta.get("source")
        })
    return docs

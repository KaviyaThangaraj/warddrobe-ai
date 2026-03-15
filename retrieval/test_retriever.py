from retrieval.retriever import search_wardrobe

# Test 1 — festive query
print("Query: Diwali festive outfit")
results = search_wardrobe("Diwali festive outfit", top_k=5)
for item in results:
    print(f"  → {item['item_name']}")
    print(f"     Similarity: {item['similarity']}")
    print(f"     Fit Score:  {item['fit_score']}")
    print(f"     Occasion:   {item['occasion']}")
    print()

# Test 2 — casual query
print("Query: something casual for summer")
results = search_wardrobe("something casual for summer", top_k=5)
for item in results:
    print(f"  → {item['item_name']}")
    print(f"     Similarity: {item['similarity']}")
    print()
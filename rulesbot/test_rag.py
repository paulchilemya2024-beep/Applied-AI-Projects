from retriever import retrieve
from generator import generate_response


def print_chunks(chunks, limit=3):
    if not chunks:
        print("No chunks retrieved.")
        return
    print(f"\nTop {min(limit, len(chunks))} retrieved chunks:")
    for i, chunk in enumerate(chunks[:limit], start=1):
        print(f"\nChunk {i}")
        print(f"Game: {chunk.get('game')} | Distance: {chunk.get('distance')}")
        text = chunk.get('text', '')
        print(text[:400].replace('\n', ' '))


def main():
    print("RulesBot RAG pipeline test")
    print("Type a question to test retrieval and generation. Press Enter on an empty line to exit.")

    while True:
        query = input("\nQuestion: ").strip()
        if not query:
            print("Exiting.")
            break

        print("\nRetrieving relevant chunks...")
        chunks = retrieve(query)
        print(f"Retrieved {len(chunks)} chunk(s).")
        print_chunks(chunks)

        print("\nGenerating response...")
        response = generate_response(query, chunks)
        print("\n=== Response ===")
        print(response)


if __name__ == "__main__":
    main()

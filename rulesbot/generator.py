from groq import Groq
from config import GROQ_API_KEY, LLM_MODEL

_client = Groq(api_key=GROQ_API_KEY)


def call_llm(prompt):
    response = _client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "user", "content": prompt},
        ],
        max_completion_tokens=512,
        temperature=0.0,
    )
    if not response.choices:
        raise RuntimeError("LLM returned no completion choices")
    return response.choices[0].message.content.strip()


def generate_response(query, retrieved_chunks):
    """
    Generate a grounded answer from retrieved rule chunks.

    TODO — Milestone 3:

    `retrieved_chunks` is the list returned by retrieve(). Each item is a dict:
      - "text"     : the chunk text
      - "game"     : the game name
      - "distance" : similarity score (you can use this to filter weak matches)

    Before writing code, talk through these with your group:
      - How will you format the chunks into a context block for the prompt?
      - What instructions will stop the model from answering beyond what the
        rules say? (Grounding is the whole point — a confident wrong answer
        is worse than an honest "I don't know.")
      - How will you surface which game each answer comes from?

    Your response should:
      1. Answer using only the retrieved context — not the model's general knowledge
      2. Make clear which game the answer comes from
      3. Say so clearly when the answer isn't in the loaded rules

    Return the response as a plain string.
    """
    if not retrieved_chunks:
        return (
            "I couldn't find anything relevant in the loaded rule books. "
            "Try rephrasing your question — or check that your ingestion pipeline is working."
        )
        
    strong_chunks = [c for c in retrieved_chunks if c['distance'] <0.50]
    if not strong_chunks:
      return (
        "I found some rule text, but none of it was strongly related to your question. "
          "Try rephrasing your query."
      )
      
    context_lines = []
    for c in strong_chunks:
      context_lines.append(f"[{c['game']}] {c['text']}")
    context_blocks ="\n\n".join(context_lines)
    grounding_instruction = """
    Answer the user's question using ONLY the rule text provided in the context below.
    Do not rely on any outside knowledge, assumptions, or information from your training
    data. Treat the provided context as the complete and authoritative rule source.

    If the context does not contain enough information to answer the question, say so
    explicitly. Do not guess, infer missing rules, or invent details about any game.
    """

    citation_instruction = """
    At the end of your answer, list the game or games whose rule text you used,
    in this exact format: [Source: <Game Name>].

    Only cite games whose chunks you actually used when forming your answer.
    Do not cite a game if its rule text was not relevant to your response.
    """
    
    fallback_instruction = """
    If the context does not contain the information needed to answer the question,
    respond with: "I don't have information about that in the rulebooks I have access to.
    You may want to check the official rulebook for the specific game you're asking about."
    """
    
    prompt = f"""
      ### SYSTEM ###
      {grounding_instruction}

      {citation_instruction}

      {fallback_instruction}

      ### CONTEXT ###
      {context_blocks}

      ### QUESTION ###
      {query}

      ### ANSWER ###
      """
      
    response = call_llm(prompt)
      
    return response.strip()
        
          
    

    # Your implementation here.
    return "⚙️ Response generation not yet implemented. Complete Milestone 3 to activate answers."

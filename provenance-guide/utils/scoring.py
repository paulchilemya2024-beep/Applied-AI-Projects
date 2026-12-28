def calculate_with_confidence(llmScore,styleScore):
    #LLM GETS 60% WEIGHT WHILE STYLE SCORE=40%
    combined = (llmScore*0.6)+(styleScore*0.4)
    return round(combined,2)
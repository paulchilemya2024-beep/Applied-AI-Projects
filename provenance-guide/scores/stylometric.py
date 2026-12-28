
def classify_with_stylometric(text):
    #This function measures statistical properties
    #to measure AI writing pattern
    #returns a score between 0 and 1

    sentences = [s.strip() for s in text.replace("!",".").replace("?",".").split(".") if s.strip()]
    words = text.split()
    if len(sentences) <2 or len(words) <10:
        return 0.5
    #Not enough text to analyse reliably
    # return uncertain score

    #AI text tends to have very similar sentence length\
    #   Human text varies more naturally

    sentence_lengths = [len(s.split()) for s in sentences ] 

    avg_length = sum(sentence_lengths)/len(sentence_lengths)

    variance =sum((l-avg_length)**2 for l in sentence_lengths)/len(sentence_lengths)
    #calculate how much lengths differ from average
    #high_variance = more human like
    #low variance = more AI like

    variance_score = 1 - min(variance / 50, 1.0)
# FLIP it because high variance = human (low AI score)

    # Vocabulary Diversity
    unique_words = set(word.lower() for word in words)
    #set removes duplicates
    ttr = len(unique_words) / len(words)
    # high TTR = diverse vocabulary = more human
    # low TTR = repetitive vocabulary = more AI
    ttr_score = 1 - ttr
    # FLIP it because high TTR = human (low AI score)

     # AI text tends to use less varied punctuation
    punctuation_marks = sum(1 for char in text if char in '!?;:,—-')
    punctuation_density = punctuation_marks / len(words)
    # how many punctuation marks per word
    punctuation_score = 1 - min(punctuation_density / 0.3, 1.0)
    # FLIP it because more punctuation = more human
    style_score = (variance_score + ttr_score + punctuation_score) / 3
    
    return max(0.0, min(1.0, style_score))


     
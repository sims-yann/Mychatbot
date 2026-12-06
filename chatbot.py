"""Part II question retrieval and sentence-based response generation."""

import math
import os
import re

from corpus_analysis import file_content, inverse_document_frequency, tf_idf_matrix


# The speeches are in French, while project examples may use English topic terms.
QUESTION_TRANSLATIONS = {
    "climate": ("climat",),
    "climates": ("climat",),
    "ecology": ("écologie",),
    "ecological": ("écologique",),
    "environment": ("environnement",),
    "environmental": ("environnemental",),
}


def tokenize_text(text):
    """Apply the same lowercasing and punctuation handling as corpus cleaning."""
    return re.sub(r"[^\w\s]", " ", text.lower()).split()


def question_words_in_corpus(question, vocabulary):
    """Return question terms present in the corpus, translating known topics."""
    matches = []
    for word in tokenize_text(question):
        if word in vocabulary:
            matches.append(word)
            continue
        for translated_word in QUESTION_TRANSLATIONS.get(word, ()):
            if translated_word in vocabulary:
                matches.append(translated_word)
    return matches


def question_tfidf_vector(question, vocabulary, idf):
    """Build a fixed-length question vector using the corpus vocabulary order."""
    vocabulary_set = set(vocabulary)
    question_counts = {}
    for word in question_words_in_corpus(question, vocabulary_set):
        question_counts[word] = question_counts.get(word, 0) + 1
    return [question_counts.get(word, 0) * idf[word] for word in vocabulary]


def dot_product(vector_a, vector_b):
    if len(vector_a) != len(vector_b):
        raise ValueError("Dot product requires vectors of equal length.")
    return sum(a * b for a, b in zip(vector_a, vector_b))


def vector_norm(vector):
    return math.sqrt(sum(value * value for value in vector))


def cosine_similarity(vector_a, vector_b):
    norm_a = vector_norm(vector_a)
    norm_b = vector_norm(vector_b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot_product(vector_a, vector_b) / (norm_a * norm_b)


def document_vectors(tf_idf, vocabulary, filenames):
    """Transpose the Part I word-by-file matrix into one vector per file."""
    return {
        filename: [tf_idf[word][index] for word in vocabulary]
        for index, filename in enumerate(filenames)
    }


def most_relevant_documents(tf_idf, question_vector, vocabulary, filenames):
    """Return filenames tied for the highest cosine similarity and that score."""
    vectors = document_vectors(tf_idf, vocabulary, filenames)
    similarities = {
        filename: cosine_similarity(vectors[filename], question_vector)
        for filename in filenames
    }
    if not similarities:
        return [], 0.0
    highest = max(similarities.values())
    return [name for name in filenames if similarities[name] == highest], highest


def highest_question_words(question_vector, vocabulary):
    """Return all words tied for the highest positive question TF-IDF."""
    if not question_vector or max(question_vector) <= 0:
        return []
    highest = max(question_vector)
    return [
        word for word, score in zip(vocabulary, question_vector)
        if score == highest
    ]


def source_filename(cleaned_filename):
    """Map a cleaned corpus filename back to its original speech filename."""
    project_directory = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(
        project_directory, "speeches", os.path.basename(cleaned_filename)
    )
    return candidate if os.path.isfile(candidate) else None


def sentence_containing_word(filename, target_word):
    """Return the first original sentence containing the exact target token."""
    if not filename or not target_word:
        return None
    text = file_content(filename)
    for sentence in re.split(r"(?<=\.)\s+", text):
        if target_word in tokenize_text(sentence):
            return sentence.strip()
    return None


QUESTION_STARTERS = {
    "how": "Apres avoir analysé le texte, ",
    "why": "Parce que, ",
    "can you": "Oui bien sûr! ",
}


def refine_response(question, sentence):
    """Capitalize and punctuate the extracted sentence with an optional opener."""
    sentence = sentence.strip()
    if not sentence:
        return "I could not find a sentence to answer that question."
    sentence = sentence[0].upper() + sentence[1:]
    if sentence[-1] not in ".!?":
        sentence += "."

    question_start = question.strip().lower()
    for starter, template in QUESTION_STARTERS.items():
        if question_start.startswith(starter):
            return template + sentence
    return sentence


def answer_question(question, filenames):
    """Retrieve and return a sentence from the most relevant source speech."""
    tf_idf = tf_idf_matrix(filenames)
    if not tf_idf:
        return "The corpus is empty, so I cannot answer that question."

    vocabulary = sorted(tf_idf)
    idf = inverse_document_frequency(filenames)
    question_words = question_words_in_corpus(question, set(vocabulary))
    if not question_words:
        return "I could not find any question words in the speech corpus."

    question_vector = question_tfidf_vector(question, vocabulary, idf)
    key_words = highest_question_words(question_vector, vocabulary)
    if not key_words:
        return "The matching words are common across the corpus, so I could not find a distinctive answer."

    relevant_files, similarity = most_relevant_documents(
        tf_idf, question_vector, vocabulary, filenames
    )
    if not relevant_files or similarity <= 0:
        return "I could not find a speech relevant to those question words."

    # Check tied speeches and tied top words in stable order.
    for relevant_file in relevant_files:
        original_file = source_filename(relevant_file)
        for key_word in key_words:
            sentence = sentence_containing_word(original_file, key_word)
            if sentence is not None:
                return refine_response(question, sentence)
    return "I found a relevant speech, but could not locate the key word in its text."


def chatbot_mode(filenames):
    print("\n===== Chatbot Mode =====")
    print("Ask a question about the speeches. Enter 'back' to return to the main menu.")
    while True:
        question = input("Question: ").strip()
        if question.lower() in {"back", "0", "quit", "exit"}:
            break
        if not question:
            print("Please enter a question.")
            continue
        print("Answer:", answer_question(question, filenames))

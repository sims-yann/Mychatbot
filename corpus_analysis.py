"""Corpus loading, preprocessing, TF-IDF, and Part I analyses."""

import math
import os
import re


def list_of_files(directory, extension):
    """Return sorted filenames in a directory that match an extension."""
    return [
        filename for filename in sorted(os.listdir(directory))
        if filename.endswith(extension)
    ]


def file_content(filename):
    with open(filename, "r", encoding="utf-8") as source:
        return "\n".join(source.read().splitlines())


def save(filename, text):
    directory = os.path.dirname(filename)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(filename, "w", encoding="utf-8") as destination:
        destination.write(text)


def clean_file_content(filenames):
    """Create lowercase, punctuation-separated copies in ./cleaned."""
    for filename in filenames:
        content = file_content(os.path.join("./speeches", filename))
        cleaned_content = re.sub(r"[^\w\s]", " ", content.lower())
        save(os.path.join("./cleaned", filename), cleaned_content)


def term_frequency(filename):
    """Count each token in one cleaned speech."""
    term_freq = {}
    words = file_content(os.path.join("./cleaned", filename)).split()
    for word in words:
        term_freq[word] = term_freq.get(word, 0) + 1
    return term_freq


def inverse_document_frequency(filenames):
    """Calculate base-10 IDF for every word across the cleaned speeches."""
    document_frequency = {}
    total_documents = len(filenames)
    for filename in filenames:
        words = set(file_content(os.path.join("./cleaned", filename)).split())
        for word in words:
            document_frequency[word] = document_frequency.get(word, 0) + 1

    return {
        word: math.log(total_documents / count, 10)
        for word, count in document_frequency.items()
    }


def tf_idf_matrix(filenames):
    """Return a word-by-file matrix of TF x IDF scores."""
    idf = inverse_document_frequency(filenames)
    frequencies = {filename: term_frequency(filename) for filename in filenames}
    return {
        word: [frequencies[filename].get(word, 0) * score for filename in filenames]
        for word, score in idf.items()
    }


def president_name(filename):
    name = re.sub(r"^Nomination_", "", filename)
    return re.sub(r"\d*\.txt$", "", name)


def president_names(filenames):
    """Return the distinct president names represented by speech filenames."""
    return list(dict.fromkeys(president_name(filename) for filename in filenames))


def least_important_words(filenames):
    matrix = tf_idf_matrix(filenames)
    return [
        word for word, scores in matrix.items()
        if all(score == 0 for score in scores)
    ]


def highest_tf_idf_words(filenames):
    matrix = tf_idf_matrix(filenames)
    if not matrix:
        return 0, []
    highest = max(score for scores in matrix.values() for score in scores)
    entries = [
        (word, filenames[index], score)
        for word, scores in matrix.items()
        for index, score in enumerate(scores)
        if score == highest
    ]
    return highest, entries


FRENCH_STOP_WORDS = {
    "a", "au", "aux", "avec", "ce", "ces", "dans", "de", "des", "du",
    "elle", "elles", "en", "et", "eux", "il", "ils", "je", "la", "le",
    "les", "leur", "leurs", "lui", "ma", "mais", "me", "mes", "mon",
    "ne", "nos", "notre", "nous", "on", "ou", "par", "pas", "pour",
    "qu", "que", "qui", "sa", "se", "ses", "son", "sur", "ta", "te",
    "tes", "toi", "ton", "tu", "un", "une", "vos", "votre", "vous",
    "cette", "comme", "est", "sont", "fait", "faire", "plus", "tous",
    "tout", "y", "d", "l", "n", "j",
}


def chirac_top_words(filenames):
    chirac_files = [
        filename for filename in filenames
        if president_name(filename) == "Chirac"
    ]
    combined = {}
    for filename in chirac_files:
        for word, count in term_frequency(filename).items():
            if word not in FRENCH_STOP_WORDS and len(word) > 1:
                combined[word] = combined.get(word, 0) + count
    if not combined:
        return []
    highest = max(combined.values())
    return [
        (word, count) for word, count in combined.items()
        if count == highest
    ]


def nation_counts(filenames):
    counts = {}
    for filename in filenames:
        president = president_name(filename)
        words = file_content(os.path.join("./cleaned", filename)).split()
        count = words.count("nation")
        if count:
            counts[president] = counts.get(president, 0) + count
    return counts


def climate_ecology_presidents(filenames):
    results = {}
    for filename in filenames:
        president = president_name(filename)
        words = file_content(os.path.join("./cleaned", filename)).split()
        has_climate = any(word.startswith("climat") for word in words)
        has_ecology = any(word.startswith("ecolog") for word in words)
        if has_climate or has_ecology:
            categories = []
            if has_climate:
                categories.append("Climate")
            if has_ecology:
                categories.append("Ecology")
            results[president] = " and ".join(categories)
    return results


def display_tf_idf_matrix(filenames):
    matrix = tf_idf_matrix(filenames)
    if not matrix or not filenames:
        print("The corpus is empty.")
        return

    word_width = max(len("Word"), *(len(word) for word in matrix))
    file_width = max(len("File"), *(len(filename) for filename in filenames))
    print("Word".ljust(word_width), end=" ")
    for filename in filenames:
        print(president_name(filename).rjust(file_width), end=" ")
    print()
    print("-" * (word_width + 1 + (file_width + 1) * len(filenames)))

    for word, row in matrix.items():
        print(word.ljust(word_width), end=" ")
        for score in row:
            print(f"{score:.3f}".rjust(file_width), end=" ")
        print()

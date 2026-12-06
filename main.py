import os
import re
import math

# Key = president name without spaces/apostrophes, in lowercase (see normalize_name)
FIRST_NAMES = {
    "chirac": "Jacques",
    "giscarddestaing": "Valéry",
    "hollande": "François",
    "macron": "Emmanuel",
    "mitterrand": "François",
    "sarkozy": "Nicolas",
}

# A few very common words kept out of the "most used word" ranking of feature 3
# (on top of the words whose TF-IDF is 0 everywhere). Adjust if needed.
EXTRA_STOP_WORDS = {
    "à", "d", "s", "c", "n", "m", "t", "elle", "elles", "ils", "un", "ses", "sa",
    "nos", "notre", "nous", "vous", "leur", "leurs", "comme", "aussi", "plus",
    "tout", "tous", "cette", "ces", "sont", "être", "avec", "pas", "ont", "sur",
    "au", "ne", "on", "y", "doit", "peut", "sera", "ma", "mon", "mes", "ou",
}

# Question opening -> beginning of the answer (longest opening is tried first)
QUESTION_STARTERS = {
    "comment": "Après analyse du texte, ",
    "pourquoi": "Parce que ",
    "peux-tu": "Oui, bien sûr ! ",
    "pouvez-vous": "Oui, bien sûr ! ",
    "est-ce que": "Oui, d'après le texte, ",
    "how": "After analysing the text, ",
    "why": "Because ",
    "can you": "Yes, of course! ",
}


def list_of_files(directory, extension):
    """Return the names of the files of `directory` ending with `extension`."""
    files_names = []
    for filename in os.listdir(directory):
        if filename.endswith(extension):
            files_names.append(filename)
    return files_names

# Call the function
SPEECHES_DIR = "./speeches"
CLEANED_DIR = "./cleaned"
files_names = list_of_files(SPEECHES_DIR, "txt")

# Extract president names from filenames
def president_names(files):
    president = []
    for name in files:
        match = re.search(r'_([A-Za-z]+)\d*\.txt$', name)
        if match:
            president.append(match.group(1))
    # removing duplicates
    president = list(dict.fromkeys(president))
    return president

president = president_names(files_names)


def file_content(filename):
    with open(filename, "r", encoding="utf-8") as f:
        content = f.read().splitlines()
    normal_content = "\n".join(content)
    return normal_content

def read_file(path):
    """Read a whole text file (utf-8, with a latin-1 fallback)."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            return file.read()
    except UnicodeDecodeError:
        with open(path, "r", encoding="latin-1") as file:
            return file.read()

def write_file(path, content):
    """Write `content` in a text file (utf-8)."""
    with open(path, "w", encoding="utf-8") as file:
        file.write(content)

def normalize_name(name):
    """Lowercase and keep only letters: "Giscard d'Estaing" -> 'giscarddestaing'."""
    result = ""
    for char in name.lower():
        if char.isalpha():
            result += char
    return result

def get_first_name(president):
    """Return the first name associated with a president."""
    return FIRST_NAMES.get(normalize_name(president), "Unknown")

def unique_presidents(files_names):
    """List of president names extracted from the file names, without duplicates."""
    presidents = []
    for filename in files_names:
        name = president_names(filename)
        if name not in presidents:
            presidents.append(name)
    return presidents

def display_presidents(files_names):
    """Print the presidents (first name + name) once each."""
    for name in unique_presidents(files_names):
        print(" -", get_first_name(name), name)

def save(filename, text):
    directory = os.path.dirname(filename)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(text)

def clean_file_content(filenames):
    for file in filenames:
        content = file_content("./speeches/"+file)
        # Convert to lowercase
        cleaned_content = content.lower()
        # Replace punctuation and special characters with space
        cleaned_content = re.sub(r'[^\w\s]', ' ', cleaned_content)
        save(CLEANED_DIR+file, cleaned_content)

clean_file_content(files_names)


print(files_names)
print(president)



# PART I - Text cleaning

def lowercase_files():
    """Copy every speech in CLEANED_DIR, converted to lowercase."""
    if not os.path.exists(CLEANED_DIR):
        os.makedirs(CLEANED_DIR)
    for filename in list_of_files(SPEECHES_DIR, ".txt"):
        text = read_file(os.path.join(SPEECHES_DIR, filename))
        write_file(os.path.join(CLEANED_DIR, filename), text.lower())


def remove_punctuation(text):
    """Replace every character that is not a letter or a digit by a space.
    Apostrophes and hyphens become spaces too, so "elle-même" -> "elle même"
    and "l'histoire" -> "l histoire" (no words glued together).
    The underscore is kept: it gives exactly the 1,681 words announced in the brief
    ("conseil_constitutionnel" in the Giscard speech stays one word)."""
    result = ""
    for char in text:
        if char.isalpha() or char.isdigit() or char == "_":  # "_" kept inside words
            result += char
        else:
            result += " "
    return " ".join(result.split())  # collapse repeated spaces / newlines

def tokenize(text):
    """Same preprocessing as the corpus: lowercase, no punctuation, list of words."""
    return remove_punctuation(text.lower()).split()



# PART I - TF, IDF, TF-IDF


def count_words(text):
    """TF: dictionary {word: number of occurrences in the text}."""
    counts = {}
    for word in text.split():
        counts[word] = counts.get(word, 0) + 1
    return counts


def compute_idf(directory):
    """IDF of every word of the corpus: log10(N documents / documents containing the word)."""
    files = list_of_files(directory, ".txt")
    total_docs = len(files)
    doc_frequency = {}
    for filename in files:
        words_of_doc = set(read_file(os.path.join(directory, filename)).split())
        for word in words_of_doc:
            doc_frequency[word] = doc_frequency.get(word, 0) + 1
    idf = {}
    for word in doc_frequency:
        idf[word] = math.log10(total_docs / doc_frequency[word])
    return idf


def compute_tfidf_matrix(directory):
    """Return (matrix, words, files, idf).
    matrix: one row per word, one column per file (same order as `words` and `files`)."""
    files = sorted(list_of_files(directory, ".txt"))
    idf = compute_idf(directory)
    words = sorted(idf)
    all_counts = []
    for filename in files:
        all_counts.append(count_words(read_file(os.path.join(directory, filename))))
    matrix = []
    for word in words:
        row = []
        for counts in all_counts:
            row.append(counts.get(word, 0) * idf[word])  # TF x IDF
        matrix.append(row)
    return matrix, words, files, idf

def transpose(matrix):
    """Transpose a matrix (list of rows) without any predefined function."""
    if len(matrix) == 0:
        return []
    result = []
    for j in range(len(matrix[0])):
        new_row = []
        for i in range(len(matrix)):
            new_row.append(matrix[i][j])
        result.append(new_row)
    return result


def build_corpus():
    """Prepare the cleaned files and compute everything the program needs."""
    lowercase_files()
    clean_file_content(files_names)
    matrix, words, files, idf = compute_tfidf_matrix(CLEANED_DIR)
    index = {}
    for i in range(len(words)):
        index[words[i]] = i
    return {
        "matrix": matrix,                    # words x documents
        "docs_matrix": transpose(matrix),    # documents x words (used in Part II)
        "words": words,
        "files": files,
        "idf": idf,
        "index": index,                      # word -> position in the vectors
    }



# PART I - Features


def least_important_words(corpus):
    """Words whose TF-IDF is 0 in every file."""
    result = []
    for i in range(len(corpus["words"])):
        if all(value == 0 for value in corpus["matrix"][i]):
            result.append(corpus["words"][i])
    return result


def highest_tfidf_words(corpus):
    """Return (best score, list of words reaching it)."""
    best = 0
    for row in corpus["matrix"]:
        if max(row) > best:
            best = max(row)
    result = []
    for i in range(len(corpus["words"])):
        if max(corpus["matrix"][i]) == best:
            result.append(corpus["words"][i])
    return best, result


def most_used_by_president(corpus, president, stop_words):
    """Most frequent word(s) in the speeches of `president`, stop words excluded.
    Return (number of occurrences, list of words)."""
    totals = {}
    for filename in corpus["files"]:
        if normalize_name(president_names(filename)) == normalize_name(president):
            counts = count_words(read_file(os.path.join(CLEANED_DIR, filename)))
            for word, number in counts.items():
                if word not in stop_words:
                    totals[word] = totals.get(word, 0) + number
    if len(totals) == 0:
        return 0, []
    best = max(totals.values())
    return best, [word for word in totals if totals[word] == best]


def president_word_counts(corpus, targets, prefix=False):
    """For each president: total number of occurrences of the words in `targets`.
    With prefix=True a token counts if it STARTS with a target ("climat" -> "climatique")."""
    totals = {}
    for filename in corpus["files"]:
        president = president_names(filename)
        tokens = read_file(os.path.join(CLEANED_DIR, filename)).split()
        number = 0
        for token in tokens:
            if prefix:
                found = any(token.startswith(target) for target in targets)
            else:
                found = token in targets
            if found:
                number += 1
        totals[president] = totals.get(president, 0) + number
    return totals


def feature_least_important(corpus):
    words = least_important_words(corpus)
    print(len(words), "unimportant words (TF-IDF = 0 in every file):")
    print(words)


def feature_highest_tfidf(corpus):
    best, words = highest_tfidf_words(corpus)
    print("Highest TF-IDF score:", round(best, 2))
    print("Word(s):", words)


def feature_chirac(corpus):
    stop_words = set(least_important_words(corpus)) | EXTRA_STOP_WORDS
    number, words = most_used_by_president(corpus, "Chirac", stop_words)
    print("Most used word(s) by Chirac (stop words excluded):", words,
          "-", number, "occurrences")


def feature_nation(corpus):
    totals = president_word_counts(corpus, ["nation"])
    mentioned = [name for name in totals if totals[name] > 0]
    print("Presidents who said 'nation':", mentioned)
    if len(mentioned) > 0:
        best = max(totals.values())
        winners = [name for name in totals if totals[name] == best]
        print("Used it the most:", winners, "-", best, "times")


def feature_climate(corpus):
    # prefixes: "climat" also finds "climatique", "écolog" finds "écologie"/"écologique"
    climate = president_word_counts(corpus, ["climat"], prefix=True)
    ecology = president_word_counts(corpus, ["écolog", "ecolog"], prefix=True)
    both, only_climate, only_ecology = [], [], []
    for name in climate:
        if climate[name] > 0 and ecology[name] > 0:
            both.append(name)
        elif climate[name] > 0:
            only_climate.append(name)
        elif ecology[name] > 0:
            only_ecology.append(name)
    print("Climate only:", only_climate)
    print("Ecology only:", only_ecology)
    print("Both:", both)


def part1_menu(corpus):
    """Sub-menu with the Part I features."""
    while True:
        print("\n--- Part I features ---")
        print("1. List of presidents")
        print("2. Least important words")
        print("3. Word(s) with the highest TF-IDF")
        print("4. Most used word(s) by Chirac")
        print("5. Who said 'nation' (and who most)")
        print("6. Who talked about climate / ecology")
        print("0. Back")
        choice = input("Your choice: ").strip()
        if choice == "1":
            display_presidents(corpus["files"])
        elif choice == "2":
            feature_least_important(corpus)
        elif choice == "3":
            feature_highest_tfidf(corpus)
        elif choice == "4":
            feature_chirac(corpus)
        elif choice == "5":
            feature_nation(corpus)
        elif choice == "6":
            feature_climate(corpus)
        elif choice == "0":
            return
        else:
            print("Invalid choice, try again.")


# PART II - Question processing


def question_words_in_corpus(question_tokens, corpus):
    """Words of the question that also exist in the corpus (set intersection)."""
    return set(question_tokens) & set(corpus["words"])


def question_tfidf_vector(question, corpus):
    """TF-IDF vector of the question, same length M as the corpus vocabulary."""
    tokens = tokenize(question)
    vector = [0.0] * len(corpus["words"])
    for word in question_words_in_corpus(tokens, corpus):
        tf = tokens.count(word)  # number of occurrences in the question
        vector[corpus["index"][word]] = tf * corpus["idf"][word]
    return vector


def dot_product(a, b):
    """Dot product of two vectors of the same length."""
    total = 0.0
    for i in range(len(a)):
        total += a[i] * b[i]
    return total


def vector_norm(a):
    """Length of a vector."""
    total = 0.0
    for value in a:
        total += value * value
    return math.sqrt(total)


def cosine_similarity(a, b):
    """Dot product / (norm A x norm B). 0 if one vector is null."""
    norms = vector_norm(a) * vector_norm(b)
    if norms == 0:
        return 0.0
    return dot_product(a, b) / norms


def most_relevant_document(docs_matrix, question_vector, files):
    """Name of the (cleaned) file whose vector is the most similar to the question."""
    best_score = -1.0
    best_file = None
    for i in range(len(files)):
        score = cosine_similarity(question_vector, docs_matrix[i])
        if score > best_score:
            best_score = score
            best_file = files[i]
    return best_file


def original_file_path(cleaned_filename):
    """Path in ./speeches of a file of ./cleaned (same file name)."""
    return os.path.join(SPEECHES_DIR, cleaned_filename)


def highest_tfidf_word_of_question(question_vector, corpus):
    """Word of the question vector with the highest TF-IDF (None if all are 0)."""
    best_value = 0.0
    best_word = None
    for i in range(len(question_vector)):
        if question_vector[i] > best_value:
            best_value = question_vector[i]
            best_word = corpus["words"][i]
    return best_word


def find_sentence(text, word):
    """Sentence (between two full stops) containing the first occurrence of `word`."""
    text = text.lower()
    start = 0
    while True:
        position = text.find(word, start)
        if position == -1:
            return None
        end_of_word = position + len(word)
        before_ok = position == 0 or not text[position - 1].isalnum()
        after_ok = end_of_word >= len(text) or not text[end_of_word].isalnum()
        if before_ok and after_ok:  # whole word, not a piece of another word
            break
        start = position + 1
    sentence_start = text.rfind(".", 0, position) + 1  # 0 if no full stop before
    sentence_end = text.find(".", position)
    if sentence_end == -1:
        sentence_end = len(text)
    return " ".join(text[sentence_start:sentence_end].split())

def refine_answer(question, answer):
    """Add an opening that depends on the question, a capital letter and a full stop."""
    lowered = question.strip().lower()
    opening = ""
    best_length = 0
    for starter in QUESTION_STARTERS:
        if lowered.startswith(starter) and len(starter) > best_length:
            opening = QUESTION_STARTERS[starter]
            best_length = len(starter)
    answer = opening + answer
    answer = answer[0].upper() + answer[1:]
    if answer[-1] not in ".!?":
        answer += "."
    return answer


def generate_answer(question, corpus, verbose=True):
    """Full pipeline: question -> vector -> best document -> sentence -> refined answer."""
    vector = question_tfidf_vector(question, corpus)
    key_word = highest_tfidf_word_of_question(vector, corpus)
    if key_word is None:
        return "Sorry, I could not find any useful word of your question in the speeches."
    document = most_relevant_document(corpus["docs_matrix"], vector, corpus["files"])
    sentence = find_sentence(read_file(original_file_path(document)), key_word)
    if verbose:
        print("[relevant document:", document, "| key word:", key_word, "]")
    if sentence is None:
        return "Sorry, I could not build an answer from " + document + "."
    return refine_answer(question, sentence)


def chatbot_mode(corpus):
    """Ask questions until the user types 'quit'."""
    print("\n--- Chatbot mode (type 'quit' to leave) ---")
    while True:
        question = input("\nYour question: ").strip()
        if question.lower() in ("quit", "q", "exit"):
            return
        if question == "":
            continue
        print("Answer:", generate_answer(question, corpus))



# MAIN PROGRAM


def main():
    print("Preparing the corpus...")
    corpus = build_corpus()
    print(len(corpus["files"]), "documents,", len(corpus["words"]), "distinct words.")
    while True:
        print("\n=== MAIN MENU ===")
        print("1. Part I features")
        print("2. Chatbot mode")
        print("0. Quit")
        choice = input("Your choice: ").strip()
        if choice == "1":
            part1_menu(corpus)
        elif choice == "2":
            chatbot_mode(corpus)
        elif choice == "0":
            print("Bye!")
            break
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()
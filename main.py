import os
import re
import math


def list_of_files(directory, extension):
    files_names = []
    for filename in sorted(os.listdir(directory)):
        if filename.endswith(extension):
            files_names.append(filename)
    return files_names

# Call the function
directory = "./speeches"
files_names = list_of_files(directory, "txt")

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

#president = president_names(files_names)


def file_content(filename):
    with open(filename, "r", encoding="utf-8") as f:
        content = f.read().splitlines()
    normal_content = "\n".join(content)
    return normal_content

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
        save("./cleaned/"+file, cleaned_content)

#clean_file_content(files_names)

#defining a function to calculate term frequency
def term_frequency(filename):
    term_freq = {}
    content = file_content("./cleaned/"+filename)
    words = content.split()
    for word in words:
            if word in term_freq:
                term_freq[word] += 1
            else:
                term_freq[word] = 1
    return term_freq

def inverse_document_frequency(filenames):
    idf = {}
    total_documents = len(filenames)
    for filename in filenames:
        content = file_content("./cleaned/"+filename)
        words = set(content.split())
        for word in words:
            if word in idf:
                idf[word] += 1
            else:
                idf[word] = 1
    for word in idf:
        idf[word] = math.log(total_documents / idf[word], 10)
    return idf

def tf_idf_matrix(filenames):
    idf = inverse_document_frequency(filenames)
    tf_idf_mat = {}
    for word in idf:
        row = []
        for file in filenames:
            term_freq = term_frequency(file)
            tf_idf = term_freq.get(word, 0) * idf[word]
            row.append(tf_idf)
        tf_idf_mat[word] = row
    return tf_idf_mat

def president_name(filename):
    name = re.sub(r'^Nomination_', '', filename)
    name = re.sub(r'\d*\.txt$', '', name)
    return name

def least_important_words(filenames):
    matrix = tf_idf_matrix(filenames)
    return [word for word, scores in matrix.items() if all(score == 0 for score in scores)]

def highest_tf_idf_words(filenames):
    matrix = tf_idf_matrix(filenames)
    highest = max(score for scores in matrix.values() for score in scores)
    return highest, [
        (word, filenames[index], score)
        for word, scores in matrix.items()
        for index, score in enumerate(scores)
        if score == highest
    ]

FRENCH_STOP_WORDS = {
    'a', 'au', 'aux', 'avec', 'ce', 'ces', 'dans', 'de', 'des', 'du',
    'elle', 'elles', 'en', 'et', 'eux', 'il', 'ils', 'je', 'la', 'le',
    'les', 'leur', 'leurs', 'lui', 'ma', 'mais', 'me', 'mes', 'mon',
    'ne', 'nos', 'notre', 'nous', 'on', 'ou', 'par', 'pas', 'pour',
    'qu', 'que', 'qui', 'sa', 'se', 'ses', 'son', 'sur', 'ta', 'te',
    'tes', 'toi', 'ton', 'tu', 'un', 'une', 'vos', 'votre', 'vous',
    'cette', 'comme', 'est', 'sont', 'fait', 'faire', 'plus', 'tous',
    'tout', 'y', 'd', 'l', 'n', 'j'
}

def chirac_top_words(filenames):
    chirac_files = [file for file in filenames if president_name(file) == 'Chirac']
    combined = {}
    for file in chirac_files:
        for word, count in term_frequency(file).items():
            if word not in FRENCH_STOP_WORDS and len(word) > 1:
                combined[word] = combined.get(word, 0) + count
    if not combined:
        return []
    highest = max(combined.values())
    return [(word, count) for word, count in combined.items() if count == highest]

def nation_counts(filenames):
    counts = {}
    for file in filenames:
        president = president_name(file)
        words = file_content('./cleaned/' + file).split()
        count = words.count('nation')
        if count:
            counts[president] = counts.get(president, 0) + count
    return counts

def climate_ecology_presidents(filenames):
    results = {}
    for file in filenames:
        president = president_name(file)
        words = file_content('./cleaned/' + file).split()
        has_climate = any(word.startswith('climat') for word in words)
        has_ecology = any(word.startswith('ecolog') for word in words)
        if has_climate or has_ecology:
            categories = []
            if has_climate:
                categories.append('Climate')
            if has_ecology:
                categories.append('Ecology')
            results[president] = ' and '.join(categories)
    return results

def display_tf_idf_matrix(filenames):
    matrix = tf_idf_matrix(filenames)
    word_width = max(len("Word"), *(len(word) for word in matrix))
    file_width = max(len("File"), *(len(file) for file in filenames))

    print("Word".ljust(word_width), end=" ")
    for file in filenames:
        print(president_name(file).rjust(file_width), end=" ")
    print()
    print("-" * (word_width + 1 + (file_width + 1) * len(filenames)))

    for word, row in matrix.items():
        print(word.ljust(word_width), end=" ")
        for score in row:
            print(f"{score:.3f}".rjust(file_width), end=" ")
        print()


# Part II: question retrieval and response generation.
# The speeches are in French, while questions may be written in English (as in
# the project brief's examples). Translate common topic terms into corpus terms
# before intersecting the question with the vocabulary.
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
    cleaned_text = text.lower()
    cleaned_text = re.sub(r'[^\w\s]', ' ', cleaned_text)
    return cleaned_text.split()


def question_words_in_corpus(question, vocabulary):
    """Return matching corpus terms, including supported English topic terms."""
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
    question_counts = {}
    for word in question_words_in_corpus(question, set(vocabulary)):
        question_counts[word] = question_counts.get(word, 0) + 1
    return [question_counts.get(word, 0) * idf[word] for word in vocabulary]


def dot_product(vector_a, vector_b):
    if len(vector_a) != len(vector_b):
        raise ValueError("Dot product requires vectors of equal length.")
    return sum(a * b for a, b in zip(vector_a, vector_b))


def vector_norm(vector):
    return math.sqrt(sum(value * value for value in vector))


def cosine_similarity(vector_a, vector_b):
    """Return cosine similarity, or zero when either vector has zero length."""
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
    """Return all filenames tied for the highest cosine similarity."""
    vectors = document_vectors(tf_idf, vocabulary, filenames)
    similarities = {
        filename: cosine_similarity(vectors[filename], question_vector)
        for filename in filenames
    }
    if not similarities:
        return [], 0.0
    highest = max(similarities.values())
    return [name for name in filenames if similarities[name] == highest], highest


def highest_question_word(question_vector, vocabulary):
    """Return the vocabulary word with the highest positive question TF-IDF."""
    words = highest_question_words(question_vector, vocabulary)
    return words[0] if words else None


def highest_question_words(question_vector, vocabulary):
    """Return all words tied for the highest positive question TF-IDF."""
    if not question_vector or max(question_vector) <= 0:
        return []
    highest = max(question_vector)
    # Vocabulary is sorted before vector creation, so tied words are stable.
    return [
        word for word, score in zip(vocabulary, question_vector)
        if score == highest
    ]


def source_filename(cleaned_filename):
    """Map a cleaned corpus filename back to its original speech filename."""
    filename = os.path.basename(cleaned_filename)
    project_directory = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(project_directory, "speeches", filename)
    return candidate if os.path.isfile(candidate) else None


def sentence_containing_word(filename, target_word):
    """Return the first original sentence containing the exact target token."""
    if not filename or not target_word:
        return None
    text = file_content(filename)
    sentences = re.split(r'(?<=\.)\s+', text)
    for sentence in sentences:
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
    sentence = None
    for relevant_file in relevant_files:
        original_file = source_filename(relevant_file)
        for key_word in key_words:
            sentence = sentence_containing_word(original_file, key_word)
            if sentence is not None:
                break
        if sentence is not None:
            break
    if sentence is None:
        return "I found a relevant speech, but could not locate the key word in its text."
    return refine_response(question, sentence)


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


def display_part_i_menu():
    print("\n===== Part I: Corpus Analysis =====")
    print("1. Display TF-IDF matrix")
    print("2. Display least important words")
    print("3. Display words with the highest TF-IDF score")
    print("4. Display Chirac's most frequent words")
    print("5. Display presidents who mentioned Nation")
    print("6. Display presidents who discussed climate or ecology")
    print("0. Back to main menu")


def part_i_menu():
    while True:
        display_part_i_menu()
        choice = input("Choose a Part I option: ").strip()

        if choice == "1":
            print("\nTF-IDF Matrix:")
            display_tf_idf_matrix(files_names)
        elif choice == "2":
            words = least_important_words(files_names)
            print("\nLeast important words:")
            print(", ".join(words) if words else "None")
        elif choice == "3":
            highest_score, entries = highest_tf_idf_words(files_names)
            print("\nWords with the highest TF-IDF score:")
            print("Highest score:", highest_score)
            for word, file, score in entries:
                print(word, "-", president_name(file), "-", score)
        elif choice == "4":
            print("\nMost frequent non-stop words used by Chirac:")
            entries = chirac_top_words(files_names)
            if entries:
                for word, count in entries:
                    print(word, "-", count)
            else:
                print("None")
        elif choice == "5":
            nation = nation_counts(files_names)
            print("\nPresidents who mentioned Nation:")
            for president, count in nation.items():
                print(president, "-", count)
            if nation:
                highest_count = max(nation.values())
                most_frequent = [
                    president for president, count in nation.items()
                    if count == highest_count
                ]
                print("Most often:", ", ".join(most_frequent), "-", highest_count)
            else:
                print("No president mentioned Nation.")
        elif choice == "6":
            print("\nPresidents who discussed climate or ecology:")
            results = climate_ecology_presidents(files_names)
            if results:
                for president, topics in results.items():
                    print(president, "-", topics)
            else:
                print("None")
        elif choice == "0":
            break
        else:
            print("Invalid option. Please choose a number from 0 to 6.")


def menu():
    while True:
        print("\n===== Presidential Speeches =====")
        print("1. Part I: Corpus analysis")
        print("2. Part II: Ask the chatbot")
        print("0. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            part_i_menu()
        elif choice == "2":
            chatbot_mode(files_names)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 0, 1, or 2.")

if __name__ == "__main__":
    menu()

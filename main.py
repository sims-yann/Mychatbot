import os
import re


def list_of_files(directory, extension):
    files_names = []
    for filename in os.listdir(directory):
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
        idf[word] = total_documents / idf[word]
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
            if word not in FRENCH_STOP_WORDS:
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

print("Least important words:")
print(least_important_words(files_names) or "None")

highest_score, highest_entries = highest_tf_idf_words(files_names)
print("\nHighest TF-IDF score:")
print(highest_score)
for word, file, score in highest_entries:
    print(word, "-", president_name(file), "-", score)

print("\nMost frequent non-stop words used by Chirac:")
for word, count in chirac_top_words(files_names):
    print(word, "-", count)

print("\nPresidents who mentioned Nation:")
nation = nation_counts(files_names)
for president, count in nation.items():
    print(president, "-", count)
if nation:
    highest_count = max(nation.values())
    print("Most often:", ", ".join(president for president, count in nation.items() if count == highest_count),
          "-", highest_count)

print("\nPresidents who discussed climate/ecology:")
for president, topic in climate_ecology_presidents(files_names).items():
    print(president, "-", topic)

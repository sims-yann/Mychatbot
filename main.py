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

print("Term Frequency:\n"+str(term_frequency(files_names[0])))
print("Inverse Document Frequency:\n"+str(inverse_document_frequency(files_names)))
print("TF-IDF Matrix:\n"+str(tf_idf_matrix(files_names)))

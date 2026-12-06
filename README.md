# Presidential Speeches Corpus Tool

A small command-line program for analysing eight French presidential speeches and retrieving a sentence from the corpus in response to a question. It uses word counts and TF-IDF; it does not use a trained AI model.

## Requirements

- Python 3.8 or newer
- No third-party Python packages
- Run commands from the project root, which contains `main.py`, `speeches/`, and `cleaned/`

The program reads source speeches from `speeches/` and their preprocessed versions from `cleaned/`. Keep matching filenames in both folders.

## Programs

- **`main.py`** - application entry point and menus for Part I and Part II.
- **`corpus_analysis.py`** - corpus file handling, preprocessing, base-10 IDF and TF-IDF calculations, and Part I analyses.
- **`chatbot.py`** - question preprocessing, supported English-to-French topic matching, cosine-similarity ranking, and response generation from the original speech text.

Run the application through `main.py`. The other two files are imported modules and should remain alongside it.

## Prepare or refresh the cleaned corpus

The supplied project includes the `cleaned/` files. If you replace or add speech files, regenerate their cleaned copies from the project root before running the program:

```powershell
py -c "from corpus_analysis import clean_file_content, list_of_files; clean_file_content(list_of_files('./speeches', '.txt'))"
```

If the `py` command is unavailable, use `python` instead. Preprocessing lowercases the text and replaces punctuation with spaces, then writes matching filenames into `cleaned/`.

## Start the program

Open PowerShell or a terminal, change to the project directory, and start the menu:

```powershell
cd "C:\path\to\Project"
py main.py
```

Replace `C:\path\to\Project` with the actual location of this project. You can use `python main.py` if your system does not provide the `py` launcher.

## Use the menus

At the main menu:

- Enter **1** to open the Part I corpus analysis menu.
- Enter **2** to start Part II chatbot mode.
- Enter **0** to quit.

In the Part I menu, choose one of the analyses:

1. Display the TF-IDF matrix.
2. Display words whose TF-IDF score is zero in every speech.
3. Display the word or words with the highest TF-IDF score.
4. Display Chirac's most frequent words after excluding the configured French stop words.
5. Display presidents who mentioned “Nation”, their counts, and the most frequent user.
6. Display presidents who mentioned climate, ecology, or both.
0. Return to the main menu.

In chatbot mode, type a question and press Enter. The chatbot compares its corpus words with the speech documents, selects the speech with the highest cosine similarity, and returns the first sentence containing the question's highest-scoring matching word. Type `back`, `quit`, `exit`, or `0` to return to the main menu.

The speeches are in French. Exact corpus matches work best for French questions. A small built-in translation list supports common English topic terms such as `climate`, `ecology`, and `environment`; it is not a general-purpose translator. If no question terms match the corpus, the chatbot explains that it cannot find a relevant answer.

## Notes

- TF-IDF is calculated as term frequency multiplied by `log10(number of speeches / number of speeches containing the word)`.
- Chatbot responses are retrieved sentences from the corpus, with a short opening based on the wording of the question. They are not generated or fact-checked explanations.
- Keep `main.py`, `corpus_analysis.py`, and `chatbot.py` together in the project root so Python can import the modules.

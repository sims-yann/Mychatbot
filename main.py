"""Application entry point and menus for Parts I and II."""

from chatbot import chatbot_mode
from corpus_analysis import (
    chirac_top_words,
    climate_ecology_presidents,
    display_tf_idf_matrix,
    highest_tf_idf_words,
    least_important_words,
    list_of_files,
    nation_counts,
    president_name,
)


SPEECHES_DIRECTORY = "./speeches"
FILES_NAMES = list_of_files(SPEECHES_DIRECTORY, ".txt")


def display_part_i_menu():
    print("\n===== Part I: Corpus Analysis =====")
    print("1. Display TF-IDF matrix")
    print("2. Display least important words")
    print("3. Display words with the highest TF-IDF score")
    print("4. Display Chirac's most frequent words")
    print("5. Display presidents who mentioned Nation")
    print("6. Display presidents who discussed climate or ecology")
    print("0. Back to main menu")


def part_i_menu(filenames):
    while True:
        display_part_i_menu()
        choice = input("Choose a Part I option: ").strip()

        if choice == "1":
            print("\nTF-IDF Matrix:")
            display_tf_idf_matrix(filenames)
        elif choice == "2":
            words = least_important_words(filenames)
            print("\nLeast important words:")
            print(", ".join(words) if words else "None")
        elif choice == "3":
            highest_score, entries = highest_tf_idf_words(filenames)
            print("\nWords with the highest TF-IDF score:")
            print("Highest score:", highest_score)
            for word, filename, score in entries:
                print(word, "-", president_name(filename), "-", score)
        elif choice == "4":
            print("\nMost frequent non-stop words used by Chirac:")
            entries = chirac_top_words(filenames)
            if entries:
                for word, count in entries:
                    print(word, "-", count)
            else:
                print("None")
        elif choice == "5":
            nation = nation_counts(filenames)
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
            results = climate_ecology_presidents(filenames)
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
            part_i_menu(FILES_NAMES)
        elif choice == "2":
            chatbot_mode(FILES_NAMES)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 0, 1, or 2.")


if __name__ == "__main__":
    menu()

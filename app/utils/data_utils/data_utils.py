import json
from functools import lru_cache
from sentence_transformers import SentenceTransformer

def read_json_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)

        return data
    except FileNotFoundError:
        print(f"Error: The file was not found. Check if the file path {file_path} is correct.")
    except json.JSONDecodeError:
        print("Error: The file contains invalid JSON syntax.")
    except UnicodeDecodeError:
        print("Error: Unable to decode the file. Please check the file's encoding.")
    except Exception as e:
        print(f"An unexpected error occured: {e}")

def store_json_data(file_path, data):
    try:
        with open(file_path, 'w') as file:
            json.dump(data, file, indent=2)
    except FileNotFoundError:
         print(f"Error: The file was not found. Check if the file path {file_path} is correct.")
    except TypeError:
        print("Error: The file contains invalid JSON type.")
    except UnicodeDecodeError:
        print("Error: Unable to decode the file. Please check the file's encoding.")
    except Exception as e:
        print(f"An unexpected error occured: {e}")

def read_text_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = file.read()

        return data
    except FileNotFoundError:
        print(f"Error: The file was not found. Check if the file path {file_path} is correct.")
    except UnicodeDecodeError:
        print("Error: Could not decode the file with the specified encoding.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# Load sentencetransformer models once and cache it for later use
@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def embed_text(text: str):
    try:
        print("Embedding user query for vector search.")
        model = get_embedder()
        vector = model.encode(text, normalize_embeddings=True).tolist()
        print("Embedded user query.")
        return vector
    except Exception as e:
        print(f"Unexpected error occured {e}")
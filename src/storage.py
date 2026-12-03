import json
import pickle


def save_chunks(chunks, path):

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=2
        )


def load_chunks(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def save_bm25(bm25, path):

    with open(
        path,
        "wb"
    ) as file:

        pickle.dump(
            bm25,
            file
        )


def load_bm25(path):

    with open(
        path,
        "rb"
    ) as file:

        return pickle.load(file)
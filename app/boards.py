from collections import Counter

OWN_THEME = {"prayers"}  # boards that should be their own theme


def split_boards(labels, boards):
    """Moves every pin on an OWN_THEME board into a group of its own."""
    next_label = max(labels) + 1
    new_labels = {}
    for board in sorted(OWN_THEME & set(boards)):
        new_labels[board] = next_label + len(new_labels)
        print(f"{board!r}: {Counter(boards)[board]} pins get their own group")
    return [new_labels.get(board, label) for label, board in zip(labels, boards)]
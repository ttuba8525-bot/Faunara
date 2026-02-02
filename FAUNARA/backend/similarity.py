import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

def find_most_similar(query, db_vectors):
    best_score = -1
    best_idx = -1

    for i, vec in enumerate(db_vectors):
        score = cosine_similarity(
            np.array(query).reshape(1, -1),
            np.array(vec).reshape(1, -1)
        )[0][0]

        if score > best_score:
            best_score = score
            best_idx = i

    return best_idx, best_score


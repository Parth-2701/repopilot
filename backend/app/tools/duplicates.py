import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..schemas import DuplicateCandidate, IssueRecord

NOISE = [
    r"<!--.*?-->",                 # hidden issue-template comments
    r"```.*?(```|$)",              # code blocks (also unclosed, after truncation)
    r"https?://\S+",
    r"(?m)^\s*#{1,6}\s.*$",        # headings: usually shared template text
    r"(?m)^\s*[-*]\s*\[[ xX]\].*$",  # checklists
    r"_No response_",
]


def clean(text: str) -> str:
    for pattern in NOISE:
        text = re.sub(pattern, " ", text, flags=re.S if "(?m)" not in pattern else 0)
    return re.sub(r"\s+", " ", text).strip()


def find_duplicates(issues: list[IssueRecord], threshold: float,
                    top_n: int = 10) -> list[DuplicateCandidate]:
    if len(issues) < 2:
        return []
    # Title repeated so it carries more weight than the longer body
    docs = [f"{i.title} {i.title} {clean(i.body)}" for i in issues]
    vec = TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2),
                          min_df=1, max_features=20_000, sublinear_tf=True)
    try:
        matrix = vec.fit_transform(docs)
    except ValueError:  # nothing left after stop-word removal
        return []
    sims, terms = cosine_similarity(matrix), vec.get_feature_names_out()
    found = []
    for a in range(len(issues)):
        for b in range(a + 1, len(issues)):  # b > a: no self-pairs, no reversed pairs
            score = float(sims[a, b])
            if score < threshold:
                continue
            shared = matrix[a].multiply(matrix[b]).toarray().ravel()
            top = [str(terms[k]) for k in shared.argsort()[::-1][:5] if shared[k] > 0]
            x, y = sorted((issues[a].number, issues[b].number))
            found.append(DuplicateCandidate(
                issue_number_a=x, issue_number_b=y, similarity=round(min(score, 1.0), 3),
                reason="Shared weighted terms: " + ", ".join(top)))
    return sorted(found, key=lambda d: (-d.similarity, d.issue_number_a, d.issue_number_b))[:top_n]

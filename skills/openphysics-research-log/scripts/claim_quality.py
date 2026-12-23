"""Reject extraction artifacts. Mathematical equivalence still needs review."""
import re
import unicodedata


def statement_key(value):
    # Preserve mathematical case and operators.
    return " ".join(unicodedata.normalize("NFC", value).split()).removesuffix(".")


def check_card(card, records):
    title, body = (card[k].strip() for k in ("title", "claim"))
    code = r"(?m)^\s*(?:@\[|(?:(?:private|protected|noncomputable|unsafe|partial)\s+)*(?:theorem|lemma|abbrev|def|inductive|structure|instance|axiom)\s+[\w.']+\s*(?:[:({\[]|$)|import\s+\w+\.\w+)"
    if (not title or not body or re.search(code, title+"\n"+body)
            or re.fullmatch(r"[\w']+(?:[._][\w']+)+", title) and ("." in title or "_" in title)
            or re.search(r"\.lean(?:\b|$)|\bby\s+(?:simp|rfl|exact)\b", title+" "+body)
            or len(re.findall(r"[A-Za-z]{2,}", body))<2
            or statement_key(title)==statement_key(body)):
        raise ValueError(f"{card['id']} needs a distinct English title and mathematical statement. Keep Lean in source evidence.")
    for other in records:
        if other["id"]!=card["id"] and statement_key(other["claim"])==statement_key(body):
            raise ValueError(f"Statement already recorded as {other['id']}. Review the scope and attach evidence to the existing claim.")

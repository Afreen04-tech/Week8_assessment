from collections import deque
import hashlib, math, json
from pathlib import Path

class Memory:
    def __init__(self, window=6, path="long_term_memory.json"):
        self.short = deque(maxlen=window)
        self.path = Path(__file__).with_name(path)
        self.facts = json.loads(self.path.read_text()) if self.path.exists() else []

    def add_message(self, role, content):
        self.short.append({"role": role, "content": content})

    def _embed(self, text, size=64):
        # Deterministic hashed bag-of-words embedding; replace with sentence-transformers if desired.
        vec = [0.0] * size
        for word in text.lower().split():
            idx = int(hashlib.sha256(word.encode()).hexdigest(), 16) % size
            vec[idx] += 1
        norm = math.sqrt(sum(x*x for x in vec)) or 1
        return [x/norm for x in vec]

    def save_facts(self, facts):
        for fact in facts[:3]:
            self.facts.append({"text": fact, "embedding": self._embed(fact)})
        self.facts = self.facts[-100:]
        self.path.write_text(json.dumps(self.facts, indent=2))

    def retrieve(self, query, limit=3):
        q = self._embed(query)
        scored = []
        for item in self.facts:
            score = sum(a*b for a,b in zip(q, item["embedding"]))
            scored.append((score, item["text"]))
        return [x[1] for x in sorted(scored, reverse=True)[:limit] if x[0] > 0]

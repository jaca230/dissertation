"""Local MiniLM inference. Only the explicit setup command accesses the network."""

import hashlib
import os
from pathlib import Path

import numpy as np
from tqdm import tqdm

MODEL = Path(__file__).resolve().parents[2] / ".context/.index/minilm"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
ASSETS = {
    "tokenizer.json": (
        "tokenizer.json",
        "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
    ),
    "model.onnx": (
        "onnx/model_qint8_avx512_vnni.onnx",
        "4278337fd0ff3c68bfb6291042cad8ab363e1d9fbc43dcb499fe91c871902474",
    ),
}


def setup():
    import requests

    MODEL.mkdir(parents=True, exist_ok=True)
    for name, (remote, digest) in ASSETS.items():
        target = MODEL / name
        if (
            target.exists()
            and hashlib.sha256(target.read_bytes()).hexdigest() == digest
        ):
            continue
        url = f"https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/{REVISION}/{remote}"
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest() != digest:
            raise ValueError(f"Unexpected checksum for {name}")
        target.write_bytes(response.content)
    print("Local MiniLM model verified.")


def ready():
    return all((MODEL / name).is_file() for name in ASSETS)


class Encoder:
    def __init__(self):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        for name, (_, digest) in ASSETS.items():
            if hashlib.sha256((MODEL / name).read_bytes()).hexdigest() != digest:
                raise ValueError(
                    f"Invalid local model file {name}. Run make semantic to restore it."
                )
        self.tokenizer = Tokenizer.from_file(str(MODEL / "tokenizer.json"))
        self.tokenizer.no_padding()
        self.tokenizer.no_truncation()
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = min(6, os.cpu_count() or 1)
        self.model = ort.InferenceSession(
            str(MODEL / "model.onnx"), opts, providers=["CPUExecutionProvider"]
        )

    def chunks(self, title, body):
        prefix = self.tokenizer.encode(title, add_special_tokens=False).ids[:24]
        enc = self.tokenizer.encode(body, add_special_tokens=False)
        ids, offsets = enc.ids, enc.offsets
        width = 253 - len(prefix)
        for i in range(0, max(len(ids), 1), width - 32):
            start = offsets[i][0] if ids else 0
            yield start, [101, *prefix, 102, *ids[i : i + width], 102]
            if i + width >= len(ids):
                break

    def encode(self, batch):
        ids = np.zeros((len(batch), max(map(len, batch))), dtype=np.int64)
        for row, tokens in enumerate(batch):
            ids[row, : len(tokens)] = tokens
        mask = (ids != 0).astype(np.int64)
        hidden = self.model.run(
            None,
            {
                "input_ids": ids,
                "attention_mask": mask,
                "token_type_ids": np.zeros_like(ids),
            },
        )[0]
        pooled = (hidden * mask[:, :, None].astype(np.float32)).sum(axis=1)
        return pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-9)


def build_vectors(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS vectors(
            passage INTEGER, offset INTEGER, embedding BLOB, PRIMARY KEY(passage,offset));
        CREATE TRIGGER IF NOT EXISTS prune_vectors AFTER DELETE ON owners BEGIN
            DELETE FROM vectors WHERE passage=OLD.passage;
        END;
    """)
    pending = db.execute("""SELECT rowid,title,body FROM passages p
        WHERE NOT EXISTS (SELECT 1 FROM vectors WHERE passage=p.rowid)""").fetchall()
    if not pending:
        print("Semantic index up to date.")
        return
    encoder = Encoder()
    # Commit whole passages together so interrupted runs can resume safely.
    with tqdm(
        total=len(pending), desc="Embedding", unit="passage", disable=None
    ) as bar:
        for begin in range(0, len(pending), 512):
            group = pending[begin : begin + 512]
            chunks = [
                (pid, start, ids)
                for pid, title, body in group
                for start, ids in encoder.chunks(title, body)
            ]
            chunks.sort(key=lambda c: len(c[2]))
            for i in range(0, len(chunks), 24):
                batch = chunks[i : i + 24]
                vectors = encoder.encode([c[2] for c in batch])
                db.executemany(
                    "INSERT INTO vectors VALUES (?,?,?)",
                    [
                        (pid, start, v.astype("<f4").tobytes())
                        for (pid, start, _), v in zip(batch, vectors)
                    ],
                )
            db.commit()
            bar.update(len(group))
            if bar.disable:
                print(
                    f"Embedded {min(begin + 512, len(pending))}/{len(pending)} passages",
                    flush=True,
                )


def nearest(db, query, source, limit):
    if (
        not ready()
        or not db.execute("SELECT 1 FROM sqlite_master WHERE name='vectors'").fetchone()
    ):
        raise ValueError("Run make semantic first.")
    if db.execute(
        "SELECT 1 FROM owners o WHERE NOT EXISTS (SELECT 1 FROM vectors WHERE passage=o.passage) LIMIT 1"
    ).fetchone():
        raise ValueError("Semantic build incomplete. Finish make index first.")
    encoder = Encoder()
    tokens = encoder.tokenizer.encode(query, add_special_tokens=False).ids[:254]
    vector = encoder.encode([[101, *tokens, 102]])[0]
    sql = "SELECT passage,offset,embedding FROM vectors"
    args = []
    if source:
        sql += " JOIN owners USING(passage) WHERE path LIKE ?"
        args.append(source + "/%")
    hits = {}
    cursor = db.execute(sql, args)
    while batch := cursor.fetchmany(4096):
        matrix = np.frombuffer(b"".join(row[2] for row in batch), dtype="<f4").reshape(
            len(batch), 384
        )
        scores = np.einsum("ij,j->i", matrix, vector)
        for (pid, start, _), score in zip(batch, scores):
            if pid not in hits or score > hits[pid][0]:
                hits[pid] = (float(score), start)
    for pid in sorted(hits, key=lambda k: hits[k][0], reverse=True)[:limit]:
        score, offset = hits[pid]
        row = db.execute(
            """SELECT rowid AS id,source,title,path,location,url,
                    substr(body,?,460) AS excerpt FROM passages WHERE rowid=?""",
            (offset + 1, pid),
        ).fetchone()
        yield {**dict(row), "similarity": round(score, 4)}

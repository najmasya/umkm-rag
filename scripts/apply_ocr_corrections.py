import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT_DIR = ROOT / "outputs" / "ocr_audit"
RECS_PATH = AUDIT_DIR / "correction_recommendations.csv"
OCCS_PATH = AUDIT_DIR / "anomaly_occurrences.csv"
DOCS_JSONL = ROOT / "extracted" / "jsonl" / "corpus_documents.jsonl"
CHUNKS_JSONL = ROOT / "extracted" / "jsonl" / "corpus_chunks.jsonl"
LOG_PATH = AUDIT_DIR / "correction_application_log.csv"
SUMMARY_PATH = AUDIT_DIR / "correction_application_summary.json"

DOC_FILES = {
    "DOC-001": (
        ROOT / "extracted" / "markdown" / "PP_007_2021_KOPERASI_UMKM.md",
        ROOT / "extracted" / "json" / "PP_007_2021_KOPERASI_UMKM.json",
    ),
    "DOC-011": (
        ROOT / "extracted" / "markdown" / "PP_055_2022_PENYESUAIAN_PPH.md",
        ROOT / "extracted" / "json" / "PP_055_2022_PENYESUAIAN_PPH.json",
    ),
    "DOC-211": (
        ROOT / "extracted" / "markdown" / "pp_51_2023_perubahan_pp_36_2021.md",
        ROOT / "extracted" / "json" / "pp_51_2023_perubahan_pp_36_2021.json",
    ),
}

OLD_PASAL_30 = """##### Pasal 30
Upah minimum
kabupaten/ kota
ayat (1) dapat
memiliki Upah
Gubernur dapat menetapkan
kabupaten/ kota.
Penetapan Upah minimum
sebagaimana dimaksud
dilakukan bagi:
a. kabupaten/kota yang
minimum;
pada
belum
(2t
b. kabupaten
SK No 187395 A

<!-- Page 8 -->
PRESIDEN
REPUBLII( INtrONESIP
-8b. kabupaten/ kota yang telah memiliki
minimum;
c. kabupaten/kota hasil pemekaran; atau
d. kabupaten/kota yang telah memiliki
minimum pada provinsi hasil pemekaran.
Upah
Upah"""

NEW_PASAL_30 = """##### Pasal 30
(1) Gubernur dapat menetapkan Upah minimum
kabupaten/kota.
(2) Penetapan Upah minimum kabupaten/kota
sebagaimana dimaksud pada ayat (1) dapat
dilakukan bagi:
a. kabupaten/kota yang belum memiliki Upah
minimum;
b. kabupaten/kota yang telah memiliki Upah
minimum;
c. kabupaten/kota hasil pemekaran; atau
d. kabupaten/kota yang telah memiliki Upah
minimum pada provinsi hasil pemekaran.
SK No 187395 A

<!-- Page 8 -->
PRESIDEN
REPUBLIK INDONESIA
-8-"""

OLD_UM_PASAL_26 = "UM6*t; = UM(t) + Nilai Penyesuaian UMlt+t1"
NEW_UM_PASAL_26 = "UM(t+1) = UM(t) + Nilai Penyesuaian UM(t+1)"
OLD_ADJ_PASAL_26 = 'Nilai Penyesuaian UM6+t1 = flnflasi + (PE x o)] " UM(t)'
NEW_ADJ_PASAL_26 = "Nilai Penyesuaian UM(t+1) = {Inflasi + (PE × α)} × UM(t)"
OLD_ADJ_PASAL_26A = "Nilai Penyesuaian UM6+11 = PExoxUMlg"
NEW_ADJ_PASAL_26A = "Nilai Penyesuaian UM(t+1) = PE × α × UM(t)"

SPECIALS = [
    {
        "doc_id": "DOC-211",
        "chunk_id": "DOC-211_C0010",
        "rec_id": "REC-0169",
        "old": OLD_PASAL_30,
        "new": NEW_PASAL_30,
        "note": "Pasal 30 official PP 51/2023 reconstruction",
    },
    {
        "doc_id": "DOC-211",
        "chunk_id": "DOC-211_C0005",
        "rec_id": "REC-0148+REC-0163",
        "old": OLD_UM_PASAL_26,
        "new": NEW_UM_PASAL_26,
        "note": "Pasal 26 official formula",
    },
    {
        "doc_id": "DOC-211",
        "chunk_id": "DOC-211_C0005",
        "rec_id": "REC-0037+REC-0071+REC-0151",
        "old": OLD_ADJ_PASAL_26,
        "new": NEW_ADJ_PASAL_26,
        "note": "Pasal 26 official formula",
    },
    {
        "doc_id": "DOC-211",
        "chunk_id": "DOC-211_C0005",
        "rec_id": "REC-0120+REC-0149",
        "old": OLD_ADJ_PASAL_26A,
        "new": NEW_ADJ_PASAL_26A,
        "note": "Pasal 26A official formula",
    },
]

SPECIAL_ANOMALY = {
    ("DOC-211", '(PE x o)] " UM(t)'),
    ("DOC-211", "flnflasi"),
    ("DOC-211", "PExoxUMlg"),
    ("DOC-211", "UM6*t;"),
    ("DOC-211", "UM6+11"),
    ("DOC-211", "UM6+t1"),
    ("DOC-211", "UMlt+t1"),
}


def load_jsonl(path):
    with path.open(encoding="utf-8-sig") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, separators=(", ", ": ")) + "\n")


def load_csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def normalize_replacement(value):
    value = value.strip()
    if value == "α (alfa)":
        return "α"
    return value


def is_pure_alpha(value):
    return bool(re.fullmatch(r"[A-Za-z]+", value))


def apply_token(content, anomaly, replacement):
    if is_pure_alpha(anomaly):
        pattern = re.compile(r"(?<![A-Za-z])" + re.escape(anomaly) + r"(?![A-Za-z])")
        return pattern.subn(replacement, content)
    return content.replace(anomaly, replacement), content.count(anomaly)


def replace_once(content, old, new):
    count = content.count(old)
    if count != 1:
        return content, count
    return content.replace(old, new, 1), 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    recs = load_csv_rows(RECS_PATH)
    occs = load_csv_rows(OCCS_PATH)
    rec_by_key = {}
    for rec in recs:
        replacement = normalize_replacement(rec["dugaan_bentuk_asli"])
        for doc_id in [part.strip() for part in rec["dokumen"].split(";") if part.strip()]:
            rec_by_key[(doc_id, rec["anomaly_ocr"])] = {
                "rec_id": rec["anomaly_id"],
                "anomaly": rec["anomaly_ocr"],
                "replacement": replacement,
            }

    occurrence_chunks = defaultdict(lambda: defaultdict(set))
    for occ in occs:
        key = (occ["doc_id"], occ["anomaly_ocr"])
        if key in rec_by_key:
            occurrence_chunks[occ["doc_id"]][occ["anomaly_ocr"]].add(occ["chunk_id"])

    docs = {row["document_id"]: row for row in load_jsonl(DOCS_JSONL)}
    chunk_rows = load_jsonl(CHUNKS_JSONL)
    chunks = {row["chunk_id"]: row for row in chunk_rows}
    doc_chunks = defaultdict(list)
    for row in chunk_rows:
        doc_chunks[row["doc_id"]].append(row["chunk_id"])
    original_chunk_content = {chunk_id: row["content"] for chunk_id, row in chunks.items()}
    new_chunk_content = dict(original_chunk_content)

    log_rows = []
    errors = []

    for special in SPECIALS:
        doc_id = special["doc_id"]
        chunk_id = special["chunk_id"]
        if chunk_id not in chunks:
            errors.append(f"SPECIAL missing chunk {chunk_id}")
            continue
        content = new_chunk_content[chunk_id]
        updated, count = replace_once(content, special["old"], special["new"])
        status = "applied" if count == 1 else "not_found"
        if count != 1:
            errors.append(f"SPECIAL {special['rec_id']} {chunk_id}: expected 1 found {count}")
        else:
            new_chunk_content[chunk_id] = updated
        log_rows.append(
            {
                "type": "special",
                "rec_id": special["rec_id"],
                "doc_id": doc_id,
                "chunk_id": chunk_id,
                "anomaly": special["old"].splitlines()[0],
                "replacement": special["new"].splitlines()[0],
                "count": count,
                "status": status,
                "note": special["note"],
            }
        )

    restricted = {("DOC-211", "o")}
    rec_keys_by_doc = {}
    for doc_id in sorted(DOC_FILES):
        rec_keys_by_doc[doc_id] = sorted(
            [
                (key_doc_id, anomaly)
                for key_doc_id, anomaly in rec_by_key
                if key_doc_id == doc_id
            ],
            key=lambda key: (-len(key[1]), key[1]),
        )

    applied_keys = set()
    token_passes = 0
    for pass_index in range(1, 11):
        token_passes = pass_index
        pass_changes = 0
        for doc_id in sorted(DOC_FILES):
            for _, anomaly in rec_keys_by_doc[doc_id]:
                if anomaly.startswith("Upah minimum / kabupaten/ kota / ayat (1) dapat"):
                    continue
                rec = rec_by_key[(doc_id, anomaly)]
                if (doc_id, anomaly) in restricted:
                    chunk_ids = sorted(occurrence_chunks[doc_id][anomaly])
                else:
                    chunk_ids = sorted(doc_chunks[doc_id])
                for chunk_id in chunk_ids:
                    content = new_chunk_content[chunk_id]
                    updated, count = apply_token(content, anomaly, rec["replacement"])
                    if not count:
                        continue
                    new_chunk_content[chunk_id] = updated
                    pass_changes += count
                    applied_keys.add((doc_id, anomaly))
                    log_rows.append(
                        {
                            "type": "token",
                            "rec_id": rec["rec_id"],
                            "doc_id": doc_id,
                            "chunk_id": chunk_id,
                            "anomaly": anomaly,
                            "replacement": rec["replacement"],
                            "count": count,
                            "status": "applied",
                            "note": f"pass {pass_index}",
                        }
                    )
        if pass_changes == 0:
            break

    for doc_id in sorted(DOC_FILES):
        for _, anomaly in rec_keys_by_doc[doc_id]:
            if (doc_id, anomaly) in applied_keys:
                continue
            rec = rec_by_key[(doc_id, anomaly)]
            status = (
                "covered_by_special"
                if (doc_id, anomaly) in SPECIAL_ANOMALY
                or anomaly.startswith("Upah minimum / kabupaten/ kota / ayat (1) dapat")
                else "not_found"
            )
            log_rows.append(
                {
                    "type": "token",
                    "rec_id": rec["rec_id"],
                    "doc_id": doc_id,
                    "chunk_id": "",
                    "anomaly": anomaly,
                    "replacement": rec["replacement"],
                    "count": 0,
                    "status": status,
                    "note": "",
                }
            )

    changed_chunks = {
        chunk_id
        for chunk_id, content in new_chunk_content.items()
        if content != original_chunk_content[chunk_id]
    }

    doc_changes = {}
    for doc_id in sorted(DOC_FILES):
        doc = docs[doc_id]
        old_text = doc["text"]
        replacements = []
        cursor = 0
        for chunk in doc["chunks"]:
            chunk_id = chunk["chunk_id"]
            old = original_chunk_content[chunk_id]
            position = old_text.find(old, cursor)
            if position < 0:
                errors.append(f"CHUNK position not found {chunk_id}")
                continue
            replacements.append((position, old, new_chunk_content[chunk_id]))
            cursor = position + len(old)
        new_text = old_text
        for position, old, new in sorted(replacements, reverse=True):
            if new_text[position : position + len(old)] != old:
                errors.append(f"CHUNK replacement mismatch {doc_id} at {position}")
                continue
            new_text = new_text[:position] + new + new_text[position + len(old) :]
        doc_changes[doc_id] = {
            "old_text": old_text,
            "new_text": new_text,
            "old_char_count": doc.get("char_count", len(old_text)),
            "new_char_count": len(new_text),
        }
        doc["text"] = new_text
        doc["char_count"] = len(new_text)
        for chunk in doc["chunks"]:
            chunk_id = chunk["chunk_id"]
            chunk["content"] = new_chunk_content[chunk_id]
            chunk["token_estimate"] = len(chunk["content"].split())

    for chunk_id in changed_chunks:
        chunks[chunk_id]["content"] = new_chunk_content[chunk_id]
        chunks[chunk_id]["token_estimate"] = len(new_chunk_content[chunk_id].split())

    applied = [row for row in log_rows if row["status"] == "applied"]
    not_found = [row for row in log_rows if row["status"] == "not_found"]
    covered = [row for row in log_rows if row["status"] == "covered_by_special"]
    summary = {
        "mode": "apply" if args.apply else "dry-run",
        "recommendations": len(recs),
        "occurrence_rows": len(occs),
        "token_passes": token_passes,
        "applied_chunk_rec_pairs": len(
            [row for row in log_rows if row["type"] == "token" and row["status"] == "applied"]
        ),
        "changed_chunks": len(changed_chunks),
        "doc_changes": {
            doc_id: {
                "old_char_count": value["old_char_count"],
                "new_char_count": value["new_char_count"],
                "delta": value["new_char_count"] - value["old_char_count"],
            }
            for doc_id, value in doc_changes.items()
        },
        "log_rows": len(log_rows),
        "applied": len(applied),
        "not_found": len(not_found),
        "covered_by_special": len(covered),
        "applied_replacements": sum(int(row["count"]) for row in applied),
        "not_found_details": not_found,
        "errors": errors,
    }

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit("Validation errors found; no files written")
    if not args.apply:
        return

    with LOG_PATH.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "type",
                "rec_id",
                "doc_id",
                "chunk_id",
                "anomaly",
                "replacement",
                "count",
                "status",
                "note",
            ],
        )
        writer.writeheader()
        writer.writerows(log_rows)

    SUMMARY_PATH.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    write_jsonl(DOCS_JSONL, list(docs.values()))
    write_jsonl(CHUNKS_JSONL, [chunks[row["chunk_id"]] for row in chunk_rows])

    for doc_id, (markdown_path, json_path) in DOC_FILES.items():
        change = doc_changes[doc_id]
        markdown = markdown_path.read_text(encoding="utf-8")
        if markdown.count(change["old_text"]) != 1:
            raise SystemExit(f"Markdown text count mismatch for {doc_id}")
        markdown = markdown.replace(change["old_text"], change["new_text"], 1)
        markdown = re.sub(
            r"(?m)^char_count: \d+$",
            f"char_count: {change['new_char_count']}",
            markdown,
            count=1,
        )
        markdown_path.write_text(markdown, encoding="utf-8")

        data = json.loads(json_path.read_text(encoding="utf-8"))
        data["text"] = change["new_text"]
        data["char_count"] = change["new_char_count"]
        for chunk in data["chunks"]:
            chunk_id = chunk["chunk_id"]
            chunk["content"] = new_chunk_content[chunk_id]
            chunk["token_estimate"] = len(new_chunk_content[chunk_id].split())
        json_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    report_path = ROOT / "extracted" / "logs" / "extraction_report.json"
    if report_path.exists():
        report = json.loads(report_path.read_text(encoding="utf-8"))
        delta = sum(
            change["new_char_count"] - change["old_char_count"]
            for change in doc_changes.values()
        )
        if "total_chars_extracted" in report:
            report["total_chars_extracted"] += delta
            report_path.write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )


if __name__ == "__main__":
    main()

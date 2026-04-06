#!/usr/bin/env python3
"""
Synthetic long-form data generator for SimulST evaluation.

Creates multiple simulated long-form SimulST systems with recordings
containing multiple segments, mimicking the IWSLT shared task log format.
"""

import json
import random
from pathlib import Path

random.seed(42)


def _uniform(a, b):
    """Simple uniform random using built-in random."""
    return a + (b - a) * random.random()


def tokenize(text):
    return text.strip().split()


def generate_longform_corpus(n_recordings=20, segs_per_recording=8):
    """Generate a synthetic long-form corpus with multiple recordings."""
    sentences = [
        "hello and welcome to this presentation",
        "today we will discuss the latest developments in machine translation",
        "the system can translate speech in real time",
        "this research was conducted at charles university in prague",
        "the findings show significant improvements over previous methods",
        "automatic speech recognition has improved dramatically",
        "neural networks have revolutionized machine translation",
        "simultaneous translation requires low latency",
        "the evaluation metrics need to be reliable",
        "this work was supported by the european union",
        "the model processes audio in small chunks",
        "translation quality depends on many factors",
        "the conference takes place in vienna this year",
        "researchers from multiple institutions contributed",
        "the dataset contains speech from various speakers",
        "accuracy and speed are both important",
        "we compare several different approaches",
        "the results are promising for future applications",
        "this paper was published in two thousand twenty five",
        "the algorithm adapts to different language pairs",
        "speech recognition systems have become more robust",
        "machine learning models require large amounts of data",
        "the translation system handles multiple languages",
        "evaluation of speech translation remains challenging",
        "our approach achieves state of the art results",
        "the framework is based on transformer architecture",
        "end to end models simplify the pipeline",
        "the training data includes parallel corpora",
        "we evaluate on standard benchmark datasets",
        "the system produces high quality translations quickly",
    ]

    de_refs = [
        "hallo und willkommen zu dieser praesentation",
        "heute besprechen wir die neuesten entwicklungen bei der maschinellen uebersetzung",
        "das system kann rede in echtzeit uebersetzen",
        "diese forschung wurde an der universitaet in prag durchgefuehrt",
        "die ergebnisse zeigen deutliche verbesserungen gegenueber frueheren methoden",
        "die automatische spracherkennung hat sich dramatisch verbessert",
        "neuronale netze haben die maschinelle uebersetzung revolutioniert",
        "simultenuebersetzung erfordert geringe latenz",
        "die bewertungsmetriken muessen zuverlaessig sein",
        "diese arbeit wurde von der europaeischen union unterstuetzt",
        "das model verarbeitet audio in kleinen chunks",
        "die uebersetzungsqualitaet haengt von vielen faktoren ab",
        "die konferenz findet dieses jahr in wien statt",
        "forscher mehrerer institutionen haben beigetragen",
        "der datensatz enthaelt sprache von verschiedenen sprechern",
        "genauigkeit und geschwindigkeit sind beide wichtig",
        "wir vergleichen mehrere verschiedene ansaetze",
        "die ergebnisse sind vielversprechend fuer zukuenftige anwendungen",
        "diese arbeit wurde im jahr zweitausendzwanzig veroeffentlicht",
        "der algorithmus passt sich an verschiedene sprachpaare an",
        "spracherkennungssysteme sind robuster geworden",
        "maschinelle lernmodelle erfordern grosse datenmengen",
        "das uebersetzungssystem verarbeitet mehrere sprachen",
        "die bewertung der sprachuebersetzung bleibt herausfordernd",
        "unser ansatz erzielt ergebnisse auf neuestem stand der technik",
        "das framework basiert auf transformer architektur",
        "end to end modelle vereinfachen die pipeline",
        "die trainingsdaten enthalten parallele korpora",
        "wir bewerten auf standard benchmark datensaetzen",
        "das system erzeugt schnell hochwertige uebersetzungen",
    ]

    recordings = []
    global_seg_idx = 0

    for rec_i in range(n_recordings):
        rec_name = f"rec_{rec_i:03d}"
        rec_duration = 0.0
        segments = []
        cumulative_offset = 0.0

        for seg_i in range(segs_per_recording):
            sent_idx = (rec_i * segs_per_recording + seg_i) % len(sentences)
            src = sentences[sent_idx]
            ref = de_refs[sent_idx]
            src_words = len(tokenize(src))
            ref_words = len(tokenize(ref))
            seg_dur = src_words * 0.5 + random.uniform(0.1, 0.3)  # ~500ms per word

            segment = {
                "index": global_seg_idx,
                "recording": rec_name,
                "seg_in_rec": seg_i,
                "offset": cumulative_offset,
                "duration": seg_dur,
                "src_text": src,
                "ref_text": ref,
                "src_words": src_words,
                "ref_words": ref_words,
            }
            segments.append(segment)
            cumulative_offset += seg_dur
            rec_duration += seg_dur

        recordings.append({
            "name": rec_name,
            "segments": segments,
            "total_duration": rec_duration,
        })
        global_seg_idx += 1

    return recordings


def generate_longform_system(recordings, system_id, latency_style="normal", quality=0.85):
    """Generate long-form system output with per-word emission delays."""
    instances = []

    for rec in recordings:
        rec_words = []
        rec_delays = []
        rec_qual_words = []

        for seg in rec["segments"]:
            ref_words = tokenize(seg["ref_text"])
            src_dur = seg["duration"] * 1000  # ms
            n_ref = len(ref_words)
            gamma = n_ref / src_dur if src_dur > 0 else 1 / 1000

            seg_offset = seg["offset"] * 1000  # ms

            for i, word in enumerate(ref_words):
                if latency_style == "normal":
                    expected_d = (i / gamma) + src_dur * 0.3 + seg_offset
                    noise = random.uniform(-0.08 * src_dur, 0.08 * src_dur)
                    d = max(seg_offset, expected_d + noise)
                elif latency_style == "fast":
                    expected_d = (i / gamma) + src_dur * 0.1 + seg_offset
                    noise = random.uniform(-0.05 * src_dur, 0.05 * src_dur)
                    d = max(seg_offset, expected_d + noise)
                elif latency_style == "degenerate":
                    n_prefix = max(1, int(n_ref * 0.2))
                    if i < n_prefix:
                        d = src_dur * 0.3 + (i / gamma) * 0.3 + seg_offset + random.uniform(-50, 50)
                    else:
                        offline_start = src_dur + seg_offset + random.uniform(100, 200)
                        d = offline_start + (i - n_prefix) * (src_dur / n_ref) + random.uniform(-50, 50)
                elif latency_style == "slow":
                    expected_d = (i / gamma) + src_dur * 0.6 + seg_offset
                    noise = random.uniform(-0.1 * src_dur, 0.1 * src_dur)
                    d = max(seg_offset, expected_d + noise)
                elif latency_style == "very_slow":
                    expected_d = (i / gamma) + src_dur * 0.8 + seg_offset
                    noise = random.uniform(-0.1 * src_dur, 0.1 * src_dur)
                    d = max(seg_offset, expected_d + noise)
                elif latency_style == "aggressive":
                    wait = src_dur * 0.95 + seg_offset
                    d = wait + random.uniform(0, 20)
                else:
                    expected_d = (i / gamma) + src_dur * 0.3 + seg_offset
                    noise = random.uniform(-0.08 * src_dur, 0.08 * src_dur)
                    d = max(seg_offset, expected_d + noise)

                rec_words.append(word)
                rec_delays.append(d)

                if random.random() < quality:
                    rec_qual_words.append(word)
                else:
                    candidates = ["word", "term", "text", "data", "model", "speech"]
                    rec_qual_words.append(random.choice(candidates))

        prediction = " ".join(rec_qual_words)
        instance = {
            "source": rec["name"],
            "prediction": prediction,
            "delays": [round(d, 1) for d in rec_delays],
            "source_length": round(rec["total_duration"] * 1000, 1),
        }
        instances.append(instance)

    return instances


def create_longform_dataset(output_dir):
    """Create a full synthetic long-form dataset."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate corpus
    recordings = generate_longform_corpus(n_recordings=20, segs_per_recording=8)

    # Build segmentation YAML
    all_segs = []
    all_refs = []
    for rec in recordings:
        for seg in rec["segments"]:
            all_segs.append({
                "wav": rec["name"],
                "offset": seg["offset"],
                "duration": seg["duration"],
            })
            all_refs.append(seg["ref_text"])

    with open(output_dir / "segmentation.yaml", "w") as f:
        for seg in all_segs:
            f.write(f"- wav: {seg['wav']}\n  offset: {seg['offset']:.6f}\n  duration: {seg['duration']:.6f}\n")

    with open(output_dir / "references.txt", "w") as f:
        f.write("\n".join(all_refs) + "\n")

    # Generate systems
    systems = [
        {"id": "lf_normal_fast", "style": "normal", "quality": 0.90},
        {"id": "lf_normal_moderate", "style": "normal", "quality": 0.85},
        {"id": "lf_slow", "style": "slow", "quality": 0.80},
        {"id": "lf_fast", "style": "fast", "quality": 0.88},
        {"id": "lf_very_slow", "style": "very_slow", "quality": 0.78},
    ]

    system_files = {}
    for sys_cfg in systems:
        instances = generate_longform_system(
            recordings,
            system_id=sys_cfg["id"],
            latency_style=sys_cfg["style"],
            quality=sys_cfg["quality"],
        )
        out_file = output_dir / f"{sys_cfg['id']}.jsonl"
        with open(out_file, "w") as f:
            for inst in instances:
                f.write(json.dumps(inst, ensure_ascii=False) + "\n")
        system_files[sys_cfg["id"]] = {
            "path": str(out_file),
            "style": sys_cfg["style"],
            "quality": sys_cfg["quality"],
        }

    manifest = {
        "recordings": [{"name": r["name"], "n_segments": len(r["segments"]), "duration": r["total_duration"]} for r in recordings],
        "systems": system_files,
    }
    with open(output_dir / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Created synthetic long-form dataset at {output_dir}")
    print(f"  {len(recordings)} recordings")
    print(f"  {len(all_segs)} segments")
    print(f"  {len(system_files)} systems")
    return manifest


if __name__ == "__main__":
    import sys
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "data/synthetic_longform"
    create_longform_dataset(output_dir)

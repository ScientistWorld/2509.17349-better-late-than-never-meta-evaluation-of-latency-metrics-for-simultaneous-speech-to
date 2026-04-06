#!/usr/bin/env python3
"""
Synthetic data generator for SimulST evaluation.

Creates multiple simulated SimulST systems with varying latency and quality patterns,
mimicking the IWSLT shared task log format used in the paper.
"""

import json
import random
from pathlib import Path

random.seed(42)


def _uniform(a, b):
    """Simple uniform random using built-in random."""
    return a + (b - a) * random.random()


def tokenize(text):
    """Simple word tokenization."""
    return text.strip().split()


def generate_reference_corpus(n_segments=100, lang_pair="en-de"):
    """
    Generate a synthetic reference corpus.
    Each segment has source text, reference translation, and audio duration.
    """
    # English source sentences (short to medium length)
    en_sources = [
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

    # German reference translations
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

    if lang_pair == "en-ja":
        ja_refs = [
            "konnichiwa to kono purezento e youkoso",
            "kyou wa saikin no mahcine honyaku no hatten wo ronshutsu shimasu",
            "sore wa jikan jitsu ni supiichi wo honyaku dekimasu",
            "kono kenkyuu wa puraha no daigaku de okonawa remashita",
            "kekka wa mae no houhou yori kanren no aru seichou wo misemashita",
            "jidou no supiichi ninshiki wa kyodai ni koujin shimashita",
            "shinkei netto wa mahcine honyaku wo kakumei shimashita",
            "douji honyaku wa hikui retnshji wo hitsuyou to shimasu",
            "hyouka no metricsu wa shinrai dekiru beki desu",
            "kono jigyou wa youroppa rentou ni yotte shiji sare mashita",
            "moderu wa chiisai chanku de odiwo shori shimasu",
            "honyaku no hinshitsu wa taishou kanren ga takusan arimasu",
            "kono kaigi wa kotoshi wa insubu de okonawa remasu",
            "tan kenkyuusha wa takusan no kikou kara寄与 shimashita",
            "datasetto wa iroiro na supiicha kara naru gimu wo fukumu",
            "seikaku to sokudo wa dochira mo juyou desu",
            "watashitachi wa ikutsu ka no tachiba wo hikakus shimasu",
            "kekka wa korekara no ouyou ni motarasu yume saga arimasu",
            "kono ronbun wa nisen-nijūgo nen ni happyou sare mashita",
            "arugorizu wa iron na gogen pair ni shouka shimasu",
        ]
        refs = ja_refs
    elif lang_pair == "en-zh":
        zh_refs = [
            "nihao huanying lai dao zhege yanjiang",
            "jintian women taolun jiqi fanyi de zuixin fazhan",
            "gai xitong ke yi yi zhengrshijian jinxing kouyi",
            "zhe xiang yanjiu zai Bula ge da xue jinxing",
            "jieguo biaoming bi zhiqian de fangfa you mingxian gaijin",
            "zidong yuyin shibie yi jing fasheng juli jinshen",
            "shenjingwangluo yijing geming le jiqi fanyi",
            "tongchuan fanyi xuyao di yanche",
            "pinggu zhibiao bi xu kekao",
            "zhe xiang gongzuo dedao oumeng zhichi",
            "moxing yi xiaokua jieduan chuli yuyin",
            "fanyi zhiliang quejue yu duo zhong yinsu",
            "jinnianhui zai Weina juxing",
            "lai zi duo ge jigou de yanji zhe zuole gongxian",
            "shujuji baohanyou lai zi bu tong fayanren de yuyin",
            "zhunque he sudu dou hen zhongyao",
            "women bijiao le ji zhong butong fangfa",
            "jieguo wei wei lai yingyong ti gong le youli",
            "zhe pian lunwen zai 2025 nian fabiao",
            "suanfa shiying ge zhong yuyan hezuo",
        ]
        refs = zh_refs
    else:
        refs = de_refs

    segments = []
    for i in range(n_segments):
        src_idx = i % len(en_sources)
        ref_idx = i % len(refs)
        src_len = len(tokenize(en_sources[src_idx]))
        ref_len = len(tokenize(refs[ref_idx]))
        # Audio duration: src_len * avg_word_duration + silence
        audio_duration = src_len * 500.0 + _uniform(100, 500)

        segments.append({
            "index": i,
            "source": f"seg_{lang_pair}_{i:04d}",
            "src_text": en_sources[src_idx],
            "ref_text": refs[ref_idx],
            "src_words": src_len,
            "ref_words": ref_len,
            "audio_duration_ms": audio_duration,
        })

    return segments


def generate_system(segments, system_id, quality=0.85, latency_style="normal"):
    """
    Generate emission delays for one simulated system.

    Args:
        segments: list of segment dicts
        system_id: unique system identifier
        quality: probability of emitting correct words (0-1)
        latency_style: emission pattern type

    Returns:
        List of dicts (one per segment) in JSONL format
    """
    instances = []

    for seg in segments:
        ref_words = tokenize(seg["ref_text"])
        n_ref = len(ref_words)
        src_dur = seg["audio_duration_ms"]
        gamma = n_ref / src_dur if src_dur > 0 else 1.0 / 1000.0

        delays = []

        if latency_style == "normal":
            # Normal simultaneous: words emitted progressively with small bursts
            # Emulate realistic simultaneous behavior: words arrive in groups
            progress = 0.0
            for i in range(n_ref):
                # Advance progress through source
                progress += _uniform(0.8, 1.2) / gamma
                # Start after 20-40% of source duration
                start_offset = src_dur * _uniform(0.2, 0.4)
                d = start_offset + progress
                # Add small jitter
                d += _uniform(-0.05 * src_dur, 0.05 * src_dur)
                delays.append(max(0.0, d))

        elif latency_style == "degenerate":
            # Degenerate: emit first ~20% of words in quick burst, rest offline
            n_prefix = max(1, int(n_ref * 0.2))
            for i in range(n_ref):
                if i < n_prefix:
                    # Prefix: fast burst, all words within 30% of source duration
                    frac = i / max(1, n_prefix - 1)
                    d = src_dur * _uniform(0.25, 0.35) * frac
                    d += _uniform(-20, 20)
                    delays.append(max(0.0, d))
                else:
                    # Tail: offline emission (after segment end)
                    offline_start = src_dur + _uniform(50, 200)
                    remaining = i - n_prefix
                    per_word = _uniform(0.5 * src_dur / n_ref, 2.0 * src_dur / n_ref)
                    d = offline_start + remaining * per_word + _uniform(-30, 30)
                    delays.append(d)

        elif latency_style == "fast":
            # Very low latency: starts very early
            for i in range(n_ref):
                start_offset = src_dur * _uniform(0.05, 0.15)
                progress = (i / gamma) * _uniform(0.7, 1.0)
                d = start_offset + progress
                d += _uniform(-0.03 * src_dur, 0.03 * src_dur)
                delays.append(max(0.0, d))

        elif latency_style == "slow":
            # Higher latency: waits longer before starting
            for i in range(n_ref):
                start_offset = src_dur * _uniform(0.5, 0.7)
                progress = i / gamma
                d = start_offset + progress
                d += _uniform(-0.08 * src_dur, 0.08 * src_dur)
                delays.append(max(0.0, d))

        elif latency_style == "aggressive":
            # Wait until near end, then burst all at once
            wait_time = src_dur * _uniform(0.88, 0.97)
            for i in range(n_ref):
                d = wait_time + _uniform(-10, 10)
                delays.append(max(0.0, d))

        elif latency_style == "moderate":
            # Between normal and slow
            for i in range(n_ref):
                start_offset = src_dur * _uniform(0.35, 0.5)
                progress = i / gamma * _uniform(0.85, 1.1)
                d = start_offset + progress
                d += _uniform(-0.06 * src_dur, 0.06 * src_dur)
                delays.append(max(0.0, d))

        elif latency_style == "very_slow":
            # Very high latency
            for i in range(n_ref):
                start_offset = src_dur * _uniform(0.7, 0.85)
                progress = i / gamma * _uniform(1.0, 1.3)
                d = start_offset + progress
                d += _uniform(-0.1 * src_dur, 0.1 * src_dur)
                delays.append(max(0.0, d))

        # Generate prediction with some quality noise
        if quality > 0.99:
            prediction = " ".join(ref_words)
        else:
            pred_words = []
            for w in ref_words:
                if random.random() < quality:
                    pred_words.append(w)
                else:
                    candidates = ["word", "term", "phrase", "text", "speech", "data", "model"]
                    pred_words.append(random.choice(candidates))
            prediction = " ".join(pred_words)

        instance = {
            "source": seg["source"],
            "prediction": prediction,
            "reference": seg["ref_text"],
            "delays": [round(d, 1) for d in delays],
            "source_length": round(src_dur, 1),
        }
        instances.append(instance)

    return instances


def create_synthetic_dataset(output_dir):
    """Create a full synthetic dataset with multiple systems."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate reference corpus
    segments = generate_reference_corpus(n_segments=100, lang_pair="en-de")
    en_sources = [seg["src_text"] for seg in segments]
    de_refs = [seg["ref_text"] for seg in segments]

    # Write reference files
    (output_dir / "references.txt").write_text("\n".join(de_refs) + "\n")
    (output_dir / "sources.txt").write_text("\n".join(en_sources) + "\n")

    # System configurations
    # Create a diverse set of systems with different latency styles
    systems = [
        # Normal systems (well-behaved simultaneous)
        {"id": "normal_fast", "style": "fast", "quality": 0.90, "n_teams": 3},
        {"id": "normal_moderate", "style": "moderate", "quality": 0.85, "n_teams": 3},
        {"id": "normal_slow", "style": "slow", "quality": 0.80, "n_teams": 2},

        # Degenerate systems (emit prefix cheaply, finish offline)
        {"id": "degenerate", "style": "degenerate", "quality": 0.85, "n_teams": 2},

        # Very high latency systems
        {"id": "aggressive", "style": "aggressive", "quality": 0.82, "n_teams": 1},
        {"id": "very_slow", "style": "very_slow", "quality": 0.78, "n_teams": 2},
    ]

    system_files = {}
    for sys_cfg in systems:
        for team_i in range(sys_cfg["n_teams"]):
            team_id = f"team_{sys_cfg['id']}_{team_i}"
            instances = generate_system(
                segments,
                system_id=team_id,
                quality=sys_cfg["quality"],
                latency_style=sys_cfg["style"],
            )
            out_file = output_dir / f"{team_id}.jsonl"
            with open(out_file, "w") as f:
                for inst in instances:
                    f.write(json.dumps(inst, ensure_ascii=False) + "\n")
            system_files[team_id] = {
                "path": str(out_file),
                "style": sys_cfg["style"],
                "quality": sys_cfg["quality"],
            }

    # Write manifest
    manifest = {
        "segments": segments,
        "systems": system_files,
    }
    with open(output_dir / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"Created synthetic dataset at {output_dir}")
    print(f"  {len(segments)} segments")
    print(f"  {len(system_files)} systems")
    return manifest


if __name__ == "__main__":
    import sys
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "data/synthetic_shortform"
    create_synthetic_dataset(output_dir)

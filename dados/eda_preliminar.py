#!/usr/bin/env python3
"""
EDA preliminar para os dados do hackathon COR.

Objetivo:
- gerar analise exploratoria para cada arquivo CSV/TXT em `dados/`;
- destacar features uteis para os desafios de transporte + pluviometria;
- produzir relatorios por arquivo e um resumo consolidado.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
import warnings
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

import numpy as np
import pandas as pd

KEYWORD_TAGS: Dict[str, Sequence[str]] = {
    "temporal": (
        "data",
        "date",
        "hora",
        "time",
        "timestamp",
        "inicio",
        "fim",
        "start",
        "end",
        "arrival",
        "departure",
        "calendar",
        "headway",
    ),
    "spatial": (
        "lat",
        "lon",
        "latitude",
        "longitude",
        "shape",
        "bairro",
        "logradouro",
        "trecho",
        "geo",
        "mapa",
        "x",
        "y",
        "endereco",
        "bacia",
        "hidro",
        "estacao",
    ),
    "transport": (
        "onibus",
        "bus",
        "linha",
        "route",
        "trip",
        "stop",
        "parada",
        "servico",
        "service",
        "agency",
        "direcao",
        "direction",
        "itiner",
        "frota",
        "faixa",
        "brs",
        "gps",
    ),
    "weather": (
        "chuva",
        "pluv",
        "alerta",
        "estacao",
        "alag",
        "desliz",
        "inunda",
        "suscet",
        "hidro",
        "bacia",
        "clima",
        "weather",
    ),
    "impact": (
        "impact",
        "risco",
        "ocorr",
        "desvio",
        "interrup",
        "atraso",
        "delay",
        "lotacao",
        "velocidade",
        "estagio",
        "evento",
    ),
}

JOIN_HINTS: Dict[str, str] = {
    "route_id": "Join GTFS: routes.txt <-> trips.txt <-> fare_rules.txt",
    "trip_id": "Join GTFS: trips.txt <-> stop_times.txt <-> frequencies.txt",
    "shape_id": "Join GTFS/linhas: shapes.txt <-> trips.txt <-> itinerarios",
    "stop_id": "Join GTFS/paradas: stops.txt <-> stop_times.txt <-> Paradas.csv",
    "service_id": "Join GTFS: calendar.txt <-> calendar_dates.txt <-> trips.txt",
    "agency_id": "Join GTFS: agency.txt <-> routes.txt",
    "cod_bairro": "Join territorial: CADLOG/Hidrografia/Sub-bacias",
    "bairro": "Join territorial por nome de bairro (validar padronizacao)",
    "ap": "Join espacial por Area de Planejamento",
    "est": "Join estacoes de chuva (Alerta Rio)",
    "cod": "Possivel chave de codificacao (validar dicionario)",
}

DATETIME_REGEX = re.compile(
    r"(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}"
    r"(?:[ T]\d{1,2}:\d{2}(?::\d{2})?(?:[+-]\d{2}:?\d{2}|Z)?)?"
    r"|\d{1,2}/\d{1,2}/\d{2,4}"
    r"(?:[ T]\d{1,2}:\d{2}(?::\d{2})?(?:[+-]\d{2}:?\d{2}|Z)?)?"
    r"|\d{8})"
)


def normalize_text(value: Any) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", ascii_text).strip().lower()


def slugify(value: str) -> str:
    clean = normalize_text(value).replace("/", "__")
    clean = re.sub(r"[^a-z0-9_]+", "_", clean)
    clean = re.sub(r"_+", "_", clean).strip("_")
    return clean or "arquivo"


def truncate(value: Any, size: int = 50) -> str:
    text = str(value)
    if len(text) <= size:
        return text
    return text[: size - 3] + "..."


def detect_delimiter(file_path: Path) -> str:
    sample = file_path.read_text(encoding="utf-8-sig", errors="ignore")[:65536]
    if not sample:
        return ","
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        return dialect.delimiter
    except csv.Error:
        header = sample.splitlines()[0] if sample.splitlines() else sample
        candidates = [",", ";", "\t", "|"]
        counts = {delimiter: header.count(delimiter) for delimiter in candidates}
        best = max(counts, key=counts.get)
        return best if counts[best] > 0 else ","


def discover_input_files(data_dir: Path) -> List[Path]:
    files: List[Path] = []
    for extension in (".csv", ".txt"):
        files.extend(data_dir.rglob(f"*{extension}"))
    return sorted({file for file in files if file.is_file()})


def safe_read_csv(file_path: Path, delimiter: str, nrows: int | None) -> pd.DataFrame:
    kwargs = {
        "sep": delimiter,
        "encoding": "utf-8-sig",
        "low_memory": False,
        "nrows": nrows,
        "on_bad_lines": "skip",
    }
    try:
        return pd.read_csv(file_path, **kwargs)
    except TypeError:
        kwargs.pop("on_bad_lines", None)
        return pd.read_csv(file_path, **kwargs)


def read_dataset(
    file_path: Path,
    large_file_mb: float,
    max_rows_large_file: int,
) -> Tuple[pd.DataFrame, str, bool]:
    delimiter = detect_delimiter(file_path)
    size_mb = file_path.stat().st_size / (1024 * 1024)
    nrows = max_rows_large_file if size_mb >= large_file_mb else None
    sampled = nrows is not None

    try:
        dataframe = safe_read_csv(file_path, delimiter, nrows)
    except Exception:
        fallback_delimiters = [",", ";", "\t", "|"]
        dataframe = None
        for fallback in fallback_delimiters:
            if fallback == delimiter:
                continue
            try:
                dataframe = safe_read_csv(file_path, fallback, nrows)
                delimiter = fallback
                break
            except Exception:
                continue
        if dataframe is None:
            raise

    return dataframe, delimiter, sampled


def clean_series(series: pd.Series) -> pd.Series:
    if pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series):
        cleaned = series.astype("string").str.strip()
        return cleaned.replace("", pd.NA)
    return series


def datetime_pattern_ratio(values: pd.Series) -> float:
    if values.empty:
        return 0.0
    text_values = values.astype("string")
    matches = text_values.str.fullmatch(DATETIME_REGEX, na=False)
    return float(matches.mean())


def parse_datetime_values(values: pd.Series) -> pd.Series:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=UserWarning)
        warnings.simplefilter("ignore", category=FutureWarning)
        parsed_default = pd.to_datetime(values, errors="coerce", dayfirst=False)
        parsed_dayfirst = pd.to_datetime(values, errors="coerce", dayfirst=True)
    return parsed_default if parsed_default.notna().mean() >= parsed_dayfirst.notna().mean() else parsed_dayfirst


def infer_semantic_type(series: pd.Series) -> str:
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"

    cleaned = clean_series(series).dropna()
    if cleaned.empty:
        return "empty"

    sample = cleaned.astype("string").head(5000)
    if sample.str.fullmatch(r"\d{1,2}:\d{2}:\d{2}").mean() >= 0.85:
        return "gtfs_time"

    numeric_like = pd.to_numeric(sample.str.replace(",", ".", regex=False), errors="coerce")
    if numeric_like.notna().mean() >= 0.92:
        return "numeric"

    if datetime_pattern_ratio(sample) >= 0.60:
        datetime_like = parse_datetime_values(sample)
        if datetime_like.notna().mean() >= 0.80:
            return "datetime"

    unique_ratio = float(sample.nunique()) / max(len(sample), 1)
    if sample.nunique() <= 60 or unique_ratio <= 0.20:
        return "categorical"
    return "text"


def infer_tags(column_name: str) -> List[str]:
    normalized = normalize_text(column_name)
    tokens = {token for token in re.split(r"[^a-z0-9]+", normalized) if token}

    def matches(keyword: str) -> bool:
        keyword_norm = normalize_text(keyword)
        if len(keyword_norm) <= 3:
            return keyword_norm in tokens
        return keyword_norm in normalized

    tags: List[str] = []
    for tag, keywords in KEYWORD_TAGS.items():
        if any(matches(keyword) for keyword in keywords):
            tags.append(tag)
    return tags


def infer_join_hints(column_name: str) -> List[str]:
    normalized = normalize_text(column_name).replace(" ", "_")
    tokens = [token for token in re.split(r"[^a-z0-9]+", normalized) if token]
    token_set = set(tokens)
    hints: List[str] = []
    for key, hint in JOIN_HINTS.items():
        key_norm = normalize_text(key).replace(" ", "_")
        if len(key_norm) <= 3:
            if key_norm == "cod":
                if any(token.startswith("cod") for token in tokens):
                    hints.append(hint)
            elif key_norm in token_set:
                hints.append(hint)
            continue

        if normalized == key_norm or key_norm in normalized:
            hints.append(hint)
    return hints


def score_feature(
    column_name: str,
    semantic_type: str,
    missing_pct: float,
    unique_ratio: float,
    nunique: int,
    total_rows: int,
    tags: Sequence[str],
) -> Tuple[int, List[str], str]:
    score = 0
    reasons: List[str] = []

    if missing_pct <= 10:
        score += 3
        reasons.append("baixo missing")
    elif missing_pct <= 30:
        score += 2
        reasons.append("missing moderado")
    elif missing_pct <= 60:
        score += 1
    elif missing_pct >= 90:
        score -= 3
        reasons.append("missing muito alto")

    if semantic_type in {"numeric", "datetime", "gtfs_time"}:
        score += 3
        reasons.append(f"tipo {semantic_type}")
    elif semantic_type == "categorical":
        score += 2
    elif semantic_type == "text":
        score += 0
    elif semantic_type == "empty":
        score -= 5
        reasons.append("coluna vazia")

    for tag in tags:
        if tag == "transport":
            score += 4
            reasons.append("sinal operacional de transporte")
        elif tag == "weather":
            score += 4
            reasons.append("sinal de chuva/hidrologia")
        elif tag == "temporal":
            score += 3
            reasons.append("sinal temporal")
        elif tag == "spatial":
            score += 3
            reasons.append("sinal espacial")
        elif tag == "impact":
            score += 3
            reasons.append("possivel variavel de impacto")

    normalized = normalize_text(column_name)
    is_key_like = bool(
        re.search(r"(^id$|_id$|^cod|^codigo|^objectid$|^fid$|^shape_id$|^trip_id$|^route_id$|^stop_id$)", normalized)
    )
    if is_key_like:
        score += 2
        reasons.append("boa candidata a chave de join")

    if nunique <= 1:
        score -= 6
        reasons.append("sem variacao")

    if unique_ratio > 0.98 and total_rows > 100:
        if is_key_like:
            score += 1
            reasons.append("chave quase unica para ligacao entre bases")
        else:
            score -= 2
            reasons.append("cardinalidade muito alta")

    if unique_ratio < 0.005 and semantic_type in {"categorical", "text"} and total_rows > 1000:
        score -= 1
        reasons.append("pouca variacao informacional")

    if score >= 11:
        priority = "alta"
    elif score >= 7:
        priority = "media"
    else:
        priority = "baixa"

    deduped_reasons = list(dict.fromkeys(reasons))
    return score, deduped_reasons[:5], priority


def numeric_summary(series: pd.Series) -> Tuple[float | None, float | None, float | None, float | None, float | None]:
    numeric = pd.to_numeric(clean_series(series), errors="coerce")
    numeric = numeric.dropna()
    if numeric.empty:
        return None, None, None, None, None
    return (
        float(numeric.min()),
        float(numeric.quantile(0.25)),
        float(numeric.median()),
        float(numeric.quantile(0.75)),
        float(numeric.max()),
    )


def gtfs_time_to_seconds(value: str) -> int | None:
    try:
        parts = value.split(":")
        if len(parts) != 3:
            return None
        hour, minute, second = (int(part) for part in parts)
        return hour * 3600 + minute * 60 + second
    except Exception:
        return None


def temporal_summary(series: pd.Series, semantic_type: str) -> Tuple[str | None, str | None]:
    cleaned = clean_series(series).dropna().astype("string")
    if cleaned.empty:
        return None, None

    if semantic_type == "gtfs_time":
        values = cleaned.head(20000).tolist()
        seconds = [gtfs_time_to_seconds(value) for value in values]
        seconds = [value for value in seconds if value is not None]
        if not seconds:
            return None, None
        min_sec = min(seconds)
        max_sec = max(seconds)
        min_text = f"{min_sec // 3600:02d}:{(min_sec % 3600) // 60:02d}:{min_sec % 60:02d}"
        max_text = f"{max_sec // 3600:02d}:{(max_sec % 3600) // 60:02d}:{max_sec % 60:02d}"
        return min_text, max_text

    sample = cleaned.head(20000)
    if datetime_pattern_ratio(sample) < 0.60:
        return None, None

    datetimes = parse_datetime_values(sample)
    datetimes = datetimes.dropna()
    if datetimes.empty:
        return None, None
    return str(datetimes.min()), str(datetimes.max())


def top_values(series: pd.Series, limit: int = 3) -> str:
    cleaned = clean_series(series).dropna().astype("string")
    if cleaned.empty:
        return ""
    top = cleaned.value_counts(dropna=True).head(limit)
    return "; ".join(f"{truncate(value, 35)} ({count})" for value, count in top.items())


def build_column_profiles(dataframe: pd.DataFrame) -> pd.DataFrame:
    rows = len(dataframe)
    profiles: List[Dict[str, Any]] = []

    for column in dataframe.columns:
        raw_series = dataframe[column]
        cleaned_series = clean_series(raw_series)
        missing_count = int(cleaned_series.isna().sum())
        missing_pct = (missing_count / rows * 100) if rows else 0.0

        non_null = cleaned_series.dropna()
        nunique = int(non_null.nunique()) if not non_null.empty else 0
        unique_ratio = (nunique / rows) if rows else 0.0

        semantic_type = infer_semantic_type(cleaned_series)
        tags = infer_tags(column)
        join_hints = infer_join_hints(column)
        score, reasons, priority = score_feature(
            column_name=column,
            semantic_type=semantic_type,
            missing_pct=missing_pct,
            unique_ratio=unique_ratio,
            nunique=nunique,
            total_rows=rows,
            tags=tags,
        )

        q_min, q_25, q_50, q_75, q_max = numeric_summary(cleaned_series) if semantic_type == "numeric" else (None, None, None, None, None)
        t_min, t_max = temporal_summary(cleaned_series, semantic_type) if semantic_type in {"datetime", "gtfs_time"} else (None, None)

        profiles.append(
            {
                "column": column,
                "semantic_type": semantic_type,
                "missing_count": missing_count,
                "missing_pct": round(missing_pct, 3),
                "nunique": nunique,
                "unique_ratio": round(unique_ratio, 6),
                "score": score,
                "priority": priority,
                "tags": "|".join(tags),
                "join_hints": " | ".join(join_hints),
                "reasons": " | ".join(reasons),
                "top_values": top_values(cleaned_series),
                "min": q_min,
                "q25": q_25,
                "median": q_50,
                "q75": q_75,
                "max": q_max,
                "time_min": t_min,
                "time_max": t_max,
            }
        )

    profile_df = pd.DataFrame(profiles)
    if profile_df.empty:
        return profile_df
    return profile_df.sort_values(["score", "missing_pct", "nunique"], ascending=[False, True, False]).reset_index(drop=True)


def evaluate_dataset_fit(profile_df: pd.DataFrame) -> Dict[str, Any]:
    tags: set[str] = set()
    for raw_tags in profile_df.get("tags", []):
        if not isinstance(raw_tags, str) or not raw_tags:
            continue
        tags.update(tag for tag in raw_tags.split("|") if tag)

    score_challenge_ii = 0
    score_challenge_ii += 3 if "transport" in tags else 0
    score_challenge_ii += 2 if "spatial" in tags else 0
    score_challenge_ii += 2 if "temporal" in tags else 0
    score_challenge_ii += 2 if "impact" in tags else 0
    score_challenge_ii += 1 if "weather" in tags else 0

    score_challenge_iii = 0
    score_challenge_iii += 3 if "weather" in tags else 0
    score_challenge_iii += 2 if "temporal" in tags else 0
    score_challenge_iii += 2 if "spatial" in tags else 0
    score_challenge_iii += 2 if "impact" in tags else 0
    score_challenge_iii += 1 if "transport" in tags else 0

    def label(score: int) -> str:
        if score >= 8:
            return "forte"
        if score >= 5:
            return "moderado"
        return "fraco"

    return {
        "challenge_ii_score": score_challenge_ii,
        "challenge_ii_fit": label(score_challenge_ii),
        "challenge_iii_score": score_challenge_iii,
        "challenge_iii_fit": label(score_challenge_iii),
        "tags_detected": "|".join(sorted(tags)),
    }


def top_correlations(dataframe: pd.DataFrame, profile_df: pd.DataFrame, limit: int = 8) -> List[Dict[str, Any]]:
    numeric_columns = profile_df.loc[profile_df["semantic_type"] == "numeric", "column"].tolist()
    if len(numeric_columns) < 2:
        return []

    numeric_df = dataframe[numeric_columns].copy()
    for column in numeric_columns:
        numeric_df[column] = pd.to_numeric(clean_series(numeric_df[column]), errors="coerce")
    corr = numeric_df.corr(numeric_only=True)
    if corr.empty:
        return []

    pairs: List[Dict[str, Any]] = []
    cols = corr.columns.tolist()
    for i, col_a in enumerate(cols):
        for col_b in cols[i + 1 :]:
            value = corr.at[col_a, col_b]
            if pd.isna(value):
                continue
            pairs.append({"col_a": col_a, "col_b": col_b, "corr": float(value), "abs_corr": abs(float(value))})

    pairs.sort(key=lambda item: item["abs_corr"], reverse=True)
    return pairs[:limit]


def write_markdown_report(
    report_path: Path,
    relative_path: Path,
    delimiter: str,
    sampled: bool,
    row_count: int,
    column_count: int,
    duplicate_rows: int,
    profile_df: pd.DataFrame,
    fit: Dict[str, Any],
    correlations: List[Dict[str, Any]],
) -> None:
    top_features = profile_df[profile_df["priority"].isin(["alta", "media"])].head(15)
    high_missing = profile_df[profile_df["missing_pct"] >= 80].head(15)
    low_signal = profile_df[(profile_df["score"] < 4) | (profile_df["priority"] == "baixa")].head(15)

    lines: List[str] = []
    lines.append(f"# EDA preliminar: {relative_path.as_posix()}")
    lines.append("")
    lines.append("## Resumo")
    lines.append(f"- Linhas analisadas: {row_count}")
    lines.append(f"- Colunas: {column_count}")
    lines.append(f"- Delimitador detectado: `{delimiter}`")
    lines.append(f"- Duplicatas de linha (na amostra): {duplicate_rows}")
    lines.append(f"- Amostragem aplicada: {'sim' if sampled else 'nao'}")
    lines.append(f"- Aderencia ao Desafio II (desvios/impactos SPPO): {fit['challenge_ii_fit']} ({fit['challenge_ii_score']}/10)")
    lines.append(f"- Aderencia ao Desafio III (alerta preditivo de ocorrencias): {fit['challenge_iii_fit']} ({fit['challenge_iii_score']}/10)")
    lines.append(f"- Tags detectadas: {fit['tags_detected'] or 'nenhuma'}")
    lines.append("")
    lines.append("## Features recomendadas (alta/media)")
    if top_features.empty:
        lines.append("- Nenhuma feature com prioridade media/alta.")
    else:
        lines.append("| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |")
        lines.append("|---|---:|---|---|---:|---:|---|---|")
        for _, row in top_features.iterrows():
            lines.append(
                "| {column} | {score} | {priority} | {semantic_type} | {missing_pct:.2f} | {unique_ratio:.4f} | {tags} | {reasons} |".format(
                    column=str(row["column"]),
                    score=int(row["score"]),
                    priority=row["priority"],
                    semantic_type=row["semantic_type"],
                    missing_pct=float(row["missing_pct"]),
                    unique_ratio=float(row["unique_ratio"]),
                    tags=row["tags"] or "-",
                    reasons=truncate(row["reasons"] or "-", 80),
                )
            )
    lines.append("")
    lines.append("## Colunas para limpeza/validacao")
    if high_missing.empty and low_signal.empty:
        lines.append("- Sem alertas principais.")
    else:
        if not high_missing.empty:
            lines.append("- Missing >= 80%:")
            for _, row in high_missing.iterrows():
                lines.append(f"  - {row['column']} ({row['missing_pct']:.2f}%)")
        if not low_signal.empty:
            lines.append("- Baixo sinal para modelagem (prioridade baixa):")
            for _, row in low_signal.iterrows():
                lines.append(f"  - {row['column']} (score={int(row['score'])})")
    lines.append("")
    lines.append("## Correlacoes numericas (absolutas)")
    if not correlations:
        lines.append("- Menos de 2 colunas numericas com correlacao calculavel.")
    else:
        lines.append("| coluna_a | coluna_b | correlacao |")
        lines.append("|---|---|---:|")
        for item in correlations:
            lines.append(f"| {item['col_a']} | {item['col_b']} | {item['corr']:.4f} |")
    lines.append("")
    lines.append("## Proximos passos sugeridos")
    lines.append("- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.")
    lines.append("- Construir features espaco-temporais por trecho/linha/parada.")
    lines.append("- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.")

    report_path.write_text("\n".join(lines), encoding="utf-8")


def analyze_single_file(
    file_path: Path,
    data_dir: Path,
    output_dir: Path,
    large_file_mb: float,
    max_rows_large_file: int,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    dataframe, delimiter, sampled = read_dataset(file_path, large_file_mb=large_file_mb, max_rows_large_file=max_rows_large_file)
    row_count, column_count = dataframe.shape
    duplicate_rows = int(dataframe.duplicated().sum()) if row_count > 0 else 0

    profile_df = build_column_profiles(dataframe)
    fit = evaluate_dataset_fit(profile_df)
    correlations = top_correlations(dataframe, profile_df)

    relative_path = file_path.relative_to(data_dir)
    output_key = slugify(relative_path.as_posix())
    per_file_dir = output_dir / "por_arquivo"
    per_file_dir.mkdir(parents=True, exist_ok=True)

    profile_csv_path = per_file_dir / f"{output_key}__features.csv"
    profile_df.to_csv(profile_csv_path, index=False)

    metadata_path = per_file_dir / f"{output_key}__metadata.json"
    metadata = {
        "arquivo": relative_path.as_posix(),
        "linhas_analisadas": row_count,
        "colunas": column_count,
        "duplicatas_linha": duplicate_rows,
        "delimitador": delimiter,
        "amostragem_aplicada": sampled,
        **fit,
    }
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    markdown_path = per_file_dir / f"{output_key}__resumo.md"
    write_markdown_report(
        report_path=markdown_path,
        relative_path=relative_path,
        delimiter=delimiter,
        sampled=sampled,
        row_count=row_count,
        column_count=column_count,
        duplicate_rows=duplicate_rows,
        profile_df=profile_df,
        fit=fit,
        correlations=correlations,
    )

    enriched = profile_df.copy()
    enriched.insert(0, "dataset", relative_path.as_posix())

    summary = {
        "dataset": relative_path.as_posix(),
        "rows_analyzed": row_count,
        "columns": column_count,
        "sampled": sampled,
        "delimiter": delimiter,
        "duplicate_rows": duplicate_rows,
        "challenge_ii_score": fit["challenge_ii_score"],
        "challenge_ii_fit": fit["challenge_ii_fit"],
        "challenge_iii_score": fit["challenge_iii_score"],
        "challenge_iii_fit": fit["challenge_iii_fit"],
        "high_priority_features": int((profile_df["priority"] == "alta").sum()),
        "medium_priority_features": int((profile_df["priority"] == "media").sum()),
        "tags_detected": fit["tags_detected"],
    }
    return enriched, summary


def write_consolidated_outputs(
    output_dir: Path,
    feature_frames: Iterable[pd.DataFrame],
    dataset_summaries: List[Dict[str, Any]],
) -> None:
    non_empty_feature_frames = [frame for frame in feature_frames if not frame.empty]
    if non_empty_feature_frames:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=FutureWarning)
            consolidated_features = pd.concat(non_empty_feature_frames, ignore_index=True)
    else:
        consolidated_features = pd.DataFrame()
    consolidated_summary = pd.DataFrame(dataset_summaries).sort_values(
        ["challenge_ii_score", "challenge_iii_score", "high_priority_features"],
        ascending=[False, False, False],
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    if not consolidated_features.empty:
        consolidated_features.to_csv(output_dir / "resumo_features_prioritarias.csv", index=False)
        top_global = consolidated_features[consolidated_features["priority"].isin(["alta", "media"])].copy()
        top_global = top_global.sort_values(["score", "missing_pct"], ascending=[False, True]).head(120)
        top_global.to_csv(output_dir / "top_features_globais.csv", index=False)

    consolidated_summary.to_csv(output_dir / "resumo_datasets.csv", index=False)

    markdown_lines: List[str] = []
    markdown_lines.append("# Resumo executivo EDA (transporte + pluviometria)")
    markdown_lines.append("")
    markdown_lines.append("## Datasets com maior aderencia aos desafios")
    if consolidated_summary.empty:
        markdown_lines.append("- Nenhum dataset analisado.")
    else:
        markdown_lines.append("| dataset | desafio_ii | desafio_iii | features_alta | features_media | amostrado |")
        markdown_lines.append("|---|---:|---:|---:|---:|---|")
        for _, row in consolidated_summary.head(25).iterrows():
            markdown_lines.append(
                f"| {row['dataset']} | {row['challenge_ii_score']} | {row['challenge_iii_score']} | "
                f"{row['high_priority_features']} | {row['medium_priority_features']} | {'sim' if row['sampled'] else 'nao'} |"
            )

    if not consolidated_features.empty:
        markdown_lines.append("")
        markdown_lines.append("## Top features globais")
        markdown_lines.append("| dataset | coluna | score | prioridade | tags |")
        markdown_lines.append("|---|---|---:|---|---|")
        top_rows = consolidated_features[consolidated_features["priority"].isin(["alta", "media"])].sort_values(
            ["score", "missing_pct"], ascending=[False, True]
        )
        for _, row in top_rows.head(40).iterrows():
            markdown_lines.append(
                f"| {row['dataset']} | {row['column']} | {int(row['score'])} | {row['priority']} | {row['tags'] or '-'} |"
            )

    (output_dir / "resumo_executivo.md").write_text("\n".join(markdown_lines), encoding="utf-8")


def resolve_user_files(data_dir: Path, provided: Sequence[str]) -> List[Path]:
    selected: List[Path] = []
    for raw in provided:
        candidate = Path(raw)
        if not candidate.is_absolute():
            candidate = data_dir / candidate
        if candidate.is_file():
            selected.append(candidate.resolve())
    return sorted(set(selected))


def parse_args() -> argparse.Namespace:
    default_data_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Gera EDA preliminar para arquivos CSV/TXT do hackathon COR.")
    parser.add_argument("--data-dir", type=Path, default=default_data_dir, help="Diretorio raiz dos dados.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=default_data_dir / "relatorios_eda",
        help="Diretorio de saida dos relatorios.",
    )
    parser.add_argument(
        "--large-file-mb",
        type=float,
        default=35.0,
        help="Acima desse tamanho (MB), analisa apenas uma amostra de linhas.",
    )
    parser.add_argument(
        "--max-rows-large-file",
        type=int,
        default=250_000,
        help="Numero maximo de linhas para arquivos grandes.",
    )
    parser.add_argument(
        "--file",
        action="append",
        default=[],
        help="Arquivo especifico para analisar (pode repetir). Se omitido, varre tudo.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data_dir = args.data_dir.resolve()
    output_dir = args.output_dir.resolve()

    if args.file:
        files = resolve_user_files(data_dir, args.file)
    else:
        files = discover_input_files(data_dir)

    files = [file for file in files if file.suffix.lower() in {".csv", ".txt"}]
    files = [file for file in files if output_dir not in file.parents]

    if not files:
        print("Nenhum arquivo CSV/TXT encontrado para analise.")
        return 1

    print(f"Iniciando EDA para {len(files)} arquivo(s)...")
    feature_frames: List[pd.DataFrame] = []
    summaries: List[Dict[str, Any]] = []
    errors: List[str] = []

    for idx, file_path in enumerate(files, start=1):
        relative = file_path.relative_to(data_dir) if file_path.is_relative_to(data_dir) else file_path
        print(f"[{idx}/{len(files)}] {relative}")
        try:
            feature_df, summary = analyze_single_file(
                file_path=file_path,
                data_dir=data_dir,
                output_dir=output_dir,
                large_file_mb=args.large_file_mb,
                max_rows_large_file=args.max_rows_large_file,
            )
            feature_frames.append(feature_df)
            summaries.append(summary)
            print(
                f"  -> concluido: alta={summary['high_priority_features']}, "
                f"media={summary['medium_priority_features']}, "
                f"DII={summary['challenge_ii_score']}, DIII={summary['challenge_iii_score']}"
            )
        except Exception as exc:
            message = f"{relative}: {exc}"
            errors.append(message)
            print(f"  -> erro: {exc}")

    write_consolidated_outputs(output_dir=output_dir, feature_frames=feature_frames, dataset_summaries=summaries)

    if errors:
        (output_dir / "erros_eda.txt").write_text("\n".join(errors), encoding="utf-8")
        print(f"Finalizado com {len(errors)} erro(s). Verifique: {output_dir / 'erros_eda.txt'}")
        return 2

    print(f"Finalizado sem erros. Relatorios em: {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

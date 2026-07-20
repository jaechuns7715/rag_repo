"""Build the redistributable NOVON USDA Foundation Foods knowledge pack.

The source archive is pinned to USDA FoodData Central's April 2026 JSON
release.  The generated pack contains search-oriented UTF-8 text shards, not
the original archive, and can be reproduced without network access once the
source archive has been downloaded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path


SOURCE_FILENAME = "FoodData_Central_foundation_food_json_2026-04-30.zip"
SOURCE_SHA256 = "186e988ec542e913f51ef62b86a47758e8cdd0d1dc3889e7b055581f3c09c77a"
SOURCE_URL = (
    "https://fdc.nal.usda.gov/fdc-datasets/"
    "FoodData_Central_foundation_food_json_2026-04-30.zip"
)
SOURCE_PAGE = "https://fdc.nal.usda.gov/download-datasets/"
LICENSE_PAGE = "https://fdc.nal.usda.gov/api-guide/"
PACK_ID = "food-nutrition-foundation"
PACK_VERSION = "2026.4.0"
PACK_FILENAME = f"{PACK_ID}-{PACK_VERSION}.zip"
FOODS_PER_SHARD = 20

# Conservative search aliases only.  These do not replace the USDA English
# description and are explicitly labelled as search aids in generated text.
SEARCH_ALIASES = {
    "apple": "사과", "apricot": "살구", "avocado": "아보카도",
    "banana": "바나나", "bean": "콩", "beef": "소고기",
    "blueberry": "블루베리", "bread": "빵", "broccoli": "브로콜리",
    "butter": "버터", "cabbage": "양배추", "carrot": "당근",
    "cheese": "치즈", "chicken": "닭고기", "chickpea": "병아리콩",
    "coffee": "커피", "corn": "옥수수", "cranberry": "크랜베리",
    "cucumber": "오이", "egg": "달걀", "fish": "생선",
    "garlic": "마늘", "grape": "포도", "grapefruit": "자몽",
    "hummus": "후무스", "lentil": "렌틸콩", "lettuce": "상추",
    "milk": "우유", "mushroom": "버섯", "oat": "귀리",
    "onion": "양파", "orange": "오렌지", "peach": "복숭아",
    "peanut": "땅콩", "pear": "배", "pepper": "고추",
    "pork": "돼지고기", "potato": "감자", "rice": "쌀",
    "salmon": "연어", "soy": "대두", "spinach": "시금치",
    "strawberry": "딸기", "sweet potato": "고구마", "tomato": "토마토",
    "tuna": "참치", "turkey": "칠면조", "walnut": "호두",
    "watermelon": "수박", "yogurt": "요거트",
    "raw": "생것", "cooked": "조리", "roasted": "구운",
    "boiled": "삶은", "frozen": "냉동", "canned": "통조림",
    "dried": "건조", "whole": "통째", "white": "흰색",
}


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _clean(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _search_aliases(description: str) -> list[str]:
    lowered = description.lower()
    aliases = {ko for en, ko in SEARCH_ALIASES.items() if en in lowered}
    return sorted(aliases)


def _format_number(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.10g}"
    return str(value)


def _food_text(food: dict) -> str:
    description = _clean(food.get("description"))
    aliases = _search_aliases(description)
    category = _clean((food.get("foodCategory") or {}).get("description"))
    lines = [
        f"식품명(USDA 원문): {description}",
        f"한국어 검색 보조어: {', '.join(aliases) if aliases else '없음(USDA 영문명을 사용)'}",
        f"FDC ID: {food.get('fdcId', '')}",
        f"자료 유형: {food.get('dataType', 'Foundation')}",
        f"식품 분류: {category}",
        f"공개일: {food.get('publicationDate', '')}",
        "출처: USDA FoodData Central Foundation Foods, 2026-04-30",
        "기준 안내: 영양소 값은 FoodData Central 레코드의 100 g 기준 값이며, "
        "별도 제공량은 아래 '제공량'을 함께 확인하십시오.",
        "주의: 이 자료는 일반적인 식품 성분 참고용이며 의료 진단·치료 또는 "
        "개인별 식단 처방을 대신하지 않습니다.",
        "",
        "영양소:",
    ]
    nutrients = sorted(
        food.get("foodNutrients") or [],
        key=lambda item: ((item.get("nutrient") or {}).get("rank", 999999), item.get("id", 0)),
    )
    for item in nutrients:
        nutrient = item.get("nutrient") or {}
        amount = _format_number(item.get("amount"))
        if not amount:
            continue
        detail = [
            f"{_clean(nutrient.get('name'))}: {amount} {_clean(nutrient.get('unitName'))}",
            f"영양소번호 {nutrient.get('number', '')}",
        ]
        for label, key in (("최소", "min"), ("중앙", "median"), ("최대", "max")):
            value = _format_number(item.get(key))
            if value:
                detail.append(f"{label} {value}")
        if item.get("dataPoints") is not None:
            detail.append(f"측정점 {item['dataPoints']}")
        lines.append("- " + "; ".join(detail))

    portions = food.get("foodPortions") or []
    if portions:
        lines.extend(["", "제공량:"])
        for portion in portions:
            measure = _clean((portion.get("measureUnit") or {}).get("name"))
            description_text = _clean(portion.get("portionDescription"))
            lines.append(
                "- " + " ".join(filter(None, [
                    _format_number(portion.get("amount")), measure, description_text,
                    f"= {_format_number(portion.get('gramWeight'))} g"
                    if portion.get("gramWeight") is not None else "",
                ]))
            )
    return "\n".join(lines).rstrip() + "\n"


def _zip_write(zf: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=(2026, 4, 30, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zf.writestr(info, data, compresslevel=9)


def build(source_archive: Path, output_dir: Path) -> tuple[Path, Path]:
    source_bytes = source_archive.read_bytes()
    actual_source_sha = _sha256(source_bytes)
    if actual_source_sha != SOURCE_SHA256:
        raise ValueError(
            f"USDA source SHA-256 mismatch: expected {SOURCE_SHA256}, got {actual_source_sha}"
        )

    with zipfile.ZipFile(source_archive) as source_zip:
        json_names = [name for name in source_zip.namelist() if name.lower().endswith(".json")]
        if len(json_names) != 1:
            raise ValueError(f"Expected one JSON source file, found {len(json_names)}")
        payload = json.loads(source_zip.read(json_names[0]).decode("utf-8"))
    source_items = payload.get("FoundationFoods")
    if not isinstance(source_items, list) or not source_items:
        raise ValueError("FoundationFoods list is missing or empty")
    null_item_count = sum(item is None for item in source_items)
    invalid_items = [item for item in source_items if item is not None and not isinstance(item, dict)]
    if invalid_items:
        raise ValueError(f"FoundationFoods contains {len(invalid_items)} unexpected non-object items")
    # USDA's April 2026 JSON currently contains 32 explicit null placeholders.
    # They carry no food data and are counted in the provenance metadata rather
    # than silently treated as foods.
    foods = [item for item in source_items if isinstance(item, dict)]
    if not foods:
        raise ValueError("FoundationFoods contains no food objects")
    foods = sorted(foods, key=lambda item: (_clean(item.get("description")).casefold(), item.get("fdcId", 0)))

    output_dir.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix="novon-usda-foundation-"))
    try:
        documents: list[dict] = []
        for start in range(0, len(foods), FOODS_PER_SHARD):
            shard_foods = foods[start:start + FOODS_PER_SHARD]
            shard_number = start // FOODS_PER_SHARD + 1
            relative = f"docs/foundation-foods-{shard_number:03d}.txt"
            header = (
                "NOVON 지식팩 — USDA FoodData Central Foundation Foods\n"
                f"릴리스: 2026-04-30 | 묶음: {shard_number} | 식품 수: {len(shard_foods)}\n"
                "라이선스: CC0-1.0 | 원본 값과 영문 식품명이 기준입니다.\n\n"
            )
            text = header + ("\n\n" + "=" * 72 + "\n\n").join(
                _food_text(food) for food in shard_foods
            )
            data = text.encode("utf-8")
            path = staging / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            documents.append({
                "path": relative,
                "title": f"USDA Foundation Foods 2026-04 ({shard_number:03d})",
                "sha256": _sha256(data),
                "metadata": {
                    "source_url": SOURCE_URL,
                    "source_page": SOURCE_PAGE,
                    "source_release": "2026-04-30",
                    "language": "en; Korean search aids",
                    "food_count": len(shard_foods),
                },
            })

        notice = (
            "USDA FoodData Central Foundation Foods\n\n"
            "Source: U.S. Department of Agriculture, Agricultural Research Service.\n"
            "Release: April 30, 2026.\n"
            f"Source file: {SOURCE_URL}\n"
            f"Source SHA-256: {SOURCE_SHA256}\n"
            f"License information: {LICENSE_PAGE}\n\n"
            "FoodData Central data are published under CC0 1.0 Universal. "
            "NOVON preserves the original English names and numeric values and adds "
            "Korean labels, conservative search aliases, source metadata, and safety notices.\n"
        ).encode("utf-8")
        notice_path = "docs/SOURCE_AND_LICENSE.txt"
        (staging / notice_path).write_bytes(notice)
        documents.append({
            "path": notice_path,
            "title": "USDA FoodData Central 출처 및 라이선스",
            "sha256": _sha256(notice),
            "metadata": {"source_url": SOURCE_PAGE, "language": "ko;en"},
        })

        manifest = {
            "format_version": 1,
            "id": PACK_ID,
            "name": "USDA 식품·영양 기초 데이터",
            "version": PACK_VERSION,
            "channel": "community",
            "publisher": "NOVON (derived from USDA FoodData Central)",
            "description": "USDA Foundation Foods 2026-04 영양성분 검색팩",
            "license": {
                "spdx_id": "CC0-1.0",
                "redistribution_allowed": True,
                "source_url": LICENSE_PAGE,
            },
            "source": {
                "publisher": "U.S. Department of Agriculture, Agricultural Research Service",
                "release": "2026-04-30",
                "url": SOURCE_URL,
                "sha256": SOURCE_SHA256,
                "food_count": len(foods),
                "source_item_count": len(source_items),
                "null_item_count": null_item_count,
            },
            "documents": documents,
        }
        manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
        pack_path = output_dir / PACK_FILENAME
        with zipfile.ZipFile(pack_path, "w") as output_zip:
            _zip_write(output_zip, "knowledge-pack.json", manifest_bytes)
            for document in documents:
                relative = document["path"]
                _zip_write(output_zip, relative, (staging / relative).read_bytes())

        release_manifest = {
            "pack_id": PACK_ID,
            "version": PACK_VERSION,
            "filename": pack_path.name,
            "sha256": _sha256(pack_path.read_bytes()),
            "size_bytes": pack_path.stat().st_size,
            "document_count": len(documents),
            "food_count": len(foods),
            "source_item_count": len(source_items),
            "null_item_count": null_item_count,
            "source": {
                "url": SOURCE_URL,
                "sha256": SOURCE_SHA256,
                "release": "2026-04-30",
            },
        }
        release_manifest_path = output_dir / f"{PACK_ID}-{PACK_VERSION}.manifest.json"
        release_manifest_path.write_text(
            json.dumps(release_manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return pack_path, release_manifest_path
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_archive", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    pack_path, manifest_path = build(args.source_archive, args.output_dir)
    print(pack_path)
    print(manifest_path)


if __name__ == "__main__":
    main()

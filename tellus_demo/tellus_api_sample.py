"""
Tellus APIによる検索とダウンロードの最小サンプル。
API_TOKEN, SEARCH_URL, DOWNLOAD_URL をセットして使用。
"""

import json
from pathlib import Path
from typing import Any, Dict, Optional

import requests

# ======= API設定（自分の値に置き換える） =======
API_TOKEN = "zlqfa5qpDDnLrJ9F*CXpxeAO5EEkJ9Lv"
SEARCH_URL = "https://api.tellusxdp.com/api/v1/origin/search"
DOWNLOAD_URL = "https://api.tellusxdp.com/api/v1/origin/download"
# ==============================================

def search_scenes(query: Dict[str, Any]) -> Dict[str, Any]:
    """Tellusの検索APIを叩いて、JSONレスポンスを返す"""
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    response = requests.post(SEARCH_URL, json=query, headers=headers, timeout=30)
    response.raise_for_status()
    results = response.json()
    print("=== 検索結果のJSON ===")
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return results


def extract_scene_id(search_results: Dict[str, Any]) -> Optional[str]:
    """検索結果の中から scene_id を取り出す"""
    try:
        # 結果が results -> [ {"sceneId": "abc123"} ] 形式だと仮定
        return search_results["results"][0]["sceneId"]
    except (KeyError, IndexError) as e:
        print("⚠️ sceneId を抽出できませんでした。レスポンス構造を確認してください。")
        return None


def download_scene(scene_id: str, output_dir: Path) -> Optional[Path]:
    """scene_id を使って画像をダウンロードする"""
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    params = {"sceneId": scene_id}

    output_dir.mkdir(parents=True, exist_ok=True)
    outfile = output_dir / f"{scene_id}.tif"

    try:
        with requests.get(DOWNLOAD_URL, params=params, headers=headers, stream=True, timeout=60) as resp:
            resp.raise_for_status()
            with outfile.open("wb") as fh:
                for chunk in resp.iter_content(chunk_size=8192):
                    if chunk:
                        fh.write(chunk)
        print(f"✅ ダウンロード完了: {outfile}")
        return outfile
    except Exception as e:
        print(f"❌ ダウンロードに失敗しました: {e}")
        return None


def main() -> None:
    # ▼クエリを設定（bbox や期間は自分の用途に合わせて変更可能）
    sample_query: Dict[str, Any] = {
        "bbox": [136.8, 35.1, 137.0, 35.2],
        "acquired": "2020-01-01/2020-12-31",
        "limit": 1
    }

    search_results = search_scenes(sample_query)
    scene_id = extract_scene_id(search_results)

    if scene_id:
        download_dir = Path(__file__).parent / "downloaded"
        download_scene(scene_id, download_dir)
    else:
        print("⚠️ scene_id が None のため、ダウンロードをスキップします。")


if __name__ == "__main__":
    main()

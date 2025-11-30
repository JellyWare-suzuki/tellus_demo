"""
Basic Tellus API search and download skeleton.
Fill API_TOKEN, SEARCH_URL, and DOWNLOAD_URL with the appropriate endpoints.
"""

import json
from pathlib import Path
from typing import Any, Dict

import requests

API_TOKEN = ""
SEARCH_URL = ""
DOWNLOAD_URL = ""


def search_scenes(query: Dict[str, Any]) -> Dict[str, Any]:
    """
    Call the Tellus search API and return JSON response.
    Replace SEARCH_URL and query payload with the correct schema for your account.
    """
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    # This payload is a placeholder. Adjust according to Tellus API docs.
    response = requests.post(SEARCH_URL, json=query, headers=headers, timeout=30)
    response.raise_for_status()
    results = response.json()
    print("Search response:", json.dumps(results, indent=2))
    return results


def download_scene(scene_id: str, output_dir: Path) -> Path:
    """
    Download a scene by its ID to the output directory.
    Replace DOWNLOAD_URL with the correct endpoint and parameters.
    """
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    params = {"sceneId": scene_id}
    output_dir.mkdir(parents=True, exist_ok=True)
    outfile = output_dir / f"{scene_id}.tif"

    with requests.get(DOWNLOAD_URL, params=params, headers=headers, stream=True, timeout=60) as resp:
        resp.raise_for_status()
        with outfile.open("wb") as fh:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    fh.write(chunk)

    print(f"Downloaded scene to {outfile}")
    return outfile


def main() -> None:
    # Example query skeleton; adapt fields to Tellus API specification.
    sample_query: Dict[str, Any] = {"limit": 1, "bbox": [0, 0, 1, 1]}
    search_results = search_scenes(sample_query)

    # Extract a scene ID from search_results according to the API response structure.
    scene_id = "scene-id-from-search-results"
    download_dir = Path(__file__).parent / "downloaded"
    download_scene(scene_id, download_dir)


if __name__ == "__main__":
    main()

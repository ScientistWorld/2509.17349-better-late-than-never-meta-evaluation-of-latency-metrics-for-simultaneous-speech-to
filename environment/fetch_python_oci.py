#!/usr/bin/env python3
"""Download a local OCI image archive from Quay for Apptainer builds."""

from __future__ import annotations

import json
import shutil
import tarfile
import tempfile
import urllib.request
from pathlib import Path


REGISTRY = "https://quay.io"
IMAGE = "fedora/fedora"
TAG = "41"
PLATFORM = ("linux", "amd64")
ARCHIVE_PATH = Path("/home/user/environment/fedora-41.oci.tar")

INDEX_ACCEPT = ", ".join(
    [
        "application/vnd.oci.image.index.v1+json",
        "application/vnd.docker.distribution.manifest.list.v2+json",
        "application/vnd.oci.image.manifest.v1+json",
        "application/vnd.docker.distribution.manifest.v2+json",
    ]
)
MANIFEST_ACCEPT = ", ".join(
    [
        "application/vnd.oci.image.manifest.v1+json",
        "application/vnd.docker.distribution.manifest.v2+json",
    ]
)


def _fetch(url: str, *, headers: dict[str, str] | None = None) -> tuple[bytes, dict[str, str]]:
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read(), dict(response.headers.items())


def _blob_url(repo: str, digest: str) -> str:
    return f"{REGISTRY}/v2/{repo}/blobs/{digest}"


def _manifest_url(repo: str, ref: str) -> str:
    return f"{REGISTRY}/v2/{repo}/manifests/{ref}"


def main() -> None:
    index_bytes, _ = _fetch(_manifest_url(IMAGE, TAG), headers={"Accept": INDEX_ACCEPT})
    index = json.loads(index_bytes)

    if "manifests" in index:
        manifest_desc = None
        for candidate in index["manifests"]:
            platform = candidate.get("platform", {})
            if (platform.get("os"), platform.get("architecture")) == PLATFORM:
                manifest_desc = candidate
                break
        if manifest_desc is None:
            raise RuntimeError(f"Could not find manifest for platform {PLATFORM!r}")
    else:
        manifest_desc = {
            "mediaType": index.get("mediaType", "application/vnd.oci.image.manifest.v1+json"),
            "digest": index["config"]["digest"],
            "size": len(index_bytes),
        }

    manifest_bytes, manifest_headers = _fetch(
        _manifest_url(IMAGE, manifest_desc["digest"]),
        headers={"Accept": MANIFEST_ACCEPT},
    )
    manifest = json.loads(manifest_bytes)
    manifest_media_type = manifest.get(
        "mediaType",
        manifest_headers.get("Content-Type", "application/vnd.oci.image.manifest.v1+json").split(";", 1)[0],
    )

    temp_dir = Path(tempfile.mkdtemp(prefix="oci-archive-"))
    try:
        def write_blob(digest: str, payload: bytes) -> Path:
            algo, hex_digest = digest.split(":", 1)
            if algo != "sha256":
                raise RuntimeError(f"Unsupported digest algorithm: {algo}")
            path = temp_dir / "blobs" / algo / hex_digest
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
            return path

        manifest_path = write_blob(manifest_desc["digest"], manifest_bytes)

        config_digest = manifest["config"]["digest"]
        config_bytes, _ = _fetch(_blob_url(IMAGE, config_digest))
        write_blob(config_digest, config_bytes)

        for layer in manifest["layers"]:
            layer_digest = layer["digest"]
            layer_bytes, _ = _fetch(_blob_url(IMAGE, layer_digest))
            write_blob(layer_digest, layer_bytes)

        (temp_dir / "oci-layout").write_text('{"imageLayoutVersion":"1.0.0"}\n', encoding="utf-8")
        index_payload = {
            "schemaVersion": 2,
            "manifests": [
                {
                    "mediaType": manifest_media_type,
                    "digest": manifest_desc["digest"],
                    "size": manifest_path.stat().st_size,
                    "annotations": {"org.opencontainers.image.ref.name": TAG},
                }
            ],
        }
        (temp_dir / "index.json").write_text(json.dumps(index_payload, indent=2) + "\n", encoding="utf-8")

        with tarfile.open(ARCHIVE_PATH, "w") as archive:
            archive.add(temp_dir / "oci-layout", arcname="oci-layout")
            archive.add(temp_dir / "index.json", arcname="index.json")
            archive.add(temp_dir / "blobs", arcname="blobs")
    finally:
        shutil.rmtree(temp_dir)

    print(f"Wrote {ARCHIVE_PATH}")


if __name__ == "__main__":
    main()

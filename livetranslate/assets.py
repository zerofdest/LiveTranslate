"""Pinned model and runtime asset metadata."""

from dataclasses import dataclass
import re

ASR_DEFAULT = "cohere-transcribe-2"
NANO_ASR_MODEL = "cohere-transcribe-2-nano"
HAAS_ASR_MODEL = "haas-ja-v1.5"
VAD_DEFAULT = "silero+euphon"

# Update tags together with the corresponding package sizes and SHA-256 values.
LLAMA_TAG = "b13141"
LLAMA_BASE = "https://github.com/ggml-org/llama.cpp/releases"
LLAMA_RELEASE_URL = f"{LLAMA_BASE}/tag/{LLAMA_TAG}"
LLAMA_EXECUTABLE = "llama.exe"
MIN_LLAMA_BUILD = 12977


@dataclass(frozen=True)
class Asset:
    filename: str
    url: str
    size: str
    sha256: str
    runtime_executable: str | None = None

    def __post_init__(self):
        if not re.fullmatch(r"[a-f0-9]{64}", self.sha256):
            raise ValueError(f"Invalid SHA-256 for {self.filename}")


def model_asset(filename, repo, size, *, revision, sha256):
    """Pair an immutable Hugging Face revision with the file's Git LFS SHA-256."""
    url = f"https://huggingface.co/{repo}/resolve/{revision}/{filename}?download=true"
    return Asset(filename, url, size, sha256)


LLAMA_PACKAGES = tuple(
    Asset(
        f"llama-{LLAMA_TAG}-bin-win-{variant}.zip",
        f"{LLAMA_BASE}/download/{LLAMA_TAG}/llama-{LLAMA_TAG}-bin-win-{variant}.zip",
        size,
        sha256,
        runtime_executable=LLAMA_EXECUTABLE,
    )
    for variant, size, sha256 in (
        ("cuda-13.5-x64", "225 MB", "10bc06e1197476b8249ca1ed5483b237240a76f728fe1ad01534c6d1721e3357"),
        ("cuda-12.4-x64", "360 MB", "d86be9e222ca81682d3a0f7b82263ed04a65d60cba4e4e46ecb647c87549db03"),
        ("vulkan-x64", "37 MB", "eb8bf92ec3184e45c6c7ec9f3f23127cdf8bafb690f16de1aec151269d39891b"),
        ("cpu-x64", "24.5 MB", "600e725a3e7747e35ad229c88af004a0daab6c3b0f3cfc5de0ae245a75f089fc"),
        ("cpu-arm64", "13 MB", "4e23cef0671dcda65c2e644d217e71791779748b2e5f548911d1c91d619fd170"),
        ("cuda-13.5-arm64", "213 MB", "16fee5eb7d66f4b6438b4dc9951b91cd5f98baf06a25156591d4c837656ceeab"),
        ("opencl-adreno-arm64", "14.1 MB", "5ba36e963f786c05881d03687fba74ce239b8cfa227473f162a4d956b4c45144"),
        ("openvino-2026.5-x64", "103 MB", "6bbf5395f1835f603025b89145d949022b1feeb5814d26b6eedc695bef3e383f"),
        ("rocm-10.0-x64", "301 MB", "cf890b58537cccd7d35f8083d47ab73bb2355285b91e12bf792f40afeb215c58"),
        ("sycl-x64", "168 MB", "bb685220c2b343b33df0b4d7271c615d9afb4021970f39a0e44e003cf4e448c0"),
        ("vulkan-arm64", "25.1 MB", "919568bdb9b19b0c6ea36404017f2344900517dcf1d3f28709fdc2cd6adebfd8"),
    )
)

PLAMO_MODEL = "plamo-3-translate-2b-Q4_K_M.gguf"
PLAMO_08B_MODEL = "plamo-3-translate-0.8b-Q4_K_M.gguf"
PLAMO_8B_MODEL = "plamo-3-translate-8b-Q4_K_M.gguf"
PLAMO_MODELS = frozenset((PLAMO_MODEL, PLAMO_08B_MODEL, PLAMO_8B_MODEL))
HYMT_18B_MODELS = ("Hy-MT3-1.8B-Q8_0.gguf", "Hy-MT3-1.8B-Q4_K_M.gguf")
HYMT_7B_MODELS = ("Hy-MT3-7B-Q8_0.gguf", "Hy-MT3-7B-Q4_K_M.gguf")
MODEL_ASSETS = {
    asset.filename: asset for asset in (
        model_asset(
            PLAMO_MODEL, "pfnet/plamo-3-translate-2b-GGUF", "1.81 GB",
            revision="784723518cc5a92bdca184a79b4b9934c9543b2d",
            sha256="1ffd9073afcc70e35ccc942428aa2b73d7aa2b9ea779bf504b775369e0276c13",
        ),
        model_asset(
            PLAMO_08B_MODEL, "pfnet/plamo-3-translate-0.8b-GGUF", "573 MB",
            revision="437115d67f543bcf630eac1cdc0735f8cdee4b2e",
            sha256="70891ec70dc7ab4205745a38307867c2881b99239f20327927633abfe4bc9ec6",
        ),
        model_asset(
            PLAMO_8B_MODEL, "pfnet/plamo-3-translate-8b-GGUF", "5.28 GB",
            revision="ac627e5679d01c716bddea731fa310a1b57f1d43",
            sha256="94e5d3f91b421f7c8900ddaac27b11a19f7441426c954bbb25a2fd60a1640187",
        ),
        model_asset(
            HYMT_18B_MODELS[0], "tencent/Hy-MT3-1.8B-GGUF", "1.91 GB",
            revision="02969629feae5b30a9c084179517a5de188f8862",
            sha256="03e246991a57d31fe01ac203331e032eabd327ffd0098e570411b811f6119af8",
        ),
        model_asset(
            HYMT_18B_MODELS[1], "tencent/Hy-MT3-1.8B-GGUF", "1.35 GB",
            revision="02969629feae5b30a9c084179517a5de188f8862",
            sha256="bae6e591103654ff43ef0de7d1492f6e6df1f955505f6bb2cc52e86fc399a942",
        ),
        model_asset(
            HYMT_7B_MODELS[0], "tencent/Hy-MT3-7B-GGUF", "8.73 GB",
            revision="4447cb3fa166b0a9b7219fe942a7fa979ac46423",
            sha256="f116ef733c802630375183ba5f6c8f92506f2d354ed708f5b2b9efb7cf621849",
        ),
        model_asset(
            HYMT_7B_MODELS[1], "tencent/Hy-MT3-7B-GGUF", "5.15 GB",
            revision="4447cb3fa166b0a9b7219fe942a7fa979ac46423",
            sha256="e08a5098918c6615e1a84fbe714637237bfdc832e17761bdde4bb65878eb17c9",
        ),
    )
}

CRISPASR_EXECUTABLE = "crispasr.exe"
# Required by the desktop Haas v1.5 and dual-VAD integration (see README).
CRISPASR_FEATURE_VERSION = (0, 8, 62)
CRISPASR_VERSION = (0, 8, 60)
CRISPASR_TAG = "v" + ".".join(map(str, CRISPASR_VERSION))
CRISPASR_BASE = "https://github.com/CrispStrobe/CrispASR/releases"
CRISPASR_RELEASE_URL = f"{CRISPASR_BASE}/tag/{CRISPASR_TAG}"
CRISPASR_DOWNLOAD_URL = f"{CRISPASR_BASE}/download/{CRISPASR_TAG}"
CRISPASR_PACKAGES = tuple(
    Asset(filename, f"{CRISPASR_DOWNLOAD_URL}/{filename}", size, sha256,
          runtime_executable=CRISPASR_EXECUTABLE)
    for variant, size, sha256 in (
        ("cuda13.zip", "587 MB", "854fadd5bd1db27022a4de23519893ac563b4ef179e43e71e82334ef4612c097"),
        ("cuda.zip", "800 MB", "e5f728c0238c8b89b798954d4ed14461f3f56d1ce13228c45c421477a6a1bd30"),
        ("cuda126.zip", "750 MB", "89e0c179d42467fdf776f97a6ef698ffd9e5d42fc3a505eb927837fb3cfc8384"),
        ("cuda13-non-cuda.zip", "204 MB", "12991a8b8508ceb0ed6491c82822530da5cda42f34815cf15624d91a69999a84"),
        ("cuda-non-cuda.zip", "247 MB", "1df6a43e89d90c411ab6dc236a5ece5cb50b29147c20c2178bf66e957462a28e"),
        ("cuda126-non-cuda.zip", "331 MB", "ea6869a60b342fd65510d3056319b3d31d25a89dcc021e651058f9236f6cf0c3"),
        ("vulkan.zip", "36.4 MB", "2cc6efa693eb5bec9cc9bce2d46f4c9e88c6af8d851b571d1f2839358fccdb3d"),
        ("cpu.zip", "9.55 MB", "fb8627056e18729c10128e542eb64792ccf77083c2a4f66a14999b37f1d19cbb"),
        ("cpu-legacy.zip", "8.99 MB", "4b07de82322b5ab40d73e5376a59217867658bab17e11fe5c0eda07d5ca28f34"),
    )
    for filename in (f"crispasr-windows-x86_64-{variant}",)
)
ASR_MODELS = {
    ASR_DEFAULT: model_asset(
        "cohere-transcribe-2-q8_0.gguf", "cstr/cohere-transcribe-2.0-GGUF", "2.31 GB",
        revision="22225efed010d41d55c7b6e188111088fab07be4",
        sha256="4f9e7fa9b5af1f4f993d6984f2218ffa38502a8578dc821f99aecefbea561820",
    ),
    NANO_ASR_MODEL: model_asset(
        "cohere-transcribe-2-nano-q8_0.gguf", "cstr/cohere-transcribe-2.0-nano-GGUF", "504 MB",
        revision="e6ea048e799a67d0d41085ccb48d72f34a6aaecb",
        sha256="190d17c4cc5eb57cea55d4b8dae41ec1c033c6f7e8a7bd1efcd526d0cc4e9037",
    ),
    HAAS_ASR_MODEL: model_asset(
        "haas-ja-v1.5-q8_0.gguf", "cstr/Haas-ja-v1.5-GGUF", "656 MB",
        revision="1b39a6ee9d942bb83f61fb3ef2b1a60cc0068005",
        sha256="f28ef2fb29850a0b9994e7dbfecf180b45a44227f48b065db04d9a5669bb1c55",
    ),
}
# The VAD is one fixed ensemble with two independently downloaded files.
# Tuple order matches the native "silero-path+euphon-path" model specification.
VAD_MODELS = {
    VAD_DEFAULT: (
        model_asset(
            "ggml-silero-v6.3.0.bin", "cstr/silero-vad-GGUF", "885 KB",
            revision="baa429e63d02402131ff3ed4369e9b40d4981627",
            sha256="93ecafbf3a42360a17ae2149ed24745587ce599d981c386ea48ab6fabcffdbd1",
        ),
        model_asset(
            "euphon-vad-r-q8_0.gguf", "tetiai/euphon-vad-r-GGUF", "7.17 MB",
            revision="b5aae6f9348292cd5b737601e8eedbc9fb87d5cc",
            sha256="0564bab3fa4b7891fdbd4b91617d9aa85b924e0a0b1cd851e5077b1a20208a59",
        ),
    ),
}

CRISP_BY_VARIANT = {a.filename.removeprefix("crispasr-windows-x86_64-"): a for a in CRISPASR_PACKAGES}
LLAMA_BY_VARIANT = {a.filename.removeprefix(f"llama-{LLAMA_TAG}-bin-win-").removesuffix(".zip"): a
                    for a in LLAMA_PACKAGES}


# Automatic download targets, keyed by the driver capability tier.
QUICK_RUNTIMES = {
    "vulkan": (CRISP_BY_VARIANT["vulkan.zip"], LLAMA_BY_VARIANT["vulkan-x64"]),
    "cuda124": (CRISP_BY_VARIANT["cuda126.zip"], LLAMA_BY_VARIANT["cuda-12.4-x64"]),
    "cuda128": (CRISP_BY_VARIANT["cuda.zip"], LLAMA_BY_VARIANT["cuda-12.4-x64"]),
    "cuda13": (CRISP_BY_VARIANT["cuda13.zip"], LLAMA_BY_VARIANT["cuda-13.5-x64"]),
}

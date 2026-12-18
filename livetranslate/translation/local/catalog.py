"""Pinned model and runtime asset metadata."""

from dataclasses import dataclass

LLAMA_RELEASE_URL = "https://github.com/ggml-org/llama.cpp/releases/tag/b13141"
LLAMA_EXECUTABLE = "llama.exe"
MIN_LLAMA_BUILD = 12977


@dataclass(frozen=True)
class Asset:
    filename: str
    url: str
    size: str = ""
    sha256: str = ""
    model_magic: tuple[bytes, ...] = (b"GGUF",)
    runtime_executable: str | None = None


LLAMA_PACKAGES = tuple(
    Asset(
        f"llama-b13141-bin-win-{variant}.zip",
        f"https://github.com/ggml-org/llama.cpp/releases/download/b13141/llama-b13141-bin-win-{variant}.zip",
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
    filename: Asset(filename, f"https://huggingface.co/{repo}/resolve/main/{filename}?download=true")
    for filename, repo in (
        (PLAMO_MODEL, "pfnet/plamo-3-translate-2b-GGUF"),
        (PLAMO_08B_MODEL, "pfnet/plamo-3-translate-0.8b-GGUF"),
        (PLAMO_8B_MODEL, "pfnet/plamo-3-translate-8b-GGUF"),
        *((model, "tencent/Hy-MT3-1.8B-GGUF") for model in HYMT_18B_MODELS),
        *((model, "tencent/Hy-MT3-7B-GGUF") for model in HYMT_7B_MODELS),
    )
}

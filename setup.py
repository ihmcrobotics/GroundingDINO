"""Installs GroundingDINO.

The compiled operators are optional: without them the model uses its PyTorch version of
the same operators, also on the GPU. To compile them (needs CUDA and an installed torch):

    GROUNDINGDINO_BUILD_OPS=1 pip install --no-build-isolation -e .
"""
import glob
import os

from setuptools import find_packages, setup


def compiled_operators():
    if os.environ.get("GROUNDINGDINO_BUILD_OPS") != "1":
        return {}
    from torch.utils.cpp_extension import CUDA_HOME, BuildExtension, CUDAExtension

    if CUDA_HOME is None:
        raise SystemExit("GROUNDINGDINO_BUILD_OPS=1 needs CUDA_HOME.")
    folder = os.path.join("groundingdino", "models", "GroundingDINO", "csrc")
    sources = [os.path.join(folder, "vision.cpp")]
    sources += glob.glob(os.path.join(folder, "**", "*.cpp")) + glob.glob(os.path.join(folder, "**", "*.cu"))
    flags = ["CUDA_HAS_FP16=1", "__CUDA_NO_HALF_OPERATORS__", "__CUDA_NO_HALF_CONVERSIONS__", "__CUDA_NO_HALF2_OPERATORS__"]
    extension = CUDAExtension(
        "groundingdino._C",
        sources,
        include_dirs=[os.path.abspath(folder)],
        define_macros=[("WITH_CUDA", None)],
        extra_compile_args={"cxx": [], "nvcc": [f"-D{flag}" for flag in flags]},
    )
    return {"ext_modules": [extension], "cmdclass": {"build_ext": BuildExtension}}


with open("requirements.txt") as file:
    requirements = [line.strip() for line in file if line.strip() and not line.startswith("#")]

setup(
    name="groundingdino",
    version="0.1.0",
    author="International Digital Economy Academy, Shilong Liu",
    url="https://github.com/IDEA-Research/GroundingDINO",
    description="open-set object detector",
    license="Apache-2.0",
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={"demo": ["opencv-python", "supervision>=0.22.0", "pycocotools"]},
    packages=find_packages(exclude=("configs", "tests")),
    **compiled_operators(),
)

from setuptools import setup, find_packages

setup(
    name="quantarena",
    version="1.0.0",
    description="Adversarial multi-agent trading simulator",
    author="Quantitative Research",
    python_requires=">=3.9",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.21.0",
        "pandas>=1.4.0",
        "torch>=2.0.0",
        "gymnasium>=0.28.0",
        "pyyaml>=6.0",
        "tqdm>=4.64.0",
        "matplotlib>=3.5.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
        ],
    },
)

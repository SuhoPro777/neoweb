from setuptools import setup, find_packages

setup(
    name="neoweb",
    version="1.0.0",
    description="neoweb - Standalone web backend library (works independently).",
    author="Neon Team",
    author_email="dev@neonlib.ai",
    packages=find_packages(),
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)

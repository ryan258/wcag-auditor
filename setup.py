import re
from pathlib import Path
from setuptools import setup, find_packages

ROOT = Path(__file__).parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
INIT = (ROOT / "wcag_auditor" / "__init__.py").read_text(encoding="utf-8")
VERSION = re.search(r'^__version__ = "(?P<version>[^"]+)"$', INIT, re.MULTILINE).group("version")

setup(
    name="wcag-auditor",
    version=VERSION,
    author="WCAG Auditor Contributors",
    description="CLI tool to audit websites for WCAG 2.2 compliance",
    long_description=README,
    long_description_content_type="text/markdown",
    url="https://github.com/ryan258/wcag-auditor",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "playwright>=1.49.0",
        "click>=8.1.0",
        "rich>=13.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-playwright>=0.4.0",
            "flake8>=5.0.0",
            "black>=22.0.0",
            "mypy>=0.990",
            "import-linter>=2.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "wcag-auditor=wcag_auditor.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Testing",
        "Topic :: Internet :: WWW/HTTP",
    ],
)

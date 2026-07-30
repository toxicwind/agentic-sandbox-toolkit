from setuptools import setup, find_packages

setup(
    name="skillforge",
    version="0.1.0",
    description="Universal skill packaging system for AI agents",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="toxicwind",
    author_email="toxicwind@users.noreply.github.com",
    url="https://github.com/toxicwind/skillforge",
    packages=find_packages(),
    install_requires=[
        "pyyaml>=6.0",
        "requests>=2.28",
    ],
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    entry_points={
        "console_scripts": [
            "skillforge=skillforge.cli:main",
        ],
    },
)

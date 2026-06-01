"""setup.py - Package installer for screenplay-agent.

安装与打包配置。"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="screenplay-agent",
    version="0.1.0",
    author="Nous Research",
    author_email="dev@nousresearch.com",
    description="AI-powered screenplay writing and storyboard generation agent",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/596600892/screenplay-agent",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Filmmakers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Creative Writing",
        "Topic :: Multimedia :: Video",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "screenplay=screenplay_agent.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)

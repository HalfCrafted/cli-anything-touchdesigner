from setuptools import setup, find_namespace_packages

setup(
    name="cli-anything-touchdesigner",
    version="0.1.0",
    description="CLI-Anything bridge for controlling TouchDesigner",
    long_description=open("README.md").read() if __import__("os").path.exists("README.md") else "",
    long_description_content_type="text/markdown",
    author="Claude Bridge",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    package_data={
        "cli_anything.touchdesigner": ["skills/*.md"],
    },
    install_requires=[
        "click>=8.0",
        "websockets>=12.0",
        "prompt_toolkit>=3.0",
    ],
    entry_points={
        "console_scripts": [
            "cli-anything-touchdesigner=cli_anything.touchdesigner.cli:main",
        ],
    },
    python_requires=">=3.10",
)

from setuptools import setup, find_packages

setup(
    name="zootoke",
    version="0.1.0",
    description="Zootoke - A cool pseudocode-inspired programming language by Ayaansh",
    author="Ayaansh Joshi",
    author_email="joshiayaansh@gmail.com",
    url="https://github.com/joshiayaansh/zootoke",
    packages=find_packages(),
    python_requires=">=3.7",
    install_requires=[
        "pyinstaller",  # needed for your build command
    ],
    entry_points={
        "console_scripts": [
            "zt=zootoke.__main__:main",  # CLI command 'zt' calls main() in zootoke/__main__.py
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
        "Topic :: Software Development :: Interpreters",
    ],
)

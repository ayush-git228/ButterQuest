from setuptools import setup, find_packages

setup(
    name="ButterQuest",
    version="1.0.0",
    author="Ayush Gupta",
    author_email="ayushgupta228@gmail.com",
    description="A gamified study focus application with timer, achievements, and scheduling.",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "ttkbootstrap>=1.10.1",
        "python-vlc>=3.0.18121",
        "Pillow>=9.2.0",
        "PyMuPDF>=1.21.1",
        "requests>=2.28.0",
    ],
    extras_require={
        "dev": [
            "autopep8>=2.0.0",
            "flake8>=6.0.0",
            "black>=23.1.0",
            "isort>=5.12.0",
            "pytest>=7.2.0",
            "pytest-cov>=4.0.0",
            "debugpy>=1.6.6",
            "wheel>=0.40.0",
            "setuptools>=67.0.0",
        ]
    },
    python_requires=">=3.8",
)
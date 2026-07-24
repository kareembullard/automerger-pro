from setuptools import setup, find_packages

setup(
    name="automerger_pro",
    version="2.0.0",
    packages=find_packages(),
    install_requires=[
        'pyyaml',
        'python-dateutil',
        'watchdog',
        'schedule',
        'rich',
        'nltk'
    ],
    author="Your Name",
    author_email="your.email@example.com",
    description="An intelligent file merging application with advanced classification and automation",
    long_description=open('docs/README.md').read(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/automerger_pro",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.8',
    entry_points={
        'console_scripts': [
            'automerger=src.main_app:main',
        ],
    },
    package_data={
        'automerger_pro': [
            'config/*.yaml',
            'data/*.json',
        ],
    },
)
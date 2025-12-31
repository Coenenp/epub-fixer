\# EPUBCheck Setup Guide



\## Where to Put epubcheck.jar



\### Recommended Location:

```

epub-fixer/

├── fix\_epub.py

├── tools/

│   └── epubcheck.jar    ← Put it here!

└── utils/

```



\## Download \& Install



\### Step 1: Download EPUBCheck

```bash

mkdir tools

cd tools

wget https://github.com/w3c/epubcheck/releases/download/v5.1.0/epubcheck-5.1.0.zip

unzip epubcheck-5.1.0.zip

mv epubcheck-5.1.0/epubcheck.jar .

```



\### Step 2: Install Java

```bash

\# Ubuntu/Debian

sudo apt install default-jre



\# macOS

brew install java



\# Verify

java -version

```



\### Step 3: Test

```bash

java -jar tools/epubcheck.jar --version

\# Output: EPUBCheck v5.1.0

```



\## Usage with Custom Path



```bash

\# Default (looks in ./tools/)

python fix\_epub.py book.epub --comprehensive



\# Custom location

python fix\_epub.py book.epub --epubcheck-jar /path/to/epubcheck.jar

```



\## What if EPUBCheck is Not Available?



The tool still works! It uses built-in validation:

\- Structure checking

\- File existence

\- Reference validation

\- Manifest/spine analysis



EPUBCheck provides additional benefits:

\- Detailed error messages with line numbers

\- Specific error codes (RSC-005, OPF-062, etc.)

\- EPUB 3 compliance checking



\## Troubleshooting



\### "Java not found"

Install Java (see Step 2 above)



\### "epubcheck.jar not found"

```bash

ls -la tools/epubcheck.jar  # Verify file exists

```



\### Permission denied

```bash

chmod +x tools/epubcheck.jar

```


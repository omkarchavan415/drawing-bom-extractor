# BOM extractor

Requires Python 3.12 or 3.13 and the Tesseract executable with English language data.
On Windows, install Tesseract in Program Files/Tesseract-OCR or add its directory to PATH.
On Debian or Ubuntu install tesseract-ocr and tesseract-ocr-eng.

From this directory run:

    python -m venv .venv

Activate the environment (Windows PowerShell: .\.venv\Scripts\Activate.ps1, Linux: source .venv/bin/activate).
Then run:

    python -m pip install -r requirements.txt
    python extract.py pdfs/ out/
    python -m streamlit run app.py

Place only drawing PDFs in pdfs/. The CLI writes one UTF-8 JSON per drawing.
Use the challenge pack validator with the output directory.
Run the included regression check with python -m unittest discover -s tests.

## Deployment

Build and run from this directory with Docker:

    docker build -t bom-extractor .
    docker run --rm -p 8501:8501 bom-extractor

Open http://localhost:8501. For hosted deployment choose a Docker web service
with this directory as its build context. The server uses PORT if the host sets
it, otherwise 8501. OCR runs on the server CPU and needs the bundled English
language data. The upload and result are held in the Streamlit session.
## Render free web service

Put this project at the top level of a GitHub repository. In the Render dashboard
choose New > Blueprint, connect the repository, review the free web service in
render.yaml, then deploy. When the health check passes, open the generated
onrender.com address and upload examples/bench-fixture.pdf. Expect two rows.
The first visit after inactivity can take longer while the free service wakes up.

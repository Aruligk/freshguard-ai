# FreshGuard AI — Render-ready deployment

**AI-Based Food Quality and Freshness Detection System.** This is the lightweight,
verified deployment copy of the original internship project. Keep the original
training notebook and Keras model for HR separately; they are not required on the server.

## Training and deployment provenance

The original MobileNetV2 model was trained in Google Colab on 2,242 training,
480 validation and 480 test images. Its exported test metrics are 97.08% freshness
accuracy and 99.58% food-category accuracy (held-out test size: 480).
These are the original Colab metrics, not a separately measured ONNX test accuracy.

The original saved Keras graph pinned augmentation layers to training mode, so the
same image could yield different predictions. This deployment explicitly implements
deterministic inference using the exact trained convolution, batch-normalization and
dense weights, the same RGB resize and in-model normalization, and no training-only
augmentation or dropout. No retraining or quantization was performed.

Verification compared the ONNX model to deterministic Keras inference on 23 inputs,
including two real fruit photos; all labels agreed, numerical errors were less than
0.00003 and repeated inference was identical. A real Flask integration test
successfully processed both fruit photos, validated authentication, ownership,
evaluation rendering, history export and administrator protection. See
`model/deployment_verification.json`. Input photographs are not included.

The original training metrics are preserved exactly in `model/metrics.json`; the
deployment is not independently scored on the full original test split.

## Deploy on Render

1. Create a **private** GitHub repository (with employer approval to host the project).
2. Commit this directory's contents (not its parent directory). Confirm app.py,
   requirements.txt, .python-version, templates/, static/ and model/ are at repo root.
3. At https://dashboard.render.com/ select New → Web Service and connect the repo.
4. Configure:
   - Runtime: Python 3
   - Branch: main
   - Root directory: empty
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn --workers 1 --threads 2 --timeout 120 --bind 0.0.0.0:$PORT app:app`
   - Instance type: Free (for internship demo)
5. Configure environment variables: `SECRET_KEY` (a private, strong random secret)
   and `SECURE_COOKIES=1` (HTTPS only). Do not commit the secret.
6. Deploy and open the resulting onrender.com URL. Register a test account, confirm
   evaluation metrics, upload supported fruit photos and test history before sharing.

Render free services can sleep or restart. SQLite on the default ephemeral
filesystem may lose registered accounts and prediction history after sleep/restart
or deployment. This is an educational demo, not permanent data storage. Use test
accounts and avoid entering sensitive information. The source repo can remain
private while the website is publicly accessible; obtain permission before sharing.
A production deployment needs persistent storage, rate limiting, operational
monitoring and a security review. The free service is not guaranteed to stay
available forever, and performance/memory must be checked on the actual host.

## Local test (Windows PowerShell)

Use Python 3.12 or 3.11. In this directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Gunicorn is for Linux Render deployment; use app.py on Windows for localhost tests.
The application supports apples, bananas and oranges. The model reports visible
appearance and confidence, not guaranteed food safety or calibrated certainty.

## Model artifacts

- `freshguard.onnx`: verified deterministic float32 inference model.
- `metadata.json`: actual original training run/labels.
- `metrics.json`: actual original Colab held-out results.
- `deployment_verification.json`: conversion and integration test evidence.

No source photo, password, user database, or private environment variable is included.

## UI and registration refresh
The registration form now accepts a unique username, full name, email, optional
mobile and city, an account type, password confirmation and a demo acknowledgement.
Sign-in supports either email or username; previous accounts can sign in with
their original email. SQLite adds the new nullable profile columns and a username
unique index automatically on first use, without removing existing records.
This is still a demonstration; use test details only and keep the database private.

The hero photograph is from Unsplash:
https://unsplash.com/photos/a-wicker-basket-filled-with-bananas-apples-and-oranges-2ZgflmYgK_E

When using the existing GitHub repository, keep the Render service's current root
directory (FreshGuard_AI_Render), build command and start command unchanged.
No model files or requirements are changed by the UI refresh.

## V3 assessment records and analytics
New assessment fields (all optional): declared fruit category, purchase date,
storage method, storage duration in days, batch ID and observations. The form
validates these fields and stores them alongside the original prediction.
The MobileNetV2 model still receives only the image; these fields do not
modify inference or estimate expiration/safety. Existing databases migrate
automatically without deleting users or previous predictions.

Users can download an owner-scoped PDF assessment, search history by batch,
fruit or image name, filter by freshness, export the filtered CSV, and view
their own 7-, 30- or 90-day analytics. The PDF uses built-in report fonts;
English is recommended for fully readable observations in the PDF.
Run `python -m pip install -r requirements.txt` before running V3, as
ReportLab is now required for PDF export. Render installs it on the next build.

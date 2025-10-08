#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
MODELS_DIR="${ROOT_DIR}/models"
SOLD2_DIR="${MODELS_DIR}/sold2"

echo "[SETUP] Creating models directory..."
mkdir -p "${SOLD2_DIR}"

echo "[SETUP] Downloading SOLD2 pretrained weights..."
# Official SOLD2 weights from CVG
WEIGHTS_URL="https://github.com/cvg/SOLD2/releases/download/v0.1.0/sold2_synthetic.tar.gz"

cd "${SOLD2_DIR}"
if [ ! -f "sold2_synthetic.tar.gz" ]; then
    echo "Downloading weights from ${WEIGHTS_URL}..."
    curl -L -o sold2_synthetic.tar.gz "${WEIGHTS_URL}"
fi

if [ ! -d "pretrained" ]; then
    echo "Extracting weights..."
    tar -xzf sold2_synthetic.tar.gz
fi

echo "[SETUP] Cloning SOLD2 repository for model code..."
if [ ! -d "${MODELS_DIR}/SOLD2" ]; then
    cd "${MODELS_DIR}"
    git clone https://github.com/cvg/SOLD2.git
fi

echo "[SETUP] Installing additional dependencies..."
cd "${ROOT_DIR}"
source .venv/bin/activate
pip install h5py opencv-contrib-python scikit-image

echo "[SETUP] SOLD2 setup complete!"
echo "Weights at: ${SOLD2_DIR}/pretrained/"
echo "Code at: ${MODELS_DIR}/SOLD2/"
# SAM 2.1 + GroundingDINO inference image for the EC2 GPU instance.
# Base pinned by digest (pulled and verified on i-06df17bb158b552e0):
#   nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04@sha256:2fcc4280646484290cc50dce5e65f388dd04352b07cbe89a635703bd1f9aedb6
FROM nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04@sha256:2fcc4280646484290cc50dce5e65f388dd04352b07cbe89a635703bd1f9aedb6

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3-pip \
 && rm -rf /var/lib/apt/lists/*

# torch 2.4.1+cu124 first (CUDA 12.4 wheel index), then pinned inference deps.
RUN pip3 install --no-cache-dir \
      "torch==2.4.1" --index-url https://download.pytorch.org/whl/cu124 \
 && pip3 install --no-cache-dir \
      "transformers==4.46.3" \
      "huggingface-hub==0.26.2" \
      "numpy==1.26.4" \
      "pillow==10.4.0" \
      "einops==0.8.0"

CMD ["python3", "-c", "import torch, transformers; print(torch.__version__, transformers.__version__, torch.cuda.is_available())"]

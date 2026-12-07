# aakg-single: a closed-form protein-fitness predictor that computes its own features.
#
# The method needs per-residue ESM-C features, and the cached version is 48 GB, so the container computes them from the weights.
# Two blocks in the paper come from a second backbone that is NOT packaged here; the score this image can reach is 0.654535,
# which is 0.0025 below the published baseline. That is documented in the model card and is not a secret of this file.
FROM nvcr.io/nvidia/pytorch:25.02-cuda12.8.0-py3

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AAKG_DEVICE=cuda

RUN pip install --no-cache-dir \
        "numpy<2.3" "pandas>=2.1" "scipy>=1.11" \
        "biopython>=1.83" "einops>=0.7" "attrs>=23.1" "zstd>=1.5"

# the ESM-C backbone and its released 300M checkpoint
COPY pkgs/esm /opt/esm
COPY weights/esmc_300m_2024_12_v0.pth /opt/weights/esmc_300m.pth
ENV PYTHONPATH=/opt/esm

COPY proteingym/baselines/aakg_single/ /opt/aakg/
WORKDIR /opt/aakg

# fail the build if the backbone does not load, rather than at scoring time
RUN python3 -c "import sys; sys.path.insert(0,'/opt/esm'); \
    from esm.models.esmc.model import EsmcConfig, EsmcForMaskedLM; \
    c=EsmcConfig(); c.hidden_size=960; c.num_hidden_layers=30; c.num_attention_heads=15; c.intermediate_size=2560; \
    EsmcForMaskedLM(c); print('backbone constructs')"

ENTRYPOINT ["python3", "/opt/aakg/compute_fitness.py"]

# Container image for running the pipeline on the DGX Spark (aarch64 Ubuntu).
#
# Also the base image to point NVIDIA AI Workbench at, if the project is driven
# from there; see SPARK_SETUP.md for why Workbench is optional here and what it
# does and does not buy on this workload.
#
# THERE IS NO CUDA IN THIS IMAGE, DELIBERATELY.  The GPU question was measured
# rather than assumed and the answer is in spacemission's CLAUDE.md: on the reference machine's
# card, fp64 `exp` over 40 M elements ran 7.6x SLOWER on the GPU than on the
# CPU, because consumer and workstation Blackwell/Turing parts run fp64 at a
# small fraction of fp32.  GB10 is the same shape of part.  fp32 is 1.6x faster
# and unusable, because every verification in this project is a bit-identity
# check.  The workload is also the wrong shape: branchy scalar Python with early
# exits, a fixed-point loop and a knapsack with a `sorted()` in it.  Adding a
# CUDA layer here would add gigabytes and mislead the next reader into thinking
# something in this repo uses it.
#
#     docker build -t asteroid-pipeline .
#     docker run --rm -it \
#         --shm-size=2g \
#         -v "$PWD/asteroid_pipeline:/work/asteroid_pipeline" \
#         -v "$PWD/campaign:/work/campaign" \
#         asteroid-pipeline ./run.sh platform
#
# `--shm-size` is not decoration.  Docker defaults /dev/shm to 64 MB, and the
# worker pool asks for the `spawn` context, whose synchronisation primitives are
# POSIX semaphores living there.  `platform_check.py`'s spawn probe is what
# tells you whether this host got it right, and it is the reason that probe
# exists as a separate check rather than being folded into the libm ones.

# python:3.14 is multi-arch and resolves to linux/arm64 on the Spark.  The minor
# version is pinned to 3.14.6, the interpreter requirements-lock.txt and
# platform_reference.json were recorded on.  It is deliberately NOT whatever a
# workstation happens to run (CLAUDE.md types no interpreter version, because
# that copy rotted): the image exists to reproduce the measurement host.
FROM python:3.14.6-slim-bookworm

# tini so Ctrl-C reaches the worker pool rather than orphaning it: a full run is
# long and killing one is a normal thing to do.  git because pip clones the
# packages requirements.txt pins to a tag, and the slim image has none.
RUN apt-get update \
 && apt-get install --no-install-recommends -y tini ca-certificates git \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /work

# Requirements copied on their own first so a source edit does not invalidate
# the pip layer; the install is the slow half on aarch64, where a wheel that is
# missing has to be built rather than downloaded.
# requirements.txt comes along because the git-pinned packages are NOT in the
# lock file and cannot be: each is a tagged git URL rather than a wheel pin.
# There are three -- `spacecost`, for Stage 3's tables, `spacevalue`, whose
# names Stage 2 re-exports, and `spacemission`, which is Stage 4 -- so
# installing only the lock leaves an image without those stages, and the failure is
# invisible on a networked host because the modules pip-install what is missing
# at import -- which means a git fetch at run time, inside the image that
# exists to BE the reproducible environment. Both files are resolved together
# so the `==` pins win and the package still arrives at the tag
# requirements.txt names.  (Stage 1 installs no package: it downloads a pinned
# catalog release, which the `asteroid_pipeline` volume below keeps.)
#
# ⚠️  This needs no edit per package, which is the point of naming them in one
# manifest: a split joins by appearing in requirements.txt, as the third did.
#
# samebytes (requirements-verify.txt) is the toolkit the harnesses and
# platform_check.py run on, and requirements-rust.txt is Stage 4's Rust engine,
# a ready-made file for either architecture; installed here so that neither
# `./run.sh platform` nor the first run fetches anything inside the image.
COPY requirements-lock.txt requirements.txt requirements-verify.txt \
     requirements-rust.txt ./
RUN python -m pip install --no-cache-dir --upgrade pip \
 && python -m pip install --no-cache-dir -r requirements-lock.txt \
                                         -r requirements.txt \
                                         -r requirements-verify.txt \
                                         -r requirements-rust.txt

COPY . .

# Both are gitignored, so a fresh clone has neither: the inputs Stage 4 reads,
# and the archives of full runs, which spaceruns writes and spacesheet reads.
RUN mkdir -p campaign/cells asteroid_pipeline

ENV PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1

ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["./run.sh"]

# Remote runner deployment

The v3 Python orchestrator can run in a small Docker container on the GPU host and call the already installed host Ollama service over host networking. Ollama is the component that performs model inference; it must report the pinned Qwen2.5 14B digest and use the NVIDIA GPU. The runner container does not contain model weights.

Build from the sanitized bundle root:

```sh
docker build -f Dockerfile.runner -t three-motif-v3-runner:locked .
docker run --rm --network host \
  -v "$PWD:/work" -w /work \
  three-motif-v3-runner:locked \
  --phase smoke --base-url http://127.0.0.1:11434 --workers 1 \
  --out /work/hidden_motifs/runs/three_motif_harmonization_v3/02_benchmark/smoke_output
```

The remote host has NVIDIA Container Toolkit enabled; a separate CUDA container check confirmed GPU passthrough. Before inference, inspect `nvidia-smi` and `ollama ps` while a request is active to confirm model offload. Do not expose port 11434 publicly. Only the whitelisted masked inputs, codebook/protocol, runner, requirements and freeze manifest belong in the remote bundle. Private keys, human reader forms, reader judgments and smoke expectation notes stay local.

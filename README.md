# Relay · Never Solve It Twice

**What should the next support shift remember, and when should it stop?** Three agents handle a missing chart. One finds a fix, one reuses it, and one catches an upgrade.

[Watch the 80-second film](https://relay-contextcon-hibi89.godls5898.workers.dev/) · [Explore the ticket replay](https://relay-contextcon-hibi89.godls5898.workers.dev/Relay.html) · [Inspect the run](docs/final.json)

![Ticket 107 connecting to ticket 101 through Meko](docs/desk1440.jpg)

## Try it offline

Open `docs/index.html` or `docs/Relay.html` locally. Choose Learn, Reuse and Hold. Compare the memory reference on tickets 101, 107 and 131. Use Full run to inspect other tickets. Check a file validates internal references in a local JSON export. The two PDF samples illustrate the symptom and desired result. The app makes no changes to customer files.

Run `python check.py` to check the 36 recorded outcomes with the standard library. Public data uses shortened memory and datapack references and local turn labels.

## Run a fresh experiment

Use Python 3.11, [Meko](https://github.com/yugabyte/meko/releases) (tested on Linux x64 release 1.20261215.0) and [Ollama](https://ollama.com) locally. Extract Meko with its bundled models into ~/relay-meko so bin/meko is inside it. Keep the server on loopback. Start Ollama and use a separate terminal for the following server.

```sh
~/relay-meko/bin/meko serve --port 17877 --data-dir ~/relay-meko/store
```

In the repository root, with a virtual environment active, run the following on Linux. On Windows with Ubuntu WSL and local Windows Ollama, start Meko in WSL, skip the export line and run the Python commands in Windows. The bridge reads the local token via WSL. Keep your token private.

```sh
export MEKO_TOKEN="$(~/relay-meko/bin/meko token --data-dir ~/relay-meko/store)"
ollama pull qwen3:4b-instruct
python -m pip install -r requirements.txt
mkdir -p replay
python run.py --out replay/final.json
python check.py replay/final.json
python render.py replay/final.json
python proof.py replay/final.json
```

Open replay/Relay.html. Each run writes a new local datapack and artifact. For manual approval use `python run.py --review --out manual.json`. Rejections change the expected sequence. The checker and case study expect the default fixture, and manual exports can be inspected as JSON. Only render trusted, locally generated runs.

## Why Meko matters

1. A new datapack indexes the Atlas handbook. Each ticket opens a separate conversation. The three named support roles use one controller and one shared model.
2. context_search retrieves prior decisions. Promotion moves a saved fix into the knowledge base, so Relay also follows memory IDs on promoted chunks. The in-process ledger checks IDs, exact text and issue codes. A ledger entry alone cannot trigger reuse.
3. On a miss, knowledgebase_search supplies the handbook. Qwen selects an article code. The controller checks the release and exact article against an answer key, then calls memory_add and memory_promote. The human review option replaces the key.
4. A matching approved fix skips generation. A release mismatch holds the reply. conversation_add_message records the outcome and artifact_put stores the run. No replies are sent externally.

## Recorded local experiment

|Path|Tickets|Median elapsed|Median workflow steps|Total Qwen input + output tokens|
|---|---:|---:|---:|---:|
|First encounter|6|906.05 ms|8|1,300|
|Matching repeat|24|299 ms|4|0|
|Different release|6|201.3 ms|4|0|

One synthetic run with six issue codes and templated repeats. Timing includes per-ticket calls and excludes initial indexing and final artifact upload. Steps are workflow labels. Embeddings and reranking still use compute. The comparison measures two paths with different workloads. It cannot isolate Meko's contribution versus a cache or predict production savings. The approval ledger lasts for one run. Cross-restart approval recovery, concurrent edits and untrusted input need further work.

Built with AI assistance for ContextCon challenge 2. The film dramatizes the recorded replay with synthetic English dialogue and captions.

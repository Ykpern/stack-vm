# Stack Virtual Machine

[![Tests](https://github.com/Ykpern/stack-vm/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/stack-vm/actions/workflows/tests.yml)

A virtual machine can be understood through the relationship between instruction dispatch, operand stack and control flow. The program report makes successful termination and bounded error cases visible.

## How it works

The interpreter parses labels and stack instructions and executes within a maximum step budget. The independent static analyzer builds jump and fall-through edges, estimates stack effects, flags possible underflow and recognizes a repeated program counter in the inspected execution path.

### Static instruction flow and stack effects

The static analyzer follows a limited program path, detects repeated instruction positions, calculates stack requirements and marks underflow risk.

```mermaid
flowchart TD
    A["Instruction source with labels"] --> B["Parse labels and instruction list"]
    B --> C["Build jump and fall-through edges"]
    C --> D{"Program counter inside instruction list?"}
    D -->|No| K["Return reachable count, loop and peak stack"]
    D -->|Yes| E{"Instruction visited before?"}
    E -->|Yes| F["Flag loop"]
    F --> K
    E -->|No| G["Determine required operands"]
    G --> H{"Stack height meets requirement?"}
    H -->|No| I["Flag underflow"]
    I --> K
    H -->|Yes| J["Apply stack effect and update peak"]
    J --> L{"Outgoing edge exists?"}
    L -->|Yes| M["Move to jump target or next instruction"]
    M --> D
    L -->|No| K
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/stack-vm.git
cd stack-vm
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`programs` contains an ID and line-oriented instruction source; `max_steps` bounds interpreted execution.

| Field | Shape in the fixture |
| --- | --- |
| `max_steps` | integer |
| `programs` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "max_steps": 20,
  "programs": [
    {
      "id": "add",
      "source": "PUSH 2\nPUSH 3\nADD\nHALT"
    },
    {
      "id": "loop",
      "source": "loop:\nJMP loop"
    },
    {
      "id": "invalid",
      "source": "PUSH 1\nPUSH 0\nDIV"
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `completed` | Completed core programs | `1` |
| `failed` | Core failed programs | `2` |
| `engineering_analysis.programs` | Static loop, reachability and stack estimates | 3 items; first: `{"id": "add", "instructions": 4, "reachable": 4, "loop": false, "underflow": false, "peak_stack": 2}` |

The `engineering_analysis` section comes from `static_bytecode_analysis.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Run a valid arithmetic program, a self-loop and one containing stack misuse; compare the two reports.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`instruction_vm.py`](instruction_vm.py) | Interpret stack instructions. |
| [`program_suite.py`](program_suite.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`static_bytecode_analysis.py`](static_bytecode_analysis.py) | Inspect control flow and stack effects. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Arithmetic, conditional jump and infinite-loop budget enforcement.

The scenario and `static_bytecode_analysis.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_static_bytecode_analysis.py`](test_static_bytecode_analysis.py) pins the following sample expectations (excerpt):

```python
self.assertTrue(report['programs'][1]['loop'])
self.assertEqual(report['programs'][0]['peak_stack'], 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_instruction_vm.py
python test_program_suite.py
python test_server.py
python test_static_bytecode_analysis.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The static analysis is a limited path walk, not a full verifier or exhaustive abstract interpreter. No general-purpose source execution is supported.

A natural next step would be to add parser diagnostics, VM state inspection, a compiler frontend and sandbox validation.

# Stack Virtual Machine

A virtual machine can be understood through the relationship between instruction dispatch, operand stack and control flow. The program report makes successful termination and bounded error cases visible.

[![Tests](https://github.com/Ykpern/stack-vm/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/stack-vm/actions/workflows/tests.yml)

## Runtime bounds complement static inspection

The interpreter parses labels and stack instructions and executes within a maximum step budget. The independent static analyzer builds jump and fall-through edges, estimates stack effects, flags possible underflow and recognizes a repeated program counter in the inspected execution path.

A jump graph reveals possible paths but does not replace execution. Step limits bound a looping demonstration; stack effects estimate operand requirements without treating every program as a valid runtime trace.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`instruction_vm.py`](instruction_vm.py) | Interpret stack instructions | `run` |
| [`program_suite.py`](program_suite.py) | Execution and static report (scenario orchestration) | `base_run`, `run` |
| [`static_bytecode_analysis.py`](static_bytecode_analysis.py) | Inspect control flow and stack effects | `inspect`, `analyze` |

## One completed program and two failure modes

A four-instruction addition program halts successfully, while a self-jump exhausts the execution budget and a divide-by-zero case fails. The static analysis distinguishes reachable instructions, loop indicators and possible stack issues.

`programs` contains an ID and line-oriented instruction source; `max_steps` bounds interpreted execution.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Completed core programs | `1` | `completed` |
| Core failed programs | `2` | `failed` |
| Static loop, reachability and stack estimates | 3 items; first: `{"id": "add", "instructions": 4, "reachable": 4, "loop": false, "underflow": false, "peak_stack": 2}` | `engineering_analysis.programs` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/stack-vm.git
cd stack-vm
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Run a valid arithmetic program, a self-loop and one containing stack misuse; compare the two reports.

## Model assumptions and limits

The static analysis is a limited path walk, not a full verifier or exhaustive abstract interpreter. No general-purpose source execution is supported.

Further work: Add parser diagnostics, VM state inspection, a compiler frontend and sandbox validation.

## Algorithm verification

Core checks: Arithmetic, conditional jump and infinite-loop budget enforcement.

[`test_static_bytecode_analysis.py`](test_static_bytecode_analysis.py) checks the sample invariants, including:

```python
self.assertTrue(report['programs'][1]['loop'])
self.assertEqual(report['programs'][0]['peak_stack'], 2)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_instruction_vm.py
python test_program_suite.py
python test_server.py
python test_static_bytecode_analysis.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

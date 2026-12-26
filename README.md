# Stack Virtual Machine

A small instruction interpreter with arithmetic, stack operations, labeled jumps and an instruction budget. Run a plain-text assembly program.

## Run

```sh
python app.py factorial.asm
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Bytecode interpreter

Parse labels and line-oriented instructions into a program, dispatch operations over an operand stack and stop on an instruction budget.

## Data contract and behavior

Programs contain PUSH, arithmetic, stack operations, conditional/unconditional jumps and HALT.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Arithmetic, conditional jump and infinite-loop budget enforcement.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add parser diagnostics, VM state inspection, a compiler frontend and sandbox validation.

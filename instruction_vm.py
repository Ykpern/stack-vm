import argparse
from pathlib import Path

def run(source, max_steps=10000):
    code = []
    labels = {}
    for line in source.splitlines():
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        if line.endswith(':'):
            labels[line[:-1]] = len(code)
        else:
            code.append(line.split())
    stack = []
    pc = 0
    steps = 0
    while pc < len(code):
        if steps >= max_steps:
            raise RuntimeError('Instruction budget exceeded')
        row = code[pc]
        op = row[0].upper()
        pc += 1
        steps += 1
        if op == 'PUSH':
            stack.append(int(row[1]))
        elif op == 'DUP':
            stack.append(stack[-1])
        elif op == 'SWAP':
            stack[-1], stack[-2] = (stack[-2], stack[-1])
        elif op == 'DROP':
            stack.pop()
        elif op in ('ADD', 'SUB', 'MUL', 'DIV'):
            b, a = (stack.pop(), stack.pop())
            stack.append(a + b if op == 'ADD' else a - b if op == 'SUB' else a * b if op == 'MUL' else a // b)
        elif op == 'JMP':
            pc = labels[row[1]]
        elif op == 'JZ':
            if stack.pop() == 0:
                pc = labels[row[1]]
        elif op == 'HALT':
            break
        else:
            raise ValueError('Unknown instruction ' + op)
    return stack
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('program', type=Path)
    a = p.parse_args()
    print(run(a.program.read_text()))

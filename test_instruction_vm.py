from instruction_vm import run
assert run('PUSH 2\nPUSH 3\nMUL\nHALT') == [6]
assert run('PUSH 0\nJZ yes\nPUSH 8\nyes:\nPUSH 2') == [2]
try:
    run('loop:\nJMP loop', 10)
except RuntimeError:
    pass
else:
    raise AssertionError('Infinite loop not stopped')
print('3 checks passed')

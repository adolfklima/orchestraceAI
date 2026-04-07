# /fuzz - Binary Fuzzing with AFL++

Automated fuzzing workflow using American Fuzzy Lop++.

## Usage
```
/fuzz <target_binary> [--corpus <dir>] [--timeout <hours>]
```

## Workflow

### Phase 1: Setup
1. Verify AFL++ installed (`afl-fuzz --version`)
2. Check target binary exists and is executable
3. Create corpus directory if not provided
4. Set up output directory: `./fuzz_output/<target>_<timestamp>/`

### Phase 2: Instrumentation Check
```bash
# Check if binary is instrumented
afl-showmap -o /dev/null -- ./<target> < seed_input

# If not instrumented, suggest recompilation:
# CC=afl-clang-fast ./configure && make
```

### Phase 3: Seed Corpus
If no corpus provided:
- Generate minimal seeds based on target type
- Check for existing test cases in `tests/`, `testdata/`
- Use `afl-cmin` to minimize corpus

### Phase 4: Fuzzing
```bash
# Single core
afl-fuzz -i corpus/ -o fuzz_output/ -- ./target @@

# Multi-core (if available)
afl-fuzz -i corpus/ -o fuzz_output/ -M fuzzer01 -- ./target @@ &
afl-fuzz -i corpus/ -o fuzz_output/ -S fuzzer02 -- ./target @@ &
```

### Phase 5: Monitoring
- Check `fuzz_output/*/fuzzer_stats` for progress
- Report unique crashes: `fuzz_output/*/crashes/`
- Report hangs: `fuzz_output/*/hangs/`

### Phase 6: Triage
For each crash:
1. Reproduce: `./target < crash_input`
2. Get stack trace: `gdb -batch -ex "run < crash" -ex "bt" ./target`
3. Classify: NULL deref, buffer overflow, use-after-free, etc.
4. Assess exploitability (use crash_analyst persona if complex)

## Output Format
```
## Fuzzing Summary: <target>

**Duration:** X hours
**Executions:** X/sec
**Paths found:** X
**Crashes:** X unique
**Hangs:** X

### Crashes
| ID | Type | Exploitability | File |
|----|------|----------------|------|
| 001 | heap-buffer-overflow | HIGH | crashes/id:000000 |

### Recommended Next Steps
1. ...
```

## Requirements
- AFL++ (`apt install afl++` or build from source)
- Target compiled with instrumentation (afl-clang-fast)
- Seed corpus (or will generate minimal)

## Tips
- Use `AFL_AUTORESUME=1` to continue interrupted sessions
- For network targets, use `AFL_PRELOAD` with desock
- Memory limits: `AFL_MAP_SIZE` for large targets

# Installation and Verification Test Results

## Test Environment
- Platform: Google Colab
- OS: Ubuntu 24.04.5 LTS
- Python: 3.13.18
- Package manager: APT

## Results

| Tool | Test | Result |
|---|---|---|
| Verilator | APT installation | Passed |
| Verilator | Version 5.020 verification | Passed |
| GHDL | LLVM installation attempt | Backend verification failed |
| GHDL | GCC fallback installation | Passed |
| GHDL | VHDL compilation and elaboration | Passed |
| KiCad | Version compatibility | Not compatible |
| Icarus Verilog | Installation detection | Passed |
| Icarus Verilog | libvvp availability | Missing |
| NGHDL | Simulator and code-model detection | Passed; components missing |

## Observations
- Ubuntu APT provides KiCad 7.0.11, below the configured minimum of version 9.
- GHDL LLVM did not pass verification, but the GCC fallback succeeded.
- Generic Icarus Verilog installation is insufficient for eSim co-simulation.
- The custom NGHDL simulator and its code models were not installed.

## Limitations
- Full NGHDL source installation was not tested.
- macOS and Windows native installations were not tested.
- Google Colab results do not establish native desktop compatibility.

## Unit Tests
- Total tests: 33
- Passed: 33
- Failed: 0

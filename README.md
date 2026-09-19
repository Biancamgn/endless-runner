# Endless Runner - Tiny Tapeout

A VGA endless driving game. The road, the obstacles and every tree, bush and
rock are generated procedurally from screen position, so the course is
infinite and uses no memory.

- Design notes: [docs/info.md](docs/info.md)
- RTL: [src/project.v](src/project.v)
- Play it in the browser: https://vga-playground.com

| | |
|---|---|
| Top module | `tt_um_endless_runner` |
| Tiles | 1x1 |
| Pixel clock | 25.175 MHz |
| Yosys generic cell count | 3016 |
| Tests | 5 cocotb tests, all passing |

## Setting it up

Start from `https://github.com/TinyTapeout/ttihp-verilog-template`, then copy in
`info.yaml`, `src/project.v`, `docs/info.md`, `test/tb.v`, `test/test.py` and
`test/requirements.txt`. Keep the template's `.github/`, `LICENSE`, `.gitignore`
and `test/Makefile`.

## Running the tests

```bash
cd test
pip install -r requirements.txt
sudo apt-get install -y iverilog
make -B
```

Expect `TESTS=5 PASS=5 FAIL=0`. The vsync test simulates a full frame, so it
takes about a minute.

## Building

1. Settings -> Pages -> Source -> GitHub Actions
2. Actions -> gds -> Run workflow
3. Check Utilisation % in the gds summary

## License

Apache-2.0

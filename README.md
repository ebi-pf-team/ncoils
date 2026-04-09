# NCOILS

`ncoils` predicts coiled-coil propensity from protein sequences.

This `2.2.1` tree is based on Rob Russell's NCOILS, with InterProScan-focused changes:
- matrix data is embedded in code (no external matrix files)
- daemon mode is available via `-d`

## Build

```bash
make
```

This builds a single binary: `./ncoils`.

## Standalone mode

Read FASTA from stdin and print per-residue scores:

```bash
./ncoils < input.fasta
```

For InterPro-style coordinate summary output:

```bash
./ncoils -c < input.fasta
```

## Daemon mode

Run as a TCP daemon:

```bash
./ncoils -d <port> <pid_dir> <log_dir>
```

Example:

```bash
./ncoils -d 51717 /tmp /tmp
```

This creates:
- `/tmp/ncoilsd.pid`
- `/tmp/ncoilsd.access.log`
- `/tmp/ncoilsd.error.log`

Protocol:
- client sends one FASTA record over TCP
- server replies with raw `float32` values (one per residue)
- server closes the connection after sending the reply

Stop the daemon:

```bash
kill "$(cat /tmp/ncoilsd.pid)"
```

## Minimal Python client

A simple daemon client is provided at `test/client.py`.

Usage:

```bash
python3 test/client.py --file test/C04A11.3.fasta --host 127.0.0.1 --port 51717
```

It prints one line per residue:

```text
1     0.0106
2     0.0153
...
```

## License

GNU General Public License v2

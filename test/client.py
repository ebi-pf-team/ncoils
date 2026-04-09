#!/usr/bin/env python3
"""Minimal NCOILS daemon client (standard library only)."""

import argparse
import socket
import struct
import sys


def iter_fasta(path):
    name = None
    seq_chunks = []

    with open(path, "r", encoding="ascii") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if seq_chunks:
                    yield (name or "sequence"), "".join(seq_chunks)
                    seq_chunks = []
                header = line[1:].strip()
                name = header.split()[0] if header else "sequence"
            else:
                seq_chunks.append(line)

    if seq_chunks:
        yield (name or "sequence"), "".join(seq_chunks)


def query_daemon(host, port, timeout, name, sequence):
    payload = f">{name}\n{sequence}\n".encode("ascii")

    with socket.create_connection((host, port), timeout=timeout) as sock:
        sock.sendall(payload)
        sock.shutdown(socket.SHUT_WR)

        data = bytearray()
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            data.extend(chunk)

    if len(data) % 4 != 0:
        raise RuntimeError(
            f"daemon reply size ({len(data)} bytes) is not a multiple of 4"
        )

    count = len(data) // 4
    scores = struct.unpack(f"={count}f", data)
    return scores


def main():
    parser = argparse.ArgumentParser(description="Query ncoils daemon with FASTA input")
    parser.add_argument("--file", required=True, help="Input FASTA file")
    parser.add_argument("--host", default="127.0.0.1", help="Daemon host")
    parser.add_argument("--port", type=int, default=51717, help="Daemon port")
    parser.add_argument("--timeout", type=float, default=30.0, help="Socket timeout (s)")
    args = parser.parse_args()

    found = False
    for name, sequence in iter_fasta(args.file):
        found = True
        scores = query_daemon(args.host, args.port, args.timeout, name, sequence)

        print(f">{name}")
        if len(scores) != len(sequence):
            print(
                f"# warning: sequence length={len(sequence)} but received {len(scores)} scores",
                file=sys.stderr,
            )
        for idx, value in enumerate(scores, start=1):
            print(f"{idx} {value:10.4f}")

    if not found:
        raise SystemExit("no sequences found in input file")


if __name__ == "__main__":
    main()

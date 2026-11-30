#!/usr/bin/env python3
"""Falha se houver link interno quebrado no site construido."""
import os, re, sys, html
from urllib.parse import urlparse, unquote

raiz = sys.argv[1] if len(sys.argv) > 1 else "site"
quebrados = set()

for dp, _, arquivos in os.walk(raiz):
    for nome in arquivos:
        if not nome.endswith(".html"):
            continue
        caminho = os.path.join(dp, nome)
        if caminho.endswith("404.html"):      # usa URLs absolutas de producao
            continue
        corpo = open(caminho, encoding="utf-8", errors="ignore").read()
        corpo = corpo.split("<main", 1)[-1]
        for bruto in re.findall(r'<a[^>]+href="([^"]+)"', corpo):
            href = html.unescape(bruto)
            u = urlparse(href)
            if u.scheme or u.netloc or href.startswith("#") or not href:
                continue
            alvo = os.path.normpath(os.path.join(os.path.dirname(caminho), unquote(u.path)))
            if os.path.isdir(alvo):
                alvo = os.path.join(alvo, "index.html")
            if not os.path.exists(alvo):
                quebrados.add((os.path.relpath(caminho, raiz), unquote(u.path)))

for origem, destino in sorted(quebrados):
    print(f"::error::link quebrado em {origem} -> {destino}")

if quebrados:
    print(f"\n✗ {len(quebrados)} link(s) interno(s) quebrado(s)")
    sys.exit(1)
print("✓ nenhum link interno quebrado")
